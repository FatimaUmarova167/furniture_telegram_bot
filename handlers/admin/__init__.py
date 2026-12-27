from aiogram import Router

from .admin_panel import guard, router as panel_router
from .new_furniture_steps import router as steps_router

admin_router = Router(name="admin")
admin_router.include_router(panel_router)

# Та же защита для шагов добавления мебели
steps_router.message.middleware(guard)
steps_router.callback_query.middleware(guard)
admin_router.include_router(steps_router)

from .new_furniture_handler import router as new_furniture_router

new_furniture_router.message.middleware(guard)
new_furniture_router.callback_query.middleware(guard)
admin_router.include_router(new_furniture_router)

from .remove_furniture import router as remove_furniture_router

remove_furniture_router.message.middleware(guard)
remove_furniture_router.callback_query.middleware(guard)
admin_router.include_router(remove_furniture_router)