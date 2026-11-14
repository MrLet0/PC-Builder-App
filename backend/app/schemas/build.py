from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator


COMPONENT_TYPE_PATTERN = (
    "^(cpu|gpu|motherboard|ram|storage|psu|case|air_cooler|aio_cooler)$"
)


def _validate_component_list(components):
    """Проверяет, что в сборке нет дублей и двух разных типов охлаждения."""
    if components is None:
        return components

    types = [component.component_type for component in components]
    if len(types) != len(set(types)):
        raise ValueError("Комплектующие одного типа не должны повторяться")
    if "air_cooler" in types and "aio_cooler" in types:
        raise ValueError("В сборке может быть только один тип охлаждения")
    return components


class BuildComponentCreate(BaseModel):
    component_type: str = Field(pattern=COMPONENT_TYPE_PATTERN)
    component_id: int = Field(gt=0)


class BuildComponentResponse(BaseModel):
    component_type: str
    component_id: int
    name: str | None = None
    manufacturer: str | None = None
    price: float | None = None
    image_path: str | None = None


class BuildCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    components: list[BuildComponentCreate] = Field(default_factory=list)

    @field_validator("components")
    @classmethod
    def validate_components(cls, value):
        return _validate_component_list(value)


class BuildUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    components: list[BuildComponentCreate] | None = None

    @field_validator("components")
    @classmethod
    def validate_components(cls, value):
        return _validate_component_list(value)


class BuildResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None
    owner_id: int
    created_at: datetime
    updated_at: datetime
    components: list[BuildComponentResponse]


class BuildListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None
    owner_id: int
    created_at: datetime
    updated_at: datetime
    components: list[BuildComponentResponse]
