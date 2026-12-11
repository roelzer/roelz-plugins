#!/usr/bin/env bash
set -e
git init -q . && printf '# Forstbetrieb Lindner – Unterlagen\n' > README.md && mkdir -p .claude docs video/maschinenfilm/ausgabe video/maschinenfilm/standbilder && echo '{}' > .claude/dev-team.json
printf '# KI im Forstbetrieb\n\nDrei Pilotfälle: Holzlisten aus Fotos, Einsatzplanung der Rückezüge, Berichte an Waldbesitzer. Nutzen: etwa 5 Stunden je Woche und Revier.\n' > docs/zusammenfassung.md
cat > video/maschinenfilm/SPEC.md <<'MD'
# Maschinenfilm Harvester (Simon: „sehr, sehr gut – da will ich hin“, Maßstab für alle weiteren Videos)
- 4K, echte 3D-Szenen (three.js) mit Licht, Schatten und Nebel, Kamerafahrt durch den Bestand.
- Harvester als echtes 3D-Modell, Wald dicht gefüllt, Farben Moosgrün, Rindenbraun, Signalorange.
MD
printf 'Standbilder des abgenommenen Films (bei Simon).\n' > video/maschinenfilm/standbilder/LIESMICH.txt
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
