from aiogram import Router

from .admin_panel import router as panel_router

admin_router = Router(name="admin")
admin_router.include_router(panel_router)