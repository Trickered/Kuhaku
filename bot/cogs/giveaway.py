import asyncio
import random
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands
from datetime import timedelta

class GiveawayView(discord.ui.View):
    def __init__(self, role: discord.Role):
        super().__init__(timeout=None)
        self.role = role
        self.entries: set[int] = set()

    @discord.ui.button(label="Join", emoji="🎉", style=discord.ButtonStyle.green)
    async def join_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        member = interaction.user

        if not self.role.is_default() and self.role not in member.roles:
            await interaction.response.send_message(
                f"❌ You need {self.role.mention} to join this giveaway.",
                ephemeral=True,
            )
            return

        if member.id in self.entries:
            await interaction.response.send_message("You already Joined!", ephemeral=True)
            return

        self.entries.add(member.id)
        await interaction.response.send_message("✅ You joined the giveaway!", ephemeral=True)

    @discord.ui.button(label="Entries", emoji="📋", style=discord.ButtonStyle.secondary)
    async def entries_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            f"👥 {len(self.entries)} member(s) joined.",
            ephemeral=True,
        )

class giveaway(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.ended: dict[int, dict] = {}

    @app_commands.command(name="giveaway", description="Start a giveaway event.")
    @app_commands.describe(title="What you gonna give?")
    @app_commands.describe(roles="What roles is able to join? @everyone will make everyone joinable")
    @app_commands.describe(minutes="How many minutes until the giveaway ends?")
    @app_commands.describe(winners="How many winners?")
    @app_commands.guild_only()
    async def giveaway_create(self, interaction: discord.Interaction, title: str, roles: discord.Role, minutes: int, winners: app_commands.Range[int, 1, 20] = 1):
        end_time = discord.utils.utcnow() + timedelta(minutes=minutes)
        timer = discord.utils.format_dt(end_time, style="R")
        embed = discord.Embed(
            title=f"🎉 GIVEAWAY",
            description=(
                        "═════════════════════\n"
                         f"# {title}\n"
                         f"✅ Required: {roles.mention}\n"
                         f"⏳ Ends {timer}\n"
                         f"🏆 Number of winners: {winners}\n"),
            color=discord.Color.gold(),
        )

        view = GiveawayView(roles)
        await interaction.response.send_message(embed=embed, view=view)
        message = await interaction.original_response()

        await asyncio.sleep(minutes * 60)

        winner_ids = []
        if view.entries:
            count = min(winners, len(view.entries))
            winner_ids = random.sample(list(view.entries), count)
            mentions = ", ".join(f"<@{uid}>" for uid in winner_ids)
            result = f"🏆 Winner(s): {mentions}"
        else:
            result = "😢 No one joined. Reward has been returned."

        self.ended[message.id] = {
            "title": title,
            "entries": set(view.entries),
            "winners": list(winner_ids),
        }

        for button in view.children:
            button.disabled = True

        ended_embed = discord.Embed(
            title="🎉 GIVEAWAY ENDED",
            description=(
                "═════════════════════\n"
                f"# {title}\n"
                f"{result}\n"
                f"👥 Entries: {len(view.entries)}"
            ),
            color=discord.Color.dark_grey(),
        )

        await interaction.channel.get_partial_message(message.id).edit(embed=ended_embed, view=view)

        await interaction.channel.send(f"🎉 Giveaway **{title}** ended! {result}")

    @app_commands.command(name="reroll", description="Pick new winner(s) for an ended giveaway.")
    @app_commands.describe(message_id="Giveaway message ID (right-click the message, Copy message ID)")
    @app_commands.describe(winners="How many new winners?")
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.guild_only()
    async def reroll(self, interaction: discord.Interaction, message_id: str, winners: app_commands.Range[int, 1, 20] = 1,):

        if not message_id.isdigit() or int(message_id) not in self.ended:
            await interaction.response.send_message("❌ Giveaway not found.", ephemeral=True)
            return

        data = self.ended[int(message_id)]
        pool = list(data["entries"] - set(data["winners"]))

        if not pool:
            await interaction.response.send_message("😢 No one left to pick.", ephemeral=True)
            return

        count = min(winners, len(pool))
        new_ids = random.sample(pool, count)
        data["winners"].extend(new_ids)

        mentions = ", ".join(f"<@{uid}>" for uid in new_ids)
        await interaction.response.send_message(f"🔁 Reroll-ed for **{data['title']}**: 🏆 {mentions}")

    
async def setup(bot: commands.Bot):
    await bot.add_cog(giveaway(bot))