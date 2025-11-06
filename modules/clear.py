# modules/clear.py

__version__ = '1.4'
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.clear</code> - Reply yoki username orqali chat tarixini tozalaydi (ikkala tomon uchun).\n"
    "<code>.del</code> - Reply qilingan bitta xabarni o‘chiradi."
)
__doc__ = "Chat tarixini va bitta xabarni tozalovchi modul."

from telethon import events
from telethon.tl.functions.messages import DeleteHistoryRequest

ADMIN_ID = 7497422976


def register(client):
    handlers = []

    async def clear_handler(event):
        if event.sender_id != ADMIN_ID:
            return
        await event.delete()
        try:
            chat = None
            if event.is_reply:
                reply = await event.get_reply_message()
                chat = await reply.get_chat()
            else:
                args = event.raw_text.split(maxsplit=1)
                if len(args) == 2:
                    entity = args[1]
                    chat = await client.get_entity(entity)
                else:
                    chat = await event.get_chat()
            await client(DeleteHistoryRequest(
                peer=chat,
                max_id=0,
                revoke=True
            ))
        except Exception as e:
            await client.send_message(
                "me",
                f"⚠️ <code>.clear</code> buyrug‘ida xatolik:\n\n<code>{str(e)}</code>",
                parse_mode="html"
            )

    async def del_handler(event):
        if event.sender_id != ADMIN_ID:
            return

        reply = await event.get_reply_message()
        if not reply:
            await event.edit("⚠️ <b>Xabar topilmadi.</b>", parse_mode="html")
            return

        try:
            await client.delete_messages(
                entity=event.chat_id,
                message_ids=[reply.id],
                revoke=True
            )
            await event.delete()
        except Exception as e:
            await client.send_message(
                "me",
                f"⚠️ <b>.del buyrug‘ida xatolik:</b>\n<code>{str(e)}</code>",
                parse_mode="html"
            )

    handlers.append((clear_handler, events.NewMessage(outgoing=True, pattern=r'^\.clear(?:\s+.+)?$')))
    handlers.append((del_handler, events.NewMessage(outgoing=True, pattern=r'^\.del$')))

    return handlers
