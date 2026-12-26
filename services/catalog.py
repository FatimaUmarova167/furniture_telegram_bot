from database.crud import CrudFurniture
from utils.formatting import KITCHEN_TYPES


class CatalogService:
    def __init__(self, crud: CrudFurniture) -> None:
        self._crud = crud

    async def register_user(
        self, telegram_id, username, firstname, lastname, is_admin=False
    ):
        await self._crud.register_user(
            telegram_id, username, firstname, lastname, is_admin=is_admin
        )

    async def get_categories(self):
        return await self._crud.get_categories()

    async def get_category(self, category_id):
        return await self._crud.get_category(category_id)

    async def add_category(self, name, category_type, description=None):
        return await self._crud.add_category(name, category_type, description)

    async def get_categories_with_furniture_count(self):
        return await self._crud.get_categories_with_furniture_count()

    async def get_furniture_list(
        self, category_id, country=None, kitchen_type=None
    ):
        return await self._crud.get_furniture_list(
            category_id, country=country, kitchen_type=kitchen_type
        )

    async def get_furniture(self, furniture_id):
        return await self._crud.get_furniture(furniture_id)

    async def get_photos(self, furniture_id):
        return await self._crud.get_photos(furniture_id)

    async def create_furniture_with_photos(
        self, description, category, country, photos
    ):
        return await self._crud.create_furniture_with_photos(
            description=description,
            category=category,
            country=country,
            photos=photos,
        )

    async def delete_furniture(self, furniture_id):
        return await self._crud.delete_furniture(furniture_id)

    @staticmethod
    def build_description(text: str, kitchen_type: str | None = None) -> str:
        if kitchen_type and kitchen_type in KITCHEN_TYPES:
            return f"[{kitchen_type}] {text}"
        return text
