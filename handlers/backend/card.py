import os
from html import escape, unescape

from aiogram.types import Message, InputMediaPhoto

from database.models import Furniture
from settings import config


async def send_card(message: Message, item: Furniture) -> None:

    # Получаем максимум 10 фотографий
    photos = item.photos[:10]

    # Если фотография одна
    if len(photos) == 1:
        await message.answer_photo(photo=photos[0].file_id)

    # Если фотографий несколько
    elif len(photos) > 1:
        media = []

        for photo in photos:
            media.append(InputMediaPhoto(media=photo.file_id))

        await message.answer_media_group(media=media)

    # Названия стран
    countries = {
        "RU": "Россия",
        "TR": "Турция",
    }

    country = countries.get(item.country_origin, "Не указана")

    # Форматируем дату
    date = (
        item.created_at.strftime("%d.%m.%Y")
        if item.created_at else "Не указана"
    )

    # Получаем контакты из настроек
    contacts = getattr(config, "ORDER_CONTACTS", None) or os.getenv(
        "ORDER_CONTACTS", ""
        )
    instagram = getattr(config, "INSTAGRAM_URL", None) or os. getenv(
        "INSTAGRAM_URL", ""
    )

    category = escape(item.category_name)
    description = escape(unescape(item.description))

    # Формируем текст карточки
    text = (
        f"🛋 <b>Категория:</b> {category}\n\n"
        f"📝 <b>Описание:</b> {description}\n\n"
        f"🌍 <b>Страна:</b> {country}\n"
        f"📅 <b>Дата добавления:</b> {date}\n\n"
        f"📞 <b>Для заказа:</b> {escape(contacts) or 'Не указаны'}\n"
        f"📸 <b>Instagram:</b> {escape(instagram) or 'Не указан'}"
    )

    # Отправляем текст карточки пользователю
    await message.answer(text, parse_mode="HTML")



