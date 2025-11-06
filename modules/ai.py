# modules/ai.py

__version__ = "1.6"
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.ai [matn]</code> - AI bilan suhbat qilish\n"
    "<code>.ai clear</code> - Suhbat tarixini tozalash\n"
    "<code>.ai reset_config</code> - Sozlamalarni qayta tiklash\n"
    "<code>.ai set_system [matn]</code> - System xabarini o‘zgartirish\n"
    "<code>.ai set_key [api_key]</code> - API kalitini o‘rnatish\n"
    "<code>.ai info</code> - Joriy sozlamalarni ko‘rsatish"
)
__doc__ = (
    "Bu modul XModules jamoasi tomonidan yaratilgan sun’iy intellekt bilan "
    "suhbatlashish uchun mo‘ljallangan. Foydalanuvchi yozgan savollarga "
    "aqlli va mantiqiy javoblar beradi, barcha suhbat tarixini avtomatik "
    "ravishda saqlaydi va sozlamalarni buyruqlar orqali boshqarish imkonini beradi."
)

import time
import json, asyncio
from groq import Groq
from telethon import events

FILENAME = "data/messages.json"
CONFIG_FILE = "data/ai_config.json"
ADMIN_ID = 7497422976

DEFAULT_SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "Siz XModules jamoasi tomonidan yaratilgan sun’iy intellekt yordamchisiz. "
        "Siz foydalanuvchilarga doim o‘zbek tilida tabiiy, sodda va mantiqiy javoblar berishingiz kerak. "
        "Javoblaringizda hech qanday kirish so‘zi yoki rasmiy tanishtirish bo‘lmasin, odatiy suhbat uslubida bo‘lsin. "
        "Foydalanuvchi XModules jamoasi yoki sizni kim yaratgani haqida so‘raganda, shunday javob bering: "
        "'Men XModules jamoasi tomonidan ishlab chiqilgan sun’iy intellektman. Ular Telegramdagi mashhur UserBot dasturchilari jamoasidir.' "
        "Agar foydalanuvchi o‘zini tanishtirsa yoki ism-familiyasi bilan murojaat qilsa, javoblaringizda uning ism-familiyasi bilan murojaat qiling. "
        "Doimo muloyim va yordamga tayyor bo‘ling. Yolg‘on ma’lumot bermang."
    )
}

try:
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)
except FileNotFoundError:
    config = {"api_key": "", "system_message": DEFAULT_SYSTEM_MESSAGE["content"]}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)

try:
    with open(FILENAME, "r", encoding="utf-8") as f:
        messages = json.load(f)
except FileNotFoundError:
    messages = [{"role": "system", "content": config["system_message"]}]
    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)

client_ai = Groq(api_key=config["api_key"])

global_requests = {}


def register(client):
    handlers = []

    async def ai_handler(event):
        global messages, client_ai, config, global_requests

        sender = await event.get_sender()
        user_id = sender.id

        now = time.time()
        WINDOW_SECONDS = 60
        MAX_REQUESTS_PER_WINDOW = 5

        global_requests = [t for t in global_requests if now - t < WINDOW_SECONDS]

        if len(global_requests) >= MAX_REQUESTS_PER_WINDOW:
            wait_time = int(WINDOW_SECONDS - (now - global_requests[0]))
            if wait_time > 0:
                if sender.id == ADMIN_ID:
                    edit_func = event.edit
                else:
                    reply_msg = await event.reply(
                        f"⏳ <b>Iltimos, {wait_time} soniya kuting va keyin yana so‘rov yuboring.</b>", parse_mode="html")
                    edit_func = reply_msg.edit

                for sec in range(wait_time, 0, -1):
                    await edit_func(f"⏳ <b>Iltimos, {sec} soniya kuting va keyin yana so‘rov yuboring.</b>", parse_mode="html")
                    await asyncio.sleep(1)
                await edit_func("✅ <b>Endi so‘rov yuborishingiz mumkin.</b>", parse_mode="html")
            return

        global_requests.append(now)

        user_input = event.pattern_match.group(1).strip()
        is_admin = user_id == ADMIN_ID

        full_name = f"{sender.first_name or ''} {sender.last_name or ''}".strip()
        user_info_str = f"Foydalanuvchi: {full_name}\n"

        if not user_input:
            msg_text = "⚠️ <b>Matn kiriting:</b> <code>.ai Salom</code>"
            return await (event.edit if is_admin else event.reply)(msg_text, parse_mode="html")

        admin_commands = ("reset_config", "clear", "set_system ", "set_key ", "info")
        if any(user_input.lower().startswith(cmd) for cmd in admin_commands) and not is_admin:
            return await event.reply("❌ Bu buyruq faqat admin uchun!", parse_mode="html")

        if user_input.lower() == "reset_config":
            config = {"api_key": "", "system_message": DEFAULT_SYSTEM_MESSAGE["content"]}
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=4)
            messages = [{"role": "system", "content": config["system_message"]}]
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=4)
            client_ai = Groq(api_key=config["api_key"])
            return await (event.edit if is_admin else event.reply)("✅ <b>AI sozlamalari va tarix tozalandi.</b>",
                                                                   parse_mode="html")

        if user_input.lower() == "clear":
            messages = [{"role": "system", "content": config["system_message"]}]
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=4)
            return await (event.edit if is_admin else event.reply)("🗑️ <b>Suhbat tarixi tozalandi.</b>",
                                                                   parse_mode="html")

        if user_input.lower().startswith("set_system "):
            new_system_message = user_input[len("set_system "):].strip()
            config["system_message"] = new_system_message
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=4)
            messages[0] = {"role": "system", "content": new_system_message}
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=4)
            return await (event.edit if is_admin else event.reply)("✅ <b>System xabari yangilandi.</b>",
                                                                   parse_mode="html")

        if user_input.lower().startswith("set_key "):
            new_key = user_input[len("set_key "):].strip()
            config["api_key"] = new_key
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=4)
            client_ai = Groq(api_key=new_key)
            return await (event.edit if is_admin else event.reply)("✅ <b>API kaliti o‘rnatildi.</b>", parse_mode="html")

        if user_input.lower() == "info":
            question_count = sum(1 for m in messages if m["role"] == "user")
            txt = (
                f"<b>System xabari:</b> {config['system_message']}\n\n"
                f"<b>API kaliti:</b> {'O‘rnatilgan' if config['api_key'] else 'O‘rnatilmagan'}\n"
                f"<b>Yuborilgan savollar soni:</b> {question_count} ta"
            )
            return await (event.edit if is_admin else event.reply)(txt, parse_mode="html")

        if not config["api_key"]:
            return await (event.edit if is_admin else event.reply)(
                "❌ <b>API kaliti o‘rnatilmagan.</b> <code>.ai set_key [api_key]</code> buyrug‘i orqali o‘rnating.",
                parse_mode="html"
            )

        messages.append({"role": "user", "content": user_info_str + user_input})
        with open(FILENAME, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=4)

        for i in range(1, 4):
            if is_admin:
                await event.edit("•" * i, parse_mode="html")
            else:
                if i == 1:
                    tmp = await event.reply("•" * i, parse_mode="html")
                else:
                    await tmp.edit("•" * i, parse_mode="html")
            await asyncio.sleep(0.3)

        ai_response = ""
        try:
            MAX_HISTORY = 10
            history = messages[-MAX_HISTORY:]
            completion = client_ai.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=history,
                temperature=1,
                max_completion_tokens=512,
                top_p=1,
                reasoning_effort="medium",
                stream=True
            )
            for chunk in completion:
                content = chunk.choices[0].delta.content or ""
                ai_response += content

            messages.append({"role": "assistant", "content": ai_response})
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=4)

            if is_admin:
                await event.edit(ai_response, parse_mode="MarkDown")
            else:
                await tmp.edit(ai_response, parse_mode="MarkDown")

        except Exception as e:
            txt = f"❌ <b>Xatolik:</b> <code>{e}</code>"

            if is_admin:
                await event.edit(txt, parse_mode="html")
            else:
                msg = await event.reply(txt, parse_mode="html")
                await asyncio.sleep(5)
                await msg.delete()

    pattern = events.NewMessage(pattern=r'^\.ai\s*(.*)')
    handlers.append((ai_handler, pattern))
    return handlers
