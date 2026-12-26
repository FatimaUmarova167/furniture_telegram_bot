from aiogram import Router

from .admin_panel import router as panel_router
from .new_furniture_steps import router as furniture_steps_router

admin_router = Router(name="admin")
admin_router.include_router(panel_router)
admin_router.include_router(furniture_steps_router)
