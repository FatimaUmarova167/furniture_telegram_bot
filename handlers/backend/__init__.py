from aiogram import Router

from . import categories, start

user_router = Router(name="user")
user_router.include_router(start.router)
user_router.include_router(categories.router)