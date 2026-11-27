from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.logging_config import get_logger
from app.schemas.recommendation import (
    AlternativesRequest,
    CompareRequest,
    EvaluateRequest,
    GenerateRequest,
)
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api/v1/recommendations", tags=["Recommendations"])
logger = get_logger(__name__)


def _run(action, *args):
    """Единая обработка непредвиденных ошибок без раскрытия деталей."""
    try:
        return action(*args)
    except HTTPException:
        raise
    except Exception:
        logger.exception("Recommendation request failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to process recommendation request",
        )


@router.post("/generate")
def generate_builds(
    request: GenerateRequest,
    db: Session = Depends(get_db),
):
    """Подбирает Gaming, Workstation и Balanced сборки под бюджет."""
    service = RecommendationService(db)
    return _run(service.generate, request)


@router.post("/alternatives")
def get_alternatives(
    request: AlternativesRequest,
    db: Session = Depends(get_db),
):
    """Возвращает альтернативы для замены комплектующего в сборке."""
    service = RecommendationService(db)
    return _run(service.alternatives, request)


@router.post("/evaluate")
def evaluate_build(
    request: EvaluateRequest,
    db: Session = Depends(get_db),
):
    """Пересчитывает сборку после ручной замены комплектующего."""
    service = RecommendationService(db)
    return _run(service.evaluate, request)


@router.post("/compare")
def compare_builds(
    request: CompareRequest,
    db: Session = Depends(get_db),
):
    """Сравнивает сборки по стоимости, комплектующим и характеристикам."""
    service = RecommendationService(db)
    return _run(service.compare, request)
