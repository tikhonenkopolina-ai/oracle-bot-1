
import json
import os
import random
import threading
import http.server
import socketserver

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

PRED_FILE = "predictions.json"


def load(path, default):
    try:
        with open(path, "r", encoding="utf8") as f:
            return json.load(f)
    except Exception:
        return default


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Ну привет. Я даю предсказания только по запросу, без расписаний и платежей 🤡✨\n"
        "Напиши /future, чтобы получить своё сегодняшнее пророчество."
    )


async def future(update: Update, context: ContextTypes.DEFAULT_TYPE):
    preds = load(PRED_FILE, [])
    if not preds:
        await update.message.reply_text("Предсказаний нет, жизнь сурова.")
        return
    chosen = random.choice(preds)
    await update.message.reply_text(chosen["text"])


def run_health_server():
    port = int(os.environ.get("PORT", "8000"))

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

        def log_message(self, format, *args):
            return

    with socketserver.TCPServer(("", port), Handler) as httpd:
        httpd.serve_forever()


def main():
    threading.Thread(target=run_health_server, daemon=True).start()

    token = os.environ.get("BOT_TOKEN", "PUT_YOUR_TOKEN_HERE")
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("future", future))
    app.run_polling()


if __name__ == "__main__":
    main()
