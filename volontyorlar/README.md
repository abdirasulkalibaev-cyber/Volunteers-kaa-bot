# 🤖 Telegram Volontyorlar Boshqaruv Tizimi

Volontyorlarni va tadbirlarni boshqarish uchun Python (aiogram 3.x) asosida yozilgan Telegram bot.

## 📋 Xususiyatlar

- ✅ Volontyorlarni qo'shish va o'chirish
- 📅 Tadbirlar yaratish va boshqarish
- ❓ Volontyorlarga "Kimlar boradi?" so'rovi yuborish
- ✅ Tadbirlarda ishtirokni belgilash (keldi/kelmadi)
- 📊 Har bir volontyor uchun to'liq statistika
- 🗄️ SQLite baza asosida ishlaydi

## 🛠️ O'rnatish

### 1. Repositoriyani klonlash

```bash
git clone <repository_url>
cd volunteer-bot
```

### 2. Virtual muhit yaratish

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. Konfiguratsiya

`.env.example` faylini `.env` ga nusxalang va o'z ma'lumotlaringizni kiriting:

```bash
cp .env.example .env
```

`.env` faylini tahrirlang:

```env
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz  # @BotFather dan olingan
ADMIN_ID=123456789  # O'zingizning Telegram ID
DB_PATH=volunteers.db
```

**Telegram ID ni qanday bilish:**
1. Telegram'da @userinfobot ga o'ting
2. `/start` yuboring
3. Bot sizga ID ni yuboradi

### 5. Papkalar strukturasi

Quyidagi strukturani yarating:

```
volunteer-bot/
├── bot.py
├── config.py
├── database.py
├── keyboards.py
├── states.py
├── utils.py
├── handlers/
│   ├── __init__.py
│   ├── common.py
│   ├── admin_volunteers.py
│   ├── admin_events.py
│   ├── admin_attendance.py
│   └── admin_statistics.py
├── .env
├── .env.example
├── requirements.txt
└── README.md
```

**`handlers/__init__.py` fayli:**

```python
# Bo'sh fayl yoki quyidagicha:
from . import common
from . import admin_volunteers
from . import admin_events
from . import admin_attendance
from . import admin_statistics

__all__ = [
    'common',
    'admin_volunteers',
    'admin_events',
    'admin_attendance',
    'admin_statistics'
]
```

### 6. MUHIM: Admin ID ni o'zgartirish

`handlers/common.py` faylida `ADMIN_ID` ni o'zgartiring yoki `.env` dan import qiling:

**Variant 1:** `common.py` da to'g'ridan-to'g'ri:
```python
ADMIN_ID = 123456789  # O'z ID ingizni qo'ying
```

**Variant 2 (tavsiya etiladi):** `config.py` dan import qiling:
```python
from config import ADMIN_ID
```

## 🚀 Ishga tushirish

```bash
python bot.py
```

Bot ishga tushgach, terminalda quyidagi xabar ko'rinadi:
```
INFO - Bot ishga tushdi...
```

## 📱 Foydalanish

### Admin komandalar

Botga `/admin` yoki `/start` yozib kirish:

1. **➕ Volontyor qo'shish** - Yangi volontyorni tizimga qo'shish
2. **🗑 Volontyor o'chirish** - Volontyorni o'chirish
3. **📅 Tadbir yaratish** - Yangi tadbir yaratish
4. **❓ Kimlar boradi?** - Volontyorlarga so'rov yuborish
5. **📋 Tadbirlar ro'yxati** - Barcha tadbirlarni ko'rish
6. **✅ Ishtirok belgilash** - Keldi/Kelmadi belgilash
7. **📊 Statistika** - To'liq statistika

### Volontyorlar uchun

Volontyorlar tizimga qo'shilgandan keyin:
- Admin so'rov yuborganda "Boraman/Bormayman" tugmalarini oladi
- O'z javobini bosish orqali beradi
- Tasdiqlash xabarini oladi

## 📊 Ma'lumotlar bazasi

Bot SQLite baza yaratadi (`volunteers.db`) quyidagi jadvallar bilan:

### `volunteers` - Volontyorlar
- id, ism, familiya, otasining_ismi
- tugilgan_kun, tugilgan_oy, tugilgan_yil
- oqish_joyi, telefon, rasm_file_id, tg_id

### `events` - Tadbirlar
- id, nomi, sana, status (open/closed)

### `attendance` - Qatnashish
- id, event_id, volunteer_id
- reja_holati (boraman/bormayman)
- real_holat (keldi/kelmadi/belgilanmagan)

## 🔧 Muammolarni hal qilish

### Bot javob bermayapti
- `.env` faylida `BOT_TOKEN` to'g'ri ekanligini tekshiring
- Internetga ulanishni tekshiring
- Bot terminalda ishlab turganligini tekshiring

### Admin panelga kira olmayman
- `.env` da `ADMIN_ID` to'g'ri ekanligini tekshiring
- O'z Telegram ID ingizni @userinfobot orqali yana bir marta tekshiring

### Volontyorlarga xabar bormayapti
- Volontyorning `tg_id` to'g'ri kiritilganligini tekshiring
- Volontyor botni oldin `/start` bosganligini tekshiring

### Baza xatolari
- `volunteers.db` faylini o'chirib, qaytadan ishga tushiring
- Baza avtomatik qayta yaratiladi

## 📝 Loyiha strukturasi

```
volunteer-bot/
├── bot.py              # Asosiy fayl
├── config.py           # Konfiguratsiya
├── database.py         # Baza bilan ishlash
├── keyboards.py        # Klaviaturalar
├── states.py          # FSM holatlar
├── utils.py           # Yordamchi funksiyalar
├── handlers/          # Handlerlar papkasi
│   ├── common.py          # Umumiy (start, admin)
│   ├── admin_volunteers.py # Volontyorlar CRUD
│   ├── admin_events.py     # Tadbirlar va so'rovlar
│   ├── admin_attendance.py # Ishtirok belgilash
│   └── admin_statistics.py # Statistika
└── volunteers.db      # SQLite baza (avtomatik)
```

## 🎯 Kelajakda qo'shilishi mumkin

- [ ] Excel export funksiyasi
- [ ] Volontyorlarga eslatma xabarlari
- [ ] Tadbirlar uchun rasm qo'shish
- [ ] Volontyorlar uchun ballar tizimi
- [ ] Web admin panel

## 📞 Aloqa

Savollar bo'lsa, loyiha egasi bilan bog'laning.

## 📄 Litsenziya

MIT License - Erkin foydalanish uchun