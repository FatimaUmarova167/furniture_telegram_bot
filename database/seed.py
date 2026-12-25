from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

DB_URL = "sqlite+aiosqlite:///furniture.db"

engine = create_async_engine(DB_URL)
Session = async_sessionmaker(engine, expire_on_commit=False)