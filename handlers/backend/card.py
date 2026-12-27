from html import escape, unescape

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message, InputMediaPhoto

from database.crud import CrudFurniture
from database.models import Furniture
from settings import config


def contacts_text() -> str:
    return (
        f"📞 <b>Для заказа:</b> {escape(config.ORDER_CONTACTS) or 'Не указаны'}\n"
        f"💬 <b>WhatsApp:</b> {escape(config.WHATSAPP_URL) or 'Не указан'}\n"
        f"✈️ <b>Telegram:</b> {escape(config.TELEGRAM_URL) or 'Не указан'}\n"
        f"📸 <b>Instagram:</b> {escape(config.INSTAGRAM_URL) or 'Не указан'}"
    )


async def send_card(message: Message, item: Furniture, category_type=None) -> None:
    # Получаем максимум 10 фотографий
    photos = item.photos[:10]

    try:
        if len(photos) == 1:
            await message.answer_photo(photo=photos[0].file_id)
        elif len(photos) > 1:
            media = [InputMediaPhoto(media=photo.file_id) for photo in photos]
            await message.answer_media_group(media=media)
    except TelegramBadRequest:
        # Даже если file_id недоступен, показываем текст карточки.
        await message.answer("⚠️ Фотографии товара временно недоступны.")

    countries = {"RU": "Россия", "TR": "Турция"}
    country = countries.get(item.country_origin, "Не указана")

    date = (
        item.created_at.strftime("%d.%m.%Y")
        if item.created_at else "Не указана"
    )

    description = unescape(item.description)

    # Тип распознаём только у кухонной категории и только один раз.
    if category_type is None:
        categories = await CrudFurniture().get_categories()
        category_type = next((c.type for c in categories
                              if c.name == item.category_name), None)

    kitchen = ""
    if category_type == "kitchen":
        for name, emoji in (("Прямая", "📏"), ("Угловая", "📐")):
            if description.startswith(f"[{name}] "):
                kitchen = f"{emoji} <b>Тип кухни:</b> {name}\n"
                description = description.removeprefix(f"[{name}] ")
                break

    text = (
        f"🛋 <b>Категория:</b> {escape(item.category_name)}\n\n"
        f"📝 <b>Описание:</b> {escape(description)}\n\n"
        f"{kitchen}"
        f"🌍 <b>Страна:</b> {country}\n"
        f"📅 <b>Дата добавления:</b> {date}\n\n"
        f"{contacts_text()}"
    )
    await message.answer(text, parse_mode="HTML")