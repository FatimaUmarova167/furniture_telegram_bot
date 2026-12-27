from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from database.crud import CrudFurniture
from keyboard.callbacks import MenuCB
from keyboard.main_menu import main_menu, back_menu
from settings.config import ADMIN_IDS
from settings import config
from .card import contacts_text

router = Router(name="start")
crud = CrudFurniture()

WELCOME_TEXT = (
    "🌟 <b>Добро пожаловать в наш мебельный бот!</b> 🌟\n\n"
    "🛋 Здесь вы найдёте стильную и качественную мебель для любого интерьера.\n\n"
    "📂 <b>Наш каталог включает:</b>\n"
    "• Спальни и матрасы\n"
    "• Кухонные гарнитуры\n"
    "• Мягкую мебель\n"
    "• Столы и стулья\n"
    "• Тумбы и комоды\n"
    "• Шкафы-купе и гардеробные\n\n"
    "🛒 <b>Как сделать заказ:</b>\n"
    "1. Выберите категорию мебели\n"
    "2. Просмотрите модели\n"
    "3. Свяжитесь с нами для заказа\n\n"
    "💬 <i>Для оформления заказа потребуется ваше имя и номер телефона</i>\n"
    "🔄 <i>В любой момент можно вернуться в главное меню</i>\n\n"
    "👇 <b>Выберите категорию из меню ниже:</b>"
)


async def show_main_menu(message: Message, edit: bool = False) -> None:
    categories = await crud.get_categories()
    keyboard = main_menu(categories)

    if edit and message.text is not None:
        try:
            await message.edit_text(WELCOME_TEXT, reply_markup=keyboard)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).casefold():
                await message.answer(WELCOME_TEXT, reply_markup=keyboard)
    else:
        await message.answer(WELCOME_TEXT, reply_markup=keyboard)


async def reset_menu_state(message: Message, state: FSMContext) -> None:
    previous_state = await state.get_state()
    await state.clear()
    if previous_state is not None:
        await message.answer(
            "Действие отменено.", reply_markup=ReplyKeyboardRemove()
        )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await reset_menu_state(message, state)
    user = message.from_user
    if user is None:
        return

    await crud.register_user(
        telegram_id=user.id,
        username=user.username,
        firstname=user.first_name,
        lastname=user.last_name,
        is_admin=user.id in ADMIN_IDS,
    )
    await show_main_menu(message)


@router.callback_query(MenuCB.filter(F.action == "main"))
async def return_to_main(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if isinstance(callback.message, Message):
        await reset_menu_state(callback.message, state)
        await show_main_menu(callback.message, edit=True)


@router.callback_query(
    MenuCB.filter(F.action == "settings"),
    ~F.from_user.id.in_(ADMIN_IDS),
)
async def deny_settings(callback: CallbackQuery) -> None:
    await callback.answer("Доступ закрыт", show_alert=True)

@router.callback_query(MenuCB.filter(F.action.in_({"about", "cooperation"})))
async def information(callback: CallbackQuery, callback_data: MenuCB,
                      state: FSMContext) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    await reset_menu_state(callback.message, state)
    if callback_data.action == "about":
        title = "ℹ️ <b>О компании / Контакты</b>"
        description = config.ABOUT_TEXT or "Информация о компании пока не указана."
    else:
        title = "🤝 <b>Сотрудничество</b>"
        description = config.COOPERATION_TEXT or "Информация о сотрудничестве пока не указана."

    text = f"{title}\n\n{html.quote(description)}\n\n{contacts_text()}"
    try:
        await callback.message.edit_text(text, reply_markup=back_menu())
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).casefold():
            await callback.message.answer(text, reply_markup=back_menu())