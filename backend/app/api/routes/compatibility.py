from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies import get_db
from app.schemas import CompatibilityCheckRequest, CompatibilityCheckResponse
from app.repositories.catalog_repository import CatalogRepository
from app.services.compatibility_service import CompatibilityEngine

router = APIRouter(prefix="/api/v1/compatibility", tags=["Compatibility"])


@router.post("/check", response_model=CompatibilityCheckResponse)
def check_compatibility(
    request: CompatibilityCheckRequest,
    db: Session = Depends(get_db),
):
    if not request.components:
        raise HTTPException(status_code=422, detail="No components provided")
    catalog_repo = CatalogRepository(db)
    components_data = catalog_repo.get_components_by_ids(request.components)
    if not components_data:
        raise HTTPException(status_code=404, detail="No valid components found")
    engine = CompatibilityEngine(components_data)
    return engine.check_all()
