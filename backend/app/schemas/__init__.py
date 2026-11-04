from pydantic import BaseModel, ConfigDict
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


class CatalogItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    manufacturer: str
    price: float | None
    image_path: str | None


class PaginationResponse(BaseModel):
    total: int
    limit: int
    offset: int


class CatalogResponse(BaseModel):
    category: str
    items: list[dict]
    pagination: PaginationResponse
