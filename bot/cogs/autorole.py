import json
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands

CONFIG_FILE = Path(__path__).resolve().parent.parent / "config.json"
DANGEROUS = ("administrator", "manage_guild", "manage_roles", "manage_channels", "kick_members", "ban_members")

class AutoRole(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    def load_config(self) -> dict:
        if not CONFIG_FILE.exists():
            with open(CONFIG_FILE, "w") as f:
                json.dump({}, f)
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)

    def save_config(self, data: dict):
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=4)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return

        role_id = self.load_config().get(str(member.guild.id), {}).get("auto_role")
        role = member.guild.get_role(role_id) if role_id else None
        if role is None:
            return

        try:
            await member.add_roles(role, reason="Auto role")
        except discord.HTTPException as e:
            print(f"⚠️ Could not give auto role in [{member.guild.name}]: {e}")

    @app_commands.command(name="set-autorole", description="Set the role given to everyone on join")
    @app_commands.describe(role="The starter role")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only()
    async def set_autorole(self, interaction: discord.Interaction, role: discord.Role | None = None):
        config = self.load_config()
        guild_data = config.setdefault(str(interaction.guild.id), {})

        if role is None:
            guild_data.pop("auto_role", None)
            self.save_config(config)
            await interaction.response.send_message("✅ Auto role turned off.", ephemeral=True)
            return

        if role.is_default() or role.managed or any(getattr(role.permissions, p) for p in DANGEROUS):
            await interaction.response.send_message(
                "❌ That role can't be an auto role (@everyone, bot roles and roles with admin or moderation powers are blocked).",
                ephemeral=True,
            )
            return

        if role >= interaction.guild.me.top_role:
            await interaction.response.send_message(
                "❌ I can't give that role. Move my role above it in Server Settings, Roles.",
                ephemeral=True,
            )
            return

        guild_data["auto_role"] = role.id
        self.save_config(config)
        await interaction.response.send_message(
            f"✅ New members will get {role.mention} when they join.", ephemeral=True
        )

async def setup(bot: commands.Bot):
    await bot.add_cog(AutoRole(bot))