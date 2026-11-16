"""Проверяет, что seed-файл заполнил поля корректно."""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))
os.chdir(BACKEND_ROOT)

from app.core.config import settings
from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg://",
    connect_args=settings.database_connect_args,
)

checks = [
    ("gpu", "name", "length_mm", "power_connector", "memory_bandwidth_gbps"),
    ("cpu", "name", "base_clock_ghz"),
    ("ram", "name", "timings"),
    ("storage", "name", "dram", "endurance_tbw"),
    ("psu", "name", "length_mm"),
    ("pc_case", "name", "max_gpu_length_mm", "max_cooler_height_mm", "included_fans_count"),
    ("air_cooler", "name", "max_tdp_watts"),
    ("aio_cooler", "name", "max_tdp_watts"),
]

all_ok = True
for table, name_col, *extra_cols in checks:
    with engine.connect() as conn:
        cols = [name_col] + extra_cols
        rows = conn.execute(
            text(f"SELECT {', '.join(cols)} FROM {table} ORDER BY id LIMIT 3")
        )
        print(f"\n--- {table} ---")
        for row in rows:
            d = dict(row._mapping)
            name = d.pop(name_col)
            missing = [c for c in extra_cols if d.get(c) is None]
            status = "OK" if not missing else f"MISSING: {missing}"
            print(f"  {name}: {status} | {d}")

print("\n--- Проверка image_path ---")
for table, *_ in checks:
    with engine.connect() as conn:
        result = conn.execute(
            text(f"SELECT COUNT(*) FROM {table} WHERE image_path IS NOT NULL")
        )
        total = conn.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        )
        with_filled = result.scalar()
        total_rows = total.scalar()
        print(f"  {table}: {with_filled}/{total_rows} с image_path")

print("\n--- Проверка цены и отсутствия дубликатов ---")
for table, *_ in checks:
    with engine.connect() as conn:
        priced = conn.execute(
            text(f"SELECT COUNT(*) FROM {table} WHERE price IS NOT NULL")
        ).scalar()
        total_rows = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        uniq = conn.execute(text(f"SELECT COUNT(DISTINCT name) FROM {table}")).scalar()
        dup = "OK" if total_rows == uniq else f"ДУБЛИКАТЫ ({total_rows} строк / {uniq} имён)"
        print(f"  {table}: цена {priced}/{total_rows} | дубликаты: {dup}")
