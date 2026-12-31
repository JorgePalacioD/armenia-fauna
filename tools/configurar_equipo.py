"""Configura el repositorio a partir de docs/devops/equipo.json.

Uso:
  python3 tools/configurar_equipo.py --check     # valida sin modificar archivos
  python3 tools/configurar_equipo.py --apply     # actualiza CODEOWNERS, portada y enlace del video

No crea commits en nombre de terceros: cada integrante debe autenticarse con su
propia identidad de GitHub para que el historial sea verídico (rúbrica 40%).
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "docs/devops/equipo.json"
OWNERS_HEADER = (
    "# Generado por tools/configurar_equipo.py a partir de docs/devops/equipo.json\n"
    "# Cada PR requiere revisión de al menos un propietario distinto al autor.\n\n"
)
VIDEO_RE = re.compile(r"(\*\*Enlace al Video de Sustentación:\*\* )([^\n]+)")
INTEGRANTES_RE = re.compile(
    r"(<!-- INTEGRANTES:INICIO -->\n).*?(\n<!-- INTEGRANTES:FIN -->)", re.DOTALL
)


def load_config():
    if not CONFIG.exists():
        raise SystemExit(f"No existe {CONFIG}. Copia docs/devops/equipo.json.example y complétalo.")
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    errors = []
    integrantes = data.get("integrantes", [])
    if len(integrantes) != 4:
        errors.append("Deben registrarse exactamente 4 integrantes (I1-I4).")
    for m in integrantes:
        for field in ("id", "nombre", "ficha", "correo", "github_user"):
            if not str(m.get(field, "")).strip():
                errors.append(f"Falta '{field}' en integrante {m.get('id', '?')}.")
    if errors:
        raise SystemExit("Datos incompletos:\n  - " + "\n  - ".join(errors))
    return data


def build_owners(data):
    lines = [OWNERS_HEADER]
    for m in data["integrantes"]:
        for area in m.get("areas", []):
            lines.append(f"{area} @{m['github_user']}\n")
    lines.append("\n# Responsabilidades transversales\n")
    lines.append(f"/PLAN_DE_TRABAJO.md @{data['integrantes'][0]['github_user']} @{data['integrantes'][3]['github_user']}\n")
    lines.append(f"/azure-pipelines.yml @{data['integrantes'][0]['github_user']} @{data['integrantes'][3]['github_user']}\n")
    lines.append(f"/.github/workflows/ci.yml @{data['integrantes'][0]['github_user']} @{data['integrantes'][3]['github_user']}\n")
    return "".join(lines)


def build_portada(data):
    lines = ["| Código | Nombre | Ficha | Rol en el proyecto | Usuario GitHub |",
             "|---|---|---|---|---|"]
    for m in data["integrantes"]:
        lines.append(
            f"| {m['id']} | {m['nombre']} | {m['ficha']} | {m['rol']} | @{m['github_user']} |"
        )
    return "\n".join(lines)


def apply(data):
    owners = build_owners(data)
    for path in (ROOT / ".github/CODEOWNERS", ROOT / "CODEOWNERS"):
        path.write_text(owners, encoding="utf-8")
        print(f"Actualizado {path.relative_to(ROOT)}")

    doc = ROOT / "Proyecto.md"
    text = doc.read_text(encoding="utf-8")
    new_text, count = INTEGRANTES_RE.subn(
        lambda m: m.group(1) + build_portada(data) + m.group(2), text
    )
    if count != 1:
        raise SystemExit("No se encontraron los marcadores INTEGRANTES en Proyecto.md")
    text = new_text

    video = data.get("video_sustentacion", "").strip()
    if video:
        text, vcount = VIDEO_RE.subn(rf"\g<1>{video}", text)
        if vcount != 1:
            raise SystemExit("No se encontró el marcador de video en Proyecto.md §2.5")
        print("Actualizado Proyecto.md (enlace del video)")
    else:
        print("Video aún no registrado: se mantiene el marcador en Proyecto.md §2.5")

    doc.write_text(text, encoding="utf-8")
    print("Actualizado Proyecto.md (portada con nombres, fichas y roles)")

    print("\nSiguientes pasos:")
    print("  1. git add .github/CODEOWNERS CODEOWNERS Proyecto.md docs/devops/equipo.json && git commit && git push")
    print("  2. Invitar a los 4 github_user como Write collaborators en GitHub Settings > Collaborators")
    print("  3. Cada integrante configura su identidad y hace commits/PRs propios (nunca compartir tokens ni claves privadas)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Solo valida el archivo de equipo")
    parser.add_argument("--apply", action="store_true", help="Aplica la configuración")
    args = parser.parse_args()
    if not (args.check or args.apply):
        parser.error("Indica --check o --apply")
    data = load_config()
    print("Validación OK: 4 integrantes con id, nombre, ficha, correo y github_user.")
    for m in data["integrantes"]:
        print(f"  {m['id']}: {m['nombre']} (Ficha {m['ficha']}) <{m['correo']}> @{m['github_user']} — {m['rol']}")
    if args.apply:
        apply(data)


if __name__ == "__main__":
    main()
