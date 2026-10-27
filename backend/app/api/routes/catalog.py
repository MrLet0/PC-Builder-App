from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy import MetaData, Table, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal


router = APIRouter(
    prefix="/api/v1",
    tags=["Catalog"],
)


CATALOG_TABLES = {
    "cpus": "cpu",
    "gpus": "gpu",
    "motherboards": "motherboard",
    "ram": "ram",
    "storage": "storage",
    "psus": "psu",
    "air-coolers": "air_cooler",
    "aio-coolers": "aio_cooler",
    "cases": "pc_case",
}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/catalog/{category}")
def get_catalog(
    category: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    table_name = CATALOG_TABLES.get(category)

    if table_name is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown catalog category: {category}",
        )

    try:
        # Читаем описание существующей таблицы из PostgreSQL.
        metadata = MetaData()
        table = Table(
            table_name,
            metadata,
            autoload_with=db.get_bind(),
        )

        total = db.scalar(
            select(func.count()).select_from(table)
        )

        statement = (
            select(table)
            .order_by(table.c.id)
            .limit(limit)
            .offset(offset)
        )

        rows = db.execute(statement).mappings().all()

        return jsonable_encoder({
            "category": category,
            "items": [dict(row) for row in rows],
            "pagination": {
                "total": total or 0,
                "limit": limit,
                "offset": offset,
            },
        })

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Failed to retrieve catalog from database",
        )
