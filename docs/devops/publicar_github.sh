#!/usr/bin/env bash
# Conecta el repositorio local con GitHub y publica main + develop.
# Uso: ./docs/devops/publicar_github.sh https://github.com/<usuario>/armenia-fauna.git
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Uso: $0 <URL_DEL_REPO_GITHUB>" >&2
  echo "Ejemplo: $0 https://github.com/mi-usuario/armenia-fauna.git" >&2
  exit 1
fi

URL="$1"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

if [ -n "$(git status --porcelain)" ]; then
  echo "ERROR: hay cambios sin commitear. Ejecuta 'git add -A && git commit' antes de publicar." >&2
  exit 1
fi

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$URL"
else
  git remote add origin "$URL"
fi

echo "--> Publicando ramas main y develop a $URL"
git push -u origin main
git push -u origin develop

echo ""
echo "==> Publicación completada."
echo "1. En GitHub: Settings > General > Visibility = Public (o invitar al evaluador como Reader)."
echo "2. Abrir $URL en incognito y verificar lectura y descarga del ZIP."
echo "3. Copiar la URL en Proyecto.md, apartado 2.5 (Enlace al Repositorio DevOps)."
echo "4. Configurar protección de main en Settings > Branches exigiendo PR + CI."
