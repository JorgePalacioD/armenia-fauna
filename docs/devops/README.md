# Repositorio DevOps — Configuración y permisos de lectura

Este directorio documenta la puesta en marcha del repositorio DevOps exigido en el **Capítulo 2.5** de `Proyecto.md`. El repositorio debe alojar el código fuente de los tres entornos, los ejecutables/instaladores compilados, los diagramas UML, las evidencias de pruebas, los reportes métricos y el `README.md`.

## 1. Contenido incluido en el repositorio

| Ruta | Contenido |
|---|---|
| `app/`, `alembic/`, `tests/`, `tools/`, `Dockerfile`, `docker-compose.yml` | Backend FastAPI, migraciones, pruebas y generador de métricas |
| `frontend/` (incluye `dist/` compilado) | Sitio Web React |
| `desktop/` | Cliente de escritorio Python/Tkinter + ejecutable en `desktop/dist/` |
| `mobile/` | Cliente móvil Kotlin/Jetpack Compose + `app-debug.apk` |
| `docs/uml/` | 4 diagramas UML (PlantUML) |
| `docs/calidad/` | Código limpio, normas ISO y reporte métrico |
| `docs/devops/` | Esta guía y el checklist de entregables |
| `Proyecto.md`, `PLAN_DE_TRABAJO.md`, `README.md` | Documento IEEE, plan de 4 personas e instrucciones |
| `.github/workflows/ci.yml`, `azure-pipelines.yml`, `.gitlab-ci.yml` | Pipelines CI/CD para compilar y publicar artefactos |
| `.github/PULL_REQUEST_TEMPLATE.md`, `.github/CODEOWNERS` | Plantilla de PR y revisión cruzada obligatoria |

## 2. Estrategia de ramas y colaboración (criterio 40%)

```text
main                 ← protegida, solo merge vía Pull Request revisado
└── develop          ← integración continua
    ├── feature/I1-auth-animales
    ├── feature/I2-sanidad-kpis
    ├── feature/I3-web-movil
    └── feature/I4-escritorio-docs
```

- Cada integrante realiza **≥ 1 commit y 1 PR por sprint** en su rama `feature/I*` y solicita revisión a otro integrante (`CODEOWNERS`).
- Los mensajes de commit incluyen el integrante y el sprint, p. ej. `[I2][Sprint 3] Agrega alertas de desparasitación`.
- **No se inventan commits con identidades de otros integrantes**: cada persona commitea con su propia identidad configurada en Git (`git config user.name` / `user.email`).

## 3. Activar permisos de lectura (obligatorio para calificar)

### Opción A — GitHub (plataforma seleccionada por el equipo)

1. Crear repositorio `armenia-fauna` en GitHub (organización o cuenta del equipo).
2. Subir el repositorio local:
   ```bash
   git remote add origin https://github.com/<usuario>/armenia-fauna.git
   git branch -M main
   git push -u origin main
   ```
3. **Settings → General → Visibility**: marcar **Public** para lectura abierta sin sesión (recomendado para la evaluación), o **Private** e invitar al docente/evaluador como **Reader** en *Settings → Collaborators* con permiso `Read`.
4. **Settings → Branches → Branch protection rules** sobre `main`: exigir Pull Request con al menos 1 aprobación y paso de `.github/workflows/ci.yml`.
5. **Actions** se activa automáticamente con `.github/workflows/ci.yml`; verificar los artefactos `web-dist`, `desktop-exe`, `mobile-apk` y `evidencias-calidad` en cada ejecución.
6. **Verificación obligatoria:** abrir `https://github.com/<usuario>/armenia-fauna` en una ventana de incógnito sin sesión y confirmar que se puede navegar el árbol de archivos y descargar el ZIP. Copiar esa URL en el **Capítulo 2.5** de `Proyecto.md`.

### Opción B — Azure DevOps (alternativa)

1. Crear organización y proyecto (p. ej. `https://dev.azure.com/<organizacion>/ArmeniaFauna`).
2. **Repositorios → Importar** desde este directorio local (o `git remote add origin <URL-SSH>` + `git push -u origin --all`).
3. **Project Settings → Permissions → Readers (o la identidad del docente/evaluador)**:
   - Asignar rol **Reader** sobre el proyecto y **Read** sobre `Repositories` (Git) y `Build` (artefactos).
   - Para enlace público sin login: **Project Settings → Security → Public project = On** (expone repositorio y pipelines en modo solo lectura).
4. **Repos → Branches → Policies** sobre `main`: exigir PR con al menos 1 revisor y compilación exitosa.
5. **Pipelines → New pipeline** seleccionando `azure-pipelines.yml`; publicar artefactos `web-dist`, `desktop-exe`, `mobile-apk`, `evidencias-calidad`.
6. **Verificación:** abrir el enlace del repositorio en una ventana de incógnito sin sesión iniciada y confirmar que se puede ver el árbol de archivos y descargar el ZIP.

### Opción C — GitLab

1. Crear proyecto `ArmeniaFauna` en GitLab.com o GitLab institucional.
2. Subir el repositorio:
   ```bash
   git remote add origin git@gitlab.com:<grupo>/armenia-fauna.git
   git push -u origin --all
   ```
3. **Project Settings → Visibility**: `Public` (lectura abierta) o `Private` con **Members → Invite** al evaluador con rol **Guest/Reporter** y permiso `Download code`.
4. **Settings → Repository → Protected branches**: proteger `main` y exigir aprobación en MR.
5. **CI/CD → Pipelines** se activa automáticamente con `.gitlab-ci.yml`; verificar artefactos en **CI/CD → Job artifacts**.
6. **Verificación:** abrir el enlace en incógnito (si es público) o con la cuenta invitada y confirmar acceso de lectura y descarga.

## 4. Publicar los ejecutables compilados

Los binarios no se generan automáticamente en el entorno de desarrollo sin SDK externo. Procedimiento:

```bash
# Escritorio (Windows, con PyInstaller)
cd desktop && pip install -r requirements.txt
pyinstaller --onefile --name ArmeniaFauna client.py
# -> desktop/dist/ArmeniaFauna.exe

# Móvil (Android Studio / Gradle con Android SDK 34)
cd mobile && ./gradlew assembleDebug
# -> mobile/app/build/outputs/apk/debug/app-debug.apk

git add desktop/dist/ mobile/app/build/outputs/apk/debug/
git commit -m "[I4][Sprint 5] Publica ejecutables compilados de escritorio y móvil"
git push
```

Alternativamente, descargar los artefactos de GitHub Actions (`desktop-exe`, `mobile-apk`) y publicarlos en **Releases → Draft a new release** (visible públicamente si el repo es público).

## 5. Enlaces que deben copiarse al Capítulo 2.5 de `Proyecto.md`

- **Repositorio:** `https://github.com/<usuario>/armenia-fauna` (con permisos de lectura verificados en incógnito).
- **Video de sustentación:** URL del video con los 4 integrantes con cámara activa y permisos de visualización habilitados.

> **Recordatorio:** sin producto en el repositorio DevOps enlazado dentro del Capítulo 2.5 del documento cargado en plataforma, la nota final es **0.0** sin excepción.
