import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from handlers.admin import admin_router
from handlers.backend import user_router
from settings.config import settings
from settings.logging import setup_logging


async def main() -> None:
    if not settings.bot_token:
        raise RuntimeError("Заполните BOT_TOKEN в файле .env")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_routers(admin_router, user_router)

    logging.getLogger(__name__).info("Запускаю бота")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    setup_logging()
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.getLogger(__name__).info("Бот остановлен")
    except Exception:
        logging.getLogger(__name__).exception("Ошибка при запуске бота")
        raise
