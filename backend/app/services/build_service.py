from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.logging_config import get_logger
from app.models.build import Build
from app.repositories.build_repository import BuildRepository
from app.repositories.catalog_repository import CatalogRepository
from app.schemas.build import BuildCreate, BuildUpdate

logger = get_logger(__name__)


class BuildService:
    def __init__(self, db: Session):
        self.db = db
        self.build_repo = BuildRepository(db)
        self.catalog_repo = CatalogRepository(db)

    def get_build(self, build_id: int, user_id: int):
        build = self._get_owned_build(build_id, user_id)
        return self._serialize_many([build])[0]

    def get_user_builds(self, user_id: int, limit: int = 50, offset: int = 0):
        builds, _total = self.build_repo.get_all_by_user(user_id, limit, offset)
        return self._serialize_many(builds)

    def create_build(self, user_id: int, build_data: BuildCreate):
        try:
            build = self.build_repo.create(user_id, build_data)
        except Exception:
            self.db.rollback()
            logger.exception("Failed to create build for user_id=%s", user_id)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Failed to create build",
            )
        logger.info("Build created: id=%s user_id=%s", build.id, user_id)
        return self._serialize_many([build])[0]

    def update_build(self, build_id: int, user_id: int, build_data: BuildUpdate):
        build = self._get_owned_build(build_id, user_id)
        try:
            build = self.build_repo.update(build, build_data)
        except Exception:
            self.db.rollback()
            logger.exception(
                "Failed to update build id=%s user_id=%s", build_id, user_id
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Failed to update build",
            )
        logger.info("Build updated: id=%s user_id=%s", build_id, user_id)
        return self._serialize_many([build])[0]

    def delete_build(self, build_id: int, user_id: int):
        build = self._get_owned_build(build_id, user_id)
        try:
            self.build_repo.delete(build)
        except Exception:
            self.db.rollback()
            logger.exception(
                "Failed to delete build id=%s user_id=%s", build_id, user_id
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Failed to delete build",
            )
        logger.info("Build deleted: id=%s user_id=%s", build_id, user_id)

    def _get_owned_build(self, build_id: int, user_id: int) -> Build:
        """Возвращает сборку только её создателю.

        Изменять и удалять сборку может только владелец, поэтому проверка
        выполняется для всех операций с конкретной сборкой.
        """
        build = self.build_repo.get_by_id(build_id)
        if build is None:
            logger.warning("Build not found: id=%s user_id=%s", build_id, user_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Build not found",
            )
        if build.owner_id != user_id:
            logger.warning(
                "Access denied to build id=%s: owner_id=%s, requester_id=%s",
                build_id, build.owner_id, user_id,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the build owner can access this build",
            )
        return build

    def _serialize_many(self, builds: list[Build]) -> list[dict]:
        """Собирает ответ API, подтягивая названия комплектующих из каталога.

        Комплектующие берутся из связи build.components (промежуточная таблица
        build_components). Названия позиций каталога подгружаются пачкой одним
        IN-запросом на все сборки, чтобы не делать запрос на каждую позицию.
        """
        ids_by_category: dict[str, set[int]] = {}
        for build in builds:
            for component in build.components:
                ids_by_category.setdefault(
                    component.component_type, set()
                ).add(component.component_id)

        catalog_items = self.catalog_repo.get_components_bulk(ids_by_category)

        result = []
        for build in builds:
            components = []
            for component in build.components:
                item = catalog_items.get(component.component_type, {}).get(
                    component.component_id
                )
                components.append({
                    "component_type": component.component_type,
                    "component_id": component.component_id,
                    "name": getattr(item, "name", None),
                    "manufacturer": getattr(item, "manufacturer", None),
                    "price": getattr(item, "price", None),
                    "image_path": getattr(item, "image_path", None),
                })

            result.append({
                "id": build.id,
                "name": build.name,
                "description": build.description,
                "owner_id": build.owner_id,
                "created_at": build.created_at,
                "updated_at": build.updated_at,
                "components": components,
            })
        return result
