from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboard.button_template import admin_kb
from keyboard.callbacks import AdminCB, MenuCB
from settings.config import ADMIN_IDS
from .new_category_handler import register_categories

router = Router(name="admin_panel")


async def guard(handler, event, data):
    if isinstance(event, CallbackQuery) and not isinstance(event.message, Message):
        return await event.answer("Сообщение недоступно.", show_alert=True)
    if event.from_user and event.from_user.id in ADMIN_IDS:
        return await handler(event, data)
    if isinstance(event, CallbackQuery):
        return await event.answer("Доступ запрещен.", show_alert=True)
    return await event.answer("Доступ запрещен.")


router.message.middleware(guard)
router.callback_query.middleware(guard)


async def panel(message, state, text="Панель администратора"):
    had_state = await state.get_state() is not None
    await state.clear()
    if had_state:
        result = text if text != "Панель администратора" else "Действие отменено."
        await message.answer(result, reply_markup=ReplyKeyboardRemove())
        text = "Панель администратора"
    await message.answer(text, reply_markup=admin_kb)


@router.message(Command("admin_panel"))
@router.message(F.text == "Настройки бота")
async def open_panel(message, state):
    await panel(message, state)


@router.callback_query(MenuCB.filter(F.action == "settings"))
@router.callback_query(AdminCB.filter(F.action == "menu"))
async def settings(callback, state):
    await callback.answer()
    await panel(callback.message, state)


@router.callback_query(AdminCB.filter(), ~F.from_user.id.in_(ADMIN_IDS))
async def deny_admin_action(callback):
    await callback.answer("Доступ запрещен.", show_alert=True)


async def cancel(message, state):
    await state.clear()
    await message.answer("Добавление отменено.", reply_markup=ReplyKeyboardRemove())
    await panel(message, state)


register_categories(router, panel, cancel)