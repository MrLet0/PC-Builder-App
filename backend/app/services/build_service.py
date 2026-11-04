from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.build_repository import BuildRepository
from app.schemas.build import BuildCreate, BuildUpdate


class BuildService:
    def __init__(self, db: Session):
        self.db = db
        self.build_repo = BuildRepository(db)

    def get_build(self, build_id: int, user_id: int):
        build = self.build_repo.get_by_id(build_id, user_id)
        if not build:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Build not found")
        return build

    def get_user_builds(self, user_id: int, limit: int = 50, offset: int = 0):
        return self.build_repo.get_all_by_user(user_id, limit, offset)

    def create_build(self, user_id: int, build_data: BuildCreate):
        try:
            return self.build_repo.create(user_id, build_data)
        except Exception:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Failed to create build")

    def update_build(self, build_id: int, user_id: int, build_data: BuildUpdate):
        build = self.get_build(build_id, user_id)
        try:
            return self.build_repo.update(build, build_data)
        except Exception:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Failed to update build")

    def delete_build(self, build_id: int, user_id: int):
        build = self.get_build(build_id, user_id)
        try:
            self.build_repo.delete(build)
        except Exception:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Failed to delete build")
