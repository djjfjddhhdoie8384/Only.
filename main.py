import asyncio
import os
import discord
from discord.ext import commands

TOKEN = (os.getenv("DISCORD_TOKEN") or "").strip()
VOICE_CHANNEL_ID = int((os.getenv("VOICE_CHANNEL_ID") or "0").strip() or "0")

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)


async def stay_in_channel(channel: discord.VoiceChannel):
    guild = channel.guild
    vc = guild.voice_client

    if vc is not None:
        if not vc.is_connected():
            try:
                await vc.disconnect(force=True)
            except Exception:
                pass
            vc = None
        elif vc.channel and vc.channel.id != channel.id:
            await vc.move_to(channel)
            return vc

    if vc is None:
        vc = await channel.connect(reconnect=True, self_deaf=True)

    return vc


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} ({bot.user.id})")
    if VOICE_CHANNEL_ID:
        ch = bot.get_channel(VOICE_CHANNEL_ID)
        if isinstance(ch, discord.VoiceChannel):
            try:
                await stay_in_channel(ch)
                print(f"Joined voice channel: {ch.name}")
            except Exception as e:
                print(f"Auto-join failed: {e}")


@bot.event
async def on_voice_state_update(member, before, after):
    if not bot.user or member.id != bot.user.id:
        return
    if before.channel and after.channel is None and VOICE_CHANNEL_ID:
        if before.channel.id == VOICE_CHANNEL_ID:
            await asyncio.sleep(3)
            ch = bot.get_channel(VOICE_CHANNEL_ID)
            if isinstance(ch, discord.VoiceChannel):
                try:
                    await stay_in_channel(ch)
                except Exception as e:
                    print(f"Reconnect failed: {e}")


@bot.command(name="onlyjoin")
async def onlyjoin(ctx: commands.Context, channel: discord.VoiceChannel = None):
    target = channel or (ctx.author.voice.channel if ctx.author.voice else None)
    if not target:
        await ctx.reply("ادخل روم صوتي أول، أو اكتب `!onlyjoin` ومعه ID الروم.")
        return
    try:
        await stay_in_channel(target)
        await ctx.reply(f"ثبّت في {target.mention}.")
    except Exception as e:
        await ctx.reply(f"تعذر الدخول: {e}")


@bot.command(name="onlyleave")
async def onlyleave(ctx: commands.Context):
    vc = ctx.guild.voice_client
    if vc and vc.is_connected():
        await vc.disconnect(force=True)
        await ctx.reply("طلعت من الروم.")
    else:
        await ctx.reply("مو داخل روم صوتي.")


if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN غير مضبوط في متغيرات البيئة.")

bot.run(TOKEN)
