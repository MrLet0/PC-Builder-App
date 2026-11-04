from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.catalog import CPU, GPU, Motherboard, RAM, Storage, PSU, PCCase, AirCooler, AIOCooler

CATALOG_MODELS = {
    "cpu": CPU, "gpu": GPU, "motherboard": Motherboard, "ram": RAM,
    "storage": Storage, "psu": PSU, "case": PCCase,
    "air_cooler": AirCooler, "aio_cooler": AIOCooler
}


class CatalogRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_category(self, category: str, limit: int = 50, offset: int = 0,
                       search: str | None = None, sort_by: str | None = None,
                       order: str = "asc") -> tuple[list, int]:
        model = CATALOG_MODELS.get(category)
        if not model:
            return [], 0
        query = self.db.query(model)
        if search:
            query = query.filter(or_(
                model.name.ilike(f"%{search}%"),
                model.manufacturer.ilike(f"%{search}%")
            ))
        total = query.count()
        if sort_by and hasattr(model, sort_by):
            sort_column = getattr(model, sort_by)
            query = query.order_by(sort_column.desc() if order == "desc" else sort_column.asc())
        else:
            query = query.order_by(model.id.asc())
        items = query.limit(limit).offset(offset).all()
        return items, total

    def get_component_by_id(self, category: str, component_id: int):
        model = CATALOG_MODELS.get(category)
        return self.db.query(model).filter(model.id == component_id).first() if model else None

    def get_components_by_ids(self, components: dict[str, int]) -> dict:
        result = {}
        for category, component_id in components.items():
            component = self.get_component_by_id(category, component_id)
            if component:
                result[category] = component
        return result
