import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Handlerlarni import qilish
from handlers import common
from handlers import admin_volunteers
from handlers import admin_events
from handlers import admin_attendance
from handlers import admin_statistics

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Konfiguratsiyadan import qilish
from config import BOT_TOKEN


async def main():
    """Asosiy funksiya - botni ishga tushirish"""

    # Bot va Dispatcher yaratish
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Routerlarni ro'yxatdan o'tkazish
    dp.include_router(common.router)
    dp.include_router(admin_volunteers.router)
    dp.include_router(admin_events.router)
    dp.include_router(admin_attendance.router)
    dp.include_router(admin_statistics.router)

    logger.info("Bot ishga tushdi...")

    # Eski yangilanishlarni o'chirish
    await bot.delete_webhook(drop_pending_updates=True)

    # Botni ishga tushirish
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi")