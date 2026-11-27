from pydantic import BaseModel, Field


SCENARIO_PATTERN = "^(gaming|workstation|balanced)$"
COMPONENT_TYPE_PATTERN = (
    "^(cpu|gpu|motherboard|ram|storage|psu|case|air_cooler|aio_cooler|cooler)$"
)


class RecommendationPreferences(BaseModel):
    """Необязательные предпочтения подбора.

    Все поля опциональны: пустой объект означает «без предпочтений».
    Значения фильтруются по реальным полям каталога.
    """

    cpu_brand: str | None = Field(default=None, max_length=50)
    gpu_brand: str | None = Field(default=None, max_length=50)
    min_ram_gb: int | None = Field(default=None, ge=0, le=4096)
    min_storage_gb: int | None = Field(default=None, ge=0, le=1_000_000)
    require_wifi: bool = False
    cooler_type: str | None = Field(
        default=None, pattern="^(air|aio|any)$"
    )
    form_factor: str | None = Field(default=None, max_length=50)


class GenerateRequest(BaseModel):
    budget: float = Field(gt=0, le=100_000_000)
    preferences: RecommendationPreferences | None = None


class AlternativesRequest(BaseModel):
    components: dict[str, int]
    component_type: str = Field(pattern=COMPONENT_TYPE_PATTERN)
    scenario: str | None = Field(default=None, pattern=SCENARIO_PATTERN)
    budget: float | None = Field(default=None, gt=0, le=100_000_000)
    limit: int = Field(default=20, ge=1, le=50)


class EvaluateRequest(BaseModel):
    components: dict[str, int]
    scenario: str = Field(pattern=SCENARIO_PATTERN)
    budget: float | None = Field(default=None, gt=0, le=100_000_000)


class CompareBuildRequest(BaseModel):
    scenario: str = Field(pattern=SCENARIO_PATTERN)
    components: dict[str, int]


class CompareRequest(BaseModel):
    builds: list[CompareBuildRequest] = Field(min_length=1, max_length=3)
    budget: float | None = Field(default=None, gt=0, le=100_000_000)
