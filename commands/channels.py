import discord
from discord.ext import commands


class ChannelCreator(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="channel")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def channel(self, ctx):

        msg = await ctx.send("⏳ Creating incense-7, incense-8, and channels incense-301 to incense-400...")

        try:
            category_plan = (
                ("incense-7", range(301, 351)),
                ("incense-8", range(351, 401)),
            )

            for category_name, channel_numbers in category_plan:
                category = await ctx.guild.create_category(category_name)
                for channel_number in channel_numbers:
                    await ctx.guild.create_text_channel(
                        name=f"incense-{channel_number}",
                        category=category,
                    )

            await msg.edit(
                content="✅ Created categories incense-7 and incense-8 with channels incense-301 to incense-400."
            )

        except discord.Forbidden:
            await msg.edit(
                content="❌ I don't have permission to manage channels."
            )

        except discord.HTTPException as e:
            await msg.edit(
                content=f"❌ Discord API error: {e}"
            )


async def setup(bot):
    await bot.add_cog(ChannelCreator(bot))