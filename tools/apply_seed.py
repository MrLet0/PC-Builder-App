"""Применяет catalog_seed.sql к локальной БД."""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))
os.chdir(BACKEND_ROOT)

from app.core.config import settings
from sqlalchemy import create_engine

# psycopg 3.3.x: пароль из URL-строки не проходит, используем connect_args
engine = create_engine(
    "postgresql+psycopg://",
    connect_args=settings.database_connect_args,
)

seed_path = PROJECT_ROOT / "data" / "db" / "catalog_seed_merged.sql"
sql = seed_path.read_text(encoding="utf-8")

# INSERT'ы в seed не идемпотентны (нет ON CONFLICT), поэтому перед применением
# каталог полностью пересоздаётся: иначе повторный запуск плодит дубликаты,
# а id уходят вразнос. На таблицы каталога нет внешних FK, поэтому TRUNCATE
# безопасен; сборка хранит component_id как обычный Integer, и при наличии
# сборок их ссылки станут невалидными — предупреждаем об этом.
CATALOG_TABLES = [
    "cpu", "gpu", "motherboard", "ram", "storage",
    "psu", "pc_case", "air_cooler", "aio_cooler",
]

with engine.begin() as conn:
    builds = conn.exec_driver_sql("SELECT count(*) FROM builds").scalar()
    if builds:
        print(
            f"ВНИМАНИЕ: в БД {builds} сборок(и). После пересоздания каталога "
            "их component_id перестанут указывать на существующие позиции."
        )
    conn.exec_driver_sql(
        "TRUNCATE " + ", ".join(f"public.{t}" for t in CATALOG_TABLES)
        + " RESTART IDENTITY CASCADE"
    )
    # Используем exec_driver_sql, чтобы SQLAlchemy не интерпретировал % в JSON
    # как bind-параметры.
    conn.exec_driver_sql(sql)
    print("Seed применён успешно.")
