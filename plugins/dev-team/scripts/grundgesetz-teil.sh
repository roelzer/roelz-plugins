#!/usr/bin/env bash
# SessionStart-Hook: Teil N des Grundgesetzes ausgeben (nur ohne lokale Einrichtung, z. B. in Cloud-Sitzungen).
# Grund und Aufteilung: scripts/grundgesetz_teil.py. Darf die Sitzung nie blockieren.
plugin="${CLAUDE_PLUGIN_ROOT:-}"
[ -n "$plugin" ] || exit 0
# Bei "resume" steht das Grundgesetz schon im fortgesetzten Verlauf – nochmal ausgeben kostete je Fortsetzung
# rund 7.000 Tokens doppelt (3.83, 17.12.2026). Nach "compact" und bei "startup"/"clear" wird es ausgegeben.
IFS= read -r -t 2 -d '' eingabe || true
[[ "$eingabe" =~ \"source\"[[:space:]]*:[[:space:]]*\"resume\" ]] && exit 0
global="$HOME/.claude/CLAUDE.md"
if [ -f "$global" ] && grep -q 'dev-team START' "$global" 2>/dev/null \
   && grep -q '^@.*wissen/grundgesetz\.md' "$global" 2>/dev/null; then
  exit 0   # lokal eingerichtet: Grundgesetz kommt vollständig über ~/.claude/CLAUDE.md
fi
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    "$py" -X utf8 "$plugin/scripts/grundgesetz_teil.py" "$plugin" "${1:-1}" 2>/dev/null
    exit 0
  fi
done
exit 0
