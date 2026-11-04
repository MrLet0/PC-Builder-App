from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.build import BuildCreate, BuildUpdate, BuildResponse, BuildListResponse
from app.services.build_service import BuildService

router = APIRouter(prefix="/api/v1/builds", tags=["Builds"])


@router.get("", response_model=list[BuildListResponse])
def get_user_builds(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    build_service = BuildService(db)
    builds, total = build_service.get_user_builds(current_user.id, limit, offset)
    return builds


@router.post("", response_model=BuildResponse, status_code=status.HTTP_201_CREATED)
def create_build(
    build_data: BuildCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    build_service = BuildService(db)
    return build_service.create_build(current_user.id, build_data)


@router.get("/{build_id}", response_model=BuildResponse)
def get_build(
    build_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    build_service = BuildService(db)
    return build_service.get_build(build_id, current_user.id)


@router.put("/{build_id}", response_model=BuildResponse)
def update_build(
    build_id: int,
    build_data: BuildUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    build_service = BuildService(db)
    return build_service.update_build(build_id, current_user.id, build_data)


@router.delete("/{build_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_build(
    build_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    build_service = BuildService(db)
    build_service.delete_build(build_id, current_user.id)
