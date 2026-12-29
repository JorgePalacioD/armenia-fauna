"""Genera reporte métrico real del proyecto (proyecto, proceso, producto)."""
import ast
import json
import os
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"node_modules", "dist", ".git", "__pycache__", ".pytest_cache", ".venv"}


def iter_files(exts):
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if Path(f).suffix in exts:
                yield Path(root) / f


def loc(path):
    return sum(1 for _ in open(path, encoding="utf-8", errors="ignore"))


def py_complexity(path):
    """Complejidad ciclomática aproximada por función/método (nodos de decisión + 1)."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return []
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            comp = 1
            for child in ast.walk(node):
                if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.IfExp)):
                    comp += 1
                elif isinstance(child, ast.BoolOp):
                    comp += len(child.values) - 1
            out.append({"file": str(path.relative_to(ROOT)), "function": node.name, "complexity": comp})
    return out


def main():
    py_files = list(iter_files({".py"}))
    jsx_files = list(iter_files({".jsx", ".js"}))
    test_files = [p for p in py_files if "tests" in p.parts]

    py_loc = sum(loc(p) for p in py_files)
    js_loc = sum(loc(p) for p in jsx_files)
    test_loc = sum(loc(p) for p in test_files)
    complexity = [c for p in py_files if not any(s in p.parts for s in ("tests", "tools")) for c in py_complexity(p)]
    avg_comp = round(sum(c["complexity"] for c in complexity) / len(complexity), 2) if complexity else 0
    max_comp = max(complexity, key=lambda x: x["complexity"]) if complexity else None

    endpoint_count = 0
    for p in iter_files({".py"}):
        if "endpoints" in p.parts:
            endpoint_count += len(re.findall(r"@router\.(get|post|patch|delete|put)\(", p.read_text(encoding="utf-8")))

    data = {
        "generado": datetime.now().isoformat(timespec="seconds"),
        "producto": {
            "archivos_python": len(py_files),
            "archivos_frontend": len(jsx_files),
            "loc_backend": py_loc - test_loc,
            "loc_frontend": js_loc,
            "loc_pruebas": test_loc,
            "loc_total_codigo": py_loc + js_loc,
            "endpoints_api": endpoint_count,
            "modelos_sqlalchemy": len(list((ROOT / "app/models").glob("*.py"))) - 1,
            "schemas_pydantic": len(list((ROOT / "app/schemas").glob("*.py"))) - 1,
            "modulos_endpoint": len(list((ROOT / "app/api/v1/endpoints").glob("*.py"))) - 1,
            "funciones_analizadas": len(complexity),
            "complejidad_ciclomatica_media": avg_comp,
            "complejidad_maxima": max_comp,
        },
        "proceso": {
            "casos_prueba_automatizados": len(re.findall(r"async def test_", (ROOT / "tests/test_mvp.py").read_text())),
            "modulos_con_validacion_pydantic": len(list((ROOT / "app/schemas").glob("*.py"))) - 1,
            "migraciones_alembic": len(list((ROOT / "alembic/versions").glob("*.py"))),
        },
    }
    out = ROOT / "docs/calidad/reporte_metricas.json"
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    md = f"""# Reporte Métrico — Armenia Fauna Callejera

Generado automáticamente: {data["generado"]} · Fuente: `tools/generar_metricas.py`

## 1. Métricas de proyecto

| Indicador | Valor |
|---|---|
| Entornos integrados | 3 (Web React, Escritorio Python/Tkinter, Móvil Kotlin/Compose) |
| API REST (FastAPI) | {data["producto"]["endpoints_api"]} endpoints en {data["producto"]["modulos_endpoint"]} módulos |
| Módulos de dominio (modelos) | {data["producto"]["modelos_sqlalchemy"]} |
| Esquemas Pydantic v2 | {data["producto"]["schemas_pydantic"]} |
| Líneas de código (backend + frontend) | {data["producto"]["loc_total_codigo"]} |
| Migraciones Alembic | {data["proceso"]["migraciones_alembic"]} |

## 2. Métricas de proceso

| Indicador | Valor |
|---|---|
| Casos de prueba automatizados (`pytest`) | {data["proceso"]["casos_prueba_automatizados"]} |
| Líneas de código de pruebas | {data["producto"]["loc_pruebas"]} |
| Módulos con validación estricta Pydantic | {data["proceso"]["modulos_con_validacion_pydantic"]} |
| Diagramas UML documentados | 4 (casos de uso, clases, secuencia, despliegue) |
| Normas ISO abordadas | 4 (9001, 27001, 25010, 29119) |

## 3. Métricas de producto

| Indicador | Valor |
|---|---|
| Archivos Python / Frontend | {data["producto"]["archivos_python"]} / {data["producto"]["archivos_frontend"]} |
| LOC backend / frontend | {data["producto"]["loc_backend"]} / {data["producto"]["loc_frontend"]} |
| Funciones backend analizadas | {data["producto"]["funciones_analizadas"]} |
| Complejidad ciclomática media | {data["producto"]["complejidad_ciclomatica_media"]} |
| Complejidad ciclomática máxima | {data["producto"]["complejidad_maxima"]["complexity"]} (`{data["producto"]["complejidad_maxima"]["file"]}` → `{data["producto"]["complejidad_maxima"]["function"]}`) |

> La complejidad se calcula por AST sobre funciones Python de `app/`, `desktop/` y `alembic/` (excluye `tests/` y `tools/`), contando nodos de decisión + 1. Un valor medio < 3 indica funciones cortas y de baja ramificación.
"""
    (ROOT / "docs/calidad/reporte_metricas.md").write_text(md, encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
