import json
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands

MEMBER_FILE = Path(__file__).resolve().parent.parent / "member.json"

def load_data() -> dict:
    if not MEMBER_FILE.exists():
        with open(MEMBER_FILE, "w") as f:
            json.dump({}, f)
    with open(MEMBER_FILE, "r") as f:
        return json.load(f)

def save_data(data: dict):
    with open(MEMBER_FILE, "w") as f:
        json.dump(data, f, indent=4)

def build_profile_embed(member: discord.Member, name: str, age: int, gender: str) -> discord.Embed:
    embed = discord.Embed(
        title=f"𓆩 𝐌𝐄𝐌𝐁𝐄𝐑 👑 𝐏𝐑𝐎𝐅𝐈𝐋𝐄 𓆪",
        description=(
            "═════════════════════\n"
            f"𝑭𝑰𝑳𝑬: {member.mention}\n"
            "═════════════════════\n"
            f"𝑵𝑨𝑴𝑬: {name}\n"
            f"𝑨𝑮𝑬: {age}\n"
            f"𝑮𝑬𝑵𝑫𝑬𝑹: {gender}\n"
            "═════════════════════"
        ),
        color=discord.Color.blurple(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    return embed

class VerifyModal(discord.ui.Modal, title="Verify"):
    name = discord.ui.TextInput(label="Name", placeholder="ชื่อเล่น, ชื่อที่อยากให้เรียก, Aka.", max_length=32)
    age = discord.ui.TextInput(label="Age", placeholder="อายุเท่าไหร่", max_length=2)
    gender = discord.ui.Label(
        text="Gender",
        component=discord.ui.Select(
            options=[
                discord.SelectOption(label="Male"),
                discord.SelectOption(label="Female"),
                discord.SelectOption(label="Other"),
            ]
        ),
    )

    async def on_submit(self, interaction: discord.Interaction):
        if not self.age.value.isdigit():
            await interaction.response.send_message("❌ Age must be a number.", ephemeral=True)
            return

        name = self.user_name.value.strip()
        age = int(self.age.value)
        gender = self.gender.component.values[0]

        data = load_data()
        guild_data = data.setdefault(str(interaction.guild.id), {})
        profiles = guild_data.setdefault("profiles", {})
        profiles[str(interaction.user.id)] = {"name": name, "age": age, "gender": gender}
        save_data(data)

        channel_id = guild_data.get("documents_channel")
        channel = interaction.guild.get_channel(channel_id) if channel_id else None
        if isinstance(channel, discord.TextChannel):
            try:
                await channel.send(embed=build_profile_embed(interaction.user, name, age, gender))
            except discord.HTTPException as e:
                print(f"⚠️ Could not post to documents channel: {e}")

        await interaction.response.send_message("✅ Your info has been saved.", ephemeral=True)

class Verify(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="verify-test", description="Open the verify modal (test)")
    @app_commands.guild_only()
    async def verify_test(self, interaction: discord.Interaction):
        await interaction.response.send_modal(VerifyModal())

    @app_commands.command(name="set-documents", description="Set a channel that stores verified member documents")
    @app_commands.describe(channel="The documents channel")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only()
    async def set_documents(self, interaction: discord.Interaction, channel: discord.TextChannel):
        data = load_data()
        guild_data = data.setdefault(str(interaction.guild.id), {})
        guild_data["documents_channel"] = channel.id
        save_data(data)

        await interaction.response.send_message(
            f"✅ Documents channel set to {channel.mention}!", ephemeral=True
        )

    @app_commands.command(name="whois", description="Show info of a member")
    @app_commands.describe(member="Which member?")
    @app_commands.guild_only()
    async def whois(self, interaction: discord.Interaction, member: discord.Member):
        data = load_data()
        profile = data.get(str(interaction.guild.id), {}).get("profiles", {}).get(str(member.id))

        if not profile:
            await interaction.response.send_message(
                f"{member.display_name} hasn't verified yet.", ephemeral=True
            )
            return

        embed = build_profile_embed(member, profile["name"], profile["age"], profile["gender"])
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(Verify(bot))