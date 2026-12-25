from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from keyboard.callbacks import CategoryCB, FurnitureCB, PageCB

PAGE_SIZE = 5


def build_products_keyboard(items, offset, category_id, page, total,
                            country="", kitchen_type=""):
    buttons = []
    for item in items:
        label = item.description
        if len(label) > 60:
            label = label[:57] + "…"
        buttons.append([InlineKeyboardButton(
            text=label,
            callback_data=FurnitureCB(
                furniture_id=item.id,
                category_id=category_id,
                page=page,
                country=country,
                kitchen_type=kitchen_type,
            ).pack(),
        )])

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
        callback_data=PageCB(
            category_id=category_id, page=page,
            country=country, kitchen_type=kitchen_type,
        ).pack(),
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
        callback_data=CategoryCB(category_id=category_id).pack(),
    )])

    return InlineKeyboardMarkup(inline_keyboard=buttons)
