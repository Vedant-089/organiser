import discord
from discord.ext import commands


class View(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="view")
    @commands.has_guild_permissions(manage_channels=True)
    async def view(self, ctx):

        guild = ctx.guild

        bot_member = guild.get_member(716390085896962058)

        if bot_member is None:
            try:
                bot_member = await guild.fetch_member(716390085896962058)
            except discord.NotFound:
                return await ctx.send("Bot member not found in this server.")

        msg = await ctx.send("Starting permission updates...")

        completed = 0
        updated = 0
        skipped = 0
        failed = 0

        for i in range(1, 401):
            channel_name = f"incense-{i}"

            channel = discord.utils.get(
                guild.text_channels,
                name=channel_name
            )

            if channel is None:
                skipped += 1
            else:
                try:
                    overwrite = channel.overwrites_for(bot_member)

                    overwrite.view_channel = True

                    await channel.set_permissions(
                        bot_member,
                        overwrite=overwrite,
                        reason="o!view command"
                    )

                    updated += 1

                except discord.Forbidden:
                    failed += 1

                except discord.HTTPException:
                    failed += 1

            completed += 1

            if completed % 10 == 0 or completed == 400:
                await msg.edit(
                    content=(
                        f"**View Permission Setup**\n"
                        f"`{completed}/400` done\n\n"
                        f"Updated: `{updated}`\n"
                        f"Skipped: `{skipped}`\n"
                        f"Failed: `{failed}`"
                    )
                )

        await msg.edit(
            content=(
                f"**View Permission Setup Complete!**\n\n"
                f"Total processed: `400/400`\n"
                f"Successfully updated: `{updated}`\n"
                f"Skipped (missing channels): `{skipped}`\n"
                f"Failed: `{failed}`"
            )
        )


async def setup(bot):
    await bot.add_cog(View(bot))