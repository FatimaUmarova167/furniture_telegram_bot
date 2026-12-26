from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from keyboard.callbacks import AdminCB
from keyboard.delete_furniture import (
    PAGE_SIZE,
    confirm_delete_kb,
    delete_categories_kb,
    delete_items_kb,
)
from services import Services
from states.states import RemoveFurnitureStates
from utils.formatting import COUNTRY_NAMES, split_kitchen_prefix

from .admin_panel import panel

router = Router(name="delete_furniture")


async def _show(callback: CallbackQuery, text: str, reply_markup=None) -> None:
    if not isinstance(callback.message, Message):
        return
    try:
        await callback.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest:
        await callback.message.answer(text, reply_markup=reply_markup)


async def _categories_with_furniture(services: Services):
    counts = await services.catalog.get_categories_with_furniture_count()
    return [(category, count) for category, count in counts if count > 0]


async def _show_categories(
    callback, state, services: Services, header=None
) -> None:
    pairs = await _categories_with_furniture(services)
    if not pairs:
        await state.clear()
        if isinstance(callback.message, Message):
            await panel(
                callback.message,
                state,
                "В каталоге пока нет мебели для удаления.",
            )
        return

    await state.set_state(RemoveFurnitureStates.select_category)
    await state.update_data(category_id=None, category_name=None, furniture_id=None)
    text = "🗑 <b>Удаление мебели</b>\n\nШаг 1. Выберите категорию:"
    if header:
        text = f"{header}\n\n{text}"
    await _show(callback, text, delete_categories_kb(pairs))


async def _show_items(
    callback, state, services: Services, category, page: int
) -> None:
    items = await services.catalog.get_furniture_list(category.id)
    if not items:
        await _show_categories(
            callback, state, services, "В этой категории больше нет мебели."
        )
        return

    total_pages = (len(items) + PAGE_SIZE - 1) // PAGE_SIZE
    page = max(0, min(page, total_pages - 1))
    start = page * PAGE_SIZE
    page_items = items[start:start + PAGE_SIZE]

    await state.set_state(RemoveFurnitureStates.select_furniture)
    await state.update_data(
        category_id=category.id, category_name=category.name
    )
    text = (
        "🗑 <b>Удаление мебели</b>\n\n"
        f"Категория: <b>{html.quote(category.name)}</b>\n"
        "Шаг 2. Выберите товар:"
    )
    await _show(
        callback,
        text,
        delete_items_kb(page_items, category.id, page, total_pages),
    )


@router.callback_query(AdminCB.filter(F.action == "delete_furniture"))
async def start_delete(
    callback: CallbackQuery, state: FSMContext, services: Services
) -> None:
    await callback.answer()
    await state.clear()
    await _show_categories(callback, state, services)


@router.callback_query(
    RemoveFurnitureStates.select_category,
    AdminCB.filter(F.action == "delete_category"),
)
async def choose_category(
    callback: CallbackQuery,
    callback_data: AdminCB,
    state: FSMContext,
    services: Services,
) -> None:
    category = await services.catalog.get_category(callback_data.category_id)
    if category is None:
        await callback.answer("Категория не найдена", show_alert=True)
        await _show_categories(callback, state, services)
        return
    await callback.answer()
    await _show_items(callback, state, services, category, 0)


@router.callback_query(
    RemoveFurnitureStates.select_furniture,
    AdminCB.filter(F.action == "delete_page"),
)
async def turn_delete_page(
    callback: CallbackQuery,
    callback_data: AdminCB,
    state: FSMContext,
    services: Services,
) -> None:
    data = await state.get_data()
    if callback_data.category_id != data.get("category_id"):
        await callback.answer("Эта кнопка уже неактуальна.", show_alert=True)
        return
    category = await services.catalog.get_category(
        data.get("category_id") or 0
    )
    if category is None:
        await callback.answer("Категория не найдена", show_alert=True)
        await _show_categories(callback, state, services)
        return
    await callback.answer()
    await _show_items(callback, state, services, category, callback_data.page)


@router.callback_query(
    RemoveFurnitureStates.select_furniture,
    AdminCB.filter(F.action == "delete_item"),
)
async def choose_item(
    callback: CallbackQuery,
    callback_data: AdminCB,
    state: FSMContext,
    services: Services,
) -> None:
    data = await state.get_data()
    category_id = data.get("category_id")
    if callback_data.category_id != category_id:
        await callback.answer("Эта кнопка уже неактуальна.", show_alert=True)
        return
    category = await services.catalog.get_category(category_id)
    item = await services.catalog.get_furniture(callback_data.furniture_id)

    item_matches = (
        item is not None
        and category is not None
        and item.category_name == category.name
    )
    if not item_matches:
        await callback.answer("Мебель не найдена", show_alert=True)
        if category is not None:
            await _show_items(
                callback, state, services, category, callback_data.page
            )
        else:
            await _show_categories(callback, state, services)
        return

    await callback.answer()
    photos = await services.catalog.get_photos(item.id)
    _, description = split_kitchen_prefix(item.description)
    country = COUNTRY_NAMES.get(item.country_origin, "Не указана")

    await state.set_state(RemoveFurnitureStates.confirm)
    await state.update_data(
        category_id=category.id,
        furniture_id=item.id,
        page=callback_data.page,
    )
    text = (
        "🗑 <b>Удалить эту мебель?</b>\n\n"
        f"• Категория: {html.quote(category.name)}\n"
        f"• Описание: {html.quote(description)}\n"
        f"• Страна: {country}\n"
        f"• Фотографий: {len(photos)}\n\n"
        "Подтвердите удаление или нажмите «Отменить»."
    )
    await _show(callback, text, confirm_delete_kb(category.id, item.id))


@router.callback_query(
    RemoveFurnitureStates.confirm,
    AdminCB.filter(F.action == "delete_confirm"),
)
async def confirm_delete(
    callback: CallbackQuery,
    callback_data: AdminCB,
    state: FSMContext,
    services: Services,
) -> None:
    data = await state.get_data()
    if callback_data.furniture_id != data.get("furniture_id"):
        await callback.answer("Эта кнопка уже неактуальна.", show_alert=True)
        return
    deleted = await services.catalog.delete_furniture(
        callback_data.furniture_id
    )
    result_text = (
        "✅ Мебель удалена."
        if deleted
        else "Мебель не найдена — возможно, она уже удалена."
    )
    await state.clear()

    if not isinstance(callback.message, Message):
        await callback.answer(result_text)
        return

    await callback.answer(
        "Мебель удалена." if deleted else "Мебель не найдена."
    )
    try:
        await callback.message.edit_text(result_text)
    except TelegramBadRequest:
        await callback.message.answer(result_text)
    await panel(callback.message, state)


@router.callback_query(
    RemoveFurnitureStates.confirm,
    AdminCB.filter(F.action == "delete_cancel"),
)
async def cancel_delete(
    callback: CallbackQuery,
    callback_data: AdminCB,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    if callback_data.furniture_id != data.get("furniture_id"):
        await callback.answer("Эта кнопка уже неактуальна.", show_alert=True)
        return
    await state.clear()
    if not isinstance(callback.message, Message):
        await callback.answer("Удаление отменено.")
        return

    await callback.answer()
    try:
        await callback.message.edit_text("Удаление отменено.")
    except TelegramBadRequest:
        await callback.message.answer("Удаление отменено.")
    await panel(callback.message, state)


@router.callback_query(
    AdminCB.filter(
        F.action.in_({
            "delete_category",
            "delete_page",
            "delete_item",
            "delete_confirm",
            "delete_cancel",
        })
    )
)
async def expired_delete(callback: CallbackQuery) -> None:
    await callback.answer("Эта кнопка уже неактуальна.")
