# modules/sticker.py

__version__ = "1.3"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.sticker on</code> - Sticker qo'riqchisini yoqish\n"
    "<code>.sticker off</code> - Sticker qo'riqchisini o‘chirish\n"
    "<code>.sticker add</code> - Reply qilingan stickerni qora ro‘yxatga qo‘shish\n"
    "<code>.sticker del</code> - Reply qilingan stickerni qora ro‘yxatdan o‘chirish\n"
    "<code>.sticker clear</code> - Qora ro‘yxatni tozalash\n"
    "<code>.sticker view</code> - Qora ro‘yxatdagi sticker ID va ko‘rinishini ko‘rsatish\n"
    "<code>.sticker id « ID »</code> - Berilgan ID bo‘yicha sticker yuborish"
)

__doc__ = (
    "Guruhda qora ro‘yxatga kiritilgan sticker ishlatilsa, uni avtomatik o‘chiradi."
)

import os
import json
from telethon import events
from telethon.tl.types import InputDocument

BLACKLIST_FILE = "data/sticker_blacklist.json"
MODULE_STATE_FILE = "data/sticker_config.json"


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

    async def sticker_guard(event):
        nonlocal blacklist, enabled
        if not enabled:
            return

        if event.sticker:
            if any(s["id"] == event.sticker.id for s in blacklist):
                try:
                    await event.delete()
                except Exception:
                    pass

    async def sticker_cmd(event):
        nonlocal blacklist, enabled
        args = event.raw_text.split()

        if len(args) < 2:
            await event.edit(
                "⚠️ <b>Foydalanish:</b>\n\n"
                "<code>.sticker on/off/add/del/view/clear/id</code>",
                parse_mode="html"
            )
            return

        cmd = args[1].lower()

        if cmd == "on":
            if enabled:
                await event.edit("ℹ️ <b>Sticker qo‘riqchisi allaqachon yoqilgan.</b>", parse_mode="html")
            else:
                enabled = True
                save_state(True)
                await event.edit("🟢 <b>Sticker qo‘riqchisi yoqildi.</b>", parse_mode="html")

        elif cmd == "off":
            if not enabled:
                await event.edit("ℹ️ <b>Sticker qo‘riqchisi allaqachon o‘chirilgan.</b>", parse_mode="html")
            else:
                enabled = False
                save_state(False)
                await event.edit("🔴 <b>Sticker qo‘riqchisi o‘chirildi.</b>", parse_mode="html")

        elif cmd == "add":
            reply = await event.get_reply_message()
            if not reply or not reply.sticker:
                await event.edit("⚠️ <b>Stickerga reply qiling.</b>", parse_mode="html")
                return
            sid = reply.sticker.id
            if not any(s["id"] == reply.sticker.id for s in blacklist):
                blacklist.append({
                    "id": reply.sticker.id,
                    "access_hash": reply.sticker.access_hash,
                    "file_reference": reply.sticker.file_reference.hex()
                })
                save_blacklist(blacklist)
                await event.edit(
                    f"➕ <b>Sticker qora ro‘yxatga qo‘shildi.</b>\n\n<code>{reply.sticker.id}</code>",
                    parse_mode="html"
                )
            else:
                await event.edit(
                    "ℹ️ <b>Bu sticker allaqachon qora ro‘yxatda.</b>",
                    parse_mode="html"
                )

        elif cmd == "del":
            reply = await event.get_reply_message()
            if not reply or not reply.sticker:
                await event.edit("⚠️ <b>Stickerga reply qiling.</b>", parse_mode="html")
                return
            sid = reply.sticker.id
            item = next((s for s in blacklist if s["id"] == sid), None)

            if item:
                blacklist.remove(item)
                save_blacklist(blacklist)
                await event.edit(
                    f"🗑 <b>Sticker qora ro‘yxatdan o‘chirildi.</b>\n\n<code>{sid}</code>",
                    parse_mode="html"
                )
            else:
                await event.edit(
                    "ℹ️ <b>Bu sticker qora ro‘yxatda emas.</b>",
                    parse_mode="html"
                )

        elif cmd == "clear":
            blacklist.clear()
            save_blacklist(blacklist)
            await event.edit("🧹 <b>Qora ro‘yxat tozalandi.</b>", parse_mode="html")

        elif cmd == "view":
            if not blacklist:
                await event.edit("📂 <b>Qora ro‘yxat bo‘sh.</b>", parse_mode="html")
                return

            text = "📋 <b>Qora ro‘yxatdagi stickerlar:</b>\n\n"
            for sid in blacklist:
                text += f"• <code>{sid['id']}</code>\n"
            text += f"\n<b>Jami:</b> {len(blacklist)} ta"
            await event.edit(text, parse_mode="html")

            try:
                for sid in blacklist:
                    await client.send_file(event.chat_id, sid)
            except Exception:
                pass

        elif cmd == "id":
            if len(args) < 3:
                await event.edit("⚠️ <b>ID ni kiriting:</b> <code>.sticker id &lt;ID&gt;</code>", parse_mode="html")
                return
            sid = int(args[2])
            data = next((x for x in blacklist if x["id"] == sid), None)
            if not data:
                await event.edit(f"❌ <b>Sticker topilmadi:</b> <code>{sid}</code>", parse_mode="html")
                return
            try:
                await client.send_file(
                    event.chat_id,
                    InputDocument(
                        id=data["id"],
                        access_hash=data["access_hash"],
                        file_reference=bytes.fromhex(data["file_reference"])
                    )
                )
                await event.delete()
            except Exception as e:
                await event.edit(f"❌ <b>Yuborishda xatolik:</b> <code>{e}</code>", parse_mode="html")

    pattern_msg = events.NewMessage(outgoing=True, pattern=r'^\.sticker(?:\s|$)(.*)')
    handlers.append((sticker_cmd, pattern_msg))
    handlers.append((sticker_guard, events.NewMessage(incoming=True)))

    return handlers
