# Aplicación Móvil — Armenia Fauna (Kotlin + Jetpack Compose)

Cliente Android que consume la misma API REST FastAPI del proyecto. Incluye login JWT, listado de animales, ficha básica, registro con cálculo de edad y captura de ubicación GPS.

## Requisitos
- Android Studio Ladybug o superior
- JDK 17
- Android SDK 34

## Compilar APK

```bash
cd mobile
# En Android Studio: File > Open > mobile > Run 'app'
# O por consola (con ANDROID_HOME configurado):
./gradlew assembleDebug
```

El instalador se genera en:

```text
mobile/app/build/outputs/apk/debug/app-debug.apk
```

Para pruebas en emulador, `API_URL` apunta a `http://10.0.2.2:8000/api/v1` (equivalente a `localhost` del host). Para un dispositivo físico o servidor remoto, cambiar `buildConfigField("API_URL", ...)` en `app/build.gradle.kts` por la IP del servidor.

> Nota: el archivo `.apk` compilado debe generarse en una máquina con Android SDK y adjuntarse al repositorio DevOps como evidencia del entorno móvil.
