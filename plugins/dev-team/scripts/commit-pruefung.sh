#!/usr/bin/env bash
# Startet die Commit-Prüfung (scripts/commit_pruefung.py), wenn seit dem letzten Mal etwas im HEAD-Protokoll dazukam –
# egal, wie der Commit entstand (Skript, cherry-pick, anderer Ordner). Läuft nach jedem Bash-Aufruf, darum erst ein
# billiger Vergleich ohne Python. Ohne Git oder Python: durchlassen.
IFS= read -r -d '' eingabe || true
noetig=
case "$eingabe" in
  *commit*|*cherry-pick*|*revert*|*"git am"*) noetig=1 ;;
esac
if [ -z "$noetig" ]; then
  vorher=
  for d in "$PWD" "${CLAUDE_PROJECT_DIR:-}"; do
    [ -n "$d" ] && [ "$d" != "$vorher" ] || continue
    vorher="$d"
    { IFS= read -r protokoll; IFS= read -r merker; } < <(git -C "$d" rev-parse --git-path logs/HEAD --git-path dev-team-commit-geprueft 2>/dev/null)
    [ -n "$protokoll" ] || continue
    case "$protokoll" in /*|?:*) ;; *) protokoll="$d/$protokoll"; merker="$d/$merker" ;; esac
    [ -f "$protokoll" ] || continue
    [ -f "$merker" ] && [ ! "$protokoll" -nt "$merker" ] || noetig=1
  done
fi
[ -n "$noetig" ] || exit 0
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/commit_pruefung.py"
    exit $?
  fi
done
exit 0
