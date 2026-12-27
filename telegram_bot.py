import os
import time
import requests

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Thiếu BOT_TOKEN")

API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    requests.post(
        f"{API}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=15
    )

def main():
    offset = None

    while True:
        try:
            data = requests.get(
                f"{API}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35
            ).json()

            for item in data.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                command = msg.get("text", "").strip()

                if not chat_id:
                    continue

                if command == "/start":
                    send(chat_id, "Bot FF đã kết nối Telegram!")
                elif command == "/help":
                    send(chat_id, "/status\n/info")
                elif command == "/status":
                    send(chat_id, "Telegram đang hoạt động.")
                elif command == "/info":
                    send(chat_id, "Chưa kết nối tài khoản Free Fire.")

        except Exception as e:
            print("Lỗi:", e)
            time.sleep(3)

if __name__ == "__main__":
    main()
