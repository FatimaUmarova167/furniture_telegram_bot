from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import Router
from aiogram.dispatcher.middlewares.base import BaseMiddleware
from aiogram.types import TelegramObject

from services import Services, services


class ServicesMiddleware(BaseMiddleware):
    def __init__(self, container: Services | None = None) -> None:
        self._services = container or services

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["services"] = self._services
        return await handler(event, data)


def register_services(
    router: Router, container: Services | None = None
) -> None:
    middleware = ServicesMiddleware(container)
    router.message.outer_middleware(middleware)
    router.callback_query.outer_middleware(middleware)
