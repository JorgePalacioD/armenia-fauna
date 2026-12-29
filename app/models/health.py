import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import DewormingKind


class VaccinationRecord(Base):
    __tablename__ = "vaccination_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    animal_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("animals.id"), nullable=False, index=True)
    vaccine_type: Mapped[str] = mapped_column(String(120), nullable=False)  # rabia, triple, quintuple, etc.
    lot: Mapped[str | None] = mapped_column(String(80))
    applied_at: Mapped[date] = mapped_column(Date, nullable=False)
    next_due_at: Mapped[date | None] = mapped_column(Date, index=True)
    veterinarian: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="vaccinations")


class DewormingRecord(Base):
    __tablename__ = "deworming_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    animal_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("animals.id"), nullable=False, index=True)
    kind: Mapped[DewormingKind] = mapped_column(Enum(DewormingKind, name="deworming_kind"), nullable=False)
    product: Mapped[str | None] = mapped_column(String(120))
    active_ingredient: Mapped[str | None] = mapped_column(String(120))
    applied_at: Mapped[date] = mapped_column(Date, nullable=False)
    next_due_at: Mapped[date | None] = mapped_column(Date, index=True)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="dewormings")


class ClinicalRecord(Base):
    __tablename__ = "clinical_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    animal_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("animals.id"), nullable=False, index=True)
    diagnosis: Mapped[str] = mapped_column(Text, nullable=False)
    treatment: Mapped[str | None] = mapped_column(Text)
    zoonotic_alert: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    alert_zone: Mapped[str | None] = mapped_column(String(120))  # comuna/barrio de alerta
    veterinarian: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="clinical_records")
