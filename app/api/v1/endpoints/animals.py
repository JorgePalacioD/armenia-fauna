import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.animal import Animal
from app.models.enums import AnimalSituation, Species, UserRole, VulnerabilityLevel
from app.models.user import User
from app.models.health import VaccinationRecord, DewormingRecord, ClinicalRecord
from app.models.sterilization import SterilizationRecord
from app.models.adoption import AdoptionRequest, PostAdoptionFollowUp
from app.schemas.animal import AnimalCreate, AnimalResponse, AnimalUpdate

router = APIRouter()

STAFF_ROLES = (UserRole.admin_alcaldia, UserRole.operador_veterinario, UserRole.brigadista_rescatista)


async def _generate_next_code(db: AsyncSession) -> str:
    # Genera código incremental tipo 00001, 00002...
    result = (await db.execute(select(Animal.code))).scalars().all()
    max_num = 0
    for code in result:
        if code and code.isdigit():
            max_num = max(max_num, int(code))
    return str(max_num + 1).zfill(5)


@router.post("/", response_model=AnimalResponse, status_code=status.HTTP_201_CREATED)
async def create_animal(
    payload: AnimalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(*STAFF_ROLES)),
) -> Animal:
    data = payload.model_dump()
    if not data.get("code"):
        data["code"] = await _generate_next_code(db)
    exists = (await db.execute(select(Animal).where(Animal.code == data["code"]))).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="Ya existe un animal con ese código")
    animal = Animal(**data, created_by=current_user.id)
    db.add(animal)
    await db.commit()
    await db.refresh(animal)
    return animal


@router.get("/", response_model=list[AnimalResponse])
async def list_animals(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
    species: Species | None = None,
    situation: AnimalSituation | None = None,
    comuna: str | None = None,
    neighborhood: str | None = None,
    vulnerability: VulnerabilityLevel | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Animal]:
    stmt = select(Animal)
    if species:
        stmt = stmt.where(Animal.species == species)
    if situation:
        stmt = stmt.where(Animal.situation == situation)
    if comuna:
        stmt = stmt.where(Animal.comuna == comuna)
    if neighborhood:
        stmt = stmt.where(Animal.neighborhood == neighborhood)
    if vulnerability:
        stmt = stmt.where(Animal.vulnerability_level == vulnerability)
    stmt = stmt.order_by(Animal.created_at.desc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


@router.get("/heatmap")
async def animals_heatmap(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin_alcaldia, UserRole.brigadista_rescatista)),
    comuna: str | None = None,
    situation: AnimalSituation | None = None,
) -> list[dict]:
    """Puntos georreferenciados para mapas de calor de densidad poblacional."""
    stmt = select(Animal.id, Animal.species, Animal.latitude, Animal.longitude, Animal.comuna, Animal.neighborhood, Animal.situation).where(
        Animal.latitude.is_not(None), Animal.longitude.is_not(None)
    )
    if comuna:
        stmt = stmt.where(Animal.comuna == comuna)
    if situation:
        stmt = stmt.where(Animal.situation == situation)
    rows = (await db.execute(stmt)).all()
    return [
        {
            "id": str(r.id),
            "species": r.species.value,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "comuna": r.comuna,
            "neighborhood": r.neighborhood,
            "situation": r.situation.value,
        }
        for r in rows
    ]


@router.get("/{animal_id}", response_model=AnimalResponse)
async def get_animal(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> Animal:
    animal = (await db.execute(select(Animal).where(Animal.id == animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    return animal


@router.patch("/{animal_id}", response_model=AnimalResponse)
async def update_animal(
    animal_id: uuid.UUID,
    payload: AnimalUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*STAFF_ROLES)),
) -> Animal:
    animal = (await db.execute(select(Animal).where(Animal.id == animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(animal, field, value)
    await db.commit()
    await db.refresh(animal)
    return animal

@router.delete("/{animal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_animal(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin_alcaldia)),
) -> None:
    animal = (await db.execute(select(Animal).where(Animal.id == animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    # Eliminar registros relacionados para evitar bloqueos por FK.
    adoption_rows = (await db.execute(select(AdoptionRequest).where(AdoptionRequest.animal_id == animal_id))).scalars().all()
    for req in adoption_rows:
        followups = (await db.execute(select(PostAdoptionFollowUp).where(PostAdoptionFollowUp.adoption_request_id == req.id))).scalars().all()
        for f in followups:
            await db.delete(f)
        await db.delete(req)
    for model in (VaccinationRecord, DewormingRecord, ClinicalRecord, SterilizationRecord):
        rows = (await db.execute(select(model).where(model.animal_id == animal_id))).scalars().all()
        for row in rows:
            await db.delete(row)
    await db.delete(animal)
    await db.commit()

