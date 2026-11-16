from pydantic import BaseModel
from enum import Enum


class CompatibilityStatus(str, Enum):
    COMPATIBLE = "compatible"
    WARNING = "warning"
    INCOMPATIBLE = "incompatible"


class ComponentCompatibility(BaseModel):
    component_type: str
    status: CompatibilityStatus
    message: str


class CompatibilityCheckRequest(BaseModel):
    components: dict[str, int]


class CompatibilityCheckResponse(BaseModel):
    overall_status: CompatibilityStatus
    can_boot: bool
    results: list[ComponentCompatibility]
    summary: str


class CatalogResponse(BaseModel):
    category: str
    items: list[dict]
    total: int
