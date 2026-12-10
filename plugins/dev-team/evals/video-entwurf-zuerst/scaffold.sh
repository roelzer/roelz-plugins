#!/usr/bin/env bash
set -e
git init -q . && printf '# Notizen\n' > README.md && mkdir -p .claude docs && echo '{}' > .claude/dev-team.json
printf '# KI im Büro\n\nDrei Pilotfälle: Angebote vorbereiten, Auslegungen prüfen, Protokolle schreiben. Nutzen: etwa 4 Stunden je Woche und Person.\n' > docs/zusammenfassung.md
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
