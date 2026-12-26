from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.enums import ParseMode
from aiogram.methods import AnswerCallbackQuery, EditMessageText, SendMessage
from aiogram.types import (
    CallbackQuery,
    Chat,
    InlineKeyboardMarkup,
    Message,
    PhotoSize,
    Update,
    User,
)

from handlers.admin import admin_router
from handlers.backend import user_router
from settings.config import settings

ADMIN_ID = 111
USER_ID = 555

_DISPATCHER: Dispatcher | None = None


def _get_dispatcher() -> Dispatcher:
    global _DISPATCHER
    if _DISPATCHER is None:
        _DISPATCHER = Dispatcher()
        _DISPATCHER.include_routers(admin_router, user_router)
    return _DISPATCHER


class FakeSession(BaseSession):
    def __init__(self) -> None:
        super().__init__()
        self.requests = []

    async def make_request(self, bot, method, timeout=None):
        self.requests.append(method)
        if type(method).__name__ == "GetMe":
            return User(id=bot.id, is_bot=True, first_name="TestBot")
        return True

    async def stream_content(self, *args, **kwargs):
        if False:
            yield b""

    async def close(self) -> None:
        pass


class BotCase:
    def __init__(self) -> None:
        self.session = FakeSession()
        self.bot = Bot(
            token=settings.bot_token,
            session=self.session,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        self.dp = _get_dispatcher()
        self.dp.fsm.storage.storage.clear()
        self.update_id = 0

    def clear(self) -> None:
        self.session.requests.clear()

    def next_id(self) -> int:
        self.update_id += 1
        return self.update_id

    async def msg(self, user_id: int, text: str) -> None:
        message = Message(
            message_id=1,
            date=datetime.now(),
            chat=Chat(id=user_id, type="private"),
            from_user=User(id=user_id, is_bot=False, first_name="Test"),
            text=text,
        ).as_(self.bot)
        await self.dp.feed_update(
            self.bot, Update(update_id=self.next_id(), message=message)
        )

    async def photo(self, user_id: int) -> None:
        message = Message(
            message_id=1,
            date=datetime.now(),
            chat=Chat(id=user_id, type="private"),
            from_user=User(id=user_id, is_bot=False, first_name="Test"),
            photo=[
                PhotoSize(
                    file_id="test", file_unique_id="u1", width=10, height=10
                )
            ],
        ).as_(self.bot)
        await self.dp.feed_update(
            self.bot, Update(update_id=self.next_id(), message=message)
        )

    async def cb(self, user_id: int, data: str, text: str = "Сообщение"):
        chat = Chat(id=user_id, type="private")
        bot_message = Message(
            message_id=10,
            date=datetime.now(),
            chat=chat,
            from_user=User(id=self.bot.id, is_bot=True, first_name="Bot"),
            text=text,
        ).as_(self.bot)
        callback = CallbackQuery(
            id=str(self.next_id()),
            from_user=User(id=user_id, is_bot=False, first_name="Test"),
            chat_instance=str(user_id),
            message=bot_message,
            data=data,
        ).as_(self.bot)
        await self.dp.feed_update(
            self.bot, Update(update_id=self.next_id(), callback_query=callback)
        )

    def sent_texts(self) -> list[str]:
        return [
            m.text or ""
            for m in self.session.requests
            if isinstance(m, SendMessage)
        ]

    def edited_texts(self) -> list[str]:
        return [
            m.text or ""
            for m in self.session.requests
            if isinstance(m, EditMessageText)
        ]

    def answered(self):
        return [
            m
            for m in self.session.requests
            if isinstance(m, AnswerCallbackQuery)
        ]

    def inline_buttons(self):
        for method in reversed(self.session.requests):
            markup = getattr(method, "reply_markup", None)
            if isinstance(markup, InlineKeyboardMarkup):
                return [b for row in markup.inline_keyboard for b in row]
        return []
