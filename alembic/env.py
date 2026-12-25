import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# Корень проекта в sys.path, чтобы работал `from database.models import Base`
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.models import Base  # noqa: E402


def get_database_url() -> str:
    """URL базы: из settings.py коллеги -> из .env -> дефолт."""
    url = None

    # 1) настройки коллеги (когда settings/settings.py появится)
    try:
        from settings.settings import settings  # type: ignore

        url = getattr(settings, "SYNC_DATABASE_URL", None) or getattr(
            settings, "DB_URL", None
        )
    except (ImportError, AttributeError):
        pass

    # 2) напрямую из .env
    if not url:
        try:
            from dotenv import load_dotenv

            load_dotenv(os.path.join(BASE_DIR, ".env"))
        except ImportError:
            pass
        url = os.getenv("SYNC_DATABASE_URL") or os.getenv("DB_URL")

    # 3) дефолт — если ни настроек, ни .env ещё нет
    if not url:
        url = "sqlite+aiosqlite:///database.db"

    # Alembic синхронный: aiosqlite-драйвер ему не подходит
    if url.startswith("sqlite+aiosqlite://"):
        url = url.replace("sqlite+aiosqlite://", "sqlite://", 1)

    # относительный путь резолвим от корня проекта, а не от текущей директории
    prefix = "sqlite:///"
    if url.startswith(prefix):
        raw = url[len(prefix):]
        if not os.path.isabs(raw):
            raw = os.path.normpath(os.path.join(BASE_DIR, raw))
        url = prefix + raw.replace("\\", "/")

    return url


DB_URL = get_database_url()

config = context.config

from database.session import DB_URL

config.set_main_option("sqlalchemy.url", DB_URL.replace("+aiosqlite", ""))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", DB_URL.replace("+aiosqlite", ""))

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()