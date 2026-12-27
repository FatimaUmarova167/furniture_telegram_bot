import asyncio

from aiogram import F, html
from aiogram.filters import CommandStart, StateFilter
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.types import ReplyKeyboardRemove
from sqlalchemy.exc import SQLAlchemyError

from database.crud import CrudFurniture
from keyboard.button_template import (
    CANCEL_TEXT,
    CATEGORY_TYPES,
    category_cancel_kb,
    category_kb,
    make_row_inline_keyboards,
)
from keyboard.callbacks import AdminCB, CategoryTypeCB
from states.states import NewCategoryStates as Steps


crud = CrudFurniture()
write_lock = asyncio.Lock()


async def prompt(message, state, step):
    target, text = {
        "name": (
            Steps.name_category,
            "Введите название категории."
        ),
        "type": (
            Steps.type_category,
            "Выберите тип категории кнопкой."
        ),
        "description": (
            Steps.description_category,
            "Введите описание или нажмите «Пропустить»."
        ),
    }[step]

    await state.update_data(description=None, preview_message_id=None)
    await state.set_state(target)

    await message.answer(
        text,
        reply_markup=category_kb(step)
    )


def register_categories(router, panel, cancel):

    @router.callback_query(
        AdminCB.filter(F.action == "add_category")
    )
    async def begin(callback, state):
        await callback.answer()
        await state.clear()

        await callback.message.answer(
            "Добавление категории",
            reply_markup=category_cancel_kb
        )

        await prompt(callback.message, state, "name")

    @router.message(
        StateFilter(Steps),
        F.text == CANCEL_TEXT
    )
    async def cancel_by_text(message, state):
        await cancel(message, state)

    @router.message(
        StateFilter(Steps),
        CommandStart()
    )
    async def leave_for_start(message, state):
        await state.clear()

        await message.answer(
            "Добавление отменено.",
            reply_markup=ReplyKeyboardRemove()
        )

        raise SkipHandler

    @router.callback_query(
        StateFilter(Steps),
        F.data == "category_cancel"
    )
    async def stop(callback, state):
        await callback.answer()
        await cancel(callback.message, state)

    @router.callback_query(
        Steps.name_category,
        F.data == "category_back:name"
    )
    @router.callback_query(
        Steps.type_category,
        F.data == "category_back:type"
    )
    @router.callback_query(
        Steps.description_category,
        F.data == "category_back:description"
    )
    async def back(callback, state):
        await callback.answer()

        step = callback.data.split(":")[1]

        if step == "name":
            return await panel(callback.message, state)

        await prompt(
            callback.message,
            state,
            "name" if step == "type" else "type"
        )

    @router.message(
        Steps.name_category,
        ~CommandStart()
    )
    async def name(message, state):
        value = " ".join(
            (message.text or "").split()
        )

        if not value or value.startswith("/"):
            return await prompt(message, state, "name")

        if len(value) > 255:
            return await message.answer(
                "Максимум 255 символов.",
                reply_markup=category_kb("name")
            )

        await state.update_data(name=value)

        await prompt(message, state, "type")

    @router.message(
        Steps.type_category,
        ~CommandStart()
    )
    async def require_button(message, state):
        await prompt(message, state, "type")

    @router.callback_query(
        Steps.type_category,
        CategoryTypeCB.filter()
    )
    async def choose(
        callback,
        state,
        callback_data: CategoryTypeCB
    ):
        kind = callback_data.category_type

        if kind not in CATEGORY_TYPES:
            return await callback.answer(
                "Неизвестный тип.",
                show_alert=True
            )

        await callback.answer()

        await state.update_data(kind=kind)

        await prompt(
            callback.message,
            state,
            "description"
        )

    async def save(message, state, description):
        data = await state.get_data()

        try:
            async with write_lock:
                await crud.add_category(
                    name=data["name"],
                    category_type=data["kind"],
                    description=description
                )

        except ValueError:
            return await panel(
                message,
                state,
                "Такая категория уже существует."
            )

        except SQLAlchemyError:
            await state.update_data(preview_message_id=None)
            return await message.answer(
                "Не удалось сохранить категорию. "
                "Повторите ввод описания или пропустите шаг.",
                reply_markup=category_kb("description"),
            )

        await panel(
            message,
            state,
            "Категория добавлена."
        )

    async def show_preview(message, state, description):
        await state.update_data(description=description, preview_message_id=None)
        data = await state.get_data()
        preview = await message.answer(
            "🎯 <b>Предпросмотр новой категории</b>\n\n"
            f"{html.quote(data['name'])}\n"
            f"Тип: {html.quote(CATEGORY_TYPES[data['kind']])}\n"
            f"<i>{html.quote(description or 'Без описания')}</i>\n\n"
            "Проверьте, всё ли верно, и нажмите «Сохранить» или «Отменить».",
            reply_markup=make_row_inline_keyboards([
                ("✅ Сохранить", "save_category"),
                ("❌ Отменить", "category_cancel"),
            ]),
        )
        await state.update_data(preview_message_id=preview.message_id)

    @router.callback_query(
        Steps.description_category,
        F.data == "save_category"
    )
    async def confirm_save(callback, state):
        data = await state.get_data()
        if callback.message.message_id != data.get("preview_message_id"):
            await callback.answer("Этот предпросмотр устарел.", show_alert=True)
            return
        await callback.answer()
        await save(callback.message, state, data["description"])




    @router.callback_query(
        Steps.description_category,
        F.data == "category_skip"
    )
    async def skip(callback, state):
        await callback.answer()

        await show_preview(
            callback.message,
            state,
            None)

    @router.message(
        Steps.description_category,
        ~CommandStart()
    )
    async def describe(message, state):
        value = (message.text or "").strip()

        if not value or value.startswith("/"):
            return await prompt(
                message,
                state,
                "description"
            )

        if len(value.encode("utf-16-le")) // 2 > 3000:
            await state.update_data(preview_message_id=None)
            return await message.answer(
                "Слишком длинное описание. Сократите его или пропустите.",
                reply_markup=category_kb("description"),
            )
        await show_preview(message, state, value)

    @router.callback_query(
        F.data.startswith(
            ("category_type:", "category_back:")
        )
        | F.data.in_(
            {"category_skip", "category_cancel", "save_category"}
        )
    )
    async def expired(callback):
        await callback.answer(
            "Эта кнопка уже неактуальна."
        )