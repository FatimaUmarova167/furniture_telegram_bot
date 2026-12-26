from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboard.button_template import admin_kb
from keyboard.callbacks import AdminCB, MenuCB
from settings.config import settings

from .new_category_handler import register_categories

router = Router(name="admin_panel")

ADMIN_PANEL_TEXT = "Панель администратора"


async def guard(handler, event, data):
    if event.from_user and event.from_user.id in settings.admin_ids:
        return await handler(event, data)
    if isinstance(event, CallbackQuery):
        return await event.answer("Доступ запрещен.", show_alert=True)
    return await event.answer("Доступ запрещен.")


async def panel(
    message: Message, state, text: str = ADMIN_PANEL_TEXT
) -> None:
    had_state = await state.get_state() is not None
    await state.clear()
    if had_state:
        await message.answer(
            text if text != ADMIN_PANEL_TEXT else "Действие отменено.",
            reply_markup=ReplyKeyboardRemove(),
        )
        text = ADMIN_PANEL_TEXT
    await message.answer(text, reply_markup=admin_kb)


@router.message(Command("admin_panel"))
@router.message(F.text == "Настройки бота")
async def open_panel(message: Message, state):
    await panel(message, state)


@router.callback_query(MenuCB.filter(F.action == "settings"))
@router.callback_query(AdminCB.filter(F.action == "menu"))
async def settings_callback(callback: CallbackQuery, state):
    await callback.answer()
    if isinstance(callback.message, Message):
        await panel(callback.message, state)


async def cancel(message: Message, state, text: str = "Добавление отменено."):
    await state.clear()
    await message.answer(text, reply_markup=ReplyKeyboardRemove())
    await panel(message, state)


register_categories(router, panel, cancel)
