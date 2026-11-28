# Kuhaku 2.0: Discord Community Manager

**Kuhaku** is an asynchronous Python Discord bot for community servers. It greets members with custom image cards, keeps live statistics in voice channel names, and runs button-based giveaways. Everything is organized as `discord.py` cogs, so each feature lives in its own file.

## Features

- **Welcome & Goodbye Cards:** Generates personalized image cards (`welcome.png` and `goodbye.png` backgrounds are optional) with circular avatars and human-only member counts using `easy-pil`.
- **Member Counter:** A background task (`discord.ext.tasks`) updates a voice channel with the human member count every 15 minutes, which stays inside Discord's channel rename rate limits.
- **Server Age Counter:** A voice channel shows how many days the server has existed. It checks every hour (Thailand time, UTC+7), so the number changes at midnight even if the bot was offline at 00:00, and it only calls Discord when the name actually changes.
- **Giveaway System:**
  - Live countdown timer that updates on screen by itself
  - **Join** and **Entries** buttons, with one entry per member
  - Role requirement (choose `@everyone` to let anyone join)
  - Multiple winners (1 to 20), picked without duplicates
  - Buttons disable automatically when the giveaway ends
  - `/reroll` picks new winners and skips anyone who already won
- **Multi-Server Configuration:** Each server picks its own channels with slash commands, saved per guild in `config.json`.
- **Modular Cog Architecture:** An automatic loader scans `bot/cogs/` and loads every cog, so adding a feature means adding a file.

## Commands

| Command | Permission | Description |
| :--- | :--- | :--- |
| `/welcome [channel]` | Administrator | Sets the text channel where Welcome and Goodbye cards are sent. |
| `/setcounter [channel]` | Administrator | Sets the voice channel that shows the live human member count. |
| `/server-age [channel]` | Administrator | Sets the voice channel that shows the server age in days. |
| `/testwelcome` | Everyone | Previews the Welcome card using your own profile. |
| `/giveaway [title] [roles] [minutes] [winners]` | Everyone | Starts a timed giveaway. `winners` defaults to 1. |
| `/reroll [message_id] [winners]` | Manage Server | Picks new winner(s) for an ended giveaway. |

To get a `message_id`, turn on Developer Mode in Discord (Settings, Advanced), then right-click the giveaway message and choose **Copy Message ID**.

## Project Structure

```text
Kuhaku/
├── README.md
├── .env                  # secrets (never commit this)
└── bot/
    ├── main.py           # bot setup, cog loader, welcome/goodbye events
    ├── config.json       # per-server settings (created automatically)
    └── cogs/
        ├── member.py     # member counter
        ├── serverage.py  # server age counter
        └── giveaway.py   # giveaway + reroll
```

## Requirements

- Python 3.10+
- `discord.py`
- `easy-pil`
- `python-dotenv`

## Setup

1. **Install dependencies** (a virtual environment is recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install discord.py easy-pil python-dotenv
   ```

2. **Create a `.env` file** in the root `Kuhaku/` folder:
   ```env
   BOT_TOKEN=your_discord_bot_token_here
   DEV_GUILD_ID=optional_test_server_id_for_instant_sync
   ```
   With `DEV_GUILD_ID` set, slash commands sync to that server instantly. Without it, they sync globally and can take a while to appear.

3. **Enable intents:** In the Discord Developer Portal, open your application's **Bot** tab and enable **Server Members Intent**.

4. **Give the bot permissions** it needs in your server: Send Messages, Embed Links, Attach Files, and Manage Channels (to rename the counter channels).

5. **Start the bot** from the root folder:
   ```bash
   python bot/main.py
   ```

## Deployment (Linux)

Kuhaku runs on a Linux VM inside a `screen` session, so it keeps running after you close SSH:

```bash
screen -S kuhaku
cd /home/bots/Kuhaku
source venv/bin/activate
python bot/main.py
# detach with Ctrl+A, then D
```

To update the bot, upload only the changed files (for example one cog) and restart it. Do not overwrite `.env`, `config.json` or `venv/` on the server.

## Known Limitations

- **Giveaways are stored in memory.** If the bot restarts while a giveaway is running, that giveaway is lost and its buttons stop working. Ended giveaways also disappear from `/reroll` after a restart.
- **The server age counter uses a fixed UTC+7 timezone.**

## Roadmap

- **Persistent giveaways:** Save giveaways to a file and resume them after a restart.
- **Shared config module:** Move the duplicated `load_config` and `save_config` helpers into one package (`bot/utils/`).
- **Anniversary event:** Announce the server's birthday once each year, using the server age counter.
- **Welcome cog:** Move the welcome and goodbye features out of `main.py` into their own cog.
- **Dice Roller:** RNG and dice commands for server events and games.
- **Member Milestone Roles:** Assign roles once a member passes a tenure threshold.
- **Auto Roles:** Assign starter roles to new members when they join.

## Companion Bot

**Kuhaku's Sibling** is a small companion bot that watches Kuhaku's online status and shows it in a channel name (🟢 active or 🔴 inactive).
