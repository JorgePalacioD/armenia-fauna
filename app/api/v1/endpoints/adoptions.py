import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.adoption import Adopter, AdoptionRequest, PostAdoptionFollowUp
from app.models.animal import Animal
from app.models.enums import AdoptionStatus, AnimalSituation, Species, UserRole
from app.models.user import User
from app.schemas.adoption import (
    AdopterCreate,
    AdopterResponse,
    AdoptionRequestCreate,
    AdoptionRequestResponse,
    AdoptionRequestUpdate,
    FollowUpCreate,
    FollowUpResponse,
    FollowUpUpdate,
)
from app.schemas.animal import AnimalResponse

router = APIRouter()
STAFF = (UserRole.admin_alcaldia, UserRole.operador_veterinario, UserRole.brigadista_rescatista)


@router.get("/catalog", response_model=list[AnimalResponse])
async def adoption_catalog(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
    species: Species | None = None,
    comuna: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Animal]:
    """Catálogo de animales aptos para adopción."""
    adoptable = [
        AnimalSituation.en_centro_bienestar,
        AnimalSituation.en_hogar_paso,
        AnimalSituation.en_proceso_adopcion,
    ]
    stmt = select(Animal).where(Animal.situation.in_(adoptable))
    if species:
        stmt = stmt.where(Animal.species == species)
    if comuna:
        stmt = stmt.where(Animal.comuna == comuna)
    stmt = stmt.order_by(Animal.created_at.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.post("/adopters", response_model=AdopterResponse, status_code=status.HTTP_201_CREATED)
async def create_adopter(
    payload: AdopterCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Adopter:
    exists = (await db.execute(select(Adopter).where(Adopter.document_id == payload.document_id))).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="Ya existe un adoptante con ese documento")
    adopter = Adopter(**payload.model_dump(), user_id=current_user.id)
    db.add(adopter)
    await db.commit()
    await db.refresh(adopter)
    return adopter


@router.get("/adopters", response_model=list[AdopterResponse])
async def list_adopters(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Adopter]:
    stmt = select(Adopter).order_by(Adopter.created_at.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.post("/requests", response_model=AdoptionRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_adoption_request(
    payload: AdoptionRequestCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> AdoptionRequest:
    animal = (await db.execute(select(Animal).where(Animal.id == payload.animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    adopter = (await db.execute(select(Adopter).where(Adopter.id == payload.adopter_id))).scalar_one_or_none()
    if not adopter:
        raise HTTPException(status_code=404, detail="Adoptante no encontrado")

    request = AdoptionRequest(**payload.model_dump())
    db.add(request)
    # Marcar animal en proceso de adopción cuando se crea solicitud.
    if animal.situation in {AnimalSituation.en_centro_bienestar, AnimalSituation.en_hogar_paso}:
        animal.situation = AnimalSituation.en_proceso_adopcion
    await db.commit()
    await db.refresh(request)
    return request


@router.get("/requests", response_model=list[AdoptionRequestResponse])
async def list_adoption_requests(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
    status_filter: AdoptionStatus | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[AdoptionRequest]:
    stmt = select(AdoptionRequest)
    if status_filter:
        stmt = stmt.where(AdoptionRequest.status == status_filter)
    stmt = stmt.order_by(AdoptionRequest.created_at.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.patch("/requests/{request_id}", response_model=AdoptionRequestResponse)
async def update_adoption_request(
    request_id: uuid.UUID,
    payload: AdoptionRequestUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
) -> AdoptionRequest:
    req = (await db.execute(select(AdoptionRequest).where(AdoptionRequest.id == request_id))).scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(req, field, value)

    # Si se aprueba y hay acta/entrega, marcar animal como adoptado.
    if req.status == AdoptionStatus.aprobada:
        animal = (await db.execute(select(Animal).where(Animal.id == req.animal_id))).scalar_one_or_none()
        if animal:
            animal.situation = AnimalSituation.adoptado
    await db.commit()
    await db.refresh(req)
    return req


@router.post("/requests/{request_id}/followups", response_model=FollowUpResponse, status_code=status.HTTP_201_CREATED)
async def create_followup(
    request_id: uuid.UUID,
    payload: FollowUpCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
) -> PostAdoptionFollowUp:
    req = (await db.execute(select(AdoptionRequest).where(AdoptionRequest.id == request_id))).scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    followup = PostAdoptionFollowUp(adoption_request_id=request_id, **payload.model_dump())
    db.add(followup)
    await db.commit()
    await db.refresh(followup)
    return followup


@router.patch("/followups/{followup_id}", response_model=FollowUpResponse)
async def update_followup(
    followup_id: uuid.UUID,
    payload: FollowUpUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
) -> PostAdoptionFollowUp:
    followup = (await db.execute(select(PostAdoptionFollowUp).where(PostAdoptionFollowUp.id == followup_id))).scalar_one_or_none()
    if not followup:
        raise HTTPException(status_code=404, detail="Seguimiento no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(followup, field, value)
    await db.commit()
    await db.refresh(followup)
    return followup


@router.get("/requests/{request_id}/followups", response_model=list[FollowUpResponse])
async def list_followups(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF)),
) -> list[PostAdoptionFollowUp]:
    stmt = (
        select(PostAdoptionFollowUp)
        .where(PostAdoptionFollowUp.adoption_request_id == request_id)
        .order_by(PostAdoptionFollowUp.scheduled_at.asc())
    )
    return list((await db.execute(stmt)).scalars().all())
