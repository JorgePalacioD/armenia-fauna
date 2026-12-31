#!/usr/bin/env bash
# Invita a los integrantes de docs/devops/equipo.json como colaboradores Write (push).
# Requiere GITHUB_TOKEN con permiso Administration: Read and write sobre el repositorio.
# Uso: GITHUB_TOKEN=ghp_xxx ./docs/devops/invitar_colaboradores.sh
set -euo pipefail

: "${GITHUB_TOKEN:?Debes exportar GITHUB_TOKEN con permiso Administration: Read and write}"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OWNER_REPO="JorgePalacioD/armenia-fauna"

python3 - "$ROOT/docs/devops/equipo.json" << 'PY' | while read -r USER; do
import json, sys
d = json.load(open(sys.argv[1]))
owner = d["repositorio"].rstrip("/").split("github.com/")[-1]
for m in d["integrantes"]:
    if m["id"] != "I1":  # I1 es el propietario del repositorio
        print(m["github_user"])
PY
  echo "--> Invitando a @$USER como Write (push) en $OWNER_REPO"
  CODE=$(curl -s -o /tmp/opencode/invite_resp.json -w "%{http_code}" \
    -X PUT \
    -H "Accept: application/vnd.github+json" \
    -H "Authorization: Bearer $GITHUB_TOKEN" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    "https://api.github.com/repos/$OWNER_REPO/collaborators/$USER" \
    -d '{"permission":"push"}')
  if [ "$CODE" = "201" ] || [ "$CODE" = "204" ]; then
    echo "    OK (@$USER invitado; debe aceptar la invitación por correo o en GitHub)"
  else
    echo "    ERROR HTTP $CODE: $(cat /tmp/opencode/invite_resp.json)" >&2
  fi
done

echo ""
echo "Verificar invitaciones pendientes:"
echo "  curl -H \"Authorization: Bearer \$GITHUB_TOKEN\" https://api.github.com/repos/$OWNER_REPO/invitations"
