# Abordaje de Normas ISO

Relación concreta entre los lineamientos normativos y los artefactos del proyecto.

## ISO 9001 — Gestión de la calidad en el proceso

| Requisito abordado | Evidencia |
|---|---|
| Planificación y control de procesos | `PLAN_DE_TRABAJO.md`: 4 roles, 6 sprints, backlog MoSCoW, matriz R/C/T y definición de terminado (DoD). |
| Control de cambios y trazabilidad | Repositorio DevOps con commits/PRs por integrante, migraciones versionadas en `alembic/versions/` (`0002_add_animal_name.py`). |
| Control de documentos | `README.md`, `Proyecto.md`, `docs/uml/*.puml`, `docs/calidad/reporte_metricas.md` versionados en el repositorio. |
| Medición y mejora continua | `tools/generar_metricas.py` genera métricas reproducibles; `docs/calidad/codigo_limpio.md` registra hallazgos y acciones de mejora. |

## ISO 27001 — Seguridad de la información

| Control abordado | Evidencia |
|---|---|
| Control de acceso | RBAC con 4 roles en `app/models/enums.py` y `require_roles()` en `app/api/deps.py`; endpoints sensibles (KPIs, eliminación, usuarios) restringidos por rol. |
| Identificación y autenticación | JWT HS256 + OAuth2 password flow (`app/core/security.py`, `app/api/v1/endpoints/auth.py`); contraseñas con hash bcrypt (`pwd_context`). |
| Protección de datos personales | Campos PII de adoptantes (`Adopter.document_id`, `phone`, `email`, `address`) solo visibles para personal municipal (`GET /adoptions/adopters` requiere rol staff). |
| Configuración segura | `SECRET_KEY`, credenciales y host de BD externalizados a variables de entorno (`.env.example`, `docker-compose.yml`). |
| Integridad y respaldo | Restricciones `UNIQUE` en `Animal.code` y `Adopter.document_id`; borrado controlado con limpieza de dependencias; volumen persistente `postgres_data` en Docker Compose. |

> Pendiente para producción: HTTPS obligatorio, rotación de `SECRET_KEY`, políticas de retención y auditoría de accesos.

## ISO/IEC 25010 — Calidad del producto software

| Característica | Evidencia |
|---|---|
| Funcionalidad | 44 endpoints cubriendo los 5 módulos solicitados + reportes avistamientos. |
| Fiabilidad | Validación Pydantic, transacciones con `commit/rollback` automático de SQLAlchemy y manejo de errores HTTP/frontend. |
| Usabilidad | Interfaz web responsive, formularios con cálculo automático de edad y código, captura GPS con un botón, mensajes de confirmación y error. |
| Eficiencia | Consultas SQLAlchemy async con `select`, paginación `limit/offset`, índices en `code`, `comuna`, `neighborhood`, `next_due_at`. |
| Mantenibilidad | Arquitectura modular, complejidad ciclomática media 2.64, documentación OpenAPI automática y diagramas UML. |
| Portabilidad | Docker/Docker Compose; cliente Web, escritorio multiplataforma (Python/Tkinter) y móvil Android (Kotlin/Compose). |
| Compatibilidad / Interoperabilidad | API REST JSON consumida por los tres entornos; exportación CSV para la Alcaldía. |

## ISO/IEC 29119 — Pruebas de software

| Práctica | Evidencia |
|---|---|
| Plan y casos de prueba | `tests/test_mvp.py` valida bootstrap, login, registro de animal, vacuna, alerta, adoptante, solicitud y KPIs. |
| Entorno de pruebas aislado | `tests/conftest.py` usa SQLite en memoria con `aiosqlite` y override de dependencia `get_db`, sin afectar PostgreSQL. |
| Pruebas automatizadas | `pytest` + `pytest-asyncio` + `httpx.AsyncClient` (`pytest.ini`, `requirements.txt`). |
| Registro de resultados | Ejecución documentada en `README.md` y reporte métrico (`docs/calidad/reporte_metricas.md`). |
| Mejora planeada | Ampliar a pruebas de RBAC, alertas de desparasitación, exportación CSV y cobertura ≥ 80% (Sprint 6 del plan). |
