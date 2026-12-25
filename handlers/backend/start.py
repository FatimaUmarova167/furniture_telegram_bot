from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from database.crud import CrudFurniture
from keyboard.callbacks import MenuCB
from keyboard.main_menu import main_menu
from settings.config import ADMIN_IDS

router = Router(name="start")
crud = CrudFurniture()

WELCOME_TEXT = (
    "👋 <b>Добро пожаловать в мебельный каталог!</b>\n\n"
    "🛋️ Выберите интересующую вас категорию."
)


async def show_main_menu(message: Message, edit: bool = False) -> None:
    categories = await crud.get_categories()
    keyboard = main_menu(categories)

    if edit and message.text is not None:
        await message.edit_text(WELCOME_TEXT, reply_markup=keyboard)
    else:
        await message.answer(WELCOME_TEXT, reply_markup=keyboard)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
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
async def return_to_main(callback: CallbackQuery) -> None:
    await callback.answer()
    if isinstance(callback.message, Message):
        await show_main_menu(callback.message, edit=True)


@router.callback_query(
    MenuCB.filter(F.action == "settings"),
    ~F.from_user.id.in_(ADMIN_IDS),
)
async def deny_settings(callback: CallbackQuery) -> None:
    await callback.answer("Доступ закрыт", show_alert=True)