import discord
from discord.ext import commands, tasks

class MemberCounter(commands.Cog):
    STATUS_CHANNEL_ID = 1575820060327419904

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.member_update.start()

    def cog_unload(self):
        self.member_update.cancel()

    @tasks.loop(minutes=15)
    async def member_update(self):
        channel = self.bot.get_channel(self.STATUS_CHANNEL_ID)
        if not channel:
            print(f"Could not find channel {self.STATUS_CHANNEL_ID}")
            return

        member_count = sum(1 for m in channel.guild.members if not m.bot)
        new_name = f"👥 𝓜𝓔𝓜𝓑𝓔𝓡 : {member_count}"

        if channel.name != new_name:
            await channel.edit(name=new_name)
            print(f"✅ Updated member counter channel to: {new_name}")

    @member_update.before_loop
    async def before_member_update(self):
        await self.bot.wait_until_ready()

async def setup(bot: commands.Bot):
    await bot.add_cog(MemberCounter(bot))
