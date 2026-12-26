from aiogram import F, Router, html
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove

from database.crud import CrudFurniture
from states.states import NewFurnitureStates

router = Router(name="new_furniture")
crud = CrudFurniture()

MAX_PHOTOS = 10


@router.message(NewFurnitureStates.photos, F.text.casefold().in_({"отменить", "отмена"}))
async def cancel_and_return_to_admin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Добавление мебели отменено. Вы вернулись в панель администратора.",
        reply_markup=ReplyKeyboardRemove(),
    )

    from handlers.admin.admin_panel import panel
    await panel(message, state)


@router.message(NewFurnitureStates.photos, F.photo)
async def handle_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos: list[str] = list(data.get("photos", []))

    if len(photos) >= MAX_PHOTOS:
        if not message.media_group_id or data.get("limit_notified_group") != message.media_group_id:
            await state.update_data(limit_notified_group=message.media_group_id)
            await message.answer(
                f"⚠️ Достигнут лимит в {MAX_PHOTOS} фотографий.\n"
                "Нажмите «Завершить добавление», чтобы сохранить мебель."
            )
        return

    file_id = message.photo[-1].file_id
    photos.append(file_id)

    last_group_id = data.get("last_media_group_id")
    await state.update_data(photos=photos, last_media_group_id=message.media_group_id)

    if message.media_group_id is None or message.media_group_id != last_group_id:
        if message.media_group_id:
            await message.answer(
                f"📸 Фотографии из альбома добавлены (всего загружено: {len(photos)}/{MAX_PHOTOS}).\n"
                "Отправьте ещё фото или нажмите «Завершить добавление»."
            )
        else:
            await message.answer(
                f"📸 Фото добавлено ({len(photos)}/{MAX_PHOTOS}).\n"
                "Отправьте ещё фото или нажмите «Завершить добавление»."
            )


@router.message(NewFurnitureStates.photos, F.text.casefold() == "завершить добавление")
async def finish_furniture_creation(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos: list[str] = data.get("photos", [])

    if not photos:
        await message.answer(
            "❗️ Нельзя сохранить мебель без фотографий. Пожалуйста, отправьте хотя бы одно фото."
        )
        return

    description: str = (data.get("description_new_furniture") or "").strip()
    category_name: str = (data.get("category_name") or "").strip()
    country_name: str = (data.get("country_name") or "").strip()
    kitchen_type: str | None = data.get("kitchen_type")

    if kitchen_type and "кух" in category_name.lower():
        prefix = f"[{kitchen_type}]"
        if not description.startswith(prefix):
            description = f"{prefix} {description}".strip()

    furniture = await crud.create_furniture(
        description=description,
        category=category_name,
        country=country_name,
    )

    if furniture is None:
        await message.answer("❌ Не удалось сохранить мебель в базу данных. Попробуйте ещё раз.")
        return

    await save_photos_and_notify(
        message=message,
        state=state,
        furniture_id=furniture.id,
        photos=photos,
        category_name=category_name,
        country_name=country_name,
        description=description,
    )


async def save_photos_and_notify(
    message: Message,
    state: FSMContext,
    furniture_id: int,
    photos: list[str],
    category_name: str,
    country_name: str,
    description: str,
) -> None:
    is_saved = await crud.add_photos_to_furniture(
        furniture_id=furniture_id,
        photos=photos,
    )

    if not is_saved:
        await message.answer("⚠️ Мебель создана, но возникла ошибка при сохранении фотографий.")
        return

    await state.clear()
    await send_success_summary(
        message=message,
        category_name=category_name,
        country_name=country_name,
        description=description,
        photos_count=len(photos),
    )


async def send_success_summary(
    message: Message,
    category_name: str,
    country_name: str,
    description: str,
    photos_count: int,
) -> None:
    
    kitchen = next(
        (k for k in ("Прямая", "Угловая") if description.startswith(f"[{k}]")),
        "Не указан",
    )
    country = {"RU": "🇷🇺 Россия", "TR": "🇹🇷 Турция"}.get(country_name, "Не указана")
    summary = (
        "🎉 <b>Мебель успешно добавлена!</b>\n\n"
        f"• Категория: {html.quote(category_name)}\n"
        f"• Тип кухни: {kitchen}\n"
        f"• Страна: {country}\n"
        f"• Фотографий: {photos_count}\n\n"
        f"📄 <b>Описание:</b>\n{description}"
    )
    await message.answer(
        summary,
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove(),
    )


@router.message(NewFurnitureStates.photos, ~CommandStart())
async def invalid_photo_input(message: Message) -> None:
    await message.answer(
        "⚠️ Отправьте фотографию (не файлом) или нажмите "
        "«Завершить добавление» или «Отменить»."
    )