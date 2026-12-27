
import os
import time
import logging
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN environment variable")

API = f"https://api.telegram.org/bot{TOKEN}/"

def send_message(chat_id, text):
    try:
        requests.post(
            API + "sendMessage",
            json={
                "chat_id": chat_id,
                "text": text
            },
            timeout=20
        )
    except requests.RequestException as e:
        logging.error("Send message failed: %s", e)


def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if text == "/start":
        send_message(
            chat_id,
            "🐜 CONKIEN BOT\n\n"
            "Bot đã kết nối thành công!\n\n"
            "Các lệnh:\n"
            "/start - Khởi động\n"
            "/help - Trợ giúp\n"
            "/ping - Kiểm tra kết nối"
        )

    elif text == "/help":
        send_message(
            chat_id,
            "📌 HƯỚNG DẪN\n"
            "/start - Khởi động bot\n"
            "/ping - Kiểm tra trạng thái"
        )

    elif text == "/ping":
        send_message(chat_id, "Pong! Bot đang hoạt động.")

    else:
        send_message(chat_id, "Lệnh không hợp lệ. Gõ /help")


def main():
    logging.info("CONKIEN BOT starting...")
    offset = 0

    while True:
        try:
            response = requests.get(
                API + "getUpdates",
                params={
                    "offset": offset,
                    "timeout": 30
                },
                timeout=40
            )

            data = response.json()

            if not data.get("ok"):
                time.sleep(3)
                continue

            for update in data.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message")
                if message:
                    handle_message(message)

        except Exception as e:
            logging.error("Bot error: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
