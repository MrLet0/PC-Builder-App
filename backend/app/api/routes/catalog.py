from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_db
from app.repositories.catalog_repository import CatalogRepository
from app.schemas import CatalogResponse, PaginationResponse

router = APIRouter(prefix="/api/v1/catalog", tags=["Catalog"])

CATALOG_MAPPING = {
    "cpus": "cpu", "gpus": "gpu", "motherboards": "motherboard",
    "ram": "ram", "storage": "storage", "psus": "psu",
    "air-coolers": "air_cooler", "aio-coolers": "aio_cooler", "cases": "case"
}


@router.get("/{category}", response_model=CatalogResponse)
def get_catalog(
    category: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None, max_length=100),
    sort_by: str | None = Query(default=None, max_length=50),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    internal_category = CATALOG_MAPPING.get(category)
    if internal_category is None:
        raise HTTPException(status_code=404, detail=f"Unknown category: {category}")
    catalog_repo = CatalogRepository(db)
    try:
        items, total = catalog_repo.get_by_category(internal_category, limit, offset, search, sort_by, order)
        items_dict = [{k: v for k, v in item.__dict__.items() if not k.startswith("_")} for item in items]
        return CatalogResponse(
            category=category,
            items=items_dict,
            pagination=PaginationResponse(total=total, limit=limit, offset=offset),
        )
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to retrieve catalog")
