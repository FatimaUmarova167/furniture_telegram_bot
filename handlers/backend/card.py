import os
from html import escape, unescape

from aiogram.types import Message, InputMediaPhoto

from database.models import Furniture
from settings import config


async def send_card(message: Message, item: Furniture) -> None:
    # Получаем максимум 10 фотографий
    photos = item.photos[:10]

    if len(photos) == 1:
        await message.answer_photo(photo=photos[0].file_id)
    elif len(photos) > 1:
        media = [InputMediaPhoto(media=photo.file_id) for photo in photos]
        await message.answer_media_group(media=media)

    countries = {"RU": "Россия", "TR": "Турция"}
    country = countries.get(item.country_origin, "Не указана")

    date = (
        item.created_at.strftime("%d.%m.%Y")
        if item.created_at else "Не указана"
    )

    contacts = getattr(config, "ORDER_CONTACTS", None) or os.getenv(
        "ORDER_CONTACTS", "")
    instagram = getattr(config, "INSTAGRAM_URL", None) or os.getenv(
        "INSTAGRAM_URL", "")

    description = unescape(item.description)

    # Тип кухни хранится в начале описания: показываем отдельной строкой
    kitchen = ""
    for name, emoji in (("Прямая", "📏"), ("Угловая", "📐")):
        if description.startswith(f"[{name}] "):
            kitchen = f"{emoji} <b>Тип кухни:</b> {name}\n"
            description = description.removeprefix(f"[{name}] ")

    text = (
        f"🛋 <b>Категория:</b> {escape(item.category_name)}\n\n"
        f"📝 <b>Описание:</b> {escape(description)}\n\n"
        f"{kitchen}"
        f"🌍 <b>Страна:</b> {country}\n"
        f"📅 <b>Дата добавления:</b> {date}\n\n"
        f"📞 <b>Для заказа:</b> {escape(contacts) or 'Не указаны'}\n"
        f"📸 <b>Instagram:</b> {escape(instagram) or 'Не указан'}"
    )
    await message.answer(text, parse_mode="HTML")