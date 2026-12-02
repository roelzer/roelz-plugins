#!/usr/bin/env bash
# Startet die Deploy-Sperre mit dem vorhandenen Python. Ohne Python: durchlassen (die Schranke selbst meldet das).
IFS= read -r -d '' eingabe || true
case "$eingabe" in *wrangler*|*vercel*|*netlify*|*firebase*) ;; *) exit 0 ;; esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/deploy_sperre.py"
    exit $?
  fi
done
exit 0
