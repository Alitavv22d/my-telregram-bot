# main.py
import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from flask import Flask, request

# تنظیمات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# توکن ربات (از متغیر محیطی می‌خونیم)
TOKEN = os.environ.get("BOT_TOKEN")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL")  # مثلاً: https://your-railway-app.up.railway.app

app_flask = Flask(__name__)

# تابع /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! خوش اومدی 🌟")

# ربات تلگرام
tg_app = Application.builder().token(TOKEN).build()
tg_app.add_handler(CommandHandler("start", start))

# مسیر webhook
@app_flask.route(f"/{TOKEN}", methods=["POST"])
def telegram_webhook():
    tg_app.update_queue.put_nowait(
        Update.de_json(request.get_json(force=True), tg_app.bot)
    )
    return "OK"

# روت اصلی (برای تست)
@app_flask.route("/")
def index():
    return "ربات تلگرام فعال است! ✅"

# تنظیم webhook در اولین اجرا
@app_flask.route("/setwebhook")
def set_webhook():
    import requests
    url = f"https://api.telegram.org/bot{TOKEN}/setWebhook"
    payload = {"url": f"{WEBHOOK_URL}/{TOKEN}"}
    response = requests.post(url, json=payload)
    return response.json()

if __name__ == "__main__":
    # راه‌اندازی webhook و سرور
    tg_app.run_polling(drop_pending_updates=True, close_loop=False)
    app_flask.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))