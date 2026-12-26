from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboard.callbacks import AdminCB, CategoryCB, CountryCB, KitchenTypeCB
from utils.formatting import COUNTRY_TITLES, KITCHEN_EMOJI, KITCHEN_TYPES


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
    for kitchen_type in KITCHEN_TYPES:
        builder.button(
            text=f"{KITCHEN_EMOJI[kitchen_type]} {kitchen_type}",
            callback_data=KitchenTypeCB(
                category_id=category_id, kitchen_type=kitchen_type
            ),
        )
    builder.adjust(2)
    return builder.as_markup()


def get_country_kb(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code, title in COUNTRY_TITLES.items():
        builder.button(
            text=title,
            callback_data=CountryCB(category_id=category_id, country=code),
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
        callback_data=AdminCB(action="menu"),
    )
    return builder.as_markup()
