import logging
from html import escape

from aiogram import html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)

from database.models import Furniture
from settings.config import settings
from utils.formatting import COUNTRY_NAMES, KITCHEN_EMOJI, split_kitchen_prefix


def _link(url: str, label: str) -> str:
    if not url:
        return "не указан"
    return f'<a href="{escape(url, quote=True)}">{label}</a>'


async def send_card(
    message: Message, item: Furniture, back_data: str
) -> None:
    photos = item.photos[:10]

    try:
        if len(photos) == 1:
            await message.answer_photo(photo=photos[0].file_id)
        elif len(photos) > 1:
            media = [
                InputMediaPhoto(media=photo.file_id) for photo in photos
            ]
            await message.answer_media_group(media=media)  # type: ignore[arg-type]
    except TelegramBadRequest:
        logging.warning(
            "Не удалось отправить фото товара %s", item.id, exc_info=True
        )

    country = COUNTRY_NAMES.get(item.country_origin, "Не указана")
    date = (
        item.created_at.strftime("%d.%m.%Y")
        if item.created_at
        else "Не указана"
    )

    kitchen_type, description = split_kitchen_prefix(item.description)
    kitchen_line = (
        f"{KITCHEN_EMOJI.get(kitchen_type, '')} "
        f"<b>Тип кухни:</b> {kitchen_type}\n"
        if kitchen_type
        else ""
    )

    text = (
        f"🛋 <b>Категория:</b> {html.quote(item.category_name)}\n\n"
        f"📝 <b>Описание:</b> {html.quote(description)}\n\n"
        f"{kitchen_line}"
        f"🌍 <b>Страна:</b> {country}\n"
        f"📅 <b>Дата добавления:</b> {date}\n\n"
        f"📞 <b>Для заказа:</b> "
        f"{html.quote(settings.order_contacts) or 'Не указаны'}\n"
        f"💬 <b>WhatsApp:</b> "
        f"{_link(settings.whatsapp_url, 'Написать')}\n"
        f"✈️ <b>Telegram:</b> "
        f"{_link(settings.telegram_url, 'Написать')}\n"
        f"📸 <b>Instagram:</b> "
        f"{_link(settings.instagram_url, 'Открыть профиль')}"
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=back_data,
            )
        ]]
    )
    await message.answer(text, reply_markup=keyboard)
