from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
        await message.answer(
        "👋 <b>Добро пожаловать в мебельный каталог!</b>\n\n"
        "🛋️ Здесь вы найдёте мебель для своего дома."
    )