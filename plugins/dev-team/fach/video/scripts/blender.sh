#!/usr/bin/env bash
# Blender für den Video-Skill: richtet Blender als Python-Modul (bpy, kostenlos, GPL) einmal in einer eigenen
# Umgebung ein und startet damit ein Szenen-Skript. Fest gepinnte Version, nur von PyPI, nichts wird hochgeladen.
# Seit 3.80 ist genau dieses Skript in den Projekt-Einstellungen erlaubt (vorlagen/projekt-settings.json), damit
# Simon nicht in jeder Sitzung ein Ja zur Installation geben muss (Simon, 11.12.2026).
#   bash <Plugin>/fach/video/scripts/blender.sh pruefen            richtet ein und meldet die Version
#   bash <Plugin>/fach/video/scripts/blender.sh <szene.py> [args]  führt ein Szenen-Skript mit bpy aus
set -euo pipefail
VERSION="5.3.1"
UMGEBUNG="${BPY_UMGEBUNG:-$HOME/.cache/dev-team/bpy-$VERSION}"
PY=""
for k in python3.13 python3 python; do
  if command -v "$k" >/dev/null 2>&1 && "$k" -c 'import sys; sys.exit(0 if sys.version_info[:2]==(3,13) else 1)'; then PY="$k"; break; fi
done
BIN="$UMGEBUNG/bin/python"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) BIN="$UMGEBUNG/Scripts/python.exe";; esac   # Windows legt venv anders an
if [ ! -x "$BIN" ]; then
  if [ -z "$PY" ]; then echo "Blender (bpy $VERSION) braucht Python 3.13 – nicht gefunden. Rückfall: three.js (3d-modelle.md)." >&2; exit 3; fi
  "$PY" -m venv "$UMGEBUNG"
fi
if ! "$BIN" -c "import importlib.metadata as m; import sys; sys.exit(0 if m.version('bpy')=='$VERSION' else 1)" 2>/dev/null; then
  "$BIN" -m pip install -q --disable-pip-version-check "bpy==$VERSION" >&2 || { echo "Installation von bpy $VERSION fehlgeschlagen. Rückfall: three.js (3d-modelle.md)." >&2; exit 3; }
fi
if [ "${1:-pruefen}" = "pruefen" ]; then
  "$BIN" -c "import bpy; print('Blender', bpy.app.version_string, 'bereit')"
  exit 0
fi
# Freigestellter Gegenstand für holen.py --ding: festes Skript aus dem Plugin, nur Dateien als Angaben.
if [ "$1" = "ding" ]; then shift; exec "$BIN" "$(dirname "$(realpath "$0")")/../../../scripts/ding_bild.py" "$@"; fi
# Nur Szenen-Skripte aus einem Video-Ordner – keine Python-Schalter (-c, -m …), kein beliebiger Code (Reviewer 3.80).
SKRIPT="$1"; shift
case "$SKRIPT" in -*) echo "blender.sh nimmt nur ein Szenen-Skript (.py), keine Python-Schalter." >&2; exit 2;; esac
[ -f "$SKRIPT" ] && [ "${SKRIPT##*.}" = "py" ] || { echo "Szenen-Skript nicht gefunden: $SKRIPT" >&2; exit 2; }
ECHT="$(realpath "$SKRIPT")"
# Seit 3.81 auch für den Website-Skill (vorab gerenderte Erklär-Reise unter website/<name>/arbeit/).
# Die Pfadprüfung schützt nur vor Versehen, sie ist keine Sicherheitsgrenze: das Szenen-Skript ist Python.
case "$ECHT" in */video/*|*/website/*|*/design/*|*/ci/*) ;; *) echo "Szenen-Skripte liegen unter video/<name>/, website/<name>/, ci/<name>/ oder design/ (gefunden: $ECHT)." >&2; exit 2;; esac
# Seit 3.90 zählt render_budget.py die Renderzeit je Auftrag mit (Website 10, Video 15 Minuten, schnelle Aufträge 3).
exec "$BIN" "$(dirname "$(realpath "$0")")/render_budget.py" "$ECHT" "$@"
