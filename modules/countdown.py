# modules/countdown.py

__version__ = "1.1"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.countdown «soniya» «matn»</code> - "
    "Berilgan matnni yuboradi va kiritilgan soniya o‘tgach xabar avtomatik o‘chiriladi."
)

__doc__ = (
    "<code>.countdown</code> komandasi berilgan matnni yuboradi va kiritilgan soniya o‘tgach uni avtomatik o‘chiradi.\n"
    "Masalan: <code>.countdown 10 Salom</code> — 10 soniyadan so‘ng 'Salom' xabari o‘chiriladi.\n"
    "Agar reply qilib <code>.countdown 5</code> yozsangiz, reply qilingan xabar 5 soniya o‘tgach o‘chiriladi."
)


import asyncio
from telethon import events

ADMIN_ID = 7497422976


def register(client):
    handlers = []

    async def countdown_handler(event):
        if event.sender_id != ADMIN_ID:
            return

        args = event.pattern_match.group(1)
        if not args:
            await event.edit("⚠️ <b>Foydalanish: .countdown «soniya» «matn»</b>", parse_mode='html')
            return

        parts = args.split(" ", 1)
        if len(parts) < 2:
            await event.edit("⚠️ <b>Matn yetarli emas. Masalan: .sleep 5 Hello</b>", parse_mode='html')
            return

        try:
            seconds = int(parts[0])
            message = parts[1]
        except ValueError:
            await event.edit("⚠️ <b>Soniya noto‘g‘ri. Butun son yozing.</b>", parse_mode='html')
            return

        for i in range(seconds, 0, -1):
            try:
                await event.edit(f"⏳ <b>{i} soniya ichida o‘chadi:</b>\n\n{message}", parse_mode='html')
                await asyncio.sleep(1)
            except:
                break

        try:
            await event.delete()
        except:
            pass

    pattern = events.NewMessage(outgoing=True, pattern=r'^\.countdown(?: |$)(.*)')
    handlers.append((countdown_handler, pattern))

    return handlers