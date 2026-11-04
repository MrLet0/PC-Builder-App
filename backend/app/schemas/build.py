from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class BuildComponentCreate(BaseModel):
    component_type: str = Field(pattern="^(cpu|gpu|motherboard|ram|storage|psu|case|air_cooler|aio_cooler)$")
    component_id: int = Field(gt=0)


class BuildComponentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    component_type: str
    component_id: int


class BuildCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    components: list[BuildComponentCreate] = Field(default_factory=list)


class BuildUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    components: list[BuildComponentCreate] | None = None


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
