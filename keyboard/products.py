from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from keyboard.callbacks import PageCB

PAGE_SIZE = 3


def build_products_keyboard(category_id, page, total,
                            country="", kitchen_type="", back_data=""):
    buttons = []

    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(
            text="◀️",
            callback_data=PageCB(
                category_id=category_id, page=page - 1,
                country=country, kitchen_type=kitchen_type,
            ).pack(),
        ))
    nav_row.append(InlineKeyboardButton(
        text=f"{page + 1}/{(total - 1) // PAGE_SIZE + 1}",
        callback_data="noop",
    ))
    if (page + 1) * PAGE_SIZE < total:
        nav_row.append(InlineKeyboardButton(
            text="▶️",
            callback_data=PageCB(
                category_id=category_id, page=page + 1,
                country=country, kitchen_type=kitchen_type,
            ).pack(),
        ))
    buttons.append(nav_row)

    buttons.append([InlineKeyboardButton(
        text="⬅️ Назад",
        callback_data=back_data,
    )])

    return InlineKeyboardMarkup(inline_keyboard=buttons)
