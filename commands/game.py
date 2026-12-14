import discord
from discord.ext import commands


EMBED_TITLE_LIMIT = 256


def is_exact_word_guess(message_content, word):
    secret = (word or "").strip().casefold()
    guess = (message_content or "").strip().casefold()
    return bool(secret) and guess == secret


def build_game_embed(description, host):
    text = description.strip()
    if len(text) <= EMBED_TITLE_LIMIT:
        embed = discord.Embed(title=text, color=discord.Color.gold())
    else:
        embed = discord.Embed(description=text[:4096], color=discord.Color.gold())
    embed.add_field(name="Hosted by", value=host.mention, inline=False)
    embed.add_field(
        name="Instructions",
        value=(
            "Send only the exact word you think it is.\n"
            "If you think it is pikachu, send only `pikachu`."
        ),
        inline=False,
    )
    embed.set_footer(text="Send only the exact word you think it is. Example: pikachu, and only pikachu.")
    return embed


class Game(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.games = {}

    @commands.command(name="game")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    async def game(self, ctx, channel: discord.TextChannel, word: str, *, description: str):
        """Start a one-word guessing game in a channel."""
        secret = word.strip()
        clue = description.strip()
        if not secret or not clue:
            await ctx.send("❌ Usage: `o!game #channel <word> <description>`")
            return

        if len(clue) > 4096:
            await ctx.send("❌ The description is too long. Keep it under 4096 characters.")
            return

        replaced = channel.id in self.games
        self.games[channel.id] = {
            "word": secret,
            "host_id": ctx.author.id,
            "won": False,
        }

        try:
            await channel.send(embed=build_game_embed(clue, ctx.author))
        except (discord.Forbidden, discord.HTTPException):
            self.games.pop(channel.id, None)
            await ctx.send(f"❌ I couldn't send the game embed in {channel.mention}.")
            return

        if ctx.channel.id == channel.id:
            try:
                await ctx.message.delete()
            except (discord.Forbidden, discord.HTTPException):
                pass

        note = " The previous game in that channel was replaced." if replaced else ""
        await ctx.send(f"✅ Game started in {channel.mention}.{note}")

    @game.error
    async def game_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ Only administrators can use this command.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ Usage: `o!game #channel <word> <description>`")
        elif isinstance(error, commands.ChannelNotFound):
            await ctx.send("❌ I couldn't find that channel.")
        elif isinstance(error, commands.NoPrivateMessage):
            await ctx.send("❌ This command can only be used in a server.")
        else:
            raise error

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or message.guild is None:
            return

        game = self.games.get(message.channel.id)
        if game is None or game["won"]:
            return
        if not is_exact_word_guess(message.content, game["word"]):
            return

        game["won"] = True
        self.games.pop(message.channel.id, None)
        word = game["word"]

        await message.reply(
            f"🎉 Congratulations! The word was **{word}**.\n🏆 You have won the challenge!"
        )

        host = message.guild.get_member(game["host_id"])
        if host is None:
            try:
                host = await self.bot.fetch_user(game["host_id"])
            except (discord.NotFound, discord.HTTPException):
                host = None

        if host is None:
            return

        try:
            await host.send(
                f"🏆 **{message.author}** won your game in {message.channel.mention}.\n"
                f"The word was **{word}**.\n"
                f"{message.jump_url}"
            )
        except (discord.Forbidden, discord.HTTPException):
            await message.channel.send("⚠️ I couldn't DM the host about the winner.")


async def setup(bot):
    await bot.add_cog(Game(bot))
