"""
🎵 Music Finder Bot
"""

BOT_TOKEN = "8672387551:AAHkV5w6sEHFs8bPemF93piUl7s-fghdIQ4"
API_ID    = 33881586
API_HASH  = "2033f4d31f0d2855477596afdf64819c"

DOWNLOADER_BOT = "@ttelerobot"
MP3_BUTTON_TEXT = "mp3"
DELAY_BETWEEN_SONGS = 30

import asyncio
import logging
from telethon import TelegramClient, events
import yt_dlp

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def search_youtube(song_name: str):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{song_name}", download=False)
            if info and "entries" in info and info["entries"]:
                return info["entries"][0]["webpage_url"]
    except Exception as e:
        log.error(f"שגיאה בחיפוש '{song_name}': {e}")
    return None

async def process_songs(userbot: TelegramClient, songs: list, bot, chat_id: int):
    total = len(songs)
    for i, song in enumerate(songs, 1):
        song = song.strip()
        if not song:
            continue

        await bot.send_message(chat_id, f"🔍 [{i}/{total}] מחפש: {song}")

        url = search_youtube(song)
        if not url:
            await bot.send_message(chat_id, f"❌ לא נמצא ביוטיוב: {song}")
            continue

        await bot.send_message(chat_id, f"🎵 נמצא!\n📤 שולח לבוט ההורדה...")
        await userbot.send_message(DOWNLOADER_BOT, url)

        try:
            response = await userbot.wait_for_event(
                events.NewMessage(from_users=DOWNLOADER_BOT, incoming=True),
                timeout=40
            )

            clicked = False
            if response.message.buttons:
                for row in response.message.buttons:
                    for button in row:
                        if MP3_BUTTON_TEXT.lower() in button.text.lower():
                            await button.click()
                            clicked = True
                            await bot.send_message(chat_id, f"✅ הורדה התחילה: {song}")
                            break
                    if clicked:
                        break

            if not clicked:
                await bot.send_message(chat_id, f"⚠️ לא מצאתי כפתור MP3 עבור: {song}\nקישור: {url}")

        except asyncio.TimeoutError:
            await bot.send_message(chat_id, f"⏱️ הבוט לא ענה בזמן עבור: {song}\nקישור: {url}")

        if i < total:
            await asyncio.sleep(DELAY_BETWEEN_SONGS)

    await bot.send_message(chat_id, f"🎉 סיימתי! עיבדתי {total} שירים.")

async def main():
    from telegram import Update
    from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

    userbot = TelegramClient("music_session", API_ID, API_HASH)
    await userbot.start()
    log.info("Userbot מחובר ✅")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🎵 Music Finder Bot\n\n"
            "שלח לי רשימת שירים, כל שיר בשורה נפרדת:\n\n"
            "Shape of You - Ed Sheeran\n"
            "Blinding Lights - The Weeknd\n"
            "רוצה לעוף - אייל גולן"
        )

    async def handle_songs(update: Update, context: ContextTypes.DEFAULT_TYPE):
        songs = [s for s in update.message.text.split("\n") if s.strip()]
        if not songs:
            await update.message.reply_text("❌ שלח כל שיר בשורה נפרדת.")
            return
        await update.message.reply_text(f"✅ קיבלתי {len(songs)} שירים! מתחיל...")
        asyncio.create_task(process_songs(userbot, songs, context.bot, update.message.chat_id))

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_songs))

    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
