import asyncio

from database.crud import CrudFurniture

CATEGORIES = [
    ("Спальная мебель", "country"),
    ("Кухонная мебель", "kitchen"),
    ("Мягкая мебель", "country"),
    ("Столы и стулья", "country"),
    ("Тумбы и комоды", "none"),
    ("Матрасы", "none"),
    ("Кровати", "none"),
    ("Шкафы", "none"),
]


async def main():
    crud = CrudFurniture()
    for name, category_type in CATEGORIES:
        try:
            await crud.add_category(name, category_type)
        except ValueError:
            pass  # уже есть
    print("Категорий в базе:", len(await crud.get_categories()))


if __name__ == "__main__":
    asyncio.run(main())
