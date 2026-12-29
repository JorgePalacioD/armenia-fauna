# Informe de Calidad del Producto — Código Limpio

Análisis técnico de los componentes del sistema con evidencias en el código fuente.

| Principio | Evidencia en el proyecto | Resultado |
|---|---|---|
| **Legibilidad** | Separación por capas (`app/core`, `app/models`, `app/schemas`, `app/api/v1/endpoints`, `app/services`); tipado estático con `Mapped[...]` en modelos y anotaciones de retorno en endpoints (`app/api/v1/endpoints/animals.py`). | Cumple |
| **Nomenclatura significativa** | Entidades y campos en español técnico coherente (`Animal`, `SterilizationRecord`, `VaccinationRecord`, `AdoptionRequest`, `PostAdoptionFollowUp`); funciones descriptivas (`_generate_next_code`, `get_vaccine_alerts`, `get_kpis`, `calcAgeMonths`). | Cumple |
| **Modularidad** | 44 endpoints distribuidos en 7 módulos REST; lógica de negocio aislada en `services/` (alertas y KPIs); validación centralizada en 8 módulos Pydantic; cliente móvil separa `ApiClient`, `FaunaApp` y `CreateAnimalDialog`; cliente de escritorio separa renderizado en `_render_animal_header`, `_render_annotation_section`, `_render_adoptions_section`, `_filter_animals` y `_row_values`. | Cumple |
| **Manejo de errores** | `HTTPException(404/400/403)` con mensajes claros en endpoints (`app/api/deps.py`, `app/api/v1/endpoints/animals.py`); `apiFetch` lanza `Error` con `detail` del backend (`frontend/src/services/api.js`); `ApiClient.request` traduce HTTP 4xx/5xx a `IllegalStateException` (`mobile/.../MainActivity.kt`); `api()` captura `HTTPError`/`URLError` (`desktop/client.py`). | Cumple |
| **Ausencia de duplicidad** | Factories reutilizables: `require_roles()` en `app/api/deps.py`, `_get_animal_or_404()` en `app/api/v1/endpoints/health.py`, `apiFetch()` única para todo el frontend, `ApiClient.request()` única para Android. | Cumple |
| **Simplicidad / complejidad controlada** | Complejidad ciclomática media de 2.64 en 83 funciones Python (`docs/calidad/reporte_metricas.md`). Puntos a mejorar: `_build_create` en `desktop/client.py` (11) y `AnimalsPage.jsx` por concentrar formulario + detalle; se recomienda extraer componentes en el siguiente sprint. | Cumple con observación |

## Evidencias concretas

1. **Código automático incremental** — `app/api/v1/endpoints/animals.py`:
   `_generate_next_code()` calcula `max(códigos numéricos) + 1` con `zfill(5)` y `AnimalCreate.code` es opcional (`app/schemas/animal.py`).
2. **Cálculo de edad** — `frontend/src/pages/AnimalsPage.jsx` y `desktop/client.py` (`calc_age_months`): convierten mes/año de nacimiento a `estimated_age_months`, compatible con el contrato de la API.
3. **Geolocalización del dispositivo** — `navigator.geolocation.getCurrentPosition` en `AnimalsPage.jsx` / `SightingsPage.jsx` y `FusedLocationProviderClient` en `MainActivity.kt`.
4. **Edición y borrado trazable** — endpoints `PATCH`/`DELETE` para vacunas, desparasitación, registros clínicos y esterilización (`health.py`, `sterilizations.py`), con borrado en cascada manual en `DELETE /animals/{id}` para integridad referencial.
5. **Validación estricta** — Pydantic v2 valida enums, longitudes, rangos de latitud/longitud y formatos de correo antes de tocar la base de datos.

## Acciones de mejora identificadas

- Extraer el formulario de registro y el panel de anotaciones de `AnimalsPage.jsx` en componentes propios.
- Añadir más casos de prueba automatizados (actualmente 1 caso E2E de flujo completo) para alcanzar ≥ 80% de cobertura en servicios críticos.
- Dividir `_build_create` del cliente de escritorio en un formulario declarativo.
