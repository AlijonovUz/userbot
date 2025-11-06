# modules/type.py

__version__ = "1.0"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.type «matn»</code> - "
    "Matnni harfma-harf yozish (typewriter effekti) bilan chiqaradi."
)

__doc__ = (
    "<code>.type</code> komandasi matnni har bir harfini ketma-ket chiqarib, yozish effektini yaratadi.\n"
    "Masalan: <code>.type Salom</code> — xabarda 'Salom' so‘zi sekin-asta, harfma-harf yoziladi."
)

import asyncio
from telethon.errors.rpcerrorlist import MessageNotModifiedError
from telethon import events


def register(client):
    handlers = []

    async def safe_edit(message, text):
        try:
            return await message.edit(text)
        except MessageNotModifiedError:
            return message
        except Exception:
            return message

    async def typewriter_handler(event):

        text = event.pattern_match.group(1)
        message = event
        typed = ""

        for c in text:
            typed += "▒"
            message = await safe_edit(message, typed)
            await asyncio.sleep(0.04)
            typed = typed[:-1] + c
            message = await safe_edit(message, typed)
            await asyncio.sleep(0.02)

    pattern = events.NewMessage(outgoing=True, pattern=r'^\.type (.+)')
    handlers.append((typewriter_handler, pattern))

    return handlers
