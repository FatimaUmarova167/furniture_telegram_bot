from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboard.callbacks import (
    MenuCB, CategoryCB, CountryCB, KitchenTypeCB,
)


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
    builder.button(
        text="🇷🇺 Россия",
        callback_data=CountryCB(category_id=category_id, country="RU"),
    )
    builder.button(
        text="🇹🇷 Турция",
        callback_data=CountryCB(category_id=category_id, country="TR"),
    )
    builder.button(text="⬅️ Назад", callback_data=MenuCB(action="main"))
    builder.adjust(1)
    return builder.as_markup()


def kitchen_menu(category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for emoji, kitchen_type in (("📏", "Прямая"), ("📐", "Угловая")):
        builder.button(
            text=f"{emoji} {kitchen_type}",
            callback_data=KitchenTypeCB(
                category_id=category_id,
                kitchen_type=kitchen_type,
            ),
        )
    builder.button(text="⬅️ Назад", callback_data=MenuCB(action="main"))
    builder.adjust(1)
    return builder.as_markup()


def back_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Назад", callback_data=MenuCB(action="main"))
    return builder.as_markup()