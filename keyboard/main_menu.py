from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboard.callbacks import (
    CategoryCB,
    CountryCB,
    KitchenTypeCB,
    MenuCB,
)
from utils.formatting import COUNTRY_TITLES, KITCHEN_EMOJI, KITCHEN_TYPES


CATEGORY_EMOJI = {
    "Спальная мебель": "🛏",
    "Кухонная мебель": "🍳",
    "Мягкая мебель": "🛋",
    "Столы и стулья": "📚",
    "Тумбы и комоды": "📺",
    "Кровати": "🛏",
    "Матрасы": "🛏",
    "Шкафы": "🚪",
}


def main_menu(categories) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for category in categories:
        builder.button(
            text=f"{CATEGORY_EMOJI.get(category.name, '🪑')} {category.name}",
            callback_data=CategoryCB(category_id=category.id),
        )

    builder.button(
        text="ℹ️ О компании / Контакты",
        callback_data=MenuCB(action="about"),
    )
    builder.button(
        text="🤝 Сотрудничество",
        callback_data=MenuCB(action="cooperation"),
    )
    builder.button(
        text="⚙️ Настройки бота",
        callback_data=MenuCB(action="settings"),
    )
    builder.adjust(1)
    return builder.as_markup()


def country_menu(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code, title in COUNTRY_TITLES.items():
        builder.button(
            text=title,
            callback_data=CountryCB(category_id=category_id, country=code),
        )
    builder.button(text="⬅️ Назад", callback_data=MenuCB(action="main"))
    builder.adjust(1)
    return builder.as_markup()


def kitchen_menu(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for kitchen_type in KITCHEN_TYPES:
        builder.button(
            text=f"{KITCHEN_EMOJI[kitchen_type]} {kitchen_type}",
            callback_data=KitchenTypeCB(
                category_id=category_id,
                kitchen_type=kitchen_type,
            ),
        )
    builder.button(text="⬅️ Назад", callback_data=MenuCB(action="main"))
    builder.adjust(1)
    return builder.as_markup()
