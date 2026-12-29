import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import AdoptionStatus


class AdopterCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    document_id: str = Field(min_length=3, max_length=50)
    phone: str | None = Field(default=None, max_length=50)
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=255)
    housing_type: str | None = Field(default=None, max_length=80)
    responsible_commitment: bool = False
    notes: str | None = None


class AdopterResponse(AdopterCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID | None = None
    created_at: datetime


class AdoptionRequestCreate(BaseModel):
    animal_id: uuid.UUID
    adopter_id: uuid.UUID
    evaluation_notes: str | None = None


class AdoptionRequestUpdate(BaseModel):
    status: AdoptionStatus | None = None
    evaluation_notes: str | None = None
    delivery_date: date | None = None
    delivery_act_number: str | None = Field(default=None, max_length=80)


class AdoptionRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    animal_id: uuid.UUID
    adopter_id: uuid.UUID
    status: AdoptionStatus
    request_date: date
    evaluation_notes: str | None = None
    delivery_date: date | None = None
    delivery_act_number: str | None = None
    created_at: datetime


class FollowUpCreate(BaseModel):
    scheduled_at: date
    report: str | None = None


class FollowUpUpdate(BaseModel):
    completed_at: date | None = None
    report: str | None = None
    welfare_ok: bool | None = None


class FollowUpResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    adoption_request_id: uuid.UUID
    scheduled_at: date
    completed_at: date | None = None
    report: str | None = None
    welfare_ok: bool | None = None
    created_at: datetime
