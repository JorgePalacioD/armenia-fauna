from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.database import Base, engine
# Import models so metadata is registered for create_all.
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    # MVP: crea tablas automáticamente si no existen. En producción usar Alembic.
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        # Permite iniciar la app sin DB disponible (p. ej. pruebas o generación de OpenAPI).
        pass
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "MVP para clasificación, control poblacional, gestión sanitaria y adopción "
        "de fauna callejera en Armenia, Quindío."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["Sistema"])
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
