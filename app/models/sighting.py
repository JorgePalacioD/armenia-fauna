import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, func
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import Species


class SightingReport(Base):
    __tablename__ = "sighting_reports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    species: Mapped[Species] = mapped_column(Enum(Species, name="species"), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    neighborhood: Mapped[str | None] = mapped_column(String(120), index=True)
    comuna: Mapped[str | None] = mapped_column(String(50), index=True)
    reporter_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(30), default="nuevo", nullable=False)  # nuevo, atendido, descartado
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
