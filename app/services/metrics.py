from datetime import date

from sqlalchemy import distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.adoption import AdoptionRequest
from app.models.animal import Animal
from app.models.enums import AdoptionStatus, AnimalSituation, SterilizationStatus
from app.models.health import DewormingRecord, VaccinationRecord
from app.models.sterilization import SterilizationRecord
from app.schemas.report import ComunaMetric, KPIReport


async def get_kpis(db: AsyncSession) -> KPIReport:
    total_animals = (await db.execute(select(func.count(Animal.id)))).scalar_one()

    by_comuna_rows = (
        await db.execute(
            select(Animal.comuna, func.count(Animal.id)).group_by(Animal.comuna).order_by(func.count(Animal.id).desc())
        )
    ).all()
    total_by_comuna = [ComunaMetric(comuna=row[0], total=row[1]) for row in by_comuna_rows]

    by_situation_rows = (await db.execute(select(Animal.situation, func.count(Animal.id)).group_by(Animal.situation))).all()
    total_by_situation = {str(row[0].value): row[1] for row in by_situation_rows}

    # Esterilización: animales con último registro en estado esterilizado.
    sterilized_subq = (
        select(SterilizationRecord.animal_id)
        .where(SterilizationRecord.status == SterilizationStatus.esterilizado)
        .distinct()
        .subquery()
    )
    sterilized_count = (await db.execute(select(func.count()).select_from(sterilized_subq))).scalar_one()

    vaccinated_subq = select(VaccinationRecord.animal_id).distinct().subquery()
    vaccinated_animals = (await db.execute(select(func.count()).select_from(vaccinated_subq))).scalar_one()

    today = date.today()
    active_deworming_subq = (
        select(DewormingRecord.animal_id)
        .where(DewormingRecord.next_due_at.is_not(None), DewormingRecord.next_due_at >= today)
        .distinct()
        .subquery()
    )
    dewormed_animals = (await db.execute(select(func.count()).select_from(active_deworming_subq))).scalar_one()

    adopted_count = (
        await db.execute(
            select(func.count(Animal.id)).where(Animal.situation == AnimalSituation.adoptado)
        )
    ).scalar_one()
    # También considerar solicitudes aprobadas con acta de entrega como adopciones concretadas.
    approved_requests = (
        await db.execute(
            select(func.count(distinct(AdoptionRequest.animal_id))).where(
                AdoptionRequest.status == AdoptionStatus.aprobada
            )
        )
    ).scalar_one()
    adopted_total = max(adopted_count, approved_requests)

    def rate(numerator: int, denominator: int) -> float:
        return round((numerator / denominator) * 100, 2) if denominator else 0.0

    return KPIReport(
        total_animals=total_animals,
        total_by_comuna=total_by_comuna,
        total_by_situation=total_by_situation,
        sterilization_rate=rate(sterilized_count, total_animals),
        sterilized_count=sterilized_count,
        vaccination_coverage=rate(vaccinated_animals, total_animals),
        vaccinated_animals=vaccinated_animals,
        active_deworming_coverage=rate(dewormed_animals, total_animals),
        dewormed_animals=dewormed_animals,
        adoption_rate=rate(adopted_total, total_animals),
        adopted_count=adopted_total,
    )
