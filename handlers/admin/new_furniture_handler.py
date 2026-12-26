from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove

from services import Services
from states.states import NewFurnitureStates
from utils.formatting import COUNTRY_TITLES, split_kitchen_prefix

from .admin_panel import panel

router = Router(name="new_furniture")

MAX_PHOTOS = 10
CANCEL_WORDS = {"отменить", "отмена"}
LIMIT_REACHED_TEXT = (
    f"⚠️ Достигнут лимит в {MAX_PHOTOS} фотографий.\n"
    "Нажмите «Завершить добавление», чтобы сохранить мебель."
)


def _photos_added_text(count: int, album: bool = False) -> str:
    if album:
        prefix = (
            "📸 Фотографии из альбома добавлены "
            f"(всего загружено: {count}/{MAX_PHOTOS})."
        )
    else:
        prefix = f"📸 Фото добавлено ({count}/{MAX_PHOTOS})."
    if count >= MAX_PHOTOS:
        tail = (
            f"⚠️ Достигнут лимит в {MAX_PHOTOS} фотографий.\n"
            "Нажмите «Завершить добавление», чтобы сохранить мебель."
        )
    else:
        tail = "Отправьте ещё фото или нажмите «Завершить добавление»."
    return f"{prefix}\n{tail}"


@router.message(NewFurnitureStates.photos, F.text.casefold().in_(CANCEL_WORDS))
async def cancel_and_return_to_admin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Добавление мебели отменено. Вы вернулись в панель администратора.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await panel(message, state)


@router.message(NewFurnitureStates.photos, F.photo)
async def handle_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos: list[str] = list(data.get("photos", []))
    group_id = message.media_group_id
    if not message.photo:
        return

    if len(photos) >= MAX_PHOTOS:
        if group_id is None:
            await message.answer(LIMIT_REACHED_TEXT)
        elif data.get("limit_notified_group") != group_id:
            await state.update_data(limit_notified_group=group_id)
            album_notice_shown = (
                data.get("album_group_id") == group_id
                and data.get("album_notice_id") is not None
            )
            if not album_notice_shown:
                await message.answer(LIMIT_REACHED_TEXT)
        return

    photos.append(message.photo[-1].file_id)
    await state.update_data(photos=photos)
    count = len(photos)

    if group_id is None:
        await message.answer(_photos_added_text(count))
        return

    notice_id = data.get("album_notice_id")
    if data.get("album_group_id") == group_id and notice_id is not None:
        if message.bot is not None:
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=notice_id,
                    text=_photos_added_text(count, album=True),
                )
            except TelegramBadRequest:
                pass
        return

    notice = await message.answer(_photos_added_text(count, album=True))
    notice_id = getattr(notice, "message_id", None)
    await state.update_data(
        album_group_id=group_id,
        album_notice_id=notice_id,
    )


@router.message(
    NewFurnitureStates.photos,
    F.text.casefold() == "завершить добавление",
)
async def finish_furniture_creation(
    message: Message, state: FSMContext, services: Services
) -> None:
    data = await state.get_data()
    photos: list[str] = data.get("photos", [])

    if not photos:
        await message.answer(
            "❗️ Нельзя сохранить мебель без фотографий. "
            "Пожалуйста, отправьте хотя бы одно фото."
        )
        return

    description = (data.get("description") or "").strip()
    category_name = (data.get("category_name") or "").strip()
    country_code = (data.get("country_code") or "").strip()

    furniture = await services.catalog.create_furniture_with_photos(
        description=description,
        category=category_name,
        country=country_code,
        photos=photos,
    )

    if furniture is None:
        await message.answer(
            "❌ Не удалось сохранить мебель в базу данных. Попробуйте ещё раз."
        )
        return

    await state.clear()
    await send_success_summary(
        message=message,
        category_name=category_name,
        country_code=country_code,
        description=description,
        photos_count=len(photos),
    )


async def send_success_summary(
    message: Message,
    category_name: str,
    country_code: str,
    description: str,
    photos_count: int,
) -> None:
    kitchen_type, description = split_kitchen_prefix(description)
    country = COUNTRY_TITLES.get(country_code, "Не указана")
    summary = (
        "🎉 <b>Мебель успешно добавлена!</b>\n\n"
        f"• Категория: {html.quote(category_name)}\n"
        f"• Тип кухни: {kitchen_type or 'Не указан'}\n"
        f"• Страна: {country}\n"
        f"• Фотографий: {photos_count}\n\n"
        f"📄 <b>Описание:</b>\n{html.quote(description)}"
    )
    await message.answer(summary, reply_markup=ReplyKeyboardRemove())


@router.message(NewFurnitureStates.photos, ~CommandStart())
async def invalid_photo_input(message: Message) -> None:
    await message.answer(
        "⚠️ Отправьте фотографию (не файлом) или нажмите "
        "«Завершить добавление» или «Отменить»."
    )
