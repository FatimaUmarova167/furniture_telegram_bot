from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from handlers.backend.card import send_card
from keyboard.callbacks import CategoryCB, MenuCB, PageCB
from keyboard.products import PAGE_SIZE, build_products_keyboard
from services import Services

router = Router(name="products")


async def show_products(
    message,
    category_id,
    services: Services,
    country=None,
    kitchen_type=None,
    page=0,
):
    """Показывает карточки товаров с пагинацией по PAGE_SIZE."""
    items = await services.catalog.get_furniture_list(
        category_id, country=country, kitchen_type=kitchen_type
    )

    category = await services.catalog.get_category(category_id)
    title = html.bold(html.quote(category.name)) if category else "Товары"

    # Без подкатегорий «Назад» ведёт в главное меню
    if category is None or category.type == "none":
        back_data = MenuCB(action="main").pack()
    else:
        back_data = CategoryCB(category_id=category_id).pack()

    if not items:
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="⬅️ Назад", callback_data=back_data
                    )
                ]
            ]
        )
        try:
            await message.edit_text(
                f"{title}\n\n📭 В этой категории пока нет товаров.",
                reply_markup=keyboard,
            )
        except TelegramBadRequest:
            pass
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
        await send_card(message, item, back_data)

    keyboard = build_products_keyboard(
        category_id,
        page,
        total,
        country=country or "",
        kitchen_type=kitchen_type or "",
        back_data=back_data,
    )
    await message.answer(
        f"📦 Показано {len(page_items)} из {total} товаров в категории",
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "noop")
async def current_page(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(PageCB.filter())
async def turn_page(
    callback: CallbackQuery,
    callback_data: PageCB,
    services: Services,
):
    await callback.answer()
    await show_products(
        callback.message,
        callback_data.category_id,
        services,
        country=callback_data.country or None,
        kitchen_type=callback_data.kitchen_type or None,
        page=callback_data.page,
    )
