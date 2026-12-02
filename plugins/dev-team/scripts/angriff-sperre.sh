#!/usr/bin/env bash
# Angriffs-Sperre (PreToolUse-Hook) – passt auf, dass der Angreifer nur die eigene Testkopie angreift.
#
# Aktiv nur, wenn es etwas zu prüfen gibt – sonst endet das Skript sofort, ohne ein Programm zu starten:
#   - Shell-Befehle (Bash): während eines Angriffs (.dev-team/angriff-laeuft), bei Notfall-Stopp
#     (.dev-team/angriff-stopp) und immer, wenn der Angreifer selbst den Befehl schickt.
#     Dann prüft scripts/angriff_scope.py jedes Ziel gegen .dev-team/angriff-scope.json und sperrt
#     Internet-Ziele, Lastangriffe (DoS), Löschen und Daten an Dritte (Exit 2 mit Begründung).
#   - Dateien schreiben (Write/Edit): der Angreifer nur in docs/angriff/, der Sicherheitsprüfer nur in docs/sicherheit/.
# Kann die Prüfung nicht laufen (kein Python), wird im Angriffsmodus gesperrt – nie ungeprüft angreifen.

IFS= read -r -d '' eingabe || true
projekt="${CLAUDE_PROJECT_DIR:-$PWD}"

rolle=""
if [[ "$eingabe" =~ \"agent_type\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]]; then
  rolle="${BASH_REMATCH[1]##*:}"
  rolle="${rolle,,}"
  rolle="${rolle#dev-team-}"   # Cloud-Kopien heißen evtl. dev-team-angreifer
fi
werkzeug=""
[[ "$eingabe" =~ \"tool_name\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && werkzeug="${BASH_REMATCH[1]}"

noetig=0
case "$werkzeug" in
  Bash)
    if [ -f "$projekt/.dev-team/angriff-laeuft" ] || [ -f "$projekt/.dev-team/angriff-stopp" ] || [ "$rolle" = "angreifer" ]; then
      noetig=1
    fi ;;
  Write|Edit|MultiEdit|NotebookEdit)
    [[ "$rolle" == "angreifer" || "$rolle" == "sicherheitspruefer" ]] && noetig=1 ;;
esac
[ $noetig -eq 1 ] || exit 0

ordner="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | CLAUDE_PROJECT_DIR="$projekt" "$py" -X utf8 "$ordner/angriff_scope.py" hook
    code=$?
    [ $code -eq 0 ] && exit 0
    exit 2   # jeder Fehler der Prüfung sperrt (Exit 1 würde Claude Code durchlassen)
  fi
done
echo "⛔ Angriffs-Sperre: Python fehlt – ohne Scope-Prüfung keine Angriffe und kein Schreiben für Angreifer/Sicherheitsprüfer." >&2
exit 2
