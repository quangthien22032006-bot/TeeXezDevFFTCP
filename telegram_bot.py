
import os
import time
import json
import logging
import requests
from pathlib import Path

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = {
    x.strip() for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip()
}

if not TOKEN:
    raise RuntimeError("Missing BOT_TOKEN")

API = f"https://api.telegram.org/bot{TOKEN}"
LIKE_API = "https://teexezlike-ob5l.onrender.com/likes"
ROOM_FILE = Path("room.json")

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("TeeXezBot")

session = requests.Session()
session.headers.update({"User-Agent": "TeeXezBot/3.0"})

def request(url, params=None, data=None, timeout=35):
    error = None
    for i in range(3):
        try:
            if data is not None:
                r = session.post(url, json=data, timeout=timeout)
            else:
                r = session.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            error = e
            time.sleep(2)
    raise RuntimeError(str(error))

def send(chat_id, message):
    try:
        request(
            API + "/sendMessage",
            data={"chat_id": chat_id, "text": str(message)[:4000]},
            timeout=20
        )
    except Exception as e:
        log.error("Send: %s", e)

def is_admin(uid):
    return str(uid) in ADMIN_IDS

def read_room():
    try:
        return json.loads(ROOM_FILE.read_text())
    except Exception:
        return {}

def save_room(data):
    ROOM_FILE.write_text(json.dumps(data, indent=2))

def handle(msg):
    chat = msg.get("chat", {})
    user = msg.get("from", {})
    chat_id = chat.get("id")
    uid = user.get("id")
    text = msg.get("text", "").strip()

    if not chat_id or not text:
        return

    p = text.split()
    cmd = p[0].split("@")[0].lower()
    args = p[1:]

    if cmd == "/start":
        send(chat_id, "TeeXez FF Bot 3.0 ONLINE\nGo /help de xem lenh.")

    elif cmd == "/help":
        send(chat_id,
             "LENH BOT\n"
             "/start - Bat dau\n"
             "/help - Huong dan\n"
             "/id - Telegram ID\n"
             "/ping - Kiem tra bot\n"
             "/status - Trang thai\n"
             "/info - Thong tin\n"
             "/like UID - Tra cuu like\n"
             "/room CODE - Luu ma phong\n"
             "/roominfo - Xem ma phong\n"
             "/delroom - Xoa ma phong\n"
             "/cancel - Huy thao tac")

    elif cmd == "/id":
        send(chat_id, f"Telegram ID: {uid}")

    elif cmd == "/ping":
        send(chat_id, "PONG - Bot dang hoat dong.")

    elif cmd == "/status":
        room = read_room()
        send(chat_id,
             "BOT: ONLINE\n"
             "TELEGRAM: CONNECTED\n"
             f"ROOM: {room.get('code', 'Chua co')}\n"
             "GAME: Chua ket noi")

    elif cmd == "/info":
        send(chat_id, "TeeXez FF Bot\nVersion 3.0\nPlatform Railway")

    elif cmd == "/room":
        if not is_admin(uid):
            send(chat_id, "Khong co quyen.")
            return
        if not args or not args[0].isdigit():
            send(chat_id, "Cu phap: /room MA_PHONG")
            return
        code = args[0]
        save_room({
            "code": code,
            "owner": str(uid),
            "created": int(time.time()),
            "status": "saved"
        })
        send(chat_id,
             f"Da luu ma phong: {code}\n"
             "Trang thai: Cho ket noi game.")

    elif cmd == "/roominfo":
        room = read_room()
        if not room:
            send(chat_id, "Chua co ma phong.")
        else:
            send(chat_id,
                 f"Ma phong: {room.get('code')}\n"
                 f"Nguoi tao: {room.get('owner')}\n"
                 f"Trang thai: {room.get('status')}")

    elif cmd == "/delroom":
        if not is_admin(uid):
            send(chat_id, "Khong co quyen.")
            return
        save_room({})
        send(chat_id, "Da xoa ma phong.")

    elif cmd == "/cancel":
        send(chat_id, "Da huy.")

    elif cmd == "/like":
        if not is_admin(uid):
            send(chat_id, "Khong co quyen.")
            return
        if not args or not args[0].isdigit():
            send(chat_id, "Cu phap: /like UID")
            return
        send(chat_id, "Dang truy van...")
        try:
            data = request(LIKE_API, params={"uid": args[0]}, timeout=50)
            info = data.get("User Info", {})
            likes = data.get("Likes Info", {})
            send(chat_id,
                 f"UID: {args[0]}\n"
                 f"Ten: {info.get('Account Name', 'N/A')}\n"
                 f"Level: {info.get('Account Level', 'N/A')}\n"
                 f"Region: {info.get('Account Region', 'N/A')}\n"
                 f"Likes them: {likes.get('Likes Added', 'N/A')}\n"
                 f"Likes sau: {likes.get('Likes After', 'N/A')}")
        except Exception as e:
            send(chat_id, f"API loi: {str(e)[:200]}")

    else:
        send(chat_id, "Lenh khong hop le. Go /help.")

def main():
    offset = None
    log.info("TeeXez Bot 3.0 started")

    while True:
        try:
            data = request(
                API + "/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=40
            )
            for item in data.get("result", []):
                offset = item["update_id"] + 1
                handle(item.get("message", {}))
        except Exception as e:
            log.error("Polling: %s", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
