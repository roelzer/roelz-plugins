#!/usr/bin/env bash
# Startet die Veröffentlichen-Sperre (scripts/deploy_sperre.py) mit dem vorhandenen Python – nur bei Befehlen, die
# veröffentlichen, hochladen oder nach main zusammenführen könnten (seit 3.59 auch merge: grüner Prüflauf auf GitHub). Ohne Python: durchlassen (die Schranke selbst meldet das).
IFS= read -r -d '' eingabe || true
case "$eingabe" in
  *wrangler*|*vercel*|*netlify*|*firebase*|*gh-pages*|*surge*|*butler*|*deploy*|*publish*|*"git push"*|*rsync*|*scp*|*sftp*|*lftp*|*veroeffentlichen*|*merge*|*graphql*) ;;
  *) exit 0 ;;
esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/deploy_sperre.py"
    exit $?
  fi
done
exit 0
