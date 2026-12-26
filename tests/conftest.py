import os
import tempfile
from pathlib import Path

import pytest_asyncio

_TMP_DIR = tempfile.TemporaryDirectory()
_TEST_DB = Path(_TMP_DIR.name) / "test.db"

os.environ["BOT_TOKEN"] = "111111:" + "A" * 35
os.environ["ADMIN_IDS"] = "111"
os.environ["ORDER_CONTACTS"] = "+7 999 000-00-00"
os.environ["WHATSAPP_URL"] = "https://wa.me/79990000000"
os.environ["TELEGRAM_URL"] = "https://t.me/test_bot"
os.environ["INSTAGRAM_URL"] = "https://www.instagram.com/test/"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TEST_DB.as_posix()}"

from database.crud import CrudFurniture  # noqa: E402
from database.models import Base  # noqa: E402
from database.seed import CATEGORIES  # noqa: E402
from database.session import engine  # noqa: E402


@pytest_asyncio.fixture(autouse=True)
async def clean_database():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    crud = CrudFurniture()
    for name, category_type in CATEGORIES:
        await crud.add_category(name, category_type)

    yield
    await engine.dispose()
