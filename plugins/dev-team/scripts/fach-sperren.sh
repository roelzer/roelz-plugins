#!/usr/bin/env bash
# Startet die Fach-Sperren (fach/sperren.mjs, PreToolUse) bzw. die Fach-Abschluss-Sperren (fach/stopp.mjs, Stop) –
# nur wenn Node da ist und der Aufruf ein Fach betreffen kann (Arbeitsordner website/, spiele/, ci/, video/ oder
# beim Abschluss auch design/referenz/, ORIGINALE.txt hier oder darüber, oder sie stehen im Befehl; dazu Befehle mit Video- oder Tondateien). Sonst nichts – kein Node-Start in anderen Projekten.
# Aufruf: fach-sperren.sh sperren|stopp
IFS= read -r -d '' eingabe || true
ziel="${1:-sperren}"
command -v node >/dev/null 2>&1 || exit 0
relevant=0
case "$eingabe" in
  *website/*|*spiele/*|*ci/*|*video/*|*ORIGINALE*|*hyperframes*|*plugin-cli.mjs*) relevant=1 ;;
  # Video- und Tondateien im Befehl: Schutz vorhandener Originale auch ohne Video-Skill (Messlauf v4, 3.66)
  *.mp4*|*.mov*|*.m4v*|*.mkv*|*.webm*|*.wav*|*.mp3*|*.m4a*|*.MP4*|*.MOV*) relevant=1 ;;
esac
if [ $relevant -eq 0 ]; then
  cwd="$(printf '%s' "$eingabe" | sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1)"
  d="${cwd:-$PWD}"
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    if [ -d "$d/website" ] || [ -d "$d/spiele" ] || [ -d "$d/ci" ] || [ -d "$d/video" ] || { [ "$ziel" = stopp ] && [ -d "$d/design/referenz" ]; } || [ -f "$d/ORIGINALE.txt" ]; then
      relevant=1
      break
    fi
    { [ "$d" = "/" ] || [ -z "$d" ]; } && break
    d="$(dirname "$d")"
  done
fi
[ $relevant -eq 1 ] || exit 0
printf '%s' "$eingabe" | node "${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/fach/$ziel.mjs"
exit 0
