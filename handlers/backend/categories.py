from aiogram import Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from database.crud import CrudFurniture
from handlers.backend.products import show_products
from keyboard.callbacks import CategoryCB, CountryCB, KitchenTypeCB
from keyboard.main_menu import country_menu, kitchen_menu
from utils.formatting import COUNTRY_NAMES, KITCHEN_TYPES


router = Router(name="categories")
crud = CrudFurniture()


async def _edit(callback: CallbackQuery, text: str, reply_markup) -> None:
    try:
        await callback.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


@router.callback_query(CategoryCB.filter())
async def select_category(
    callback: CallbackQuery, callback_data: CategoryCB
) -> None:
    category = await crud.get_category(callback_data.category_id)

    if category is None:
        await callback.answer("Категория не найдена", show_alert=True)
        return

    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    name = html.quote(category.name)

    if category.type == "country":
        await callback.answer()
        await _edit(
            callback,
            f"<b>{name}</b>\nВыберите страну производства:",
            country_menu(category.id),
        )
    elif category.type == "kitchen":
        await callback.answer()
        await _edit(
            callback,
            f"<b>{name}</b>\nВыберите тип кухни:",
            kitchen_menu(category.id),
        )
    else:
        await callback.answer()
        await show_products(callback.message, callback_data.category_id)


@router.callback_query(CountryCB.filter())
async def select_country(
    callback: CallbackQuery, callback_data: CountryCB
) -> None:
    if callback_data.country not in COUNTRY_NAMES:
        await callback.answer("Неверная страна", show_alert=True)
        return
    await callback.answer()
    await show_products(
        callback.message,
        callback_data.category_id,
        country=callback_data.country or None,
    )


@router.callback_query(KitchenTypeCB.filter())
async def select_kitchen_type(
    callback: CallbackQuery, callback_data: KitchenTypeCB
) -> None:
    if callback_data.kitchen_type not in KITCHEN_TYPES:
        await callback.answer("Неверный тип кухни", show_alert=True)
        return
    await callback.answer()
    await show_products(
        callback.message,
        callback_data.category_id,
        kitchen_type=callback_data.kitchen_type or None,
    )
