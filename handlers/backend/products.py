from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

from database.crud import CrudFurniture
from keyboard.callbacks import PageCB
from keyboard.products import PAGE_SIZE, build_products_keyboard

router = Router(name="products")
crud = CrudFurniture()


async def show_products(message, category_id,
                        country=None, kitchen_type=None, page=0):
    """Показывает список товаров с пагинацией по PAGE_SIZE."""
    items = await crud.get_furniture_list(
        category_id, country=country, kitchen_type=kitchen_type)

    category = await crud.get_category(category_id)
    title = category.name if category else "Товары"

    if not items:
        try:
            await message.edit_text(
                f"{title}\n\nВ этой категории пока нет товаров.")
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
        f"Показано {start + 1}–{start + len(page_items)} из {total}",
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
    )

    try:
        await message.edit_text("\n".join(lines), reply_markup=keyboard)
    except TelegramBadRequest:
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
