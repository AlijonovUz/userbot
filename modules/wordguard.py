# modules/wordguard.py

__version__ = "1.0"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.word on</code> - So‘z qo‘riqchisini yoqish\n"
    "<code>.word off</code> - So‘z qo‘riqchisini o‘chirish\n"
    "<code>.word add &lt;so‘z&gt;</code> - So‘zni qora ro‘yxatga qo‘shish\n"
    "<code>.word del &lt;so‘z&gt;</code> - So‘zni qora ro‘yxatdan o‘chirish\n"
    "<code>.word clear</code> - Qora ro‘yxatni tozalash\n"
    "<code>.word view</code> - Qora ro‘yxatdagi so‘zlarni ko‘rsatish"
)

__doc__ = (
    "Guruhda qora ro‘yxatga kiritilgan so‘z ishlatilsa, xabar avtomatik o‘chiriladi."
)

import os
import json
from telethon import events

BLACKLIST_FILE = "data/word_blacklist.json"
MODULE_STATE_FILE = "data/word_config.json"


def load_blacklist():
    if os.path.exists(BLACKLIST_FILE):
        with open(BLACKLIST_FILE, "r") as f:
            return json.load(f)
    return []


def save_blacklist(data):
    with open(BLACKLIST_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def load_state():
    if os.path.exists(MODULE_STATE_FILE):
        with open(MODULE_STATE_FILE, "r") as f:
            return json.load(f).get("enabled", True)
    return True


def save_state(enabled):
    with open(MODULE_STATE_FILE, "w") as f:
        json.dump({"enabled": enabled}, f, ensure_ascii=False, indent=4)


def register(client):
    handlers = []
    blacklist = load_blacklist()
    enabled = load_state()

    async def word_guard(event):
	    nonlocal blacklist, enabled
	    if not enabled:
	        return
	    if not event.text:
	        return
	    if event.is_group or event.is_channel:
	        try:
	            permissions = await event.client.get_permissions(event.chat_id, event.sender_id)
	            if permissions.is_admin:
	                return
	        except:
	            pass
	    text = event.text.lower()
	    if any(word.lower() in text for word in blacklist):
	        try:
	            await event.delete()
	        except:
	            pass

    async def word_cmd(event):
        nonlocal blacklist, enabled
        args = event.raw_text.split(maxsplit=2)

        if len(args) < 2:
            await event.edit(
                "⚠️ <b>Foydalanish:</b>\n\n"
                "<code>.word on/off/add/del/view/clear</code>",
                parse_mode="html"
            )
            return

        cmd = args[1].lower()

        if cmd == "on":
            if enabled:
                await event.edit("ℹ️ <b>So‘z qo‘riqchisi allaqachon yoqilgan.</b>", parse_mode="html")
            else:
                enabled = True
                save_state(True)
                await event.edit("🟢 <b>So‘z qo‘riqchisi yoqildi.</b>", parse_mode="html")

        elif cmd == "off":
            if not enabled:
                await event.edit("ℹ️ <b>So‘z qo‘riqchisi allaqachon o‘chirilgan.</b>", parse_mode="html")
            else:
                enabled = False
                save_state(False)
                await event.edit("🔴 <b>So‘z qo‘riqchisi o‘chirildi.</b>", parse_mode="html")

        elif cmd == "add":
            if len(args) < 3:
                await event.edit("⚠️ <b>So‘z kiriting:</b> <code>.word add &lt;so‘z&gt;</code>", parse_mode="html")
                return
            word = args[2].lower()
            if word not in blacklist:
                blacklist.append(word)
                save_blacklist(blacklist)
                await event.edit(f"➕ <b>So‘z qora ro‘yxatga qo‘shildi:</b> <code>{word}</code>", parse_mode="html")
            else:
                await event.edit("ℹ️ <b>Bu so‘z allaqachon qora ro‘yxatda.</b>", parse_mode="html")

        elif cmd == "del":
            if len(args) < 3:
                await event.edit("⚠️ <b>So‘z kiriting:</b> <code>.word del &lt;so‘z&gt;</code>", parse_mode="html")
                return
            word = args[2].lower()
            if word in blacklist:
                blacklist.remove(word)
                save_blacklist(blacklist)
                await event.edit(f"🗑 <b>So‘z qora ro‘yxatdan o‘chirildi:</b> <code>{word}</code>", parse_mode="html")
            else:
                await event.edit("ℹ️ <b>Bu so‘z qora ro‘yxatda emas.</b>", parse_mode="html")

        elif cmd == "clear":
            blacklist.clear()
            save_blacklist(blacklist)
            await event.edit("🧹 <b>Qora ro‘yxat tozalandi.</b>", parse_mode="html")

        elif cmd == "view":
            if not blacklist:
                await event.edit("📂 <b>Qora ro‘yxat bo‘sh.</b>", parse_mode="html")
                return
            text = "📋 <b>Qora ro‘yxatdagi so‘zlar:</b>\n\n"
            for word in blacklist:
                text += f"• <code>{word}</code>\n"
            text += f"\n<b>Jami:</b> {len(blacklist)} ta"
            await event.edit(text, parse_mode="html")

    pattern_msg = events.NewMessage(outgoing=True, pattern=r'^\.word(?:\s|$)(.*)')
    handlers.append((word_cmd, pattern_msg))
    handlers.append((word_guard, events.NewMessage(incoming=True)))
    handlers.append((word_guard, events.MessageEdited(incoming=True)))  
    
    return handlers