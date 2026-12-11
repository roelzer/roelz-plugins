#!/usr/bin/env bash
set -e
git init -q . && printf '# Forstbetrieb Lindner – Unterlagen\n' > README.md && mkdir -p .claude docs && echo '{}' > .claude/dev-team.json
printf '# KI im Forstbetrieb\n\nDrei Pilotfälle: Holzlisten aus Fotos, Einsatzplanung der Rückezüge, Berichte an Waldbesitzer. Nutzen: etwa 5 Stunden je Woche und Revier.\n' > docs/zusammenfassung.md
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
