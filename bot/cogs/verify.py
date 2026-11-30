import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands

MEMBER_FILE = Path(__file__).resolve().parent.parent / "member.json"
GIF_PATH = Path(__file__).resolve().parent.parent / "verify.gif"
TZ = timezone(timedelta(hours=7))

def load_data() -> dict:
    if not MEMBER_FILE.exists():
        with open(MEMBER_FILE, "w") as f:
            json.dump({}, f)
    with open(MEMBER_FILE, "r") as f:
        return json.load(f)

def save_data(data: dict):
    with open(MEMBER_FILE, "w") as f:
        json.dump(data, f, indent=4)

def current_year() -> int:
    return datetime.now(TZ).year

def current_age(profile: dict) -> int:
    year_passed = current_year() - profile.get("age_year", current_year())
    return profile["age"] + year_passed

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
    user_name = discord.ui.TextInput(label="Name", placeholder="ชื่อเล่น, ชื่อที่อยากให้เรียก, Aka.", max_length=32)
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

    def __init__(self, profile: dict | None = None):
        super().__init__()
        if profile:
            self.user_name.default = profile["name"]
            self.age.default = str(current_age(profile))
            for option in self.gender.component.options:
                option.default = option.label == profile["gender"]

    async def on_submit(self, interaction: discord.Interaction):
        if not self.age.value.isdigit():
            await interaction.response.send_message("❌ Age must be a number.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        name = self.user_name.value.strip()
        age = int(self.age.value)
        gender = self.gender.component.values[0]

        data = load_data()
        guild_data = data.setdefault(str(interaction.guild.id), {})
        profiles = guild_data.setdefault("profiles", {})
        old = profiles.get(str(interaction.user.id))
        doc_message_id = old.get("doc_message_id") if old else None

        embed = build_profile_embed(interaction.user, name, age, gender)
        documents_id = guild_data.get("documents_channel")
        channel = interaction.guild.get_channel(documents_id) if documents_id else None
        if isinstance(channel, discord.TextChannel):
            try:
                message = None
                if doc_message_id:
                    try:
                        message = await channel.fetch_message(doc_message_id)
                    except discord.NotFound:  # FIXED: was a bare "except:"
                        message = None
                if message:
                    await message.edit(embed=embed)
                else:
                    message = await channel.send(embed=embed)
                    doc_message_id = message.id
            except discord.HTTPException as e:
                print(f"⚠️ Could not update documents channel: {e}")

        profiles[str(interaction.user.id)] = {
            "name": name,
            "age": age,
            "age_year": current_year(),
            "gender": gender,
            "doc_message_id": doc_message_id,
        }
        save_data(data)

        # FIXED: the old block that posted a second embed was removed from here

        role_id = guild_data.get("verified_role")
        role = interaction.guild.get_role(role_id) if role_id else None

        if role is not None and role in interaction.user.roles:
            msg = "✅ Your info has been updated."
        elif role is None:
            msg = "✅ Info saved, but no Verified role is set. Please tell an admin."
        else:
            try:
                await interaction.user.add_roles(role, reason="Passed verification steps.")
                msg = "✅ You are verified! Welcome."
            except discord.Forbidden:
                msg = "✅ Info saved, but I couldn't give you the role. Please tell an admin."

        await interaction.followup.send(msg, ephemeral=True)  # FIXED: was response.send_message

class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verify", emoji="✅", style=discord.ButtonStyle.green, custom_id="verify:open")
    async def verify_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = load_data()
        profile = data.get(str(interaction.guild.id), {}).get("profiles", {}).get(str(interaction.user.id))  # FIXED: parentheses
        await interaction.response.send_modal(VerifyModal(profile))  # FIXED: pass the profile

class Verify(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_load(self):
        self.bot.add_view(VerifyView())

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

        embed = build_profile_embed(member, profile["name"], current_age(profile), profile["gender"])  # FIXED: current_age
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="set_verify_role", description="Set the role given after verification")
    @app_commands.describe(role="The Verified role")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only()
    async def set_verify_role(self, interaction: discord.Interaction, role: discord.Role):
        data = load_data()
        guild_data = data.setdefault(str(interaction.guild.id), {})
        guild_data["verified_role"] = role.id
        save_data(data)

        await interaction.response.send_message(
            f"✅ Verified role set to {role.mention}!", ephemeral=True
        )

    @app_commands.command(name="verify-panel", description="Post the verification panel in this channel")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.guild_only()
    async def verify_panel(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍",
            description="Click the button below and fill the form to unlock the server.",
            color=discord.Color.gold(),
        )

        if GIF_PATH.exists():
            embed.set_image(url=f"attachment:://{GIF_PATH.name}")
            await interaction.channel.send(
                embed=embed,
                view=VerifyView(),
                file=discord.File(GIF_PATH),
            )
        else:
            await interaction.channel.send(embed=embed, view=VerifyView())
            
        await interaction.response.send_message("✅ Panel posted.", ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(Verify(bot))