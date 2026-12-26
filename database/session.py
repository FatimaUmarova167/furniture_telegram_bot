from pathlib import Path

from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from settings.config import settings

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database.db"

DB_URL = (
    settings.database_url
    or f"sqlite+aiosqlite:///{DB_PATH.as_posix()}"
)

engine = create_async_engine(DB_URL)


@event.listens_for(engine.sync_engine, "connect")
def _enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


Session = async_sessionmaker(engine, expire_on_commit=False)
