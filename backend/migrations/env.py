import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import create_engine, pool

from alembic import context

# Добавляем каталог backend в sys.path, чтобы импортировать пакет app
# (alembic запускается из backend/, но пакет app виден только отсюда).
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import settings  # noqa: E402
from app.db.session import Base  # noqa: E402
# Импортируем все модели, чтобы они зарегистрировались в Base.metadata
# и autogenerate увидел таблицы.
from app import models  # noqa: E402,F401

# Alembic Config object — доступ к значениям в .ini файле.
config = context.config

# Интерпретация config файла для логирования.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# MetaData моделей для поддержки 'autogenerate'.
target_metadata = Base.metadata


def _build_engine():
    """Создаёт engine из .env через connect_args.

    Параметры передаём не через URL (в configparser/URI аутентификация по
    паролю в psycopg3 3.3.x не проходит), а через connect_args — как в
    основном приложении (app/db/session.py).
    """
    return create_engine(
        "postgresql+psycopg://",
        connect_args=settings.database_connect_args,
        poolclass=pool.NullPool,
    )


def run_migrations_offline() -> None:
    """Запуск миграций в 'offline' режиме: генерируем SQL без подключения к БД."""
    context.configure(
        url=str(settings.database_url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Запуск миграций в 'online' режиме: через живое подключение к БД."""
    connectable = _build_engine()

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
