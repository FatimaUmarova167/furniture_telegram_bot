import asyncio
import logging

from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from handlers.admin import admin_router
from handlers.backend import user_router
from settings.config import BOT_TOKEN


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Заполните BOT_TOKEN в файле .env")

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(events_isolation=SimpleEventIsolation())
    dp.include_routers(admin_router, user_router)

    logging.info("Запускаю бота")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Бот остановлен")
    except Exception:
        logging.exception("Ошибка при запуске бота")
        raise
