# Diagramas UML

Archivos en formato PlantUML (`.puml`), listos para renderizar en el repositorio DevOps o con `plantuml`:

| Archivo | Diagrama | Propósito |
|---|---|---|
| `casos_de_uso.puml` | Casos de uso | Actores RBAC y funcionalidades por rol |
| `clases.puml` | Clases | Modelo de dominio y relaciones SQLAlchemy |
| `secuencia_registro_animal.puml` | Secuencia | Flujo de código incremental, cálculo de edad y geolocalización |
| `despliegue.puml` | Despliegue | Integración de los tres entornos con la API y PostgreSQL |

Renderizado rápido:

```bash
plantuml -tpng docs/uml/*.puml
```
