import pytest

from database.crud import CrudFurniture
from services import create_services
from utils.formatting import shorten, split_kitchen_prefix


async def test_seed_and_service_description():
    service = create_services()
    categories = await service.catalog.get_categories()
    assert [category.name for category in categories] == [
        "Спальная мебель",
        "Кухонная мебель",
        "Мягкая мебель",
        "Столы и стулья",
        "Тумбы и комоды",
        "Матрасы",
        "Кровати",
        "Шкафы",
    ]
    assert (
        service.catalog.build_description("Текст", "Прямая")
        == "[Прямая] Текст"
    )
    assert service.catalog.build_description("Текст") == "Текст"


def test_formatting_helpers():
    assert split_kitchen_prefix("[Угловая] Шкаф") == ("Угловая", "Шкаф")
    assert split_kitchen_prefix("Шкаф") == (None, "Шкаф")
    assert shorten("a" * 50, limit=10) == "a" * 9 + "…"


async def test_atomic_furniture_save_and_cascade_delete():
    crud = CrudFurniture()
    categories = {c.name: c for c in await crud.get_categories()}
    kitchen = categories["Кухонная мебель"]

    item = await crud.create_furniture_with_photos(
        "[Прямая] Диван <x>", kitchen.name, "RU", ["f1", "f2"]
    )
    assert item is not None and item.id
    assert await crud.get_photos(item.id) == ["f1", "f2"]
    assert item.description == "[Прямая] Диван <x>"

    counts = await crud.get_categories_with_furniture_count()
    assert dict((c.name, count) for c, count in counts)[kitchen.name] == 1

    assert await crud.delete_furniture(item.id) is True
    assert await crud.get_furniture(item.id) is None
    assert await crud.get_photos(item.id) == []
    assert await crud.delete_furniture(item.id) is False


async def test_duplicate_category_and_foreign_key():
    crud = CrudFurniture()
    with pytest.raises(ValueError):
        await crud.add_category("кухонная мебель", "kitchen")
    assert await crud.create_furniture("x", "Нет категории", "RU") is None


async def test_register_user_and_admin_flag():
    crud = CrudFurniture()
    await crud.register_user(999, "user", "Имя", "Фамилия")
    assert await crud.is_admin(999) is False
    await crud.register_user(999, "user", "Имя", "Фамилия", is_admin=True)
    assert await crud.is_admin(999) is True
