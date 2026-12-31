# Cliente de Escritorio — Armenia Fauna

Aplicación de escritorio multiplataforma (Python + Tkinter, sin dependencias de UI adicionales) que consume la API REST de `app/main.py`.

## Ejecutar desde código fuente

```bash
cd desktop
python3 client.py
```

Por defecto se conecta a `http://localhost:8000/api/v1`. Para apuntar a otro servidor:

```bash
API_URL=http://servidor:8000/api/v1 python3 client.py
```

## Compilar ejecutable (.exe en Windows / binario en Linux/macOS)

```bash
pip install -r requirements.txt
pyinstaller --onefile --windowed --name ArmeniaFauna client.py
```

El ejecutable queda en `dist/ArmeniaFauna.exe` (Windows) o `dist/ArmeniaFauna` (Linux/macOS).

## Funcionalidades
- Inicio de sesión JWT (OAuth2 password flow).
- Listado de animales con búsqueda por código/nombre.
- Ficha del animal con foto (URL o base64) y datos completos.
- Anotaciones: vacunas, desparasitación, historial clínico, esterilización y adopciones.
- Registro de animal con cálculo automático de edad (mes/año de nacimiento) y código incremental.
- Captura manual o automática de coordenadas (latitud/longitud).
- Eliminación de animales (solo `admin_alcaldia`).
