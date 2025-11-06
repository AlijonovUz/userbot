# XModules UserBot

XModules UserBot — bu [Telethon](https://github.com/LonamiWebs/Telethon) kutubxonasi asosida yozilgan Telegram userbot bo‘lib, buyruqlar orqali modullarni yuklash, tizim ma’lumotlarini ko‘rish va kutubxonalarni o‘rnatish imkonini beradi.

---

## O‘rnatish

1. Repozitoriyani klonlang:
```bash
git clone https://github.com/AlijonovUz/userbot.git
cd userbot
```

2. Kutubxonalarni o‘rnating:
```bash
pip install -r requirements.txt
```

3. `main.py` faylida quyidagi qiymatlarni kiriting:
```python
API_ID = 123456
API_HASH = "your_api_hash"
ADMIN_ID = 123456789  # o‘zingizning Telegram ID’ingiz
```

4. Ishga tushuring:
```bash
python main.py
```

---

## Buyruqlar ro‘yxati

| Buyruq | Tavsif |
|--------|--------|
| `.ping` | Botning javob berish vaqtini o‘lchaydi |
| `.sysinfo` | Tizim ma’lumotlarini ko‘rsatadi |
| `.restart` | Botni qayta ishga tushuradi |
| `.load` *(reply bilan)* | Modulni yuklaydi |
| `.unload` *(reply bilan)* | Modulni o‘chiradi |
| `.info modul_nomi` | Modul haqida ma’lumot beradi |
| `.list` | Yuklangan modullar ro‘yxatini ko‘rsatadi |
| `.install kutubxona` | Kutubxonani o‘rnatadi |

---

## Papka tuzilmasi

```
main.py
modules/      # Modullar joylashadigan papka
data/         # Ma’lumotlar uchun
media/        # Media fayllar uchun
.secure_data/ # Telegram sessiya fayli
```

---

## Xavfsizlik

- Faqat ishonchli `.py` modullarni yuklang.  
- `session.txt` faylni hech kimga bermang.  
- `.install` buyrug‘ini ehtiyotkorlik bilan ishlating.