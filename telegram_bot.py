
import os
import time
import logging
import requests

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = {
    x.strip()
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip()
}

if not TOKEN:
    raise RuntimeError("Thieu BOT_TOKEN")

API = f"https://api.telegram.org/bot{TOKEN}"
LIKE_API = "https://teexezlike-ob5l.onrender.com/likes"

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("FFBOT")

session = requests.Session()
session.headers.update({
    "User-Agent": "TeeXezTelegramBot/2.0"
})


def api_request(url, params=None, json_data=None, timeout=40):
    last_error = None

    for attempt in range(3):
        try:
            if json_data is not None:
                r = session.post(
                    url, json=json_data, timeout=timeout
                )
            else:
                r = session.get(
                    url, params=params, timeout=timeout
                )

            r.raise_for_status()
            return r.json()

        except (requests.RequestException, ValueError) as e:
            last_error = e
            log.warning("Request retry %s: %s", attempt + 1, e)
            time.sleep(2 + attempt)

    raise RuntimeError(str(last_error))


def send(chat_id, message):
    try:
        api_request(
            f"{API}/sendMessage",
            json_data={
                "chat_id": chat_id,
                "text": str(message)[:4000]
            },
            timeout=20
        )
    except Exception as e:
        log.error("Send error: %s", e)


def admin(user_id):
    return str(user_id) in ADMIN_IDS


def get_like(uid):
    data = api_request(
        LIKE_API,
        params={"uid": uid},
        timeout=50
    )

    if not isinstance(data, dict):
        raise RuntimeError("API tra ve du lieu khong hop le")

    info = data.get("User Info", {})
    likes = data.get("Likes Info", {})

    return (
        "KET QUA LIKE\n"
        f"Ten: {info.get('Account Name', 'N/A')}\n"
        f"UID: {uid}\n"
        f"Level: {info.get('Account Level', 'N/A')}\n"
        f"Region: {info.get('Account Region', 'N/A')}\n"
        f"Like them: {likes.get('Likes Added', 'N/A')}\n"
        f"Truoc: {likes.get('Likes Before', 'N/A')}\n"
        f"Sau: {likes.get('Likes After', 'N/A')}"
    )


def handle(msg):
    chat_id = msg.get("chat", {}).get("id")
    user = msg.get("from", {})
    user_id = user.get("id")
    text = msg.get("text", "").strip()

    if not chat_id or not text:
        return

    parts = text.split()
    command = parts[0].split("@")[0].lower()
    args = parts[1:]

    if command == "/start":
        send(chat_id, "TeeXez FF Bot da san sang!\nGo /help.")

    elif command == "/help":
        send(chat_id,
            "DANH SACH LENH\n"
            "/start - Khoi dong\n"
            "/help - Huong dan\n"
            "/id - Telegram ID\n"
            "/ping - Kiem tra phan hoi\n"
            "/status - Trang thai\n"
            "/info - Thong tin bot\n"
            "/like UID - Like FF (admin)\n"
            "/room CODE - Nhan ma phong\n"
            "/cancel - Huy thao tac"
        )

    elif command == "/id":
        send(chat_id, f"Telegram ID: {user_id}")

    elif command == "/ping":
        send(chat_id, "Pong! Bot dang hoat dong.")

    elif command == "/status":
        send(chat_id,
            "TELEGRAM: ONLINE\n"
            "POLLING: ACTIVE\n"
            "GAME FF: CHUA KET NOI"
        )

    elif command == "/info":
        send(chat_id,
            "TeeXez FF Bot\n"
            "Version: 2.1\n"
            "Platform: Railway"
        )

    elif command == "/cancel":
        send(chat_id, "Da huy thao tac.")

    elif command == "/room":
        if not args:
            send(chat_id, "Dung: /room MA_PHONG")
        else:
            code = args[0]
            send(chat_id,
                f"Da nhan ma phong: {code}\n"
                "Chuc nang tu dong vao phong chua duoc ket noi."
            )

    elif command == "/like":
        if not admin(user_id):
            send(chat_id, "Ban khong co quyen su dung lenh nay.")
            return

        if not args or not args[0].isdigit():
            send(chat_id, "Dung: /like UID")
            return

        uid = args[0]
        send(chat_id, "Dang truy van UID...")

        try:
            send(chat_id, get_like(uid))
        except Exception as e:
            send(chat_id,
                "Khong ket noi duoc API.\n"
                f"Chi tiet: {str(e)[:250]}\n"
                "Hay thu lai sau."
            )

    else:
        send(chat_id, "Lenh khong ton tai. Go /help.")


def main():
    offset = None
    log.info("TeeXez Telegram Bot started")

    while True:
        try:
            data = api_request(
                f"{API}/getUpdates",
                params={
                    "offset": offset,
                    "timeout": 30
                },
                timeout=40
            )

            if not data.get("ok"):
                log.error("Telegram API: %s", data)
                time.sleep(3)
                continue

            for item in data.get("result", []):
                offset = item["update_id"] + 1
                handle(item.get("message", {}))

        except Exception as e:
            log.error("Polling error: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
