# Checklist de entregables en el repositorio DevOps

Alineado con la rúbrica del Proyecto ACA (Calidad de Software) y el Capítulo 2.5 de `Proyecto.md`.

| # | Requisito | Ruta / artefacto | Estado local | Verificación final |
|---|---|---|---|---|
| 1 | Código fuente Web | `frontend/` + `frontend/dist/` | Listo | `npm run build` |
| 2 | Código fuente Escritorio | `desktop/client.py`, `desktop/README.md` | Listo | `python3 client.py` |
| 3 | Código fuente Móvil | `mobile/` (Kotlin + Compose) | Listo | `./gradlew assembleDebug` |
| 4 | Backend y base de datos | `app/`, `alembic/`, `docker-compose.yml`, `Dockerfile` | Listo | `docker compose up --build` |
| 5 | Ejecutable de escritorio | `desktop/dist/ArmeniaFauna.exe` (o equivalente) | **Pendiente de compilar** | Abrir en PC |
| 6 | Instalador móvil | `mobile/app/build/outputs/apk/debug/app-debug.apk` | **Pendiente de compilar** | Instalar en Android |
| 7 | Diagramas UML | `docs/uml/*.puml` (4) | Listo | Renderizado PlantUML |
| 8 | Evidencias de pruebas | `tests/test_mvp.py`, `tests/conftest.py`, `pytest.ini` | Listo | `pytest -q` |
| 9 | Reporte métrico | `tools/generar_metricas.py`, `docs/calidad/reporte_metricas.*` | Listo | Ejecutar generador |
| 10 | Análisis de código limpio e ISO | `docs/calidad/codigo_limpio.md`, `normas_iso.md` | Listo | Revisión |
| 11 | Instrucciones de instalación | `README.md`, `docs/devops/README.md` | Listo | Seguir pasos |
| 12 | Documento IEEE | `Proyecto.md`, `PLAN_DE_TRABAJO.pdf` | Listo (enlaces por completar) | Cargar en plataforma |
| 13 | CI/CD multiplataforma | `.github/workflows/ci.yml`, `azure-pipelines.yml`, `.gitlab-ci.yml` | Listo | Pipeline verde |
| 14 | Permisos de lectura activos | https://github.com/JorgePalacioD/armenia-fauna (público) | **Completado** | Verificado sin sesión el 29 dic 2026 |
| 15 | Historial colaborativo 4 integrantes | Commits/PRs por `I1`–`I4` | **Pendiente en remoto** | `git shortlog -sn` |
| 16 | Video con cámara activa (4 integrantes) | Enlace en Capítulo 2.5 | **Pendiente** | Reproducir con permisos |

## Registro de avance del Sprint 0

- [x] Inicializar repositorio Git local en `main` con `.gitignore` que versiona artefactos compilados.
- [x] Añadir pipelines CI/CD (GitHub Actions, Azure DevOps y GitLab), plantilla de PR, `CODEOWNERS` y guía de permisos de lectura.
- [x] Publicar checklist de entregables.
- [x] Crear repositorio remoto en GitHub (`https://github.com/JorgePalacioD/armenia-fauna`) y configurar permisos de lectura (público, verificado sin sesión).
- [x] Copiar la URL del repositorio en `Proyecto.md` §2.5.
- [x] Registrar nombres, fichas, correos y usuarios GitHub de los 4 integrantes en `docs/devops/equipo.json`, portada de `Proyecto.md`, `PLAN_DE_TRABAJO.md` y `CODEOWNERS`.
- [ ] Invitar a los 4 usuarios GitHub como colaboradores *Write* y crear commits/PRs propios en `feature/I1..I4` desde el Sprint 1.
