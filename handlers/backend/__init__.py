from aiogram import Router

from . import categories, info, products, start

user_router = Router(name="user")
user_router.include_router(start.router)
user_router.include_router(info.router)
user_router.include_router(categories.router)
user_router.include_router(products.router)
