import os
import shutil
import platform
import subprocess
import importlib
import sys
import time
import traceback
import psutil
import ast
import asyncio

from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError

API_ID = 29820936
API_HASH = 'cef60a895413c8a606d5c1570a08fcd2'
ADMIN_ID = 7497422976

SESSION_DIR = ".secure_data"
SESSION_FILE = os.path.join(SESSION_DIR, "session.txt")

MODULES_PATH = "modules"
DATA_PATH = "data"
MEDIA_PATH = "media"

loaded_modules = {}

for path in (MODULES_PATH, DATA_PATH, MEDIA_PATH):
    os.makedirs(path, exist_ok=True)

if not os.path.exists(SESSION_DIR):
    os.makedirs(SESSION_DIR, exist_ok=True)
    try:
        os.chmod(SESSION_DIR, 0o700)
    except:
        pass

client = None


async def create_or_load_session():
    global client
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            session_str = f.read().strip()
        client = TelegramClient(StringSession(session_str), API_ID, API_HASH)
    else:
        client = TelegramClient(StringSession(), API_ID, API_HASH)
        await client.connect()
        if not await client.is_user_authorized():
            phone = input("Telefon raqamingiz: ")
            await client.send_code_request(phone)
            while True:
                code = input("Kodni kiriting: ")
                try:
                    await client.sign_in(phone=phone, code=code)
                    break
                except SessionPasswordNeededError:
                    while True:
                        password = input("Parol: ")
                        try:
                            await client.sign_in(password=password)
                            break
                        except Exception as e:
                            print(f"❌ Parol xato")
                            continue
                    break
                except Exception as e:
                    print(f"❌ Kod xato yoki noto‘g‘ri")
                    continue
        session_str = client.session.save()
        with open(SESSION_FILE, "w") as f:
            f.write(session_str)
        try:
            os.chmod(SESSION_FILE, 0o600)
        except:
            pass
        print(f"✅ Session saqlandi: {SESSION_FILE}")


def is_admin(event):
    return event.sender_id == ADMIN_ID


def load_module(module_name):
    if module_name in loaded_modules:
        unload_module(module_name)
    try:
        full_module_name = f"modules.{module_name}"
        if full_module_name in sys.modules:
            del sys.modules[full_module_name]
        importlib.invalidate_caches()
        module = importlib.import_module(full_module_name)
        importlib.reload(module)
        handlers = []
        if hasattr(module, 'register') and callable(module.register):
            result = module.register(client)
            if isinstance(result, list):
                for callback, builder in result:
                    client.add_event_handler(callback, builder)
                    handlers.append((callback, builder))
        loaded_modules[module_name] = {
            "module": module,
            "handlers": handlers
        }
        return f"✅ <code>{module_name}</code> <b>yuklandi.</b>"
    except Exception:
        return f"⚠️ <b>Xatolik:</b>\n<pre>{traceback.format_exc(limit=2)}</pre>"


def unload_module(module_name):
    if module_name in loaded_modules:
        module_info = loaded_modules.pop(module_name)
        for callback, builder in module_info.get("handlers", []):
            try:
                client.remove_event_handler(callback, builder)
            except:
                pass
        full_module_name = f"modules.{module_name}"
        if full_module_name in sys.modules:
            del sys.modules[full_module_name]
        importlib.invalidate_caches()
    py_path = os.path.join(MODULES_PATH, f"{module_name}.py")
    if os.path.exists(py_path):
        os.remove(py_path)
        return f"🗑 <code>{module_name}</code> <b>moduli o‘chirildi.</b>"
    return f"⚠️ <code>{module_name}</code> <b>fayli topilmadi.</b>"


def extract_imports_from_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names:
                    imports.add(n.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split('.')[0])
        return list(imports)
    except Exception as e:
        return [f"<Xatolik: {e}>"]


async def register_handlers():
    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.load$'))
    async def load_handler(event):
        if not is_admin(event): return
        reply = await event.get_reply_message()
        if not reply or not reply.media or not reply.file.name.endswith(".py"):
            return await event.edit("⚠️ <b>Fayl topilmadi.</b>", parse_mode='html')
        name = reply.file.name.replace(".py", "")
        if name in loaded_modules:
            return await event.edit(f"⚠️ <code>{name}</code> <b>moduli allaqachon yuklangan.</b>", parse_mode='html')
        path = os.path.join(MODULES_PATH, f"{name}.py")
        await reply.download_media(path)
        msg = load_module(name)
        await event.edit(f"{msg}", parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.unload$'))
    async def unload_handler(event):
        if not is_admin(event): return
        reply = await event.get_reply_message()
        if not reply or not reply.media or not reply.file.name.endswith(".py"):
            return await event.edit("⚠️ <b>Fayl topilmadi.</b>", parse_mode='html')
        name = reply.file.name.replace(".py", "")
        msg = unload_module(name)
        await event.edit(f"{msg}", parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.info(?: (\w+))?$'))
    async def info_handler(event):
        if not is_admin(event): return
        module_name = event.pattern_match.group(1)
        if not module_name:
            return await event.edit("⚠️ <b>Iltimos, modul nomini kiriting.</b>", parse_mode='html')
        mod_info = loaded_modules.get(module_name)
        if not mod_info:
            return await event.edit(f"⚠️ <b>Modul</b> <code>{module_name}</code> <b>topilmadi.</b>", parse_mode='html')
        mod = mod_info["module"]
        doc = getattr(mod, '__doc__', 'Mavjud emas')
        version = getattr(mod, '__version__', 'Noma\'lum')
        author = getattr(mod, '__author__', 'Noma\'lum')
        commands = getattr(mod, '__commands__', 'Ko‘rsatilmagan')
        text = (
            f"🧩 <b>Modul:</b> <code>{module_name}</code>\n\n"
            f"📘 <b>Tavsif:</b>\n{doc}\n\n"
            f"📌 <b>Versiya:</b> <code>{version}</code>\n"
            f"👤 <b>Muallif:</b> {author}\n"
            f"💬 <b>Buyruqlar:</b>\n\n{commands}"
        )
        await event.edit(text, parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.install (.+)$'))
    async def install_pkg(event):
        if not is_admin(event): return
        pkg = event.pattern_match.group(1)
        await event.edit(f"📦 <code>{pkg}</code> <b>o‘rnatilmoqda...</b>", parse_mode='html')
        result = subprocess.run(["pip", "install", pkg], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0:
            await event.edit(f"✅ <code>{pkg}</code> <b>o‘rnatildi.</b>", parse_mode='html')
        else:
            await event.edit(f"⚠️ <b>Xatolik:</b>\n<pre>{result.stderr}</pre>", parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.list$'))
    async def listmodules_handler(event):
        if not is_admin(event): return
        if not loaded_modules:
            await event.edit("📂 <b>Hech qanday modul yuklanmagan.</b>", parse_mode='html')
        else:
            modlist = '\n'.join(f"• <code>{m}</code>" for m in loaded_modules)
            await event.edit(f"📚 <b>Yuklangan modullar:</b>\n\n{modlist}", parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.checkdeps$'))
    async def checkdeps_handler(event):
        if not is_admin(event): return
        reply = await event.get_reply_message()
        if not reply or not reply.media or not reply.file.name.endswith(".py"):
            return await event.edit("⚠️ <b>Fayl topilmadi.</b>", parse_mode='html')
        name = reply.file.name.replace(".py", "")
        path = os.path.join(MODULES_PATH, f"{name}.py")
        await reply.download_media(path)
        deps = extract_imports_from_file(path)
        await event.edit(
            f"📦 <code>{name}</code> <b>moduli quyidagilarni import qiladi:</b>\n\n" + '\n'.join(
                f"• <code>{d}</code>" for d in deps),
            parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.sysinfo$'))
    async def sysinfo_handler(event):
        if not is_admin(event):
            return
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1)
        plat = platform.uname()

        process = psutil.Process(os.getpid())
        mem_info = process.memory_info().rss
        mem_in_mb = round(mem_info / (1024 * 1024), 2)

        text = (
            f"🖥 <b>Tizim:</b> <code>{plat.system} {plat.release}</code>\n"
            f"🧠 <b>RAM (jami):</b> <code>{round(mem.total / 1e9, 2)} GB</code>\n"
            f"📭 <b>Bo‘sh RAM:</b> <code>{round(mem.available / 1e9, 2)} GB</code>\n"
            f"⚙️ <b>CPU yuklanish:</b> <code>{cpu}%</code>\n\n"
            f"🤖 <b>UserBot xotira ishlatishi:</b> <code>{mem_in_mb} MB</code>"
        )
        await event.edit(text, parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.ping$'))
    async def ping_handler(event):
        if event.sender_id != ADMIN_ID:
            return
        start = time.perf_counter()
        await event.delete()
        sent = await client.send_message(event.chat_id, "Ping tekshirilmoqda...")
        end = time.perf_counter()
        ping_time = (end - start) * 1000
        await sent.edit(f"⏱ <b>Ping:</b> <code>{int(ping_time)} ms</code>", parse_mode='html')

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.restart$'))
    async def restart_handler(event):
        if not is_admin(event): return
        await event.edit("🔄 <b>UserBot qayta ishga tushirilmoqda...</b>", parse_mode='html')
        await asyncio.sleep(1)
        await event.edit("🗑️ <b>Yuklangan barcha modullar olib tashlanmoqda...</b>", parse_mode='html')
        await asyncio.sleep(1.5)

        for path in (MODULES_PATH, DATA_PATH, MEDIA_PATH):
            if os.path.exists(path):
                shutil.rmtree(path)

        try:
            await event.delete()
        except:
            pass
        os.execv(sys.executable, [sys.executable] + sys.argv)

    @client.on(events.NewMessage(outgoing=True, pattern=r'^\.help$'))
    async def help_handler(event):
        if not is_admin(event): return
        text = (
            "<b>📘 UserBot Yordam!</b>\n\n"
            "⚙️ <b>Asosiy buyruqlar:</b>\n"
            "• <code>.ping</code> – <b>Botning javob berish tezligini o‘lchash</b>\n"
            "• <code>.restart</code> – <b>UserBot’ni qayta ishga tushurish</b>\n"
            "• <code>.sysinfo</code> – <b>Tizim va xotira ma’lumotlarini ko‘rish</b>\n\n"
            "📦 <b>Modul boshqaruvi:</b>\n"
            "• <code>.load</code> – <b>Modulni yuklash (reply orqali)</b>\n"
            "• <code>.unload</code> – <b>Modulni o‘chirish (reply orqali)</b>\n"
            "• <code>.info [modul nomi]</code> – <b>Modul haqida batafsil ma’lumot olish</b>\n"
            "• <code>.list</code> – <b>Yuklangan modullar ro‘yxatini ko‘rish</b>\n\n"
            "📚 <b>Kutubxonalar:</b>\n"
            "• <code>.install [kutubxona nomi]</code> – <b>Kutubxonani o‘rnatish</b>\n"
            "• <code>.checkdeps</code> – <b>Modulning import qilgan kutubxonalarini ko‘rish (reply orqali)</b>"
        )
        await event.edit(text, parse_mode='html')


async def main():
    await create_or_load_session()
    await register_handlers()
    await client.start()
    await client.send_message('me', '🤖 <b>Userbot ishga tushdi!</b>\n\n@XModules', parse_mode='html')
    print("🤖 Userbot ishga tushdi!")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
