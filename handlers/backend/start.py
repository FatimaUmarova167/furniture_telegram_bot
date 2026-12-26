from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboard.callbacks import MenuCB
from keyboard.main_menu import main_menu
from services import Services
from settings.config import settings

router = Router(name="start")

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


async def show_main_menu(
    message: Message, services: Services, edit: bool = False
) -> None:
    categories = await services.catalog.get_categories()
    keyboard = main_menu(categories)

    if edit and message.text is not None:
        if message.text == WELCOME_TEXT:
            return
        try:
            await message.edit_text(WELCOME_TEXT, reply_markup=keyboard)
            return
        except TelegramBadRequest:
            pass
    await message.answer(WELCOME_TEXT, reply_markup=keyboard)


async def reset_menu_state(message: Message, state: FSMContext) -> None:
    previous_state = await state.get_state()
    await state.clear()
    if previous_state is not None:
        await message.answer(
            "Действие отменено.", reply_markup=ReplyKeyboardRemove()
        )


@router.message(CommandStart())
async def cmd_start(
    message: Message, state: FSMContext, services: Services
) -> None:
    await reset_menu_state(message, state)
    user = message.from_user
    if user is None:
        return

    await services.catalog.register_user(
        telegram_id=user.id,
        username=user.username,
        firstname=user.first_name,
        lastname=user.last_name,
        is_admin=user.id in settings.admin_ids,
    )
    await show_main_menu(message, services)


@router.callback_query(MenuCB.filter(F.action == "main"))
async def return_to_main(
    callback: CallbackQuery, state: FSMContext, services: Services
) -> None:
    await callback.answer()
    if isinstance(callback.message, Message):
        await reset_menu_state(callback.message, state)
        await show_main_menu(callback.message, services, edit=True)
