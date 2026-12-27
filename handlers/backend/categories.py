from aiogram import Router, html
from aiogram.types import CallbackQuery, Message

from database.crud import CrudFurniture
from handlers.backend.products import show_products
from keyboard.callbacks import CategoryCB, CountryCB, KitchenTypeCB
from keyboard.main_menu import country_menu, kitchen_menu


router = Router(name="categories")
crud = CrudFurniture()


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
        await callback.message.edit_text(
            f"<b>{name}</b>\nВыберите страну производства:",
            reply_markup=country_menu(category.id),
        )
    elif category.type == "kitchen":
        await callback.answer()
        await callback.message.edit_text(
            f"<b>{name}</b>\nВыберите тип кухни:",
            reply_markup=kitchen_menu(category.id),
        )
    elif category.type == "none":
        await callback.answer()
        await show_products(callback.message, callback_data.category_id)
    else:
        await callback.answer("Неизвестный тип категории.", show_alert=True)


@router.callback_query(CountryCB.filter())
async def select_country(callback: CallbackQuery, callback_data: CountryCB) -> None:
    category = await crud.get_category(callback_data.category_id)
    if (not isinstance(callback.message, Message) or category is None
            or category.type != "country" or callback_data.country not in ("RU", "TR")):
        await callback.answer("Неверная категория или страна.", show_alert=True)
        return
    await callback.answer()
    await show_products(
        callback.message, callback_data.category_id,
        country=callback_data.country,
    )


@router.callback_query(KitchenTypeCB.filter())
async def select_kitchen_type(
    callback: CallbackQuery, callback_data: KitchenTypeCB
) -> None:
    category = await crud.get_category(callback_data.category_id)
    if (not isinstance(callback.message, Message) or category is None
            or category.type != "kitchen"
            or callback_data.kitchen_type not in ("Прямая", "Угловая")):
        await callback.answer("Неверная категория или тип кухни.", show_alert=True)
        return
    await callback.answer()
    await show_products(
        callback.message, callback_data.category_id,
        kitchen_type=callback_data.kitchen_type,
    )