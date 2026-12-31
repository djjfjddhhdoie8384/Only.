import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
# اختياري: حط آيدي الروم الصوتي إذا تبيه يدخل تلقائياً أول ما يشتغل، أو خله 0
VOICE_CHANNEL_ID = 0

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)


async def connect_to_voice(channel: discord.VoiceChannel):
    vc = channel.guild.voice_client
    if vc and vc.is_connected():
        if vc.channel.id != channel.id:
            await vc.move_to(channel)
    else:
        await channel.connect(reconnect=True, self_deaf=True)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} ({bot.user.id})")
    if VOICE_CHANNEL_ID:
        channel = bot.get_channel(VOICE_CHANNEL_ID)
        if isinstance(channel, discord.VoiceChannel):
            try:
                await connect_to_voice(channel)
                print(f"Auto-joined: {channel.name}")
            except Exception as e:
                print(f"Auto-join error: {e}")


@bot.command(name="onlyjoin")
async def onlyjoin(ctx: commands.Context, channel: discord.VoiceChannel = None):
    target = channel or (ctx.author.voice.channel if ctx.author.voice else None)
    if not target:
        await ctx.reply("ادخل روم صوتي أول، أو اكتب `!onlyjoin` ومعه ID الروم.")
        return
    try:
        await connect_to_voice(target)
        await ctx.reply(f"ثبّت في {target.mention}.")
    except Exception as e:
        await ctx.reply(f"ما قدرت أدخل الروم: {e}")


@bot.command(name="onlyleave")
async def onlyleave(ctx: commands.Context):
    vc = ctx.guild.voice_client
    if vc and vc.is_connected():
        await vc.disconnect()
        await ctx.reply("طلعت من الروم.")
    else:
        await ctx.reply("أنا أصلاً مو داخل روم صوتي.")


if not TOKEN:
    raise ValueError("متغير DISCORD_TOKEN غير موجود في إعدادات الهوست.")

bot.run(TOKEN)
