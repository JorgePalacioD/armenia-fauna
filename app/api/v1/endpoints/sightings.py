import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.enums import UserRole
from app.models.sighting import SightingReport
from app.models.user import User
from app.schemas.sighting import SightingCreate, SightingResponse, SightingUpdate

router = APIRouter()
STAFF = (UserRole.admin_alcaldia, UserRole.operador_veterinario, UserRole.brigadista_rescatista)


@router.post("/", response_model=SightingResponse, status_code=status.HTTP_201_CREATED)
async def create_sighting(
    payload: SightingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SightingReport:
    sighting = SightingReport(**payload.model_dump(), reporter_id=current_user.id)
    db.add(sighting)
    await db.commit()
    await db.refresh(sighting)
    return sighting


@router.get("/", response_model=list[SightingResponse])
async def list_sightings(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
    comuna: str | None = None,
    status_filter: str | None = Query(default=None, pattern="^(nuevo|atendido|descartado)$"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[SightingReport]:
    stmt = select(SightingReport)
    if comuna:
        stmt = stmt.where(SightingReport.comuna == comuna)
    if status_filter:
        stmt = stmt.where(SightingReport.status == status_filter)
    stmt = stmt.order_by(SightingReport.created_at.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.patch("/{sighting_id}", response_model=SightingResponse)
async def update_sighting_status(
    sighting_id: uuid.UUID,
    payload: SightingUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
) -> SightingReport:
    sighting = (await db.execute(select(SightingReport).where(SightingReport.id == sighting_id))).scalar_one_or_none()
    if not sighting:
        raise HTTPException(status_code=404, detail="Reporte de avistamiento no encontrado")
    sighting.status = payload.status
    await db.commit()
    await db.refresh(sighting)
    return sighting
