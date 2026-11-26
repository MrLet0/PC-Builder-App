from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from app.api.dependencies import get_db
from app.core.logging_config import get_logger
from app.repositories.catalog_repository import CatalogRepository
from app.schemas import CatalogResponse


def _normalize_values(obj):
    """Приводит Decimal к float перед JSON-сериализацией.

    Pydantic v2 по умолчанию отдаёт Decimal как строку ("3.50"), из-за чего
    фронт принимает числа строками и форматирование в карточке товара
    работает некорректно. Обходим это явным преобразованием.
    """
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, dict):
        return {key: _normalize_values(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [_normalize_values(value) for value in obj]
    return obj

router = APIRouter(prefix="/api/v1/catalog", tags=["Catalog"])
logger = get_logger(__name__)

CATALOG_MAPPING = {
    "cpus": "cpu", "gpus": "gpu", "motherboards": "motherboard",
    "ram": "ram", "storage": "storage", "psus": "psu",
    "air-coolers": "air_cooler", "aio-coolers": "aio_cooler", "cases": "case",
    # Алиасы для фронтенда, который использует внутренние ключи
    "cpu": "cpu", "gpu": "gpu", "motherboard": "motherboard",
    "psu": "psu", "case": "case",
    "air-cooler": "air_cooler", "aio-cooler": "aio_cooler",
}

RESERVED_QUERY_PARAMS = {"search", "sort_by", "order"}


@router.get("/{category}/filters")
def get_catalog_filters(category: str, db: Session = Depends(get_db)):
    """Доступные фильтры и их значения для категории каталога."""
    internal_category = CATALOG_MAPPING.get(category)
    if internal_category is None:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")

    catalog_repo = CatalogRepository(db)
    try:
        filters = catalog_repo.get_filter_options(internal_category)
        return {"category": category, "filters": filters}
    except Exception:
        logger.exception("Failed to retrieve filters for category=%s", category)
        raise HTTPException(status_code=500, detail="Failed to retrieve catalog filters")


@router.get("/{category}/{component_id}")
def get_catalog_item(
    category: str,
    component_id: int,
    db: Session = Depends(get_db),
):
    """Полная информация о компоненте для экрана карточки товара."""
    internal_category = CATALOG_MAPPING.get(category)
    if internal_category is None:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")

    catalog_repo = CatalogRepository(db)
    item = catalog_repo.get_by_id(internal_category, component_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Component {component_id} not found")

    items_dict = _normalize_values(
        {k: v for k, v in item.__dict__.items() if not k.startswith("_")}
    )
    return items_dict


@router.get("/{category}", response_model=CatalogResponse)
def get_catalog(
    category: str,
    request: Request,
    search: str | None = Query(default=None, max_length=100),
    sort_by: str | None = Query(default=None, max_length=50),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    internal_category = CATALOG_MAPPING.get(category)
    if internal_category is None:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")

    # Любые query-параметры кроме служебных считаем фильтрами.
    # Репозиторий применяет только поля из белого списка FILTER_FIELDS.
    filters = {
        key: request.query_params.getlist(key)
        for key in request.query_params.keys()
        if key not in RESERVED_QUERY_PARAMS
    }

    catalog_repo = CatalogRepository(db)
    try:
        items, total = catalog_repo.get_by_category(
            internal_category, search, sort_by, order, filters, limit, offset
        )
        # items уже содержит словари с нужными полями (LIST_FIELDS)
        items_dict = [_normalize_values(item) for item in items]
        return CatalogResponse(
            category=category,
            items=items_dict,
            total=total,
        )
    except Exception:
        logger.exception(
            "Failed to retrieve catalog for category=%s", category
        )
        raise HTTPException(status_code=500, detail="Failed to retrieve catalog")
