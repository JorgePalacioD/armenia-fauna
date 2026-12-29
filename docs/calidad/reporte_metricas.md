# Reporte Métrico — Armenia Fauna Callejera

Generado automáticamente: 2026-12-26T15:04:33 · Fuente: `tools/generar_metricas.py`

## 1. Métricas de proyecto

| Indicador | Valor |
|---|---|
| Entornos integrados | 3 (Web React, Escritorio Python/Tkinter, Móvil Kotlin/Compose) |
| API REST (FastAPI) | 44 endpoints en 7 módulos |
| Módulos de dominio (modelos) | 7 |
| Esquemas Pydantic v2 | 8 |
| Líneas de código (backend + frontend) | 3709 |
| Migraciones Alembic | 1 |

## 2. Métricas de proceso

| Indicador | Valor |
|---|---|
| Casos de prueba automatizados (`pytest`) | 1 |
| Líneas de código de pruebas | 135 |
| Módulos con validación estricta Pydantic | 8 |
| Diagramas UML documentados | 4 (casos de uso, clases, secuencia, despliegue) |
| Normas ISO abordadas | 4 (9001, 27001, 25010, 29119) |

## 3. Métricas de producto

| Indicador | Valor |
|---|---|
| Archivos Python / Frontend | 45 / 13 |
| LOC backend / frontend | 2331 / 1243 |
| Funciones backend analizadas | 83 |
| Complejidad ciclomática media | 2.64 |
| Complejidad ciclomática máxima | 11 (`desktop/client.py` → `_build_create`) |

> La complejidad se calcula por AST sobre funciones Python de `app/`, `desktop/` y `alembic/` (excluye `tests/` y `tools/`), contando nodos de decisión + 1. Un valor medio < 3 indica funciones cortas y de baja ramificación.
