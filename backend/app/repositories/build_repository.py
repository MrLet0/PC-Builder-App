from sqlalchemy.orm import Session

from app.models.build import Build
from app.schemas.build import BuildCreate, BuildUpdate


# Соответствие типа комплектующего и колонки в таблице builds.
COMPONENT_COLUMNS = {
    "cpu": "cpu_id",
    "gpu": "gpu_id",
    "motherboard": "motherboard_id",
    "ram": "ram_id",
    "storage": "storage_id",
    "psu": "psu_id",
    "case": "case_id",
    "air_cooler": "air_cooler_id",
    "aio_cooler": "aio_cooler_id",
}


class BuildRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, build_id: int) -> Build | None:
        return self.db.query(Build).filter(Build.id == build_id).first()

    def get_all_by_user(self, user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[Build], int]:
        query = self.db.query(Build).filter(Build.owner_id == user_id)
        total = query.count()
        builds = query.order_by(Build.updated_at.desc()).limit(limit).offset(offset).all()
        return builds, total

    def create(self, user_id: int, build_data: BuildCreate) -> Build:
        build = Build(
            name=build_data.name,
            description=build_data.description,
            owner_id=user_id,
        )
        self._set_components(build, build_data.components)
        self.db.add(build)
        self.db.commit()
        self.db.refresh(build)
        return build

    def update(self, build: Build, build_data: BuildUpdate) -> Build:
        if build_data.name is not None:
            build.name = build_data.name
        if build_data.description is not None:
            build.description = build_data.description
        if build_data.components is not None:
            self._set_components(build, build_data.components)
        self.db.commit()
        self.db.refresh(build)
        return build

    def delete(self, build: Build) -> None:
        self.db.delete(build)
        self.db.commit()

    @staticmethod
    def _set_components(build: Build, components) -> None:
        """Полностью заменяет набор комплектующих в одной строке сборки."""
        for column in COMPONENT_COLUMNS.values():
            setattr(build, column, None)

        for component in components:
            setattr(build, COMPONENT_COLUMNS[component.component_type], component.component_id)
