import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import SterilizationStatus


class SterilizationRecord(Base):
    __tablename__ = "sterilization_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    animal_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("animals.id"), nullable=False, index=True)
    status: Mapped[SterilizationStatus] = mapped_column(
        Enum(SterilizationStatus, name="sterilization_status"), nullable=False
    )
    procedure_date: Mapped[date | None] = mapped_column(Date)
    veterinarian: Mapped[str | None] = mapped_column(String(255))
    responsible_entity: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="sterilizations")


class SterilizationCampaign(Base):
    __tablename__ = "sterilization_campaigns"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    comuna: Mapped[str | None] = mapped_column(String(50), index=True)
    neighborhood: Mapped[str | None] = mapped_column(String(120))
    campaign_date: Mapped[date] = mapped_column(Date, nullable=False)
    animals_sterilized: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
