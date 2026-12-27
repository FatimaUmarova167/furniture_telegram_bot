from html import unescape

from aiogram import F, Router, html
from aiogram.filters import CommandStart, StateFilter
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from sqlalchemy.exc import SQLAlchemyError

from database.crud import CrudFurniture
from keyboard.button_template import make_row_inline_keyboards
from keyboard.callbacks import AdminCB
from states.states import RemoveFurnitureStates as Steps
from .admin_panel import panel

router = Router(name="remove_furniture")
crud = CrudFurniture()


def button(text, action, category_id=0, furniture_id=0):
    return text, AdminCB(action=action, category_id=category_id,
                         furniture_id=furniture_id).pack()


@router.callback_query(AdminCB.filter(F.action == "delete_furniture"))
@router.callback_query(Steps.select_furniture, AdminCB.filter(F.action == "delete_back_categories"))
async def begin(callback: CallbackQuery, callback_data: AdminCB, state):
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    if callback_data.action == "delete_furniture" and await state.get_state() is not None:
        await callback.message.answer("Предыдущее действие отменено.",
                                      reply_markup=ReplyKeyboardRemove())
    await state.clear()
    categories = await crud.get_categories()
    buttons = [button(c.name, "delete_category", c.id) for c in categories]
    buttons.append(button("⬅️ Назад", "menu"))
    buttons.append(button("❌ Отменить", "delete_cancel"))
    await state.set_state(Steps.select_category)
    await callback.message.answer(
        "Удаление мебели. Выберите категорию:" if categories else "Категорий пока нет.",
        reply_markup=make_row_inline_keyboards(buttons),
    )


@router.callback_query(Steps.select_category, AdminCB.filter(F.action == "delete_category"))
async def choose_category(callback: CallbackQuery, callback_data: AdminCB, state):
    category = await crud.get_category(callback_data.category_id)
    if category is None or not isinstance(callback.message, Message):
        await callback.answer("Категория не найдена.", show_alert=True)
        return
    await callback.answer()
    items = await crud.get_furniture_list(category.id)
    buttons = [
        button(f"#{item.id} {unescape(item.description)[:50]}",
               "delete_item", category.id, item.id)
        for item in items
    ]
    buttons.append(button("⬅️ Назад", "delete_back_categories"))
    buttons.append(button("❌ Отменить", "delete_cancel"))
    await state.update_data(category_id=category.id)
    await state.set_state(Steps.select_furniture)
    await callback.message.answer(
        f"<b>{html.quote(category.name)}</b>\n"
        + ("Выберите товар для удаления:" if items else "В этой категории пока нет товаров."),
        reply_markup=make_row_inline_keyboards(buttons),
    )


@router.callback_query(Steps.select_furniture, AdminCB.filter(F.action == "delete_item"))
async def choose_item(callback: CallbackQuery, callback_data: AdminCB, state):
    data = await state.get_data()
    item = await crud.get_furniture(callback_data.furniture_id)
    category = await crud.get_category(callback_data.category_id)
    if (not isinstance(callback.message, Message)
            or data.get("category_id") != callback_data.category_id
            or item is None or category is None or item.category_name != category.name):
        await callback.answer("Товар недоступен.", show_alert=True)
        return
    await callback.answer()
    await state.update_data(furniture_id=item.id)
    await state.set_state(Steps.confirm)
    confirmation = await callback.message.answer(
        f"Удалить мебель #{item.id}?\n"
        f"<b>Категория:</b> {html.quote(category.name)}\n"
        f"<b>Описание:</b> {html.quote(unescape(item.description))}\n"
        "Фотографии товара тоже будут удалены из каталога.",
        reply_markup=make_row_inline_keyboards([
            button("✅ Подтвердить удаление", "delete_confirm", category.id, item.id),
            button("❌ Отменить", "delete_cancel"),
        ]),
    )
    await state.update_data(confirmation_message_id=confirmation.message_id)


@router.callback_query(Steps.confirm, AdminCB.filter(F.action == "delete_confirm"))
async def confirm(callback: CallbackQuery, callback_data: AdminCB, state):
    data = await state.get_data()
    if (not isinstance(callback.message, Message)
            or data.get("category_id") != callback_data.category_id
            or data.get("furniture_id") != callback_data.furniture_id
            or data.get("confirmation_message_id") != callback.message.message_id):
        await callback.answer("Подтверждение устарело.", show_alert=True)
        return

    category = await crud.get_category(callback_data.category_id)
    item = await crud.get_furniture(callback_data.furniture_id)
    if category is None or item is None or item.category_name != category.name:
        await callback.answer("Товар уже недоступен.", show_alert=True)
        return
    await callback.answer()
    try:
        removed = await crud.delete_furniture(item.id)
    except SQLAlchemyError:
        await callback.message.answer("Не удалось удалить товар. Попробуйте снова.")
        return
    await panel(callback.message, state, "Мебель удалена." if removed else "Товар уже удалён.")


@router.callback_query(StateFilter(Steps), AdminCB.filter(F.action == "delete_cancel"))
async def cancel(callback: CallbackQuery, state):
    await callback.answer()
    if isinstance(callback.message, Message):
        await panel(callback.message, state, "Удаление отменено.")


@router.message(StateFilter(Steps), F.text.casefold().in_({"отменить", "отмена"}))
async def cancel_text(message, state):
    await panel(message, state, "Удаление отменено.")


@router.message(StateFilter(Steps), ~CommandStart())
async def require_button(message):
    await message.answer("Выберите действие кнопками выше или отправьте «Отменить».")


@router.callback_query(AdminCB.filter(F.action.in_({
    "delete_category", "delete_item", "delete_confirm", "delete_cancel",
    "delete_back_categories"
})))
async def expired(callback: CallbackQuery):
    await callback.answer("Эта кнопка уже неактуальна.", show_alert=True)