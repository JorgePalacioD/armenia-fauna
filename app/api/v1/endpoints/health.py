import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.animal import Animal
from app.models.enums import UserRole
from app.models.health import ClinicalRecord, DewormingRecord, VaccinationRecord
from app.models.user import User
from app.schemas.health import (
    ClinicalRecordCreate,
    ClinicalRecordResponse,
    ClinicalRecordUpdate,
    DewormingCreate,
    DewormingResponse,
    DewormingUpdate,
    VaccinationCreate,
    VaccinationResponse,
    VaccinationUpdate,
    VaccineAlert,
)
from app.services.alerts import get_vaccine_alerts

router = APIRouter()
VET_ROLES = (UserRole.admin_alcaldia, UserRole.operador_veterinario)


async def _get_animal_or_404(db: AsyncSession, animal_id: uuid.UUID) -> Animal:
    animal = (await db.execute(select(Animal).where(Animal.id == animal_id))).scalar_one_or_none()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal no encontrado")
    return animal


@router.post("/animals/{animal_id}/vaccinations", response_model=VaccinationResponse, status_code=status.HTTP_201_CREATED)
async def add_vaccination(
    animal_id: uuid.UUID,
    payload: VaccinationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES)),
) -> VaccinationRecord:
    await _get_animal_or_404(db, animal_id)
    record = VaccinationRecord(animal_id=animal_id, **payload.model_dump())
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/animals/{animal_id}/vaccinations", response_model=list[VaccinationResponse])
async def list_vaccinations(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[VaccinationRecord]:
    await _get_animal_or_404(db, animal_id)
    stmt = select(VaccinationRecord).where(VaccinationRecord.animal_id == animal_id).order_by(VaccinationRecord.applied_at.desc())
    return list((await db.execute(stmt)).scalars().all())


@router.post("/animals/{animal_id}/dewormings", response_model=DewormingResponse, status_code=status.HTTP_201_CREATED)
async def add_deworming(
    animal_id: uuid.UUID,
    payload: DewormingCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES)),
) -> DewormingRecord:
    await _get_animal_or_404(db, animal_id)
    record = DewormingRecord(animal_id=animal_id, **payload.model_dump())
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/animals/{animal_id}/dewormings", response_model=list[DewormingResponse])
async def list_dewormings(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DewormingRecord]:
    await _get_animal_or_404(db, animal_id)
    stmt = select(DewormingRecord).where(DewormingRecord.animal_id == animal_id).order_by(DewormingRecord.applied_at.desc())
    return list((await db.execute(stmt)).scalars().all())


@router.post("/animals/{animal_id}/clinical-records", response_model=ClinicalRecordResponse, status_code=status.HTTP_201_CREATED)
async def add_clinical_record(
    animal_id: uuid.UUID,
    payload: ClinicalRecordCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES)),
) -> ClinicalRecord:
    await _get_animal_or_404(db, animal_id)
    record = ClinicalRecord(animal_id=animal_id, **payload.model_dump())
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/animals/{animal_id}/clinical-records", response_model=list[ClinicalRecordResponse])
async def list_clinical_records(
    animal_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ClinicalRecord]:
    await _get_animal_or_404(db, animal_id)
    stmt = select(ClinicalRecord).where(ClinicalRecord.animal_id == animal_id).order_by(ClinicalRecord.created_at.desc())
    return list((await db.execute(stmt)).scalars().all())


@router.get("/alerts/vaccinations", response_model=list[VaccineAlert])
async def vaccination_alerts(
    days_ahead: int = Query(default=7, ge=0, le=365),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(*VET_ROLES, UserRole.brigadista_rescatista)),
) -> list[VaccineAlert]:
    """Vacunas vencidas o próximas a vencer (alertas de refuerzo)."""
    return await get_vaccine_alerts(db, days_ahead=days_ahead)


@router.patch("/vaccinations/{record_id}", response_model=VaccinationResponse)
async def update_vaccination(record_id: uuid.UUID, payload: VaccinationUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(VaccinationRecord).where(VaccinationRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de vacunación no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    await db.commit(); await db.refresh(record); return record


@router.delete("/vaccinations/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vaccination(record_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(VaccinationRecord).where(VaccinationRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de vacunación no encontrado")
    await db.delete(record); await db.commit()


@router.patch("/dewormings/{record_id}", response_model=DewormingResponse)
async def update_deworming(record_id: uuid.UUID, payload: DewormingUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(DewormingRecord).where(DewormingRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de desparasitación no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    await db.commit(); await db.refresh(record); return record


@router.delete("/dewormings/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deworming(record_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(DewormingRecord).where(DewormingRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro de desparasitación no encontrado")
    await db.delete(record); await db.commit()


@router.patch("/clinical-records/{record_id}", response_model=ClinicalRecordResponse)
async def update_clinical_record(record_id: uuid.UUID, payload: ClinicalRecordUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(ClinicalRecord).where(ClinicalRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro clínico no encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    await db.commit(); await db.refresh(record); return record


@router.delete("/clinical-records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_clinical_record(record_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles(*VET_ROLES))):
    record = (await db.execute(select(ClinicalRecord).where(ClinicalRecord.id == record_id))).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Registro clínico no encontrado")
    await db.delete(record); await db.commit()
