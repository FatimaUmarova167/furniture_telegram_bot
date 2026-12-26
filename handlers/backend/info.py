from html import escape

from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from keyboard.callbacks import MenuCB
from settings.config import (
    INSTAGRAM_URL,
    ORDER_CONTACTS,
    TELEGRAM_URL,
    WHATSAPP_URL,
)

router = Router(name="info")


def _link(url: str, label: str) -> str:
    if not url:
        return ""
    return f'<a href="{escape(url, quote=True)}">{label}</a>'


def _contacts_block() -> str:
    lines = []
    if ORDER_CONTACTS:
        lines.append(f"📞 Телефон: {html.quote(ORDER_CONTACTS)}")
    if WHATSAPP_URL:
        lines.append(
            f"💬 WhatsApp: {_link(WHATSAPP_URL, 'Написать в WhatsApp')}"
        )
    if TELEGRAM_URL:
        lines.append(
            f"✈️ Telegram: {_link(TELEGRAM_URL, 'Написать в Telegram')}"
        )
    if INSTAGRAM_URL:
        lines.append(
            f"📸 Instagram: {_link(INSTAGRAM_URL, 'Открыть профиль')}"
        )
    return "\n".join(lines) if lines else "Контакты для связи уточняются."


def _back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=MenuCB(action="main").pack(),
            )
        ]]
    )


ABOUT_TEXT = (
    "🏢 <b>О компании</b>\n\n"
    "Мы подбираем качественную мебель для дома и офиса: "
    "спальни, кухни, мягкую мебель, столы, шкафы и матрасы.\n\n"
    "🛒 <b>Как сделать заказ:</b>\n"
    "1. Выберите категорию в главном меню\n"
    "2. Посмотрите фотографии и описание\n"
    "3. Свяжитесь с нами удобным способом\n\n"
    "📞 <b>Контакты:</b>\n{contacts}"
)

COOPERATION_TEXT = (
    "🤝 <b>Сотрудничество</b>\n\n"
    "Мы открыты к сотрудничеству с дизайнерами интерьеров, "
    "строительными компаниями и мебельными салонами.\n\n"
    "Если у вас есть предложение или вы хотите стать нашим партнёром — "
    "напишите нам:\n{contacts}"
)


async def _show(callback: CallbackQuery, text: str) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    try:
        await callback.message.edit_text(text, reply_markup=_back_kb())
    except TelegramBadRequest:
        await callback.message.answer(text, reply_markup=_back_kb())


@router.callback_query(MenuCB.filter(F.action == "about"))
async def about(callback: CallbackQuery) -> None:
    await _show(callback, ABOUT_TEXT.format(contacts=_contacts_block()))


@router.callback_query(MenuCB.filter(F.action == "cooperation"))
async def cooperation(callback: CallbackQuery) -> None:
    await _show(callback, COOPERATION_TEXT.format(contacts=_contacts_block()))
