import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import SterilizationStatus


class SterilizationCreate(BaseModel):
    status: SterilizationStatus
    procedure_date: date | None = None
    veterinarian: str | None = Field(default=None, max_length=255)
    responsible_entity: str | None = Field(default=None, max_length=255)
    notes: str | None = None


class SterilizationResponse(SterilizationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    animal_id: uuid.UUID
    created_at: datetime

class SterilizationUpdate(BaseModel):
    status: SterilizationStatus | None = None
    procedure_date: date | None = None
    veterinarian: str | None = Field(default=None, max_length=255)
    responsible_entity: str | None = Field(default=None, max_length=255)
    notes: str | None = None


class CampaignCreate(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    comuna: str | None = Field(default=None, max_length=50)
    neighborhood: str | None = Field(default=None, max_length=120)
    campaign_date: date
    animals_sterilized: int = Field(default=0, ge=0)
    notes: str | None = None


class CampaignResponse(CampaignCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
