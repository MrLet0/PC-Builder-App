from sqlalchemy.orm import Session, selectinload

from app.models.build import Build, BuildComponent
from app.schemas.build import BuildCreate, BuildUpdate


class BuildRepository:
    def __init__(self, db: Session):
        self.db = db

    def _query(self):
        """Базовый запрос сборки с гарантированной загрузкой связей.

        selectinload подтягивает комплектующие отдельным IN-запросом на весь
        список, а не по запросу на каждую сборку (решает проблему N+1).
        """
        return self.db.query(Build).options(selectinload(Build.components))

    def get_by_id(self, build_id: int) -> Build | None:
        return self._query().filter(Build.id == build_id).first()

    def get_all_by_user(self, user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[Build], int]:
        query = self.db.query(Build).filter(Build.owner_id == user_id)
        total = query.count()
        builds = (
            query.options(selectinload(Build.components))
            .order_by(Build.updated_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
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
        """Полностью заменяет набор комплектующих через промежуточную таблицу."""
        build.components.clear()
        for component in components:
            build.components.append(
                BuildComponent(
                    component_type=component.component_type,
                    component_id=component.component_id,
                )
            )
