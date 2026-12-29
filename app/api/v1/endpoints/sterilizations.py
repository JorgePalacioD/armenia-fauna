import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.animal import Animal
from app.models.enums import UserRole
from app.models.sterilization import SterilizationCampaign, SterilizationRecord
from app.models.user import User
from app.schemas.sterilization import CampaignCreate, CampaignResponse, SterilizationCreate, SterilizationResponse, SterilizationUpdate

router = APIRouter()
VET_ROLES = (UserRole.admin_alcaldia, UserRole.operador_veterinario)


@router.post("/animals/{animal_id}", response_model=SterilizationResponse, status_code=status.HTTP_201_CREATED)
async def create_sterilization(
    animal_id: uuid.UUID,
    payload: SterilizationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES)),
) -> SterilizationRecord:
    animal = (await db.execute(select(Animal).where(Animal.id == animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    record = SterilizationRecord(animal_id=animal_id, **payload.model_dump())
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/animals/{animal_id}", response_model=list[SterilizationResponse])
async def list_sterilizations(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[SterilizationRecord]:
    stmt = (
        select(SterilizationRecord)
        .where(SterilizationRecord.animal_id == animal_id)
        .order_by(SterilizationRecord.created_at.desc())
    )
    return list((await db.execute(stmt)).scalars().all())


@router.post("/campaigns", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    payload: CampaignCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES)),
) -> SterilizationCampaign:
    campaign = SterilizationCampaign(**payload.model_dump())
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.get("/campaigns", response_model=list[CampaignResponse])
async def list_campaigns(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
    comuna: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[SterilizationCampaign]:
    stmt = select(SterilizationCampaign)
    if comuna:
        stmt = stmt.where(SterilizationCampaign.comuna == comuna)
    stmt = stmt.order_by(SterilizationCampaign.campaign_date.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.get("/campaigns/summary")
async def campaigns_summary(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin_alcaldia, UserRole.operador_veterinario)),
) -> list[dict]:
    """Métricas de cobertura de esterilización por comuna."""
    stmt = (
        select(
            SterilizationCampaign.comuna,
            func.count(SterilizationCampaign.id).label("campaigns"),
            func.coalesce(func.sum(SterilizationCampaign.animals_sterilized), 0).label("animals_sterilized"),
        )
        .group_by(SterilizationCampaign.comuna)
        .order_by(SterilizationCampaign.comuna)
    )
    rows = (await db.execute(stmt)).all()
    return [
        {"comuna": r.comuna, "campaigns": r.campaigns, "animals_sterilized": int(r.animals_sterilized)}
        for r in rows
    ]


@router.patch("/records/{record_id}", response_model=SterilizationResponse)
async def update_sterilization(record_id: uuid.UUID, payload: SterilizationUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(SterilizationRecord).where(SterilizationRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de esterilización no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    await db.commit(); await db.refresh(record); return record


@router.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sterilization(record_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(SterilizationRecord).where(SterilizationRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de esterilización no encontrado")
    await db.delete(record); await db.commit()
