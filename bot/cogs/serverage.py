import json
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands, tasks
from datetime import time, timedelta, timezone

CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.json"
TZ = timezone(timedelta(hours=7))
RUN_TIMES = [time(hour=h, tzinfo=TZ) for h in range(24)]

class ServerAge(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.age_update.start()

    def cog_unload(self):
        self.age_update.cancel()

    def load_config(self) -> dict:
        if not CONFIG_FILE.exists():
            with open(CONFIG_FILE, "w") as f:
                json.dump({}, f)
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
        
    def save_config(self, data: dict):
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=4)

    async def update_age_counter(self, guild: discord.Guild, channel_id: int):
        channel = guild.get_channel(channel_id)
        if not isinstance(channel, discord.VoiceChannel):
            return

        now = discord.utils.utcnow().astimezone(TZ)
        created = guild.created_at.astimezone(TZ)
        days = (now.date() - created.date()).days
        new_name = f"📅 𝓢𝓔𝓡𝓥𝓔𝓡 𝓐𝓖𝓔: {days} 𝓓𝓐𝓨𝓢"

        if channel.name != new_name:
            try:
                await channel.edit(name=new_name)
            except discord.HTTPException as e:
                print(f"⚠️ Failed to update server age in [{guild.name}]: {e}")

    @tasks.loop(time=RUN_TIMES)
    async def age_update(self):
        config = self.load_config()
        for guild_id_str, guild_data in config.items():
            channel_id = guild_data.get("server_age")
            if not channel_id:
                continue

            guild = self.bot.get_guild(int(guild_id_str))
            if guild:
                await self.update_age_counter(guild, channel_id)

    @age_update.before_loop
    async def before_age_update(self):
        await self.bot.wait_until_ready()
        await self.age_update()


    @app_commands.command(name="server-age", description="Set the voice channel for show server age")
    @app_commands.describe(channel="Select the voice channel to display")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only
    async def serverage(self, interaction: discord.Interaction, channel: discord.VoiceChannel):
        await interaction.response.defer(ephemeral=True)

        config = self.load_config()
        guild_id = str(interaction.guild.id)

        if guild_id not in config:
            config[guild_id] = {}

        config[guild_id]["server_age"] = channel.id
        self.save_config(config)

        await self.update_age_counter(interaction.guild, channel.id)

        await interaction.followup.send(f"✅ Server age voice channel set to **{channel.name}**!", ephemeral=True)

    @serverage.error
    async def serverage_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to use this command.", ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(ServerAge(bot))