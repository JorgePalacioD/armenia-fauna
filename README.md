# Armenia Fauna Callejera — Proyecto ACA (Calidad de Software)

Sistema de información **multiplataforma** para la **Alcaldía de Armenia (Quindío, Colombia)** orientado a la **clasificación, control poblacional, gestión sanitaria y adopción** de fauna callejera (caninos y felinos), alineado con la Ley 1774 de 2016 y la Ley 2054 de 2020.

El producto centraliza la trazabilidad del ciclo de vida del animal (reporte/rescate, ficha única, atención sanitaria, esterilización, adopción y seguimiento post-adopción) y se entrega en **tres entornos integrados** sobre una misma API REST: **Sitio Web**, **Aplicación de Escritorio** y **Aplicación Móvil**.

> Documento principal bajo norma IEEE: [`Proyecto.md`](Proyecto.md) · Plan de trabajo para 4 personas: [`PLAN_DE_TRABAJO.md`](PLAN_DE_TRABAJO.md) · Evidencias de calidad: [`docs/calidad/`](docs/calidad/) · Diagramas UML: [`docs/uml/`](docs/uml/).

## Stack

- **Backend:** Python 3.11+ · FastAPI · Pydantic v2 · SQLAlchemy 2.0 (async) · PostgreSQL 16 · Alembic · JWT/OAuth2 + bcrypt · Docker Compose
- **Sitio Web:** React 18 + Vite + React Router (`frontend/`)
- **Escritorio:** Python 3.11 + Tkinter + PyInstaller (`desktop/`)
- **Móvil:** Kotlin + Jetpack Compose + Android SDK 34 (`mobile/`)
- **Pruebas y calidad:** pytest + httpx + aiosqlite · `tools/generar_metricas.py`

## Módulos implementados

1. **Animales (ficha y clasificación):** registro único con **código incremental automático desde `00001`**, nombre, foto (URL o base64), mes/año de nacimiento con **cálculo automático de edad**, especie, raza, sexo, señas, salud, situación, vulnerabilidad, temperamento y **georreferenciación por dispositivo** (lat/lon, barrio, comuna). Incluye mapa de calor, edición y eliminación (solo `admin_alcaldia`).
2. **Sanidad:** vacunas (con próximo refuerzo y alertas), desparasitación interna/externa, historial clínico con alertas zoonóticas, y edición/eliminación de anotaciones (`admin_alcaldia`, `operador_veterinario`).
3. **Esterilización y control poblacional:** historial reproductivo por animal y campañas/brigadas por comuna con métricas de cobertura, con edición/eliminación de registros.
4. **Adopciones:** catálogo de animales aptos, adoptantes, solicitudes (`pendiente`, `en_estudio`, `aprobada`, `rechazada`), acta de entrega y seguimientos post-adopción.
5. **Avistamientos y KPIs:** reportes ciudadanos con ubicación, indicadores por comuna/situación, tasa de esterilización, cobertura de vacunación y desparasitación, tasa de adopción, exportación CSV/JSON.

## Roles (RBAC)

| Rol | Permisos principales |
|---|---|
| `admin_alcaldia` | Gestión total, usuarios, eliminación de animales, adopciones y métricas |
| `operador_veterinario` | Registro clínico, vacunas, desparasitación, esterilizaciones y edición de anotaciones |
| `brigadista_rescatista` | Registro/clasificación de animales, geolocalización y consulta operativa |
| `ciudadano_adoptante` | Reporte de avistamientos, consulta de catálogo y solicitud de adopción |

## Estructura del proyecto

```text
.
├── Proyecto.md                # Documento IEEE (Cap. 1 Anteproyecto, Cap. 2 Aplicación, Cap. 3 Conclusiones)
├── PLAN_DE_TRABAJO.md         # Plan para 4 integrantes, sprints, RACI, DoD y checklist DevOps
├── README.md                  # Este archivo
├── app/                       # Backend FastAPI (core, models, schemas, api, services)
├── alembic/                   # Migraciones de esquema
├── tests/                     # Pruebas pytest
├── frontend/                  # Entorno Web (React + Vite)
├── desktop/                   # Entorno Escritorio (Python + Tkinter + PyInstaller)
├── mobile/                    # Entorno Móvil (Kotlin + Jetpack Compose)
├── docs/
│   ├── uml/                   # Diagramas UML en PlantUML
│   └── calidad/               # Código limpio, normas ISO y reporte métrico
├── tools/generar_metricas.py  # Generador reproducible de métricas
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Ejecución con Docker (backend + PostgreSQL)

```bash
docker compose up --build
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/health

> El puerto host de PostgreSQL está comentado en `docker-compose.yml` para evitar conflictos con otros servicios; la API conecta internamente por `db:5432`. Aplicar migraciones si la base ya existía: `docker compose exec -T api alembic upgrade head` y `docker compose restart api`.

## Ejecución local (backend)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Ajustar POSTGRES_* en .env

uvicorn app.main:app --reload
```

## Entorno Web (React)

```bash
cd frontend
npm install
npm run dev
```

- Frontend: http://localhost:5173
- El proxy de Vite envía `/api` a `http://localhost:8000` (`frontend/vite.config.js`).
- Build de producción: `npm run build` (salida en `frontend/dist`).

## Entorno de Escritorio (Python/Tkinter)

```bash
cd desktop
python3 client.py
# Compilar ejecutable:
pip install -r requirements.txt
pyinstaller --onefile --name ArmeniaFauna client.py
```

Ver detalles en [`desktop/README.md`](desktop/README.md).

## Entorno Móvil (Kotlin + Jetpack Compose)

Abrir `mobile/` en Android Studio (JDK 17, Android SDK 34) y ejecutar `app`, o compilar:

```bash
cd mobile
./gradlew assembleDebug
# APK: mobile/app/build/outputs/apk/debug/app-debug.apk
```

Ver detalles en [`mobile/README.md`](mobile/README.md). Para dispositivo físico, cambiar `API_URL` en `mobile/app/build.gradle.kts` por la IP del servidor.

## Flujo rápido de uso (API)

1. **Bootstrap del primer admin:** `POST /api/v1/auth/register` con `admin@armenia.gov.co` / `secret123` / `admin_alcaldia`.
2. **Login (OAuth2):** `POST /api/v1/auth/login` (form-data: `username`, `password`).
3. **Crear usuarios adicionales (solo admin):** `POST /api/v1/auth/users`.
4. **Registrar animal:** `POST /api/v1/animals/` (dejar `code` vacío para generación automática; enviar `birth_month`/`birth_year` para calcular `estimated_age_months`).
5. **Registrar vacuna / desparasitación / clínica:** `POST /api/v1/health/animals/{animal_id}/vaccinations|dewormings|clinical-records`.
6. **Consultar alertas:** `GET /api/v1/health/alerts/vaccinations?days_ahead=7`.
7. **Catálogo y adopción:** `GET /api/v1/adoptions/catalog`, `POST /api/v1/adoptions/adopters`, `POST /api/v1/adoptions/requests`.
8. **KPIs / exportación:** `GET /api/v1/reports/kpis`, `GET /api/v1/reports/kpis/export.csv`.

## Pruebas y métricas

```bash
pytest -q
python3 tools/generar_metricas.py
```

- Las pruebas usan SQLite en memoria (async) y no dependen de PostgreSQL.
- El generador produce `docs/calidad/reporte_metricas.md` y `docs/calidad/reporte_metricas.json` con métricas de proyecto, proceso y producto.

## Evidencias de calidad

| Documento | Contenido |
|---|---|
| `docs/uml/*.puml` | Casos de uso, clases, secuencia de registro y despliegue multiplataforma |
| `docs/calidad/codigo_limpio.md` | Análisis técnico por principio y acciones de mejora |
| `docs/calidad/normas_iso.md` | Evidencias de ISO 9001, 27001, 25010 y 29119 |
| `docs/calidad/reporte_metricas.md` | Indicadores cuantitativos de proyecto, proceso y producto |

## Notas de diseño

- **Código del animal:** opcional en la API; si se omite, `_generate_next_code()` toma el mayor código numérico existente + 1 con `zfill(5)`.
- **Edad:** calculada en cliente desde mes/año de nacimiento y persistida en `estimated_age_months`.
- **Geolocalización:** `navigator.geolocation` en Web, `FusedLocationProviderClient` en Android, coordenadas manuales en Escritorio. En producción usar HTTPS.
- **Foto:** `photo_url` admite URL o `data URL` base64 (límite de 2 MB en el frontend).
- **Seguridad:** contraseñas bcrypt, JWT con rol en el token, PII de adoptantes restringida a personal municipal. Para producción: HTTPS, rotación de `SECRET_KEY` y auditoría.

## Licencia

Uso institucional para la Alcaldía de Armenia (MVP académico/técnico).
