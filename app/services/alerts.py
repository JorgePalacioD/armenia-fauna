from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.animal import Animal
from app.models.health import VaccinationRecord
from app.schemas.health import VaccineAlert


async def get_vaccine_alerts(db: AsyncSession, days_ahead: int = 7) -> list[VaccineAlert]:
    """Retorna vacunas vencidas o próximas a vencer dentro de `days_ahead` días."""
    limit_date = date.today().toordinal() + days_ahead
    target = date.fromordinal(limit_date)
    stmt = (
        select(VaccinationRecord, Animal.code)
        .join(Animal, Animal.id == VaccinationRecord.animal_id)
        .where(VaccinationRecord.next_due_at.is_not(None), VaccinationRecord.next_due_at <= target)
        .order_by(VaccinationRecord.next_due_at.asc())
    )
    rows = (await db.execute(stmt)).all()
    today = date.today()
    alerts: list[VaccineAlert] = []
    for record, code in rows:
        due = record.next_due_at
        assert due is not None
        alerts.append(
            VaccineAlert(
                animal_id=record.animal_id,
                animal_code=code,
                vaccine_type=record.vaccine_type,
                next_due_at=due,
                days_overdue=(today - due).days,
            )
        )
    return alerts
