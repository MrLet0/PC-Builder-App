from sqlalchemy.orm import Session, lazyload, selectinload
from app.models.build import Build
from app.models.build_component import BuildComponent
from app.schemas.build import BuildCreate, BuildUpdate


class BuildRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, build_id: int, user_id: int | None = None) -> Build | None:
        # Одна сборка: компоненты забираем вторым запросом пачкой (selectin),
        # без дублирования строк сборки, как было бы с joinedload.
        query = self.db.query(Build).options(selectinload(Build.components))
        if user_id is not None:
            query = query.filter(Build.id == build_id, Build.owner_id == user_id)
        else:
            query = query.filter(Build.id == build_id)
        return query.first()

    def get_all_by_user(self, user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[Build], int]:
        # Списку сборок компоненты не нужны (BuildListResponse их не содержит),
        # поэтому для этого запроса оставляем их незагруженными.
        query = (
            self.db.query(Build)
            .options(lazyload(Build.components))
            .filter(Build.owner_id == user_id)
        )
        total = query.count()
        builds = query.order_by(Build.updated_at.desc()).limit(limit).offset(offset).all()
        return builds, total

    def create(self, user_id: int, build_data: BuildCreate) -> Build:
        build = Build(
            name=build_data.name,
            description=build_data.description,
            owner_id=user_id,
        )
        self.db.add(build)
        self.db.flush()
        for component_data in build_data.components:
            component = BuildComponent(
                build_id=build.id,
                component_type=component_data.component_type,
                component_id=component_data.component_id,
            )
            self.db.add(component)
        self.db.commit()
        self.db.refresh(build)
        return build

    def update(self, build: Build, build_data: BuildUpdate) -> Build:
        if build_data.name is not None:
            build.name = build_data.name
        if build_data.description is not None:
            build.description = build_data.description
        if build_data.components is not None:
            self.db.query(BuildComponent).filter(BuildComponent.build_id == build.id).delete()
            for component_data in build_data.components:
                component = BuildComponent(
                    build_id=build.id,
                    component_type=component_data.component_type,
                    component_id=component_data.component_id,
                )
                self.db.add(component)
        self.db.commit()
        self.db.refresh(build)
        return build

    def delete(self, build: Build) -> None:
        self.db.delete(build)
        self.db.commit()
