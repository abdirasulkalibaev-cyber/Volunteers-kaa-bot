import os
from dotenv import load_dotenv

# .env faylidan o'qish
load_dotenv()

# Bot sozlamalari
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))  # O'z Telegram ID ingizni qo'ying

# Baza sozlamalari
DB_PATH = os.getenv("DB_PATH", "volunteers.db")