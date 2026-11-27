# Kuhaku — Discord Community Manager

**Kuhaku** is an asynchronous Python Discord bot that generates custom Welcome and Goodbye cards when members join or leave, paired with an automated voice-channel member counter that updates every 15 minutes to respect Discord's API rate limits.

## Features

- **Custom Welcome & Goodbye Cards:** Dynamically generates personalized image cards (`welcome.png` & `goodbye.png`) with circular user avatars and human-only member counts using `easy-pil`.
- **Automated Member Counter:** Background task (`discord.ext.tasks`) that updates a designated voice channel (`👥 𝓜𝓔𝓜𝓑𝓔𝓡 : X`) every 15 minutes to prevent `429` rate-limit errors.
- **Multi-Server Configuration:** Server administrators can dynamically bind their own notification and counter channels using native slash commands (`/welcome` and `/setcounter`), persisted per-guild in `config.json`.
- **Modular Cog Architecture:** Organized with `discord.py` cogs (`bot/cogs/member.py`) and an automatic extension loader for clean scalability.

## Requirements

- Python 3.10+
- `discord.py`
- `easy-pil`
- `python-dotenv`

## Setup & How to Use

1. **Install dependencies:**
   ```bash
   py -m pip install discord.py easy-pil python-dotenv
   ```

2. **Configure environment variables:**
   Create a `.env` file in the root `Kuhaku/` folder and add your bot token (and optional test server ID for instant slash command syncing):
   ```env
   BOT_TOKEN=your_discord_bot_token_here
   DEV_GUILD_ID=optional_test_server_id_for_instant_sync
   ```

3. **Enable Discord Intents:**
   In the [Discord Developer Portal](https://discord.com "Discord Developer Portal applications"), open your application's **Bot** tab and enable **Server Members Intent**.

4. **Start the bot:**
   Open a terminal in the root project folder (`Kuhaku/`) and run:
   ```bash
   py bot/main.py
   ```

## Commands & How It Works

| Command | Permission | Description |
| :--- | :--- | :--- |
| `/welcome [channel]` | Administrator | Sets the text channel where Welcome and Goodbye cards are sent. |
| `/setcounter [channel]` | Administrator | Sets the voice channel used to display the live human member count. |
| `/testwelcome` | Everyone | Generates a preview of the Welcome card using your profile. |

Once configured, Kuhaku automatically sends cards whenever members join or leave and refreshes the member counter voice channel every 15 minutes.

## Future Improvements

- **Giveaway System:** Host timed giveaways and randomly pick winners.
- **Dice Roller:** Built-in RNG/dice commands for server events and games.
- **Member Milestone Roles:** Automatically assign roles once a member passes a server tenure threshold.
- **Auto Roles:** Automatically assign starter roles to new members upon joining.
