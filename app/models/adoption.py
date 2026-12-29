import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AdoptionStatus


class Adopter(Base):
    __tablename__ = "adopters"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    document_id: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(255))
    address: Mapped[str | None] = mapped_column(String(255))
    housing_type: Mapped[str | None] = mapped_column(String(80))  # casa, apartamento, finca, etc.
    responsible_commitment: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    requests = relationship("AdoptionRequest", back_populates="adopter")


class AdoptionRequest(Base):
    __tablename__ = "adoption_requests"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    animal_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("animals.id"), nullable=False, index=True)
    adopter_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("adopters.id"), nullable=False, index=True)
    status: Mapped[AdoptionStatus] = mapped_column(
        Enum(AdoptionStatus, name="adoption_status"), default=AdoptionStatus.pendiente, nullable=False
    )
    request_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    evaluation_notes: Mapped[str | None] = mapped_column(Text)
    delivery_date: Mapped[date | None] = mapped_column(Date)
    delivery_act_number: Mapped[str | None] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    animal = relationship("Animal", back_populates="adoption_requests")
    adopter = relationship("Adopter", back_populates="requests")
    followups = relationship("PostAdoptionFollowUp", back_populates="adoption_request", cascade="all, delete-orphan")


class PostAdoptionFollowUp(Base):
    __tablename__ = "post_adoption_followups"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    adoption_request_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("adoption_requests.id"), nullable=False, index=True
    )
    scheduled_at: Mapped[date] = mapped_column(Date, nullable=False)
    completed_at: Mapped[date | None] = mapped_column(Date)
    report: Mapped[str | None] = mapped_column(Text)
    welfare_ok: Mapped[bool | None] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    adoption_request = relationship("AdoptionRequest", back_populates="followups")
