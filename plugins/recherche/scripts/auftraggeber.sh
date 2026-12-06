#!/usr/bin/env bash
# SessionStart-Hook der Recherche: nur wenn DEV_TEAM_AUFTRAGGEBER gesetzt ist, ein Satz in den Kontext. Blockiert nie.
cat >/dev/null 2>&1
[ -n "${DEV_TEAM_AUFTRAGGEBER:-}" ] || exit 0
wurzel="${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    "$py" -X utf8 "$wurzel/scripts/auftraggeber.py" 2>/dev/null
    break
  fi
done
exit 0
