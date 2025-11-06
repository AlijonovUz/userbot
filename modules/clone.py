__version__ = '1.9'
__author__ = "@AlijonovUz"
__commands__ = (
    "<code>.clone @username</code> - Foydalanuvchining profilini (ism, bio, rasm) klonlaydi.\n"
    "<code>.clone</code> (reply bilan) - Reply qilingan foydalanuvchini klonlaydi.\n"
    "<code>.revert</code> - Profilni asl holatga qaytaradi."
)
__doc__ = "Bu buyruq orqali siz boshqa foydalanuvchining profilini to‘liq klonlashingiz mumkin: ism, bio, profil rasmi."

import os
import shutil
from telethon import events, functions, types

ADMIN_ID = 7497422976

DATA_DIR = "media"
CLONE_PHOTO_PATH = os.path.join(DATA_DIR, "temp_clone.jpg")

original_profile = {
    "first_name": None,
    "last_name": None,
    "about": None,
    "photo_id": None
}


def register(client):
    handlers = []

    async def clone_handler(event):
        if event.sender_id != ADMIN_ID:
            return
        await event.delete()
        input_data = event.pattern_match.group(1)

        try:

            if event.is_reply:
                reply_msg = await event.get_reply_message()
                user = reply_msg.sender
                if not user:
                    raise ValueError("Reply qilingan foydalanuvchi aniqlanmadi.")
            elif input_data:
                user = await client.get_entity(input_data)
            else:
                raise ValueError("Username yozing yoki reply qiling. Masalan: .clone @username")

            me = await client.get_me()

            if not original_profile["first_name"]:
                full_me = await client(functions.users.GetFullUserRequest(me.id))
                original_profile["first_name"] = me.first_name or ""
                original_profile["last_name"] = me.last_name or ""
                original_profile["about"] = full_me.full_user.about or ""

            full_user = await client(functions.users.GetFullUserRequest(user.id))
            first_name = user.first_name or ""
            last_name = user.last_name or ""
            about = full_user.full_user.about or ""

            await client(functions.account.UpdateProfileRequest(
                first_name=first_name,
                last_name=last_name,
                about=about
            ))

            if user.photo:
                photo = await client.download_profile_photo(user, file=CLONE_PHOTO_PATH)
                if photo:
                    uploaded = await client.upload_file(CLONE_PHOTO_PATH)
                    result = await client(functions.photos.UploadProfilePhotoRequest(file=uploaded))
                    if result and isinstance(result.photo, types.Photo):
                        original_profile["photo_id"] = result.photo.id

        except Exception as e:
            await client.send_message("me",
                                      f"❌ <code>.clone</code> <b>buyrug'ida xatolik:</b>\n\n<code>{str(e)}</code>",
                                      parse_mode='html')

    async def revert_handler(event):
        if event.sender_id != ADMIN_ID:
            return
        await event.delete()

        try:
            if not original_profile["first_name"]:
                raise ValueError("Asl profil ma’lumoti saqlanmagan.")

            await client(functions.account.UpdateProfileRequest(
                first_name=original_profile["first_name"],
                last_name=original_profile["last_name"],
                about=original_profile["about"]
            ))

            if original_profile.get("photo_id"):
                photos = await client.get_profile_photos("me", limit=10)
                for photo in photos:
                    if photo.id == original_profile["photo_id"]:
                        await client(functions.photos.DeletePhotosRequest(id=[photo]))
                        break

            if os.path.exists(CLONE_PHOTO_PATH):
                os.remove(CLONE_PHOTO_PATH)

            if os.path.exists(DATA_DIR) and not os.listdir(DATA_DIR):
                shutil.rmtree(DATA_DIR)

        except Exception as e:
            await client.send_message(
                "me",
                f"❌ <code>.revert</code> <b>buyrug'ida xatolik:</b>\n\n<code>{str(e)}</code>",
                parse_mode='html')

    handlers.append((clone_handler, events.NewMessage(outgoing=True, pattern=r'^\.clone(?:\s+(@[\w\d_]+))?$')))
    handlers.append((revert_handler, events.NewMessage(outgoing=True, pattern=r'^\.revert$')))

    return handlers