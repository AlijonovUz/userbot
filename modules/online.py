# modules/online.py

__version__ = "1.0"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.online on</code> - 24/7 online xizmatini yoqish\n"
    "<code>.online off</code> - 24/7 online xizmatini o'chirish"
)
__doc__ = (
    "Bu modul foydalanuvchining Telegram akkauntini doimiy ravishda online "
    "holatda ushlab turish uchun mo‘ljallangan. `.online on` komandasidan so‘ng, "
    "akkaunt avtomatik tarzda online qilinadi. "
    "`.online off` orqali bu xizmatni to‘xtatish mumkin."
)


import asyncio
from telethon import events
from telethon.tl.functions.account import UpdateStatusRequest

ADMIN_ID = 7497422976
status = False
online_task = None


async def stay_online_loop(client):
    while status:
        await client(UpdateStatusRequest(offline=False))
        await asyncio.sleep(30)


def register(client):
    handlers = []

    async def online_handler(event):
        global online_task, status

        if event.sender_id != ADMIN_ID:
            return

        args = event.pattern_match.group(1).strip().split(" ", 1)

        if args[0] == "on":
            if not status:
                status = True
                online_task = asyncio.create_task(stay_online_loop(client))
                await event.edit("✅ <b>24/7 online yoqildi.</b>", parse_mode="html")
            else:
                await event.edit("ℹ️ <b>Allaqachon yoqilgan.</b>", parse_mode="html")

        elif args[0] == "off":
            if status:
                status = False
                if online_task:
                    online_task.cancel()
                    try:
                        await online_task
                    except asyncio.CancelledError:
                        pass
                    online_task = None
                await event.edit("✅ <b>24/7 online o'chirildi.</b>", parse_mode="html")
            else:
                await event.edit("ℹ️ <b>Allaqachon o'chirilgan.</b>", parse_mode="html")

        else:
            await event.edit("⚠️ <b>Buyruq topilmadi.</b>", parse_mode="html")

    pattern = events.NewMessage(outgoing=True, pattern=r'^\.online\s*(.*)')
    handlers.append((online_handler, pattern))

    return handlers