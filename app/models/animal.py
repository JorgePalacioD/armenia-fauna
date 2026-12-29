import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, func
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AnimalSituation, HealthStatus, Sex, Species, Temperament, VulnerabilityLevel


class Animal(Base):
    __tablename__ = "animals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    species: Mapped[Species] = mapped_column(Enum(Species, name="species"), nullable=False)
    breed: Mapped[str | None] = mapped_column(String(120))
    sex: Mapped[Sex] = mapped_column(Enum(Sex, name="sex"), default=Sex.desconocido, nullable=False)
    estimated_age_months: Mapped[int | None] = mapped_column()
    color_marks: Mapped[str | None] = mapped_column(Text)
    photo_url: Mapped[str | None] = mapped_column(Text)  # URL o imagen en base64 (data URL)
    health_status: Mapped[HealthStatus] = mapped_column(
        Enum(HealthStatus, name="health_status"), default=HealthStatus.desconocido, nullable=False
    )
    situation: Mapped[AnimalSituation] = mapped_column(
        Enum(AnimalSituation, name="animal_situation"), default=AnimalSituation.en_calle, nullable=False
    )
    vulnerability_level: Mapped[VulnerabilityLevel] = mapped_column(
        Enum(VulnerabilityLevel, name="vulnerability_level"), default=VulnerabilityLevel.media, nullable=False
    )
    temperament: Mapped[Temperament] = mapped_column(
        Enum(Temperament, name="temperament"), default=Temperament.desconocido, nullable=False
    )

    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    neighborhood: Mapped[str | None] = mapped_column(String(120), index=True)
    comuna: Mapped[str | None] = mapped_column(String(50), index=True)

    created_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    created_by_user = relationship("User", back_populates="animals_registered")
    sterilizations = relationship("SterilizationRecord", back_populates="animal", cascade="all, delete-orphan")
    vaccinations = relationship("VaccinationRecord", back_populates="animal", cascade="all, delete-orphan")
    dewormings = relationship("DewormingRecord", back_populates="animal", cascade="all, delete-orphan")
    clinical_records = relationship("ClinicalRecord", back_populates="animal", cascade="all, delete-orphan")
    adoption_requests = relationship("AdoptionRequest", back_populates="animal", cascade="all, delete-orphan")
