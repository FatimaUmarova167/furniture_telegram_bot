from aiogram.filters.callback_data import CallbackData


class MenuCB(CallbackData, prefix="menu"):
    action: str  # main, about, cooperation, settings


class CategoryCB(CallbackData, prefix="category"):
    category_id: int


class CountryCB(CallbackData, prefix="country"):
    category_id: int
    country: str  # RU или TR


class KitchenTypeCB(CallbackData, prefix="kitchen"):
    category_id: int
    kitchen_type: str  # Прямая или Угловая


class PageCB(CallbackData, prefix="page"):
    category_id: int
    page: int
    country: str
    kitchen_type: str


class FurnitureCB(CallbackData, prefix="furniture"):
    furniture_id: int
    category_id: int
    page: int
    country: str
    kitchen_type: str


class CategoryTypeCB(CallbackData, prefix="category_type"):
    category_type: str  # country, kitchen, none


class AdminCB(CallbackData, prefix="admin"):
    # menu, add_category, add_furniture, delete_furniture,
    # delete_category, delete_item, delete_confirm
    action: str
    category_id: int
    furniture_id: int
