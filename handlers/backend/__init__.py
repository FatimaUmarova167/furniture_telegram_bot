from aiogram import Router

from services.middleware import register_services

from . import categories, info, products, start

user_router = Router(name="user")

for child_router in (
    start.router,
    info.router,
    categories.router,
    products.router,
):
    register_services(child_router)
    user_router.include_router(child_router)
