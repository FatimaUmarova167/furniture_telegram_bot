from aiogram import F, Router, html
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from database.crud import CrudFurniture
from keyboard.callbacks import AdminCB, CategoryCB, CountryCB, KitchenTypeCB
from keyboard.new_furniture import (
    get_admin_return_kb,
    get_cancel_kb,
    get_categories_kb,
    get_country_kb,
    get_kitchen_type_kb,
    get_photos_kb,
)
from states.states import NewFurnitureStates

router = Router(name="new_furniture_steps")
router.message.filter(~CommandStart())  # /start не должен стать описанием
crud = CrudFurniture()

VALID_KITCHEN_TYPES = ("Прямая", "Угловая")
VALID_COUNTRIES = ("RU", "TR")
MAX_DESCRIPTION_LENGTH = 800


@router.callback_query(AdminCB.filter(F.action == "add_furniture"))
async def start_add_furniture(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    previous_state = await state.get_state()
    await state.clear()
    categories = await crud.get_categories()
    if not categories:
        if previous_state is not None:
            await callback.message.answer("Предыдущее действие отменено.", reply_markup=ReplyKeyboardRemove())
        await callback.message.answer(
            "Категорий пока нет. Сначала добавьте категорию в админ-панели.",
            reply_markup=get_admin_return_kb(),
        )
        return

    await state.set_state(NewFurnitureStates.category)
    await callback.message.answer(
        "Добавление мебели.\nДля отмены на любом шаге нажмите «Отменить».",
        reply_markup=get_cancel_kb(),
    )
    await callback.message.answer(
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
    F.text.casefold().in_({"отменить", "отмена"}),
)
async def cancel_add_furniture(message: Message, state: FSMContext) -> None:
    from handlers.admin.admin_panel import cancel
    await cancel(message, state)


@router.callback_query(NewFurnitureStates.category, CategoryCB.filter())
async def process_category(
    callback: CallbackQuery,
    callback_data: CategoryCB,
    state: FSMContext,
) -> None:
    await callback.answer()
    category = await crud.get_category(callback_data.category_id)
    if category is None:
        await callback.message.answer("Категория не найдена. Выберите категорию из списка.")
        return

    await state.update_data(category_id=category.id, category_name=category.name)

    if category.type == "kitchen":
        await state.update_data(country_name="RU")
        await state.set_state(NewFurnitureStates.kitchen_type)
        await callback.message.answer(
            f"Категория: <b>{html.quote(category.name)}</b>\n"
            "Шаг 2. Выберите тип кухни:",
            reply_markup=get_kitchen_type_kb(category.id),
        )
    else:
        await state.update_data(kitchen_type=None)
        await state.set_state(NewFurnitureStates.country)
        await callback.message.answer(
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


@router.callback_query(NewFurnitureStates.kitchen_type, KitchenTypeCB.filter())
async def process_kitchen_type(
    callback: CallbackQuery,
    callback_data: KitchenTypeCB,
    state: FSMContext,
) -> None:
    await callback.answer()
    data = await state.get_data()
    if callback_data.category_id != data.get("category_id"):
        await callback.message.answer("Выберите тип кухни для выбранной категории.")
        return
    if callback_data.kitchen_type not in VALID_KITCHEN_TYPES:
        await callback.message.answer("Неверный тип кухни. Выберите «Прямая» или «Угловая».")
        return

    await state.update_data(kitchen_type=callback_data.kitchen_type)
    await state.set_state(NewFurnitureStates.description)
    await callback.message.answer(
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
    data = await state.get_data()
    if callback_data.category_id != data.get("category_id"):
        await callback.message.answer("Выберите страну для выбранной категории.")
        return
    if callback_data.country not in VALID_COUNTRIES:
        await callback.message.answer("Неверная страна. Выберите Россию или Турцию.")
        return

    await state.update_data(country_name=callback_data.country, kitchen_type=None)
    await state.set_state(NewFurnitureStates.description)
    await callback.message.answer(
        f"Страна производства: <b>{html.quote(callback_data.country)}</b>\n"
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
async def process_description(message: Message, state: FSMContext) -> None:
    raw_text = message.text.strip()
    if not raw_text or raw_text.startswith("/"):
        await message.answer(
            "Описание не может быть пустым. Введите название, размеры, материалы и цену:",
            reply_markup=get_cancel_kb(),
        )
        return

    data = await state.get_data()
    kitchen_type = data.get("kitchen_type")
    escaped_text = html.quote(raw_text)

    if kitchen_type:
        full_description = f"[{kitchen_type}] {escaped_text}"
    else:
        full_description = escaped_text

    if len(raw_text) > MAX_DESCRIPTION_LENGTH:
        await message.answer(
            f"Описание слишком длинное ({len(raw_text)} символов). "
            f"Максимум — {MAX_DESCRIPTION_LENGTH} символов. Сократите текст и отправьте снова:",
            reply_markup=get_cancel_kb(),
        )
        return

    await state.update_data(
        description_new_furniture=full_description,
        photos=[],
    )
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

@router.callback_query(
    StateFilter(NewFurnitureStates),
    F.data.startswith(("category:", "country:", "kitchen:")),
)
async def expired_selection(callback: CallbackQuery) -> None:
    await callback.answer("Эта кнопка не относится к текущему шагу.", show_alert=True)