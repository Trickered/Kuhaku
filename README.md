# Kuhaku — Discord Community Manager

**Kuhaku** is an asynchronous Python Discord bot that generates custom Welcome and Goodbye cards when members join or leave, paired with an automated member counter that updates every 15 minutes to respect Discord's API rate limits.

## Features

- **Custom Welcome & Goodbye Cards:** Dynamically generates personalized image cards (`welcome.png` & `goodbye.png`) with user avatars and human-only member counts using `easy-pil`.
- **Automated Member Counter:** Background task (`discord.ext.tasks`) that updates the server's member count channel every 15 minutes to prevent `429` rate-limit errors.
- **Multi-Server Setup:** Server administrators can bind their own notification channel using native slash commands (`/setwelcome`).
- **Modular Cog Architecture:** Organized with `discord.py` cogs (`bot/cogs/member.py`) for easy scalability.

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
   Create a `.env` file in the root `Kuhaku/` folder and add your bot token:
   ```env
   DISCORD_TOKEN=your_discord_bot_token_here
   ```

3. **Enable Discord Intents:**
   In the [Discord Developer Portal](https://discord.com "Discord Developer Portal applications"), go to your bot's settings and enable **Server Members Intent**.

4. **Start the bot:**
   Open a terminal in the root project folder (`Kuhaku/`) and run:
   ```bash
   py bot/main.py
   ```

## How It Works

1. Run **`/welcome [channel]`** inside your Discord server to choose where Welcome and Goodbye cards should be posted.
2. Once configured, Kuhaku automatically generates cards on member join/leave events and refreshes your member counter channel every 15 minutes.

## Future Improvements

- **Giveaway System:** Host timed giveaways and randomly pick winners.
- **Dice Roller:** Built-in RNG/dice commands for server events and games.
- **Member Milestone Roles:** Automatically assign roles once a member passes a server tenure threshold.
- **Auto Roles:** Automatically assign starter roles to new members upon joining.
