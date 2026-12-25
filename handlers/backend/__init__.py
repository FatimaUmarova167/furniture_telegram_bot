from aiogram import Router

from . import start

user_router = Router(name="user")
user_router.include_router(start.router)