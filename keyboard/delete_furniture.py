from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from keyboard.callbacks import AdminCB
from utils.formatting import shorten, split_kitchen_prefix

PAGE_SIZE = 5


def delete_categories_kb(categories_with_counts) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{category.name} ({count})",
                callback_data=AdminCB(
                    action="delete_category",
                    category_id=category.id,
                ).pack(),
            )
        ]
        for category, count in categories_with_counts
    ]
    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data=AdminCB(action="menu").pack(),
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def delete_items_kb(
    items, category_id: int, page: int, total_pages: int
) -> InlineKeyboardMarkup:
    buttons = []
    for item in items:
        _, description = split_kitchen_prefix(item.description)
        label = shorten(description) or f"Мебель №{item.id}"
        buttons.append([
            InlineKeyboardButton(
                text=f"№{item.id} · {label}",
                callback_data=AdminCB(
                    action="delete_item",
                    category_id=category_id,
                    furniture_id=item.id,
                    page=page,
                ).pack(),
            )
        ])

    if total_pages > 1:
        nav_row = []
        if page > 0:
            nav_row.append(
                InlineKeyboardButton(
                    text="◀️",
                    callback_data=AdminCB(
                        action="delete_page",
                        category_id=category_id,
                        page=page - 1,
                    ).pack(),
                )
            )
        nav_row.append(
            InlineKeyboardButton(
                text=f"{page + 1}/{total_pages}",
                callback_data="noop",
            )
        )
        if page + 1 < total_pages:
            nav_row.append(
                InlineKeyboardButton(
                    text="▶️",
                    callback_data=AdminCB(
                        action="delete_page",
                        category_id=category_id,
                        page=page + 1,
                    ).pack(),
                )
            )
        buttons.append(nav_row)

    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data=AdminCB(action="delete_furniture").pack(),
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_delete_kb(
    category_id: int, furniture_id: int
) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Удалить",
                    callback_data=AdminCB(
                        action="delete_confirm",
                        category_id=category_id,
                        furniture_id=furniture_id,
                    ).pack(),
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Отменить",
                    callback_data=AdminCB(
                        action="delete_cancel",
                        category_id=category_id,
                        furniture_id=furniture_id,
                    ).pack(),
                )
            ],
        ]
    )
