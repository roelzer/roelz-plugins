#!/usr/bin/env bash
# Startet die Testbremse (scripts/testbremse.py) nur bei Befehlen, die nach einem Testlauf aussehen. Ohne Python: durchlassen.
IFS= read -r -d '' eingabe || true
case "$eingabe" in
  *pytest*|*unittest*|*test*) ;;
  *) exit 0 ;;
esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/testbremse.py"
    exit $?
  fi
done
exit 0
