# Plan de Trabajo — Proyecto ACA (Calidad de Software)

**Proyecto:** Sistema multiplataforma Armenia Fauna Callejera  
**Equipo:** 4 integrantes · **Duración:** 12 semanas (6 sprints quincenales)  
**Alineación:** rúbrica de evaluación (trabajo colaborativo 40%, norma IEEE, caso base/UML, código limpio, ISO, métricas y producto multiplataforma en DevOps + video).

---

## 1. Distribución de roles (participación equitativa)

| Integrante | Nombre (Ficha) · GitHub | Rol | Responsabilidades principales | Evidencia obligatoria en DevOps |
|---|---|---|---|---|
| **I1** | Jorge Andres Palacio Diaz (55543) · @JorgePalacioD | Líder / Arquitecto + Backend API | Arquitectura limpia, modelos, migraciones Alembic, RBAC/JWT, endpoints de animales y reportes, Docker | ≥ 1 commit y 1 PR por sprint; revisión de PRs de I2 e I4; exposición en video |
| **I2** | Moises David Perdomo Perpiñan (55543) · @moisesperdomop-cloud | Backend sanitario + Calidad | Vacunas/desparasitación/clínico, esterilización/campañas, alertas, KPIs, pruebas `pytest`, generador de métricas | ≥ 1 commit y 1 PR por sprint; casos de prueba y reporte métrico; exposición en video |
| **I3** | Gustavo Adolfo Mercado Paternina (55537) · @gustavomercadopa-max | Frontend Web + Cliente Móvil | React (Vite) y Kotlin/Jetpack Compose: login, ficha animal, formularios, GPS, anotaciones, catálogo y reportes | ≥ 1 commit y 1 PR por sprint; build Web y APK; exposición en video |
| **I4** | Kevin Alejandro Parra Cifuentes (55537) · @KevinAlejandroParra | Cliente Escritorio + Documentación ISO/QA | Python/Tkinter + PyInstaller, documentos IEEE (`Proyecto.md`), UML, `codigo_limpio.md`, `normas_iso.md`, README y organización del video | ≥ 1 commit y 1 PR por sprint; diagramas y evidencias; exposición en video |

> **Regla de colaboración (40% de la nota):** cada integrante debe tener historial visible de commits y pull requests con revisiones cruzadas. No se acepta un único autor en el repositorio ni ausencia de algún integrante en el video con cámara activa.

---

## 2. Cronograma por sprints

| Sprint | Semanas | Entregables | Responsable líder |
|---|---|---|---|
| **0 — Planificación** | 1 | `Proyecto.md` (anteproyecto), `PLAN_DE_TRABAJO.md`, repositorio DevOps con permisos de lectura, branches y plantilla de PR | I1 + I4 |
| **1 — Base y auth** | 2–3 | FastAPI + PostgreSQL + Docker Compose, modelos, JWT/RBAC, bootstrap y login; esqueleto Web | I1 (I3, I2, I4 soporte) |
| **2 — Animales y geo** | 4–5 | Ficha única (nombre, foto, código incremental `00001`, edad mes/año, GPS), heatmap, UI Web y ficha con anotaciones | I1 + I3 |
| **3 — Sanidad y población** | 6–7 | Vacunas, desparasitación, clínico, alertas, esterilización/campañas, edición/eliminación de anotaciones | I2 + I3 |
| **4 — Adopciones y avistamientos** | 8–9 | Catálogo, adoptantes, solicitudes, acta, seguimientos, reportes ciudadanos; pruebas de integración | I2 + I3 |
| **5 — Escritorio, móvil y calidad** | 10–11 | Cliente Tkinter + `.exe`, cliente Kotlin/Compose + `.apk`, diagramas UML, análisis de código limpio, normas ISO, `tools/generar_metricas.py` | I4 + I3 |
| **6 — Cierre y sustentación** | 12 | `Proyecto.md` completo con enlaces del Cap. 2.5, video con los 4 integrantes (cámara activa), carga en plataforma y verificación del repositorio | Todos (I4 coordina) |

**Estado del Sprint 0 (29 dic 2026):** completado. Repositorio remoto https://github.com/JorgePalacioD/armenia-fauna (público, lectura verificada sin sesión) con ramas `main` y `develop`, pipelines `.github/workflows/ci.yml`, `azure-pipelines.yml`, `.gitlab-ci.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/CODEOWNERS`, `docs/devops/README.md` y `docs/devops/ENTREGABLES.md`. URL enlazada en `Proyecto.md` §2.5. Pendiente para Sprint 1: sustituir marcadores de `CODEOWNERS` y crear commits/PRs con las identidades de los 4 integrantes.

---

## 3. Backlog priorizado (MoSCoW)

**Must have:** JWT/RBAC; ficha única con nombre/foto/código automático/edad calculada/gps; sanidad y alertas; esterilización y campañas; adopciones; KPIs JSON/CSV; 3 entornos integrados; documentación IEEE y enlaces DevOps/video.

**Should have:** edición y eliminación de anotaciones; ficha con historial completo; generador automático de métricas; diagramas UML completos; cobertura de pruebas ≥ 80%.

**Could have:** reglas automáticas de próxima dosis; PWA offline; gráficas; notificaciones; carga masiva CSV; PostGIS.

**Won't have (alcance actual):** app iOS nativa, pasarelas de pago, integración financiera municipal.

---

## 4. Matriz de responsabilidades

| Módulo / evidencia | I1 | I2 | I3 | I4 |
|---|---|---|---|---|
| Auth/RBAC y animales | **R** | C | **R** | T |
| Sanidad, esterilización y alertas | C | **R** | **R** | T |
| Adopciones y avistamientos | C | **R** | **R** | T |
| KPIs y reportes | **R** | C | **R** | T |
| Frontend Web | C | C | **R** | T |
| Cliente Escritorio | C | C | C | **R** |
| Cliente Móvil | C | C | **R** | C |
| UML, ISO, código limpio, métricas | C | **R** | C | **R** |
| Repositorio DevOps y video | **R** | C | C | **R** |

R = responsable · C = consultado · T = tester/validador.

---

## 5. Definición de terminado (DoD)

1. Endpoint o pantalla documentado y verificado contra la API real.
2. Validación de entradas y manejo de errores consistente.
3. Revisión de código por otro integrante mediante PR.
4. Pruebas automatizadas o evidencia de ejecución registrada.
5. Actualización de `README.md`, UML o documentación IEEE cuando aplique.

---

## 6. Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| Producto no subido al DevOps en plazo → nota 0.0 | Checkpoint obligatorio en Sprint 5: verificar builds `.exe`/`.apk`, permisos de lectura y enlaces del Cap. 2.5 antes del cierre |
| Desbalance de commits/PRs | Mínimo 1 commit y 1 PR por integrante por sprint, revisados por otro miembro |
| Falta de cámara activa o participación en video | Guion ensayado en Sprint 6 con los 4 integrantes; cada uno presenta su módulo |
| Bibliografía no institucional | Confirmar las referencias [1]–[3] y [6]–[8] en bases de datos de la biblioteca universitaria y añadir enlace permanente |
| Conflicto de puertos / migraciones en BD existente | Puerto de PostgreSQL no expuesto al host; migración `0002_add_animal_name.py` documentada |
| Compilación de `.apk` / `.exe` sin SDK | Generar en máquina con Android SDK / PyInstaller y publicar los binarios en el repositorio |

---

## 7. Checklist previo a la entrega (Capítulo 2.5)

- [ ] Repositorio DevOps con permisos de lectura activos.
- [ ] Código fuente de `app/` (API), `frontend/` (Web), `desktop/` (Escritorio), `mobile/` (Móvil).
- [ ] Ejecutable de escritorio (`ArmeniaFauna.exe` o binario equivalente) y APK (`app-debug.apk`) en el repositorio.
- [ ] Diagramas UML (`docs/uml/`), evidencias de pruebas (`tests/`), reporte métrico (`docs/calidad/`).
- [ ] `README.md` con instrucciones de instalación y ejecución de los tres entornos.
- [ ] `Proyecto.md` con los **dos enlaces funcionales dentro del Capítulo 2.5**.
- [ ] Video con los 4 integrantes con cámara activa, permisos de visualización habilitados.
- [ ] Cargar `Proyecto.md` en la plataforma dentro del plazo.
