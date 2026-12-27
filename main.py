import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram.types import BotCommand, BotCommandScopeChat

from handlers.admin import admin_router
from handlers.backend import user_router
from settings.config import BOT_TOKEN, ADMIN_IDS


async def setup_bot(bot: Bot) -> None:
    await bot.set_my_description(
        "🛋 Добро пожаловать в наш мебельный каталог!\n\n"
        "Здесь вы сможете подобрать мебель для вашего дома, "
        "посмотреть фотографии, характеристики и узнать, "
        "как оформить заказ.\n\n"
        "Нажмите «Запустить», чтобы открыть каталог."
    )

    commands = [
        BotCommand(command="start", description="Главное меню"),
    ]
    await bot.set_my_commands(commands)

    admin_commands = commands + [
        BotCommand(
            command="admin_panel",
            description="Панель администратора"
        ),
    ]

    for admin_id in ADMIN_IDS:
        try:
            await bot.set_my_commands(
                admin_commands,
                scope=BotCommandScopeChat(chat_id=admin_id)
            )
        except TelegramBadRequest:
            logging.warning(
                "Не удалось настроить команды для %s", admin_id
            )


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Заполните BOT_TOKEN в файле .env")

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(events_isolation=SimpleEventIsolation())
    dp.include_routers(admin_router, user_router)

    logging.info("Запускаю бота")
    try:
        await setup_bot(bot)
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