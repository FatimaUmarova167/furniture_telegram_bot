from aiogram import Router

from .admin_panel import guard, router as panel_router
from .delete_furniture_handler import router as delete_furniture_router
from .new_furniture_handler import router as new_furniture_router
from .new_furniture_steps import router as steps_router

admin_router = Router(name="admin")

for child_router in (
    panel_router,
    steps_router,
    new_furniture_router,
    delete_furniture_router,
):
    child_router.message.middleware(guard)
    child_router.callback_query.middleware(guard)
    admin_router.include_router(child_router)
