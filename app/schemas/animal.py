import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import AnimalSituation, HealthStatus, Sex, Species, Temperament, VulnerabilityLevel


class AnimalBase(BaseModel):
    code: str | None = Field(default=None, min_length=3, max_length=64, description="Código QR, microchip o identificador único (se genera automáticamente si se omite)")
    name: str | None = Field(default=None, max_length=120, description="Nombre del animal")
    species: Species
    breed: str | None = Field(default=None, max_length=120)
    sex: Sex = Sex.desconocido
    estimated_age_months: int | None = Field(default=None, ge=0, le=360)
    color_marks: str | None = None
    photo_url: str | None = Field(default=None, description="URL o imagen en base64 (data URL)")
    health_status: HealthStatus = HealthStatus.desconocido
    situation: AnimalSituation = AnimalSituation.en_calle
    vulnerability_level: VulnerabilityLevel = VulnerabilityLevel.media
    temperament: Temperament = Temperament.desconocido
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    neighborhood: str | None = Field(default=None, max_length=120)
    comuna: str | None = Field(default=None, max_length=50)


class AnimalCreate(AnimalBase):
    pass


class AnimalUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=3, max_length=64)
    name: str | None = Field(default=None, max_length=120)
    species: Species | None = None
    breed: str | None = None
    sex: Sex | None = None
    estimated_age_months: int | None = Field(default=None, ge=0, le=360)
    color_marks: str | None = None
    photo_url: str | None = None
    health_status: HealthStatus | None = None
    situation: AnimalSituation | None = None
    vulnerability_level: VulnerabilityLevel | None = None
    temperament: Temperament | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    neighborhood: str | None = None
    comuna: str | None = None


class AnimalResponse(AnimalBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_by: uuid.UUID | None = None
    created_at: datetime
    updated_at: datetime
