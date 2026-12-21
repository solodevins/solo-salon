"""Telegram adapter. Run with BOT_TOKEN in the environment."""
import json
import os
import secrets
import sqlite3
import time
from html import escape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from docs.dialog import BOOK, FIND, buttons
from booking import process
from database import initialize

IMAGES = Path(__file__).parent / "docs" / "images"
PHOTO_IDS = {}


def api(method, **params):
    url = "https://api.telegram.org/bot" + os.environ["BOT_TOKEN"] + "/" + method
    if not params:
        with urlopen(url, timeout=15) as response:
            return json.load(response)["result"]
    boundary = secrets.token_hex(16)
    parts = []
    for name, value in params.items():
        header = f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'
        if isinstance(value, bytes):
            header += '; filename="style.jpg"\r\nContent-Type: image/jpeg'
        else:
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            value = str(value).encode()
        parts.append((header + "\r\n\r\n").encode() + value + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    request = Request(url, b"".join(parts), {
        "Content-Type": "multipart/form-data; boundary=" + boundary})
    with urlopen(request, timeout=40) as response:
        return json.load(response)["result"]


def keyboard(rows):
    result = []
    for row in rows:
        line = []
        for label, action in buttons(row):
            key = "url" if action.startswith("https://") else "callback_data"
            button = {"text": label, key: action}
            if action in (BOOK, FIND):
                button["style"] = "success" if action == BOOK else "primary"
            line.append(button)
        result.append(line)
    return {"inline_keyboard": result}


def send(chat_id, view, message_id=None, call=api):
    caption = "<b>" + escape(view["title"]) + "</b>\n\n" + escape(view["body"])
    base = dict(chat_id=chat_id, reply_markup=keyboard(view["rows"]))
    index = view["photo"]
    try:
        image = PHOTO_IDS.get(index) or (IMAGES / f"{index}.jpg").read_bytes()
        if message_id:
            media = dict(type="photo", caption=caption, parse_mode="HTML")
            if isinstance(image, bytes):
                media["media"] = "attach://image"
                base["image"] = image
            else:
                media["media"] = image
            sent = call("editMessageMedia", **base, message_id=message_id, media=media)
        else:
            sent = call("sendPhoto", **base, photo=image, caption=caption, parse_mode="HTML")
        if sent and sent.get("photo"):
            PHOTO_IDS[index] = sent["photo"][-1]["file_id"]
        return
    except HTTPError as error:
        if error.code != 400:
            raise
        if b"message is not modified" in error.read():
            return
        PHOTO_IDS.pop(index, None)
        if message_id:
            return send(chat_id, view, call=call)
    except FileNotFoundError:
        pass
    base.pop("image", None)
    call("sendMessage", **base, text=caption, parse_mode="HTML")


def handle(update, call=api):
    callback = update.get("callback_query")
    if callback:
        try:
            call("answerCallbackQuery", callback_query_id=callback["id"])
        except HTTPError as error:
            if error.code != 400:
                raise
        message = callback.get("message", {})
        text = callback.get("data")
    else:
        message = update.get("message", {})
        text = message.get("text")
    chat = message.get("chat", {})
    user = (callback or message).get("from", {})
    if chat.get("type") != "private" or user.get("id") != chat.get("id"):
        return
    view = process(user, text or "/start", bool(callback))
    send(chat["id"], view, message.get("message_id") if callback else None, call)


def run():
    if not os.getenv("BOT_TOKEN"):
        raise SystemExit("Set BOT_TOKEN before starting the bot")
    initialize()
    offset = 0
    while True:
        try:
            updates = api("getUpdates", offset=offset, timeout=25,
                          allowed_updates=["message", "callback_query"])
            for update in updates:
                try:
                    handle(update)
                except HTTPError as error:
                    if error.code not in (400, 403):
                        raise
                offset = update["update_id"] + 1
        except HTTPError as error:
            if error.code in (401, 409):
                raise SystemExit(f"Telegram HTTP {error.code}: check token or duplicate process")
            print("Telegram HTTP", error.code, flush=True)
            time.sleep(5)
        except sqlite3.OperationalError:
            print("Database unavailable. Retrying in 5 seconds.", flush=True)
            time.sleep(5)
        except (URLError, OSError, ValueError):
            print("Connection failed. Retrying in 5 seconds.", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    run()
