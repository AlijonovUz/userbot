# modules/flood.py

__version__ = "1.2"
__author__ = "@AlijonovUz"
__commands__ = "<code>.flood «miqdor» [matn]</code> - Xabarni yoki reply qilingan xabarni takrorlab yuboradi."
__doc__ = (
    "Berilgan matnni yoki reply qilingan xabarni berilgan miqdorda yuboradi. "
    "Masalan, `.flood 5 Salom` deb yozsangiz, 5 marta 'Salom' yuboradi. "
    "Agar reply qilib `.flood 5` yozsangiz, reply qilingan xabarni 5 marta yuboradi (reply qilmasdan)."
)

from telethon import events
import asyncio


def register(client):
    handlers = []

    async def flood_handler(event):
        args = event.pattern_match.group(1).strip().split(' ', 1)
        count = int(args[0])
        reply = await event.get_reply_message()

        if len(args) > 1:
            text = args[1]
            await event.delete()
            for _ in range(count):
                await client.send_message(
                    event.chat_id,
                    text,
                    reply_to=reply.id if reply else None
                )
                await asyncio.sleep(0.2)
        else:
            if reply:
                await event.delete()
                for _ in range(count):
                    await client.send_message(
                        event.chat_id,
                        reply
                    )
                    await asyncio.sleep(0.2)
            else:
                await event.edit(
                    "⚠️ <b>Xabar matni topilmadi.</b>",
                    parse_mode="html"
                )

    pattern = events.NewMessage(outgoing=True, pattern=r'^\.flood (.+)')
    handlers.append((flood_handler, pattern))

    return handlers
