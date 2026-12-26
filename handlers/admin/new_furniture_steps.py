from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboard.callbacks import AdminCB, CategoryCB, CountryCB, KitchenTypeCB
from keyboard.new_furniture import (
    get_admin_return_kb,
    get_cancel_kb,
    get_categories_kb,
    get_country_kb,
    get_kitchen_type_kb,
    get_photos_kb,
)
from services import Services
from states.states import NewFurnitureStates
from utils.formatting import COUNTRY_NAMES, KITCHEN_TYPES

from .admin_panel import panel

router = Router(name="new_furniture_steps")
router.message.filter(~CommandStart())  # /start не должен стать описанием

MAX_DESCRIPTION_LENGTH = 800


@router.callback_query(AdminCB.filter(F.action == "add_furniture"))
async def start_add_furniture(
    callback: CallbackQuery, state: FSMContext, services: Services
) -> None:
    await callback.answer()
    message = callback.message
    if not isinstance(message, Message):
        return
    categories = await services.catalog.get_categories()
    if not categories:
        await message.answer(
            "Категорий пока нет. Сначала добавьте категорию в админ-панели.",
            reply_markup=get_admin_return_kb(),
        )
        return

    await state.clear()
    await state.set_state(NewFurnitureStates.category)
    await message.answer(
        "Добавление мебели.\nДля отмены на любом шаге нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )
    await message.answer(
        "Шаг 1. Выберите категорию мебели:",
        reply_markup=get_categories_kb(categories),
    )


@router.message(
    StateFilter(
        NewFurnitureStates.category,
        NewFurnitureStates.kitchen_type,
        NewFurnitureStates.country,
        NewFurnitureStates.description,
    ),
    F.text.casefold() == "отменить",
)
async def cancel_add_furniture(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Добавление мебели отменено.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await panel(message, state)


@router.callback_query(NewFurnitureStates.category, CategoryCB.filter())
async def process_category(
    callback: CallbackQuery,
    callback_data: CategoryCB,
    state: FSMContext,
    services: Services,
) -> None:
    await callback.answer()
    message = callback.message
    if not isinstance(message, Message):
        return
    category = await services.catalog.get_category(callback_data.category_id)
    if category is None:
        await message.answer(
            "Категория не найдена. Выберите категорию из списка."
        )
        return

    await state.update_data(category_name=category.name, kitchen_type=None)

    try:
        await message.edit_text(
            f"Категория выбрана: <b>{html.quote(category.name)}</b>"
        )
    except TelegramBadRequest:
        pass

    if category.type == "kitchen":
        await state.update_data(country_code="RU")
        await state.set_state(NewFurnitureStates.kitchen_type)
        await message.answer(
            f"Категория: <b>{html.quote(category.name)}</b>\n"
            "Шаг 2. Выберите тип кухни:",
            reply_markup=get_kitchen_type_kb(category.id),
        )
    else:
        await state.update_data(country_code=None)
        await state.set_state(NewFurnitureStates.country)
        await message.answer(
            f"Категория: <b>{html.quote(category.name)}</b>\n"
            "Шаг 2. Выберите страну производства:",
            reply_markup=get_country_kb(category.id),
        )


@router.message(NewFurnitureStates.category)
async def invalid_category_input(message: Message) -> None:
    await message.answer(
        "Неверный ввод. Пожалуйста, выберите категорию с помощью кнопок выше "
        "или нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )


@router.callback_query(
    NewFurnitureStates.kitchen_type, KitchenTypeCB.filter()
)
async def process_kitchen_type(
    callback: CallbackQuery,
    callback_data: KitchenTypeCB,
    state: FSMContext,
) -> None:
    await callback.answer()
    message = callback.message
    if not isinstance(message, Message):
        return
    if callback_data.kitchen_type not in KITCHEN_TYPES:
        await message.answer(
            "Неверный тип кухни. Выберите «Прямая» или «Угловая»."
        )
        return

    await state.update_data(kitchen_type=callback_data.kitchen_type)
    await state.set_state(NewFurnitureStates.description)
    try:
        await message.edit_text(
            f"Тип кухни выбран: <b>{html.quote(callback_data.kitchen_type)}</b>"
        )
    except TelegramBadRequest:
        pass
    await message.answer(
        f"Тип кухни: <b>{html.quote(callback_data.kitchen_type)}</b>\n"
        "Шаг 3. Введите описание мебели (название, размеры, материалы, цена — "
        f"не пустое, до {MAX_DESCRIPTION_LENGTH} символов):",
        reply_markup=get_cancel_kb(),
    )


@router.message(NewFurnitureStates.kitchen_type)
async def invalid_kitchen_type_input(message: Message) -> None:
    await message.answer(
        "Неверный ввод. Пожалуйста, выберите тип кухни («Прямая» или «Угловая») "
        "кнопками выше или нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )


@router.callback_query(NewFurnitureStates.country, CountryCB.filter())
async def process_country(
    callback: CallbackQuery,
    callback_data: CountryCB,
    state: FSMContext,
) -> None:
    await callback.answer()
    message = callback.message
    if not isinstance(message, Message):
        return
    if callback_data.country not in COUNTRY_NAMES:
        await message.answer(
            "Неверная страна. Выберите Россию или Турцию."
        )
        return

    await state.update_data(
        country_code=callback_data.country,
        kitchen_type=None,
    )
    await state.set_state(NewFurnitureStates.description)
    country_title = COUNTRY_NAMES[callback_data.country]
    try:
        await message.edit_text(
            f"Страна выбрана: <b>{html.quote(country_title)}</b>"
        )
    except TelegramBadRequest:
        pass
    await message.answer(
        f"Страна производства: <b>{html.quote(country_title)}</b>\n"
        "Шаг 3. Введите описание мебели (название, размеры, материалы, цена — "
        f"не пустое, до {MAX_DESCRIPTION_LENGTH} символов):",
        reply_markup=get_cancel_kb(),
    )


@router.message(NewFurnitureStates.country)
async def invalid_country_input(message: Message) -> None:
    await message.answer(
        "Неверный ввод. Пожалуйста, выберите страну производства кнопками выше "
        "или нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )


@router.message(NewFurnitureStates.description, F.text)
async def process_description(
    message: Message, state: FSMContext, services: Services
) -> None:
    raw_text = (message.text or "").strip()
    if not raw_text:
        await message.answer(
            "Описание не может быть пустым. Введите название, размеры, материалы и цену:",
            reply_markup=get_cancel_kb(),
        )
        return

    data = await state.get_data()
    kitchen_type = data.get("kitchen_type")
    full_description = services.catalog.build_description(
        raw_text, kitchen_type
    )

    if len(raw_text) > MAX_DESCRIPTION_LENGTH:
        await message.answer(
            f"Описание слишком длинное ({len(raw_text)} символов). "
            f"Максимум — {MAX_DESCRIPTION_LENGTH} символов. Сократите текст и отправьте снова:",
            reply_markup=get_cancel_kb(),
        )
        return

    await state.update_data(description=full_description, photos=[])
    await state.set_state(NewFurnitureStates.photos)
    await message.answer(
        "Описание сохранено.\n"
        "Теперь отправьте фотографии мебели (по одной или несколько), "
        "а затем нажмите «Завершить добавление».",
        reply_markup=get_photos_kb(),
    )


@router.message(NewFurnitureStates.description)
async def invalid_description_input(message: Message) -> None:
    await message.answer(
        "Неверный ввод. Пожалуйста, отправьте описание мебели текстовым сообщением "
        f"(до {MAX_DESCRIPTION_LENGTH} символов) или нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )
