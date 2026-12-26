from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboard.callbacks import AdminCB, CategoryCB, CountryCB, KitchenTypeCB


def get_categories_kb(categories) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=category.name,
            callback_data=CategoryCB(category_id=category.id),
        )
    builder.adjust(2)
    return builder.as_markup()


def get_kitchen_type_kb(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Прямая",
        callback_data=KitchenTypeCB(category_id=category_id, kitchen_type="Прямая"),
    )
    builder.button(
        text="Угловая",
        callback_data=KitchenTypeCB(category_id=category_id, kitchen_type="Угловая"),
    )
    builder.adjust(2)
    return builder.as_markup()


def get_country_kb(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Россия (RU)",
        callback_data=CountryCB(category_id=category_id, country="RU"),
    )
    builder.button(
        text="Турция (TR)",
        callback_data=CountryCB(category_id=category_id, country="TR"),
    )
    builder.adjust(2)
    return builder.as_markup()


def get_cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Отменить")]],
        resize_keyboard=True,
    )


def get_photos_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Завершить добавление")],
            [KeyboardButton(text="Отменить")],
        ],
        resize_keyboard=True,
    )


def get_admin_return_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⬅️ В админ-панель",
        callback_data=AdminCB(action="menu", category_id=0, furniture_id=0),
    )
    return builder.as_markup()
