import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN") or "حط_التوكن_الجديد_هنا"
VOICE_CHANNEL_ID = 0  # اختياري: حط ID الروم الصوتي للدخول التلقائي

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)


async def join_channel(channel: discord.VoiceChannel):
    vc = discord.utils.get(bot.voice_clients, guild=channel.guild)
    if vc and vc.is_connected():
        if vc.channel.id != channel.id:
            await vc.move_to(channel)
        return vc
    return await channel.connect(self_deaf=True)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    if VOICE_CHANNEL_ID:
        channel = bot.get_channel(VOICE_CHANNEL_ID)
        if isinstance(channel, discord.VoiceChannel):
            try:
                await join_channel(channel)
            except Exception as e:
                print(f"Voice join failed: {e}")


@bot.command()
async def join(ctx: commands.Context):
    if not ctx.author.voice or not ctx.author.voice.channel:
        await ctx.reply("ادخل روم صوتي أول.")
        return
    await join_channel(ctx.author.voice.channel)
    await ctx.reply("ثبّت في الروم.")


@bot.command()
async def leave(ctx: commands.Context):
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc and vc.is_connected():
        await vc.disconnect(force=True)
        await ctx.reply("طلعت من الروم.")


bot.run(TOKEN)
