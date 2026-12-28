#!/usr/bin/env bash
# Startet die Commit-Prüfung (scripts/commit_pruefung.py) nur nach Befehlen mit „commit“. Ohne Python: durchlassen.
IFS= read -r -d '' eingabe || true
case "$eingabe" in
  *commit*) ;;
  *) exit 0 ;;
esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/commit_pruefung.py"
    exit $?
  fi
done
exit 0
