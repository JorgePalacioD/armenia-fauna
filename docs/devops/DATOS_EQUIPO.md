# Datos que deben enviar los integrantes del equipo

Para ejecutar el plan de trabajo (`PLAN_DE_TRABAJO.md`) hasta la entrega, cada integrante debe enviar **solo datos públicos y de contacto**. **Nunca compartir contraseñas, tokens de GitHub ni claves SSH privadas.**

## 1. Datos obligatorios por integrante (I1–I4)

| Dato | Para qué se usa | Ejemplo |
|---|---|---|
| Nombre completo | Autoría real de commits/PRs y créditos en `Proyecto.md` | `Ana Torres Ruiz` |
| Número de ficha | Identificación institucional en la portada de `Proyecto.md` (junto al nombre) | `55543` |
| Correo electrónico asociado a GitHub | Identidad de autor en `git config user.email` y trazabilidad de commits | `ana.torres@correo.com` |
| Usuario de GitHub (`@usuario`) | Generar `.github/CODEOWNERS`, invitar colaboradores y revisar PRs | `@anatorres` |
| Rol asignado (I1–I4) | Matriz RACI y `CODEOWNERS` | `I3 — Frontend Web + Móvil` |

Formato para copiar y pegar en el chat del equipo:

```text
I1 | Nombre:  | Ficha:  | Correo GitHub:  | Usuario GitHub:  | Rol: Líder / Arquitecto + Backend API
I2 | Nombre:  | Ficha:  | Correo GitHub:  | Usuario GitHub:  | Rol: Backend sanitario + Calidad
I3 | Nombre:  | Ficha:  | Correo GitHub:  | Usuario GitHub:  | Rol: Frontend Web + Cliente Móvil
I4 | Nombre:  | Ficha:  | Correo GitHub:  | Usuario GitHub:  | Rol: Escritorio + Documentación ISO/QA
```

## 2. Datos obligatorios del producto y la sustentación

| Dato | Quién lo envía | Para qué se usa |
|---|---|---|
| **URL del video de sustentación** (con permiso *Anyone with the link*) | I4 / coordinador | Copiarla en `Proyecto.md` §2.5 (requisito de calificación) |
| **Confirmación de los 4 integrantes con cámara activa** en el video | Todos | Criterio 1 (40% de la nota) |
| **3 enlaces/DOI de la biblioteca universitaria** para las citas [1]–[3] y normas [6]–[8] | I4 + equipo | Sustentar la justificación con bases de datos institucionales (criterio 2) |
| **Sistema operativo para `.exe`** (Windows) y **disponibilidad de Android SDK** para `.apk` | I3, I4 | Compilar o descargar artefactos de GitHub Actions y subirlos al repo |

## 3. Datos opcionales (aceleran la automatización)

- Capturas o evidencias de ejecución de cada módulo por integrante.
- Resultado de `pytest -q` en el equipo de I2.
- Horarios de disponibilidad para revisiones cruzadas de PRs.
- Nombre de la organización/grupo de GitHub si el repo se moverá a una organización.

## 4. Cómo se procesan automáticamente

1. Copiar `docs/devops/equipo.json.example` a `docs/devops/equipo.json` y diligenciar los campos.
2. Ejecutar:
   ```bash
   python3 tools/configurar_equipo.py --apply
   ```
   Esto genera `.github/CODEOWNERS`, `CODEOWNERS` y, si está disponible, reemplaza el marcador del video en `Proyecto.md` §2.5.
3. Invitar a los 4 usuarios de GitHub como colaboradores con permiso **Write** en `Settings → Collaborators`.
4. Cada integrante, **en su propia sesión autenticada**, configura su identidad y trabaja en su rama `feature/I*` con PR hacia `develop`:
   ```bash
   git config user.name "Nombre Completo"
   git config user.email "correo-github@ejemplo.com"
   git checkout -b feature/I3-web-movil develop
   # ... commits propios ...
   git push -u origin feature/I3-web-movil
   ```

## 5. Qué NO se puede automatizar (y por qué)

- **Commits en nombre de otros integrantes:** la rúbrica evalúa historial real de commits/PRs de cada persona; fabricar autoría sería fraudulento y detectable en GitHub.
- **Aceptar invitaciones, configurar SSH/PAT o grabar cámara activa:** requieren acción personal de cada integrante en su cuenta y dispositivo.
- **Generar `.apk`/`.exe` en este equipo:** no hay Android SDK ni entorno Windows; sí se puede automatizar su compilación en GitHub Actions (`.github/workflows/ci.yml`) y descargar los artefactos para publicarlos en el repositorio/Release.
