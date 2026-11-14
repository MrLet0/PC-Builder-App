#!/usr/bin/env python3
"""Заполняет каталог фотографиями комплектующих.

Скрипт ищет фото каждой позиции каталога в Яндексе, скачивает подходящее,
нормализует его и кладёт в data/assets/<category>/<id>.jpg, после чего
обновляет колонку image_path в соответствующей таблице.

Путь в БД хранится относительно корня проекта ("data/assets/cpu/1.jpg"),
поэтому он работает и в десктопной сборке (файл читается локально), и на
мобильном клиенте, который добирается до файла через /media backend'а.

Запуск из корня проекта:
    python tools/fetch_component_images.py --dry-run --limit 5
    python tools/fetch_component_images.py --apply
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import random
import sys
import time
from pathlib import Path

import requests
from PIL import Image, UnidentifiedImageError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
ASSETS_ROOT = PROJECT_ROOT / "data" / "assets"

sys.path.insert(0, str(BACKEND_ROOT))

# Таблица каталога -> подсказка для поискового запроса. Подсказка нужна, чтобы
# поиск не подсовывал фото коробки вместо самого комплектующего и различал
# позиции с похожими названиями.
CATEGORY_HINTS: dict[str, str] = {
    "cpu": "процессор",
    "gpu": "видеокарта",
    "motherboard": "материнская плата",
    "ram": "модуль оперативной памяти",
    "storage": "накопитель SSD",
    "psu": "блок питания ПС",
    "pc_case": "корпус для ПК",
    "air_cooler": "башенный кулер процессора",
    "aio_cooler": "система жидкостного охлаждения",
}

CATEGORY_ORDER = list(CATEGORY_HINTS)

SEARCH_URL = "https://yandex.ru/images/search"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# Служебные домены Яндекса и слова-признаки того, что это не фото товара.
BLOCKED_HOSTS = ("yastatic.net", "yandex.", "avatars.mds.", "avatars.yandex.")
BLOCKED_URL_WORDS = (
    "logo",
    "icon",
    "sprite",
    "banner",
    "avatar",
    "placeholder",
    "noimage",
    "no_image",
    "no-image",
    "notfound",
    "default",
    "favicon",
    "watermark",
)

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")
# Символы, которыми обрывается URL в HTML/JSON выдачи Яндекса.
URL_TERMINATORS = frozenset(chr(34) + chr(39) + chr(92) + "<> ()[]{}")

# Яндекс отдаёт ссылки в HTML/JSON в виде экранированных сущностей, из-за чего
# к URL приклеивается хвост вида "&quot;,...". Разворачиваем сущности заранее.
HTML_ENTITIES = (
    ("&quot;", '"'),
    ("&#34;", '"'),
    ("&#x22;", '"'),
    ("&#39;", "'"),
    ("&#x27;", "'"),
)

MIN_DIMENSION = 160          # меньше — иконка или превью, а не фото
MAX_DIMENSION = 512          # длинная сторона после нормализации
MIN_FILE_BYTES = 1500
MIN_RESULT_BYTES = 1200
JPEG_QUALITY = 82
REQUEST_TIMEOUT = 25
DOWNLOAD_TIMEOUT = 20
CANDIDATES_PER_ITEM = 8      # сколько ссылок пробуем на одну позицию


def normalize_title(manufacturer: str, name: str) -> str:
    """Убирает технические пометки вроде "(GPU reference specifications)"."""
    text = f"{manufacturer} {name}"
    cleaned = []
    depth = 0
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            cleaned.append(char)
    return " ".join("".join(cleaned).split())


def model_tokens(text: str) -> list[str]:
    """Токены названия, по которым видно, что фото именно этой модели."""
    flattened = "".join(
        char if char.isalnum() else " " for char in text.lower()
    )
    return [token for token in flattened.split() if len(token) >= 3]


def relevance_score(url: str, tokens: list[str]) -> int:
    """Насколько URL похож на фото конкретной модели.

    Токены с цифрами (название модели: 9600x, rx9070, b580) весят больше, чем
    производитель: они отличают нужную позицию от соседней в той же линейке.
    """
    lowered = url.lower()
    score = 0
    for token in tokens:
        if token in lowered:
            score += 3 if any(char.isdigit() for char in token) else 1
    return score


def extract_urls(html: str, tokens: list[str]) -> list[str]:
    """Достаёт из выдачи Яндекса прямые ссылки на картинки, отранжированные.

    Сначала идут ссылки, в которых упомянуто название модели, затем те, что
    чаще встречаются в выдаче: фото товара обычно повторяется несколько раз,
    а случайная картинка — один раз.
    """
    # Яндекс отдаёт ссылки внутри HTML/JSON экранированными.
    prepared = html.replace(r"\u002F", "/").replace(r"\/", "/")
    for entity, replacement in HTML_ENTITIES:
        prepared = prepared.replace(entity, replacement)

    found: dict[str, int] = {}
    for scheme in ("https://", "http://"):
        position = 0
        while True:
            start = prepared.find(scheme, position)
            if start < 0:
                break
            end = start
            while end < len(prepared) and prepared[end] not in URL_TERMINATORS:
                end += 1
            position = start + len(scheme)
            url = prepared[start:end]

            path = url.split("?", 1)[0].split("#", 1)[0].lower()
            if not path.endswith(ALLOWED_EXTENSIONS) or len(url) < 20:
                continue
            if any(host in url for host in BLOCKED_HOSTS):
                continue
            if any(word in url.lower() for word in BLOCKED_URL_WORDS):
                continue

            found[url] = found.get(url, 0) + 1

    ranked = sorted(
        found,
        key=lambda url: (
            -relevance_score(url, tokens),
            -found[url],
            len(url),
        ),
    )

    # Ссылки без упоминания модели берём только если ничего лучше нет: иначе
    # вместо конкретной модели приедет фото похожей или вообще постороннее.
    matched = [url for url in ranked if relevance_score(url, tokens) > 0]
    return matched or ranked


def download(session: requests.Session, url: str) -> bytes | None:
    try:
        response = session.get(url, timeout=DOWNLOAD_TIMEOUT)
    except requests.RequestException:
        return None

    if response.status_code != 200 or not response.content:
        return None
    if len(response.content) < MIN_FILE_BYTES:
        return None
    return response.content


def normalize_image(payload: bytes) -> tuple[bytes, str] | None:
    """Проверяет, что это подходящее фото, и приводит его к JPEG.

    Возвращает (данные, строку с итогом размером) либо None, если не годится.
    """
    try:
        with Image.open(io.BytesIO(payload)) as image:
            image.load()
            if min(image.size) < MIN_DIMENSION:
                return None

            source_format = (image.format or "").upper()
            has_transparency = image.mode in ("RGBA", "LA") or (
                image.mode == "P" and "transparency" in image.info
            )
            if has_transparency:
                # JPEG альфу не умеет, поэтому прозрачность заполняем белым.
                rgba = image.convert("RGBA")
                flattened = Image.new("RGB", rgba.size, (255, 255, 255))
                flattened.paste(rgba, mask=rgba.split()[-1])
                image = flattened
            else:
                image = image.convert("RGB")

            if source_format != "JPEG" or max(image.size) > MAX_DIMENSION:
                image.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=JPEG_QUALITY, optimize=True)
            data = buffer.getvalue()
            if len(data) < MIN_RESULT_BYTES:
                return None
            return data, f"{image.size[0]}x{image.size[1]}"
    except (UnidentifiedImageError, OSError, ValueError):
        return None


def search_html(session: requests.Session, query: str) -> str | None:
    """Возвращает HTML страницы поиска Яндекса по картинкам."""
    try:
        response = session.get(SEARCH_URL, params={"text": query}, timeout=REQUEST_TIMEOUT)
    except requests.RequestException:
        return None

    if response.status_code != 200:
        return None
    return response.text


def process_item(
    session: requests.Session,
    category: str,
    item_id: int,
    manufacturer: str,
    name: str,
    seen_hashes: dict[str, str],
) -> tuple[str | None, str]:
    """Подбирает фото для одной позиции.

    Возвращает (путь для БД или None, пояснение для отчёта).
    """
    title = normalize_title(manufacturer, name)
    query = f"{title} {CATEGORY_HINTS[category]}"
    tokens = model_tokens(title)

    html = search_html(session, query)
    if html is None:
        return None, f"поиск недоступен: {query}"

    candidates = extract_urls(html, tokens)[:CANDIDATES_PER_ITEM]
    if not candidates:
        return None, f"нет кандидатов: {query}"

    failures: list[str] = []
    for url in candidates:
        payload = download(session, url)
        if payload is None:
            failures.append("не скачалось")
            continue

        normalized = normalize_image(payload)
        if normalized is None:
            failures.append("не фото или слишком маленькое")
            continue

        data, size = normalized
        digest = hashlib.md5(data).hexdigest()
        owner = seen_hashes.get(digest)
        if owner:
            # Файл уже отдан другой позиции — берём следующий кандидат, иначе
            # половина каталога получит одинаковые фотографии.
            failures.append(f"дубликат {owner}")
            continue

        target = ASSETS_ROOT / category / f"{item_id}.jpg"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        seen_hashes[digest] = f"{category}/{item_id}"

        # score=0 означает, что название модели в ссылке не упомянуто: такое
        # фото стоит проверить глазами.
        score = relevance_score(url, tokens)
        relative = target.relative_to(PROJECT_ROOT).as_posix()
        return relative, f"score={score} {size} {url[:70]}"

    return None, f"{query} -> " + "; ".join(failures[:3])


def load_items(session_factory, only: str | None) -> list[dict]:
    """Читает позиции каталога."""
    from sqlalchemy import text

    categories = [only] if only else CATEGORY_ORDER
    items: list[dict] = []
    with session_factory() as connection:
        for category in categories:
            rows = connection.execute(
                text(f"SELECT id, manufacturer, name, image_path FROM {category} ORDER BY id")
            )
            for row in rows:
                items.append(
                    {
                        "category": category,
                        "id": row.id,
                        "manufacturer": row.manufacturer,
                        "name": row.name,
                        "image_path": row.image_path,
                    }
                )
    return items


def apply_paths(session_factory, updates: list[tuple[str, int, str]]) -> None:
    """Записывает подобранные пути в таблицы каталога."""
    from sqlalchemy import text

    with session_factory.begin() as connection:
        for category, item_id, path in updates:
            connection.execute(
                text(f"UPDATE {category} SET image_path = :path WHERE id = :id"),
                {"path": path, "id": item_id},
            )


def emit_seed_sql(session_factory) -> int:
    """Печатает SQL с путями фото для catalog_seed.sql.

    В seed INSERT'ы идут без явных id, поэтому пути привязываются к name:
    так блок не зависит от порядка строк и его можно применять повторно.
    """
    from sqlalchemy import text

    lines = [
        "-- Пути к фотографиям. Файлы лежат в data/assets, backend отдаёт их",
        "-- по /media, поэтому в БД хранится путь относительно корня проекта.",
        "-- Сгенерировано tools/fetch_component_images.py --emit-seed-sql.",
    ]
    total = 0
    with session_factory() as connection:
        for category in CATEGORY_ORDER:
            rows = connection.execute(
                text(
                    f"SELECT name, image_path FROM {category} "
                    "WHERE image_path IS NOT NULL ORDER BY id"
                )
            )
            values = [
                (row.name, row.image_path)
                for row in rows
            ]
            if not values:
                continue

            total += len(values)
            lines.append(f"UPDATE public.{category} AS t SET image_path = v.image_path")
            lines.append("FROM (VALUES")
            for index, (name, path) in enumerate(values):
                terminator = "," if index < len(values) - 1 else ""
                escaped = name.replace("'", "''")
                lines.append(f"  ('{escaped}', '{path}'){terminator}")
            lines.append(") AS v(name, image_path)")
            lines.append("WHERE t.name = v.name;")
            lines.append("")

    print("\n".join(lines).rstrip())
    print(f"\n-- позиций с фото: {total}", file=sys.stderr)
    return total


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Подбирает и скачивает фото для позиций каталога"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--dry-run", action="store_true", help="только подобрать фото, БД не менять"
    )
    mode.add_argument(
        "--apply", action="store_true", help="подобрать фото и записать пути в БД"
    )
    mode.add_argument(
        "--emit-seed-sql",
        action="store_true",
        help="напечатать SQL с путями фото для catalog_seed.sql",
    )
    parser.add_argument("--only", choices=CATEGORY_ORDER, help="обработать одну категорию")
    parser.add_argument("--limit", type=int, help="обработать не более N позиций")
    parser.add_argument(
        "--force",
        action="store_true",
        help="переподобрать фото и там, где image_path уже заполнен",
    )
    args = parser.parse_args()

    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    # app.core.config читает .env как "../.env" относительно CWD, то есть ждёт
    # запуска из backend/. Переходим в backend, чтобы переиспользовать проектную
    # конфигурацию; все пути в скрипте абсолютные и от CWD не зависят.
    os.chdir(BACKEND_ROOT)
    from app.core.config import settings  # type: ignore[import-not-found]  # noqa: PLC0415,E402

    engine = create_engine(settings.database_url)
    session_factory = sessionmaker(bind=engine)

    if args.emit_seed_sql:
        emit_seed_sql(session_factory)
        return 0

    items = load_items(session_factory, args.only)
    if not args.force:
        items = [item for item in items if not item["image_path"]]
    if args.limit:
        items = items[: args.limit]

    print(f"позиций к обработке: {len(items)}")
    if not items:
        return 0

    session = requests.Session()
    session.headers.update(HEADERS)

    seen_hashes: dict[str, str] = {}
    updates: list[tuple[str, int, str]] = []
    missing: list[str] = []
    low_confidence: list[str] = []

    for index, item in enumerate(items, start=1):
        path, note = process_item(
            session,
            item["category"],
            item["id"],
            item["manufacturer"],
            item["name"],
            seen_hashes,
        )
        label = f"{item['category']}/{item['id']}"
        if path:
            updates.append((item["category"], item["id"], path))
            if note.startswith("score=0 "):
                low_confidence.append(label)
            print(f"[{index}/{len(items)}] OK   {label}: {note}")
        else:
            missing.append(label)
            print(f"[{index}/{len(items)}] MISS {label}: {note}")

        # Пауза между позициями, чтобы не выглядеть как атака на поиск.
        time.sleep(random.uniform(0.6, 1.1))

    print()
    print(f"подобрано: {len(updates)}  |  без фото: {len(missing)}")
    if missing:
        print("не найдено:", ", ".join(missing))
    if low_confidence:
        print(
            "проверить глазами (название модели не упомянуто в ссылке):",
            ", ".join(low_confidence),
        )

    if args.apply and updates:
        apply_paths(session_factory, updates)
        print(f"записано в БД: {len(updates)}")
    elif args.dry_run:
        print("dry-run: БД не изменена")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
