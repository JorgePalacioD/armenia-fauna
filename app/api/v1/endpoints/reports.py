import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.database import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.report import KPIReport
from app.services.metrics import get_kpis

router = APIRouter()


@router.get("/kpis", response_model=KPIReport)
async def kpis(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin_alcaldia, UserRole.operador_veterinario)),
) -> KPIReport:
    return await get_kpis(db)


@router.get("/kpis/export.csv")
async def kpis_export_csv(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin_alcaldia)),
) -> StreamingResponse:
    report = await get_kpis(db)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["metric", "value"])
    writer.writerow(["total_animals", report.total_animals])
    writer.writerow(["sterilized_count", report.sterilized_count])
    writer.writerow(["sterilization_rate_percent", report.sterilization_rate])
    writer.writerow(["vaccinated_animals", report.vaccinated_animals])
    writer.writerow(["vaccination_coverage_percent", report.vaccination_coverage])
    writer.writerow(["dewormed_animals_active", report.dewormed_animals])
    writer.writerow(["active_deworming_coverage_percent", report.active_deworming_coverage])
    writer.writerow(["adopted_count", report.adopted_count])
    writer.writerow(["adoption_rate_percent", report.adoption_rate])
    writer.writerow([])
    writer.writerow(["comuna", "total_animals"])
    for row in report.total_by_comuna:
        writer.writerow([row.comuna or "sin_comuna", row.total])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=kpis_armenia_fauna.csv"},
    )
