# modules/save.py

__version__ = "1.2"
__author__ = "@AlijonovUz"
__commands__ = "<code>.ok</code> - 1 marta ko'rinadigan media-ni jim holda saqlaydi."
__doc__ = "View-once media’ni hech qanday xabar yubormasdan 'Saved Messages' ga yuboradi."

from telethon import events
import os


def register(client):
    handlers = []

    async def save_handler(event):
        reply = await event.get_reply_message()
        await event.delete()

        if not reply or not reply.media:
            await client.send_message("me", "❗ <b>View-once media-ga reply qilinmagan yoki media mavjud emas.</b>", parse_mode='html')
            return

        try:
            folder = "media"

            file_path = await client.download_media(reply.media, file=f"{folder}/")
            await client.send_file("me", file_path)

            os.remove(file_path)

        except Exception as e:
            await client.send_message("me", f"⚠️ <b>Xatolik:</b>\n\n<code>{str(e)}</code>", parse_mode="html")

    pattern = events.NewMessage(outgoing=True, pattern=r'^\.ok$')
    handlers.append((save_handler, pattern))
    return handlers