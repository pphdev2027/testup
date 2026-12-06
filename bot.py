import os
import logging
import asyncio
import yt_dlp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

BOT_TOKEN = "9153728590:AAGSuXXWeSPRqYoB5WYNKCnzOtPSGpGKIoE"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "မင်္ဂလာပါ! TikTok ဗီဒီယို Link ပို့ပေးပါ။ Watermark မပါဘဲ ဒေါင်းလုဒ်ဆွဲပေးပါမည်။"
    )

def download_tiktok_video(url: str, chat_id: int) -> str:
    output_template = f"downloads/{chat_id}_%(id)s.%(ext)s"
    ydl_opts = {
        "outtmpl": output_template,
        "format": "best[ext=mp4]/best",
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if "tiktok.com" not in text:
        await update.message.reply_text("ကျေးဇူးပြု၍ မှန်ကန်သော TikTok Link တစ်ခုခု ပို့ပေးပါ။")
        return

    status_msg = await update.message.reply_text("ဗီဒီယိုကို ဒေါင်းလုဒ်ဆွဲနေပါသည်... ခဏစောင့်ပါ။")
    os.makedirs("downloads", exist_ok=True)
    file_path = None

    try:
        file_path = await asyncio.to_thread(
            download_tiktok_video, text, update.effective_chat.id
        )

        with open(file_path, "rb") as video_file:
            await update.message.reply_video(
                video=video_file,
                caption="ဒေါင်းလုဒ်ဆွဲပြီးပါပြီ။",
                supports_streaming=True,
            )
        await status_msg.delete()

    except Exception as e:
        logging.error(f"Error downloading video: {e}")
        await status_msg.edit_text("ဒေါင်းလုဒ်ဆွဲရာတွင် အမှားအယွင်းရှိနေပါသည်။ Link ကို ပြန်စစ်ပေးပါ။")

    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot စတင်အလုပ်လုပ်နေပါပြီ...")
    app.run_polling()

if __name__ == "__main__":
    main()
