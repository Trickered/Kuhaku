import json
import os
import traceback
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from easy_pil import Editor, Canvas, Font, load_image_async

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
DEV_GUILD_ID = os.getenv("DEV_GUILD_ID")

if not BOT_TOKEN:
    raise ValueError("Bot Token is missing! Check your .env file.")

intents = discord.Intents.default()
intents.members = True

class Kuhaku(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
    
    async def setup_hook(self):
        cogs_dir = Path(__file__).resolve().parent / "cogs"
        cogs_dir.mkdir(exist_ok=True)

        for file in cogs_dir.glob("*.py"):
            if file.name.startswith("_"):
                continue
            await self.load_extension(f"cogs.{file.stem}")
            print(f"Loaded cog: {file.stem}")

        if DEV_GUILD_ID:
            guild = discord.Object(id=int(DEV_GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            print(f"Instant-synced {len(synced)} command(s) to dev server!")
        else:
            synced = await self.tree.sync()
            print(f"Globally synced {len(synced)} command(s)!")

bot = Kuhaku()

CONFIG_FILE = Path(__file__).resolve().parent / "config.json"

def load_config() -> dict:
    if not CONFIG_FILE.exists():
        with open(CONFIG_FILE, "w") as f:
            json.dump({}, f)
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(data: dict):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)

async def create_welcome_card(member: discord.Member) -> discord.File:
    bg_path = Path(__file__).resolve().parent / "welcome.png"

    if bg_path.exists():
        background = Editor(str(bg_path)).resize((900, 450))
    else:
        background = Editor(Canvas((900, 450), color="#23272A"))

    overlay = Editor(Canvas((820, 370), color=(20, 22, 25, 190)))
    background.paste(overlay, (40, 40))

    avatar_image = await load_image_async(str(member.display_avatar.url))
    avatar = Editor(avatar_image).resize((160, 160)).circle_image()

    poppins_bold = Font.poppins(size=45, variant="bold")
    poppins_regular = Font.poppins(size=20, variant="regular")

    background.paste(avatar, (370, 65))
    background.ellipse((370, 65), 160, 160, outline="white", stroke_width=6)

    member_count = sum(1 for m in member.guild.members if not m.bot)

    background.text(
        (450, 250),
        f"WELCOME {member.name.upper()}",
        color="white",
        font=poppins_bold,
        align="center"
    )
    background.text(
        (450, 315),
        f"You are member #{member_count} in {member.guild.name}!",
        color="#ffce42",
        font=poppins_regular,
        align="center"
    )

    return discord.File(fp=background.image_bytes, filename="welcome_card.png")

async def create_goodbye_card(member: discord.Member) -> discord.File:
    bg_path = Path(__file__).resolve().parent / "goodbye.png"

    if bg_path.exists():
        background = Editor(str(bg_path)).resize((900, 450))
    else:
        background = Editor(Canvas((900, 450), color="#23272A"))

    overlay = Editor(Canvas((820, 370), color=(20, 22, 25, 190)))
    background.paste(overlay, (40, 40))

    avatar_image = await load_image_async(str(member.display_avatar.url))
    avatar = Editor(avatar_image).resize((160, 160)).circle_image()

    poppins_bold = Font.poppins(size=45, variant="bold")
    poppins_regular = Font.poppins(size=20, variant="regular")

    background.paste(avatar, (370, 65))
    background.ellipse((370, 65), 160, 160, outline="white", stroke_width=6)

    background.text(
        (450, 250),
        f"GOODBYE {member.name.upper()}",
        color="white",
        font=poppins_bold,
        align="center"
    )
    background.text(
        (450, 315),
        "Take care of yourself.",
        color="#ffce42",
        font=poppins_regular,
        align="center"
    )

    return discord.File(fp=background.image_bytes, filename="goodbye_card.png")

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}!")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    traceback.print_exc()
    error_msg = f"Error: '{error}'"
    if interaction.response.is_done():
        await interaction.followup.send(error_msg, ephemeral=True)
    else:
        await interaction.response.send_message(error_msg, ephemeral=True)

@bot.event
async def on_member_join(member: discord.Member):
    if member.bot:
        return

    config = load_config()
    channel_id = config.get(str(member.guild.id), {}).get("welcome_channel")
    if not channel_id:
        return
    
    channel = bot.get_channel(channel_id)
    if not channel:
        return
    
    file = await create_welcome_card(member)
    await channel.send(f"Welcome to the server, {member.mention}!", file=file)

@bot.event
async def on_member_remove(member: discord.Member):
    if member.bot:
        return

    config = load_config()
    channel_id = config.get(str(member.guild.id), {}).get("welcome_channel")
    if not channel_id:
        return
    
    channel = bot.get_channel(channel_id)
    if not channel:
        return
    
    file = await create_goodbye_card(member)
    await channel.send(f"Goodbye, **{member.name}**.", file=file)

@bot.tree.command(name="welcome", description="Set a channel to send welcome card channel")
@app_commands.describe(channel="The channel where welcome cards will be sent")
@app_commands.checks.has_permissions(administrator=True)
async def setwelcome(interaction: discord.Interaction, channel: discord.TextChannel):
    config = load_config()
    guild_id = str(interaction.guild.id)

    if guild_id not in config:
        config[guild_id] = {}

    config[guild_id]["welcome_channel"] = channel.id
    save_config(config)

    await interaction.response.send_message(
        f"Welcome channel has been set to {channel.mention}!",
        ephemeral=True
    )

@setwelcome.error
async def setwelcome_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "You need **Administrator** permissions to use this command.",
            ephemeral=True
        )

@bot.tree.command(name="testwelcome", description="Preview the welcome card with your profile")
async def testwelcome(interaction: discord.Interaction):
    await interaction.response.defer()
    file = await create_welcome_card(interaction.user)
    await interaction.followup.send(f"Welcome to the server, {interaction.user.mention}!", file=file)

bot.run(BOT_TOKEN)
