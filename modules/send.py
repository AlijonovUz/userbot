# modules/send.py

__version__ = '1.0'
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.sendu</code> - reply qilingan xabarni foydalanuvchilarga yuborish\n"
    "<code>.sendgr</code> - reply qilingan xabarni guruhlarga yuborish"
)
__doc__ = (
    "Ushbu modul orqali admin .sendu va .sendgr buyruqlari yordamida "
    "reply qilingan xabarni barcha foydalanuvchilar yoki guruhlarga jo'natadi."
)

from telethon import events
import asyncio

ADMIN_ID = 7497422976


def register(client):
    handlers = []

    async def sendu_handler(event):
        if event.sender_id != ADMIN_ID:
            return

        if not event.is_reply:
            await event.edit("⚠️ <b>Iltimos, xabarni reply qilib yuboring.</b>", parse_mode='html')
            return

        message = await event.get_reply_message()

        me = await client.get_me()
        users = []
        async for dialog in client.iter_dialogs():
            if (
                    dialog.is_user
                    and not dialog.entity.bot
                    and dialog.entity.id != me.id
            ):
                users.append(dialog.entity)

        sent = 0
        for user in users:
            try:
                await client.send_message(user.id, message)
                sent += 1
                await asyncio.sleep(0.3)
            except Exception as e:
                print(f"Xabar yuborishda xato: {e} — User ID: {user.id}")
                continue

        await event.edit(f"✅ {sent} <b>ta foydalanuvchiga xabar yuborildi.</b>", parse_mode='html')

    async def sendgr_handler(event):
        if event.sender_id != ADMIN_ID:
            return

        if not event.is_reply:
            await event.edit("⚠️ <b>Iltimos, xabarni reply qilib yuboring.</b>", parse_mode='html')
            return

        message = await event.get_reply_message()

        groups = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group:  
                groups.append(dialog.entity)

        sent = 0
        for group in groups:
            try:
                await client.send_message(group.id, message)
                sent += 1
                await asyncio.sleep(0.3)
            except Exception as e:
                print(f"Guruhga yuborilmadi {group.id}: {e}")

        await event.edit(f"{sent} <b>ta guruhga xabar yuborildi.</b>", parse_mode='html')

    handlers.append((sendu_handler, events.NewMessage(outgoing=True, pattern=r'^\.sendu$')))
    handlers.append((sendgr_handler, events.NewMessage(outgoing=True, pattern=r'^\.sendgr$')))

    return handlers
