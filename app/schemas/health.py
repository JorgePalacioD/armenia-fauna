import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DewormingKind


class VaccinationCreate(BaseModel):
    vaccine_type: str = Field(min_length=2, max_length=120)
    lot: str | None = Field(default=None, max_length=80)
    applied_at: date
    next_due_at: date | None = None
    veterinarian: str | None = Field(default=None, max_length=255)
    notes: str | None = None


class VaccinationResponse(VaccinationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    animal_id: uuid.UUID
    created_at: datetime

class VaccinationUpdate(BaseModel):
    vaccine_type: str | None = Field(default=None, min_length=2, max_length=120)
    lot: str | None = Field(default=None, max_length=80)
    applied_at: date | None = None
    next_due_at: date | None = None
    veterinarian: str | None = Field(default=None, max_length=255)
    notes: str | None = None


class DewormingCreate(BaseModel):
    kind: DewormingKind
    product: str | None = Field(default=None, max_length=120)
    active_ingredient: str | None = Field(default=None, max_length=120)
    applied_at: date
    next_due_at: date | None = None
    notes: str | None = None


class DewormingResponse(DewormingCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    animal_id: uuid.UUID
    created_at: datetime

class DewormingUpdate(BaseModel):
    kind: DewormingKind | None = None
    product: str | None = Field(default=None, max_length=120)
    active_ingredient: str | None = Field(default=None, max_length=120)
    applied_at: date | None = None
    next_due_at: date | None = None
    notes: str | None = None


class ClinicalRecordCreate(BaseModel):
    diagnosis: str = Field(min_length=2)
    treatment: str | None = None
    zoonotic_alert: bool = False
    alert_zone: str | None = Field(default=None, max_length=120)
    veterinarian: str | None = Field(default=None, max_length=255)


class ClinicalRecordResponse(ClinicalRecordCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    animal_id: uuid.UUID
    created_at: datetime

class ClinicalRecordUpdate(BaseModel):
    diagnosis: str | None = Field(default=None, min_length=2)
    treatment: str | None = None
    zoonotic_alert: bool | None = None
    alert_zone: str | None = Field(default=None, max_length=120)
    veterinarian: str | None = Field(default=None, max_length=255)


class VaccineAlert(BaseModel):
    animal_id: uuid.UUID
    animal_code: str
    vaccine_type: str
    next_due_at: date
    days_overdue: int
