import json
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands, tasks

CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.json"

class MemberCounter(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.member_update.start()

    def cog_unload(self):
        self.member_update.cancel()

    def load_config(self) -> dict:
        if not CONFIG_FILE.exists():
            with open(CONFIG_FILE, "w") as f:
                json.dump({}, f)
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)

    def save_config(self, data: dict):
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=4)

    async def update_guild_counter(self, guild: discord.Guild, channel_id: int):
        channel = guild.get_channel(channel_id)
        if not isinstance(channel, discord.VoiceChannel):
            return

        member_count = sum(1 for m in guild.members if not m.bot)
        new_name = f"👥 𝓜𝓔𝓜𝓑𝓔𝓡 : {member_count}"

        if channel.name != new_name:
            try:
                await channel.edit(name=new_name)
                print(f"✅ Updated [{guild.name}] counter to: {new_name}")
            except discord.HTTPException as e:
                print(f"⚠️ Failed to update counter in [{guild.name}]: {e}")

    @tasks.loop(minutes=15)
    async def member_update(self):
        config = self.load_config()
        for guild_id_str, guild_data in config.items():
            channel_id = guild_data.get("counter_channel")
            if not channel_id:
                continue

            guild = self.bot.get_guild(int(guild_id_str))
            if guild:
                await self.update_guild_counter(guild, channel_id)

    @member_update.before_loop
    async def before_member_update(self):
        await self.bot.wait_until_ready()

    @app_commands.command(name="setcounter", description="Set the voice channel for the live member counter")
    @app_commands.describe(channel="Select the voice channel to display the member count")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only()
    async def setcounter(self, interaction: discord.Interaction, channel: discord.VoiceChannel):
        await interaction.response.defer(ephemeral=True)

        config = self.load_config()
        guild_id = str(interaction.guild.id)

        if guild_id not in config:
            config[guild_id] = {}

        config[guild_id]["counter_channel"] = channel.id
        self.save_config(config)

        await self.update_guild_counter(interaction.guild, channel.id)

        await interaction.followup.send(
            f"✅ Member counter voice channel set to **{channel.name}**!",
            ephemeral=True
        )

    @setcounter.error
    async def setcounter_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "❌ You need **Administrator** permissions to use this command.",
                ephemeral=True
            )

async def setup(bot: commands.Bot):
    await bot.add_cog(MemberCounter(bot))
