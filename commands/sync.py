import json
import os

import discord
from discord.ext import commands


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC_FILE = os.path.join(BASE_DIR, "sync.json")


def save_sync_data(data, path=None):
    with open(path or SYNC_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_sync_data(path=None):
    sync_path = path or SYNC_FILE
    if not os.path.exists(sync_path):
        save_sync_data({}, sync_path)
        return {}

    with open(sync_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    return data if isinstance(data, dict) else {}


def category_ids_for_guild(data, guild_id):
    raw_ids = data.get(str(guild_id), [])
    if isinstance(raw_ids, (int, str)):
        raw_ids = [raw_ids]
    if not isinstance(raw_ids, list):
        return []

    category_ids = []
    for raw_id in raw_ids:
        try:
            category_id = int(raw_id)
        except (TypeError, ValueError):
            continue
        if category_id not in category_ids:
            category_ids.append(category_id)
    return category_ids


def add_synced_category(data, guild_id, category_id):
    category_ids = category_ids_for_guild(data, guild_id)
    normalized_id = int(category_id)
    added = normalized_id not in category_ids
    if added:
        category_ids.append(normalized_id)
    data[str(guild_id)] = category_ids
    return added


class Sync(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        load_sync_data()

    @commands.command(name="sync")
    @commands.guild_only()
    @commands.has_permissions(administrator=True)
    async def sync(self, ctx):
        """Store this channel's category as an incense category."""
        category = getattr(ctx.channel, "category", None)
        if category is None:
            await ctx.send("❌ Run `o!sync` inside a channel that belongs to an incense category.")
            return

        sync_data = load_sync_data()
        added = add_synced_category(sync_data, ctx.guild.id, category.id)
        save_sync_data(sync_data)

        if added:
            await ctx.send(
                f"✅ Saved `{category.name}` as an incense category. "
                "`o!resume all` will restore the tracker bot's send permission in its channels."
            )
            return

        await ctx.send(f"ℹ️ `{category.name}` is already saved for this server.")

    @sync.error
    async def sync_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ Only administrators can use this command.")
        elif isinstance(error, commands.NoPrivateMessage):
            await ctx.send("❌ This command can only be used in a server.")
        else:
            raise error


async def setup(bot):
    await bot.add_cog(Sync(bot))
