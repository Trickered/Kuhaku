# Kuhaku v1.2: Discord Community Manager

**Kuhaku** is an asynchronous Python Discord bot for community servers. It greets members with custom image cards, keeps live statistics in voice channel names, runs button-based giveaways, and verifies new members with a form. Everything is organized as `discord.py` cogs, so each feature lives in its own file.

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
- **Member Verification:**
  - A panel with a **Verify** button opens a form (name, age, gender)
  - After the first submit, the member gets the **Verified** role
  - A profile embed is posted to a hidden **documents channel**, so staff always know who is who
  - Members can press **Verify** again to edit their info. The form opens pre-filled, the same embed is updated in place, and the role is not given twice
  - Ages grow automatically: the age and the year it was entered are saved, so an age entered as 18 in 2026 shows as 19 in 2027
  - `/whois` shows a member's profile in a private reply that only you can see
  - The panel can show an optional GIF banner (`verify.gif`), and its button keeps working after a bot restart
- **Multi-Server Configuration:** Each server picks its own channels with slash commands. Settings are saved per guild in `config.json`, and member profiles are kept separately in `member.json`.
- **Modular Cog Architecture:** An automatic loader scans `bot/cogs/` and loads every cog, so adding a feature means adding a file.

## Commands

| Command | Permission | Description |
| :--- | :--- | :--- |
| `/welcome [channel]` | Administrator | Sets the text channel where Welcome and Goodbye cards are sent. |
| `/setcounter [channel]` | Administrator | Sets the voice channel that shows the live human member count. |
| `/server-age [channel]` | Administrator | Sets the voice channel that shows the server age in days. |
| `/giveaway [title] [roles] [minutes] [winners]` | Everyone | Starts a timed giveaway. `winners` defaults to 1. |
| `/reroll [message_id] [winners]` | Manage Server | Picks new winner(s) for an ended giveaway. |
| `/set-documents [channel]` | Administrator | Sets the hidden channel where member profiles are posted. |
| `/set_verify_role [role]` | Administrator | Sets the role given after a member verifies. |
| `/verify-panel` | Administrator | Posts the verification panel in the current channel. |
| `/whois [member]` | Everyone | Shows a member's profile, visible only to you. |

To get a `message_id`, turn on Developer Mode in Discord (Settings, Advanced), then right-click the giveaway message and choose **Copy Message ID**.

## Verification Setup

1. Create a role called `Verified` with no special permissions, and move the bot's role **above** it in Server Settings, Roles.
2. Create a hidden channel for documents (deny View Channel for `@everyone`) and give the bot View Channel, Send Messages, Embed Links and Read Message History there.
3. Run `/set-documents` and `/set_verify_role`.
4. Run `/verify-panel` in the channel where new members should start.
5. Set your other channels so only `Verified` can see them.

Members' names, ages and genders are personal data. Tell members what you collect before they fill in the form, and keep the documents channel private.

## Project Structure

```text
Kuhaku/
├── README.md
├── .env                  # secrets (never commit this)
└── bot/
    ├── main.py           # bot setup, cog loader, welcome/goodbye events
    ├── config.json       # per-server settings (created automatically, never commit)
    ├── member.json       # member profiles (created automatically, never commit)
    ├── verify.gif        # optional banner for the verification panel
    ├── welcome.png       # optional card backgrounds
    ├── goodbye.png
    └── cogs/
        ├── member.py     # member counter
        ├── serverage.py  # server age counter
        ├── giveaway.py   # giveaway + reroll
        └── verify.py     # verification, documents channel, /whois
```

## Requirements

- Python 3.10+
- `discord.py` 2.6 or newer (the verification form uses a dropdown inside a modal)
- `easy-pil`
- `python-dotenv`

## Setup

1. **Install dependencies** (a virtual environment is recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -U discord.py easy-pil python-dotenv
   ```

2. **Create a `.env` file** in the root `Kuhaku/` folder:
   ```env
   BOT_TOKEN=your_discord_bot_token_here
   DEV_GUILD_ID=optional_test_server_id_for_instant_sync
   ```
   With `DEV_GUILD_ID` set, slash commands sync to that server instantly. Without it, they sync globally and can take a while to appear.

3. **Enable intents:** In the Discord Developer Portal, open your application's **Bot** tab and enable **Server Members Intent**.

4. **Give the bot permissions** it needs in your server: Send Messages, Embed Links, Attach Files, Read Message History, Manage Channels (to rename the counter channels) and Manage Roles (to give the Verified role).

5. **Start the bot** from the root folder:
   ```bash
   python bot/main.py
   ```

Add `.env`, `bot/config.json`, `bot/member.json` and `venv/` to your `.gitignore` before pushing to GitHub.

## Deployment (Linux)

Kuhaku runs on a Linux VM inside a `screen` session, so it keeps running after you close SSH:

```bash
screen -S kuhaku
cd /home/bots/Kuhaku
source venv/bin/activate
python bot/main.py
# detach with Ctrl+A, then D
```

To update the bot, upload only the changed files (for example one cog) and restart it. Do not overwrite `.env`, `config.json`, `member.json` or `venv/` on the server.

## Known Limitations

- **Giveaways are stored in memory.** If the bot restarts while a giveaway is running, that giveaway is lost and its buttons stop working. Ended giveaways also disappear from `/reroll` after a restart.
- **Editing a profile replaces the old info.** There is no history of previous names or ages.
- **Ages go up on January 1 for everyone,** not on each person's birthday.
- **The profile embed in the documents channel shows the age from the last time it was edited.** `/whois` always shows the current age.
- **The server age counter uses a fixed UTC+7 timezone.**

## Roadmap

- **Persistent giveaways:** Save giveaways to a file and resume them after a restart.
- **Shared config module:** Move the duplicated JSON helpers into one package (`bot/utils/`).
- **Anniversary event:** Announce the server's birthday once each year, using the server age counter.
- **Welcome cog:** Move the welcome and goodbye features out of `main.py` into their own cog.
- **Game Roles:** An optional second button on the verification panel with a dropdown of game roles.
- **Dice Roller:** RNG and dice commands for server events and games.
- **Member Milestone Roles:** Assign roles once a member passes a tenure threshold.
- **Auto Roles:** Assign starter roles to new members when they join.

## Companion Bot

**Kuhaku's Sibling** is a small companion bot that watches Kuhaku's online status and shows it in a channel name (🟢 active or 🔴 inactive).
