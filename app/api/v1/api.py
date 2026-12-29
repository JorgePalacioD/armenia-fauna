from fastapi import APIRouter

from app.api.v1.endpoints import adoptions, animals, auth, health, reports, sightings, sterilizations

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Autenticación"])
api_router.include_router(animals.router, prefix="/animals", tags=["Animales"])
api_router.include_router(health.router, prefix="/health", tags=["Sanidad"])
api_router.include_router(sterilizations.router, prefix="/sterilizations", tags=["Esterilización"])
api_router.include_router(adoptions.router, prefix="/adoptions", tags=["Adopciones"])
api_router.include_router(sightings.router, prefix="/sightings", tags=["Avistamientos"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reportes"])
