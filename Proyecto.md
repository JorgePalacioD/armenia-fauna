# Proyecto

**Título:** Sistema de información multiplataforma para la clasificación, control poblacional, gestión sanitaria y adopción de fauna callejera en Armenia (Quindío, Colombia)

**Asignatura:** Calidad de Software (Proyecto ACA)  
**Integrantes:**

<!-- INTEGRANTES:INICIO -->
| Código | Nombre | Ficha | Rol en el proyecto | Usuario GitHub |
|---|---|---|---|---|
| I1 | Jorge Andres Palacio Diaz | 55543 | Líder / Arquitecto + Backend API | @JorgePalacioD |
| I2 | Moises David Perdomo Perpiñan | 55543 | Backend sanitario + Calidad | @moisesperdomop-cloud |
| I3 | Gustavo Adolfo Mercado Paternina | 55537 | Frontend Web + Cliente Móvil | @gustavomercadopa-max |
| I4 | Kevin Alejandro Parra Cifuentes | 55537 | Cliente Escritorio + Documentación ISO/QA | @KevinAlejandroParra |
<!-- INTEGRANTES:FIN -->

**Fecha:** 31 de diciembre de 2026  
**Formato:** Norma IEEE para documentación técnica de proyectos de software (sesión 1): portada, resumen, capítulos numerados jerárquicamente, figuras/tablas numeradas y referencias en estilo IEEE.

---

## Resumen

Este documento presenta el anteproyecto, la aplicación y las conclusiones del sistema **Armenia Fauna Callejera**, desarrollado para centralizar el ciclo de vida de caninos y felinos en condición de calle en el municipio de Armenia (Quindío). El producto se construyó desde cero con arquitectura limpia y modular: API REST en Python/FastAPI con PostgreSQL y SQLAlchemy asíncrono, autenticación JWT con control de acceso basado en roles (RBAC), y tres entornos integrados (sitio web React, aplicación de escritorio Python/Tkinter y aplicación móvil Kotlin/Jetpack Compose). El documento incluye análisis del caso base y diagramas UML, evaluación de código limpio, abordaje de las normas ISO 9001, 27001, 25010 y 29119, reporte métrico cuantitativo y los enlaces al repositorio DevOps y al video de sustentación.

**Palabras clave:** calidad de software, código limpio, ISO 9001, ISO/IEC 25010, bienestar animal, FastAPI, arquitectura limpia, producto multiplataforma.

---

## Tabla de contenido

- [Capítulo 1: Anteproyecto](#capítulo-1-anteproyecto)
  - [1.1. Introducción](#11-introducción)
  - [1.2. Objetivo](#12-objetivo)
  - [1.3. Justificación](#13-justificación)
  - [1.4. Contextualización](#14-contextualización)
- [Capítulo 2: Aplicación](#capítulo-2-aplicación)
  - [2.1. Descripción y Análisis del Caso Base (Calidad en el Proceso)](#21-descripción-y-análisis-del-caso-base-calidad-en-el-proceso)
  - [2.2. Informe de Calidad del Producto (Código Limpio)](#22-informe-de-calidad-del-producto-código-limpio)
  - [2.3. Abordaje de Normas ISO](#23-abordaje-de-normas-iso)
  - [2.4. Reporte Métrico](#24-reporte-métrico)
  - [2.5. Evidencia del Producto Multiplataforma y Sustentación (Enlaces)](#25-evidencia-del-producto-multiplataforma-y-sustentación-enlaces)
- [Capítulo 3: Conclusiones](#capítulo-3-conclusiones)
  - [3.1. Estado final del proyecto](#31-estado-final-del-proyecto)
  - [3.2. Ventajas y retos](#32-ventajas-y-retos)
  - [3.3. Importancia en la vida profesional](#33-importancia-en-la-vida-profesional)
- [Referencias](#referencias)

---

# Capítulo 1: Anteproyecto

## 1.1. Introducción

Este documento describe de forma integrada el desarrollo del proyecto **Armenia Fauna Callejera**, desde su formulación hasta la evidencia técnica del producto y la sustentación. El Capítulo 1 presenta el anteproyecto: introducción, objetivo investigativo, justificación sustentada en fuentes bibliográficas y contextualización del entorno municipal. El Capítulo 2 desarrolla la aplicación: origen y análisis del caso base con diagramas UML, evaluación de código limpio, aplicación de las normas ISO 9001, 27001, 25010 y 29119, reporte métrico en tres niveles y los enlaces al repositorio DevOps y al video de sustentación. El Capítulo 3 cierra con el estado final, ventajas/retos y la reflexión profesional sobre la calidad de software.

## 1.2. Objetivo

**Diseñar y construir** un sistema de información multiplataforma para la clasificación, control poblacional, gestión sanitaria y adopción de fauna callejera (caninos y felinos), **mediante** una arquitectura limpia y modular con API REST, control de acceso por roles, trazabilidad clínica, georreferenciación y prácticas de calidad de software (código limpio, normas ISO y pruebas automatizadas), **durante** el periodo académico del proyecto ACA (agosto–diciembre de 2026), **para** la Alcaldía de Armenia (Quindío, Colombia) y sus brigadistas, personal veterinario y ciudadanía adoptante.

## 1.3. Justificación

La dispersión de datos y la ausencia de trazabilidad operativa dificultan la atención integral de los animales en condición de calle, una problemática que requiere información confiable para la toma de decisiones municipales [1], [2]. Un sistema de información centralizado permite estandarizar procesos, medir coberturas y reducir reprocesos, mejorando la calidad del servicio público [3].

Desde la perspectiva normativa, la Ley 1774 de 2016 y la Ley 2054 de 2020 establecen deberes de bienestar animal, tenencia responsable y control poblacional en Colombia [4], [5]. El registro único por animal, el control de esterilización, el esquema de vacunación y el seguimiento post-adopción responden directamente a esas obligaciones y facilitan la rendición de cuentas.

Desde la ingeniería de software, aplicar código limpio, modelado UML y las normas ISO 9001, 27001, 25010 y 29119 garantiza que el producto sea mantenible, seguro y verificable [3], [6], [7], [8]. En este contexto, el proyecto aporta una solución técnica reproducible alineada con la calidad del proceso y del producto.

> **Nota de trazabilidad bibliográfica para el equipo:** las referencias [1]–[3] y [6]–[8] deben confirmarse y descargarse desde las bases de datos suscritas por la biblioteca de la universidad (por ejemplo IEEE Xplore, ScienceDirect, Scopus, EBSCO o catálogo institucional), adjuntando el enlace permanente/DOI institucional en la versión final que se cargue en la plataforma, junto con las normas colombianas [4], [5] en la base jurídica institucional.

## 1.4. Contextualización

**Problema.** En Armenia (Quindío) las labores de rescate, registro sanitario, esterilización y adopción se documentan en formatos dispersos, sin identificador único ni historial consolidado. Esto impide estimar densidad poblacional por comuna, controlar refuerzos de vacunación y dar seguimiento a animales adoptados.

**Actores y roles (RBAC).**

| Rol | Responsabilidad operativa |
|---|---|
| `admin_alcaldia` | Gestión total, usuarios, eliminación de animales y métricas |
| `operador_veterinario` | Vacunas, desparasitación, historial clínico, esterilización y campañas |
| `brigadista_rescatista` | Registro inicial, clasificación, geolocalización y alertas |
| `ciudadano_adoptante` | Reporte de avistamientos, consulta de catálogo y solicitud de adopción |

**Condiciones técnicas.** API REST FastAPI (Python 3.11+) con Pydantic v2, SQLAlchemy 2.0 asíncrono sobre PostgreSQL 16, migraciones Alembic, autenticación JWT/OAuth2 y bcrypt, contenedorización con Docker Compose. Los tres entornos comparten el mismo backend: Web (React + Vite), Escritorio (Python + Tkinter, empaquetable con PyInstaller) y Móvil (Kotlin + Jetpack Compose, compilable a APK).

**Contexto operativo.** Las coordenadas geográficas (latitud/longitud), barrio y comuna permiten generar mapas de calor y reportes por comuna. El código del animal se asigna automáticamente de forma incremental (`00001`, `00002`, …); la edad se calcula a partir del mes y año de nacimiento; la ubicación se captura desde el GPS del dispositivo. La ficha del animal concentra sus anotaciones sanitarias, reproductivas y de adopción, con edición y eliminación controladas por rol.

---

# Capítulo 2: Aplicación

## 2.1. Descripción y Análisis del Caso Base (Calidad en el Proceso)

**Origen del software.** El sistema fue **creado desde cero** para este proyecto; no se partió de un programa existente. Se definió un modelo de dominio propio a partir de los requerimientos de la Alcaldía de Armenia y se gestionó la calidad durante todo el proceso de construcción con las prácticas descritas en `PLAN_DE_TRABAJO.md` (roles, sprints, DoD, revisiones y trazabilidad en el repositorio DevOps).

**Tipo de código y arquitectura.** Código fuente abierto y modular, organizado según Arquitectura Limpia:

- `app/core/`: configuración (`pydantic-settings`), motor async de base de datos y seguridad JWT.
- `app/models/`: 7 modelos SQLAlchemy de dominio más enumeraciones.
- `app/schemas/`: 8 módulos de DTOs Pydantic v2 (request/response).
- `app/api/v1/endpoints/`: 7 módulos REST (44 operaciones) + dependencias de RBAC.
- `app/services/`: lógica de negocio (alertas de vacunación y cálculo de KPIs).
- `web` (`frontend/`), `desktop/` y `mobile/`: tres clientes sobre la misma API.

**Diagramas UML** (archivos PlantUML en `docs/uml/`):

- **Figura 2.1.** Casos de uso por actor RBAC — `docs/uml/casos_de_uso.puml`.
- **Figura 2.2.** Clases del modelo de dominio y relaciones — `docs/uml/clases.puml`.
- **Figura 2.3.** Secuencia de registro de animal (código automático, cálculo de edad y geolocalización) — `docs/uml/secuencia_registro_animal.puml`.
- **Figura 2.4.** Despliegue multiplataforma (Web, Escritorio, Móvil → API → PostgreSQL) — `docs/uml/despliegue.puml`.

**Gestión de la calidad del proceso.** Se aplicaron: (i) planificación por sprints con entregables verificables; (ii) validación estricta en fronteras (Pydantic v2); (iii) migraciones versionadas para evolución segura del esquema; (iv) revisiones de código y refactorizaciones documentadas (p. ej., división de `_show_detail` y `_load_animals` en el cliente de escritorio para reducir complejidad); (v) pruebas automatizadas aisladas con SQLite en memoria; (vi) generador reproducible de métricas (`tools/generar_metricas.py`). Los incidentes detectados en ejecución (conflicto de puertos Docker y ausencia de la columna `animals.name` en una base ya creada) se resolvieron documentando la configuración y aplicando la migración `0002_add_animal_name.py`.

## 2.2. Informe de Calidad del Producto (Código Limpio)

El análisis técnico completo, con evidencias por principio y acciones de mejora, se encuentra en `docs/calidad/codigo_limpio.md`. Resumen:

| Criterio | Evidencia representativa |
|---|---|
| Legibilidad | Tipado estático `Mapped[...]` en `app/models/animal.py`; anotaciones de retorno en `app/api/v1/endpoints/*.py`. |
| Nomenclatura significativa | `_generate_next_code`, `get_vaccine_alerts`, `get_kpis`, `calcAgeMonths`, `require_roles`. |
| Modularidad | 44 endpoints en 7 módulos; lógica de negocio aislada en `app/services/`; `apiFetch` único en frontend; `ApiClient` único en Android. |
| Manejo de errores | `HTTPException` con `detail` en API; `apiFetch` y `ApiClient.request` propagan errores al usuario; `api()` captura `HTTPError`/`URLError` en escritorio. |
| Ausencia de duplicidad | Factories `require_roles()` y `_get_animal_or_404()`; consulta centralizada de la ficha en los tres entornos. |
| Complejidad | Media de **2.64** en 83 funciones Python (`docs/calidad/reporte_metricas.md`). |

## 2.3. Abordaje de Normas ISO

Evidencia detallada en `docs/calidad/normas_iso.md`:

- **ISO 9001 (gestión de la calidad):** planificación por sprints, DoD, matriz de responsabilidades, control de cambios mediante commits/PRs y migraciones versionadas, documentación versionada en el repositorio.
- **ISO 27001 (seguridad de la información):** RBAC de 4 roles (`require_roles`), JWT + bcrypt, restricción de PII de adoptantes a personal municipal, configuración externa por variables de entorno, integridad referencial y respaldo con volumen persistente.
- **ISO/IEC 25010 (calidad del producto):** funcionalidad completa de los 5 módulos, fiabilidad con validación y transacciones, usabilidad con cálculos automáticos y GPS, eficiencia con consultas async e índices, mantenibilidad medible, portabilidad multiplataforma e interoperabilidad JSON/CSV.
- **ISO/IEC 29119 (pruebas):** `tests/test_mvp.py` + `tests/conftest.py` con `pytest`/`httpx` sobre SQLite en memoria, cubriendo flujo completo de autenticación, animal, vacuna/alerta, adopción y KPIs; plan de ampliación de cobertura en el Sprint 6.

## 2.4. Reporte Métrico

Generado con `python3 tools/generar_metricas.py` (salida en `docs/calidad/reporte_metricas.md` y `reporte_metricas.json`):

**Métricas de proyecto**

| Indicador | Valor |
|---|---|
| Entornos integrados | 3 (Web, Escritorio, Móvil) |
| Endpoints API / módulos | 44 / 7 |
| Modelos de dominio / esquemas Pydantic | 7 / 8 |
| LOC total (backend + frontend) | 3709 |
| Migraciones Alembic | 1 |

**Métricas de proceso**

| Indicador | Valor |
|---|---|
| Casos de prueba automatizados | 1 (flujo E2E completo) |
| LOC de pruebas | 135 |
| Módulos con validación Pydantic | 8 |
| Diagramas UML / normas ISO | 4 / 4 |

**Métricas de producto**

| Indicador | Valor |
|---|---|
| Archivos Python / Frontend | 45 / 13 |
| LOC backend / frontend | 2331 / 1243 |
| Funciones analizadas | 83 |
| Complejidad ciclomática media | 2.64 |
| Complejidad máxima | 11 (`desktop/client.py` → `_build_create`) |

## 2.5. Evidencia del Producto Multiplataforma y Sustentación (Enlaces)

El producto se entrega completo y funcional en tres entornos integrados sobre la misma API REST:

| Entorno | Tecnología | Ubicación en el repositorio | Ejecutable / instalador |
|---|---|---|---|
| **Sitio Web** | React 18 + Vite + React Router | `frontend/` | `npm run build` → `frontend/dist/` |
| **Aplicación de Escritorio** | Python 3.11 + Tkinter + PyInstaller | `desktop/` | `dist/ArmeniaFauna.exe` (Windows) / binario Linux/macOS |
| **Aplicación Móvil** | Kotlin + Jetpack Compose (Android SDK 34) | `mobile/` | `app-debug.apk` |
| **Backend y BD** | FastAPI + SQLAlchemy async + PostgreSQL 16 | `app/`, `alembic/`, `docker-compose.yml` | Docker Compose |

**Enlace al Repositorio DevOps:** https://github.com/JorgePalacioD/armenia-fauna (repositorio público con permisos de lectura activos, verificado sin sesión; incluye código de los tres entornos, artefactos compilados, diagramas UML, evidencias de pruebas, reportes métricos, pipelines CI/CD y `README.md`)  
Debe contener: código fuente de los tres entornos, ejecutables/instaladores compilados, diagramas UML (`docs/uml/`), evidencias de pruebas (`tests/`, `docs/calidad/`), reportes métricos (`tools/generar_metricas.py`, `docs/calidad/reporte_metricas.md`), `README.md` y este documento `Proyecto.md`.

**Enlace al Video de Sustentación:** `[COMPLETAR CON LA URL DEL VIDEO CON PERMISOS DE VISUALIZACIÓN HABILITADOS]`  
Debe mostrar a los **4 integrantes con cámara activa** explicando el funcionamiento de los tres entornos, los hallazgos de calidad y la aplicación de las normas ISO.

> **Condición obligatoria de calificación:** si el producto alojado en el repositorio DevOps y enlazado en este Capítulo 2 no se sube dentro de los plazos establecidos, la nota final del proyecto será **0.0**, sin excepción. Verificar antes de cargar en plataforma: (1) enlaces funcionales con permisos públicos/de lectura, (2) `.exe`/binario y `.apk` presentes en el repositorio, (3) los 4 integrantes visibles en el video.

---

# Capítulo 3: Conclusiones

## 3.1. Estado final del proyecto

El proyecto finaliza con un producto funcional que cumple los requerimientos del MVP planteados inicialmente y con evidencias de calidad documentadas: 44 endpoints operativos, tres entornos integrados sobre una única API, trazabilidad completa por animal (ficha, foto, nombre, geolocalización, sanidad, esterilización y adopciones), validación estricta, control de acceso por roles y reportes exportables. La evolución iterativa incorporó mejoras solicitadas durante el desarrollo (código incremental automático, cálculo de edad por mes/año, captura GPS, edición/eliminación de anotaciones y ficha detallada), manteniendo la coherencia arquitectónica. Los puntos abiertos para una siguiente iteración son la ampliación de la cobertura de pruebas, la extracción de componentes frontend y las reglas automáticas de refuerzos sanitarios.

## 3.2. Ventajas y retos

**Ventajas.** Centralización de la información en una sola ficha por animal; trazabilidad de principio a fin del ciclo de vida; reducción de errores de captura mediante cálculo automático de edad y código; operación en campo desde cualquier dispositivo; indicadores exportables para decisión municipal; base de código legible y fácil de extender.

**Retos.** Resolución de conflictos de puertos y evolución del esquema en bases ya pobladas (migración Alembic); coordinación de cuatro integrantes con entregables entrelazados entre backend, los tres clientes y evidencias; compilación de artefactos nativos (`.exe` y `.apk`) en entornos con herramientas distintas; equilibrio entre funcionalidad MVP y rigurosidad de las normas ISO y la documentación IEEE.

## 3.3. Importancia en la vida profesional

La asignatura de Calidad de Software aporta criterios para construir soluciones que no solo "funcionan", sino que son verificables, seguras y sostenibles en el tiempo. En el ejercicio profesional, estas competencias permiten diseñar arquitecturas mantenibles, documentar decisiones con rigor, prevenir defectos mediante pruebas y estándares, y comunicar evidencias técnicas a audiencias técnicas y institucionales. Aplicar normas ISO y código limpio en un proyecto de impacto social como la gestión de fauna callejera refuerza la responsabilidad ética del ingeniero frente a datos personales, recursos públicos y bienestar animal.

---

# Referencias

[1] I. Sommerville, *Software Engineering*, 10th ed. Boston, MA, USA: Pearson, 2016.

[2] R. S. Pressman and D. C. Bell, *Software Engineering: A Practitioner's Approach*, 8th ed. New York, NY, USA: McGraw-Hill, 2019.

[3] ISO/IEC 25010:2011, *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models*. Geneva, Switzerland: ISO, 2011.

[4] Congreso de la República de Colombia, *Ley 1774 de 2016: Por medio de la cual se modifican el Código Civil, la Ley 84 de 1989, el Código Penal, el Código de Procedimiento Penal y se dictan otras disposiciones para el bienestar de los animales*. Bogotá, Colombia, 2016.

[5] Congreso de la República de Colombia, *Ley 2054 de 2020: Por medio de la cual se modifica la Ley 84 de 1989 y se dictan otras disposiciones para el bienestar animal*. Bogotá, Colombia, 2020.

[6] ISO 9001:2015, *Quality management systems — Requirements*. Geneva, Switzerland: ISO, 2015.

[7] ISO/IEC 27001:2022, *Information security, cybersecurity and privacy protection — Information security management systems — Requirements*. Geneva, Switzerland: ISO, 2022.

[8] ISO/IEC 29119-1:2013, *Software and systems engineering — Software testing — Part 1: Concepts and definitions*. Geneva, Switzerland: ISO, 2013.
