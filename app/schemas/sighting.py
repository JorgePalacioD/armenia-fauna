import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Species


class SightingCreate(BaseModel):
    species: Species
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    neighborhood: str | None = Field(default=None, max_length=120)
    comuna: str | None = Field(default=None, max_length=50)


class SightingUpdate(BaseModel):
    status: str = Field(pattern="^(nuevo|atendido|descartado)$")


class SightingResponse(SightingCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    reporter_id: uuid.UUID | None = None
    status: str
    created_at: datetime
