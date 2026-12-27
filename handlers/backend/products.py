from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery, Message,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from database.crud import CrudFurniture
from handlers.backend.card import send_card
from keyboard.callbacks import CategoryCB, MenuCB, PageCB
from keyboard.products import PAGE_SIZE, build_products_keyboard

router = Router(name="products")
crud = CrudFurniture()


async def show_products(message, category_id,
                        country=None, kitchen_type=None, page=0):
    """Показывает карточки товаров с пагинацией по PAGE_SIZE."""
    category = await crud.get_category(category_id)
    if not valid_selection(category, country, kitchen_type):
        await message.answer("Неверная категория или фильтр. Откройте /start.")
        return

    items = await crud.get_furniture_list(
        category_id, country=country, kitchen_type=kitchen_type)
    title = html.bold(html.quote(category.name))

    # Без подкатегорий «Назад» ведёт в главное меню
    if category.type == "none":
        back_data = MenuCB(action="main").pack()
    else:
        back_data = CategoryCB(category_id=category_id).pack()

    if not items:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="⬅️ Назад", callback_data=back_data)]])
        text = f"{title}\n\n📭 В этой категории пока нет товаров."
        try:
            await message.edit_text(text, reply_markup=keyboard)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).casefold():
                await message.answer(text, reply_markup=keyboard)
        return

    total = len(items)
    last_page = (total - 1) // PAGE_SIZE
    page = max(0, min(page, last_page))

    start = page * PAGE_SIZE
    page_items = items[start:start + PAGE_SIZE]

    # Убираем кнопки у прошлого сообщения, чтобы не нажимали старые
    try:
        await message.edit_text(title)
    except TelegramBadRequest:
        pass

    for item in page_items:
        await send_card(message, item, category.type)

    keyboard = build_products_keyboard(
        category_id, page, total,
        country=country or "", kitchen_type=kitchen_type or "",
        back_data=back_data,
    )
    await message.answer(
        f"📦 Показано {len(page_items)} из {total} товаров в категории",
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "noop")
async def current_page(callback: CallbackQuery):
    await callback.answer()


def valid_selection(category, country=None, kitchen_type=None):
    if category is None:
        return False
    if category.type == "country":
        return country in ("RU", "TR") and not kitchen_type
    if category.type == "kitchen":
        return kitchen_type in ("Прямая", "Угловая") and not country
    return category.type == "none" and not country and not kitchen_type


@router.callback_query(PageCB.filter())
async def turn_page(callback: CallbackQuery, callback_data: PageCB):
    category = await crud.get_category(callback_data.category_id)
    if (not isinstance(callback.message, Message)
            or not valid_selection(category, callback_data.country, callback_data.kitchen_type)):
        await callback.answer("Страница недоступна.", show_alert=True)
        return
    await callback.answer()
    await show_products(
        callback.message,
        callback_data.category_id,
        country=callback_data.country or None,
        kitchen_type=callback_data.kitchen_type or None,
        page=callback_data.page,
    )