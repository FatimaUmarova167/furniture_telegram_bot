from aiogram import Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from database.crud import CrudFurniture
from keyboard.callbacks import CategoryCB, MenuCB, PageCB
from keyboard.products import PAGE_SIZE, build_products_keyboard

router = Router(name="products")
crud = CrudFurniture()


async def show_products(message, category_id,
                        country=None, kitchen_type=None, page=0):
    """Показывает список товаров с пагинацией по PAGE_SIZE."""
    items = await crud.get_furniture_list(
        category_id, country=country, kitchen_type=kitchen_type)

    category = await crud.get_category(category_id)
    title = html.bold(html.quote(category.name)) if category else "Товары"

    # Без подкатегорий «Назад» ведёт в главное меню
    if category is None or category.type == "none":
        back_data = MenuCB(action="main").pack()
    else:
        back_data = CategoryCB(category_id=category_id).pack()

    if not items:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="⬅️ Назад", callback_data=back_data)]])
        try:
            await message.edit_text(
                f"{title}\n\n📭 В этой категории пока нет товаров.",
                reply_markup=keyboard)
        except TelegramBadRequest:
            pass
        return

    total = len(items)
    last_page = (total - 1) // PAGE_SIZE
    page = max(0, min(page, last_page))

    start = page * PAGE_SIZE
    page_items = items[start:start + PAGE_SIZE]

    lines = [
        title,
        f"📦 Показано {len(page_items)} из {total} товаров в категории",
        "",
    ]
    for number, item in enumerate(page_items, start + 1):
        desc = item.description
        if desc.startswith("[") and "] " in desc:
            desc = desc.split("] ", 1)[1]
        lines.append(f"{number}. {desc}")

    keyboard = build_products_keyboard(
        page_items, start, category_id, page, total,
        country=country or "", kitchen_type=kitchen_type or "",
        back_data=back_data,
    )

    try:
        await message.edit_text("\n".join(lines), reply_markup=keyboard)
    except TelegramBadRequest as error:
        # Повторное нажатие на номер страницы не должно слать список заново
        if "message is not modified" not in str(error):
            await message.answer("\n".join(lines), reply_markup=keyboard)


@router.callback_query(PageCB.filter())
async def turn_page(callback: CallbackQuery, callback_data: PageCB):
    await callback.answer()
    await show_products(
        callback.message,
        callback_data.category_id,
        country=callback_data.country or None,
        kitchen_type=callback_data.kitchen_type or None,
        page=callback_data.page,
    )