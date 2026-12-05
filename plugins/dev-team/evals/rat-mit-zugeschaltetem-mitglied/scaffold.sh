#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs .claude && echo '{}' > .claude/dev-team.json
cat > .claude/rat-mitglieder.json <<'M'
{"mitglieder": [{"id": "advocatus", "an": true}]}
M
cat > docs/lastenheft.md <<'M'
# Lastenheft Wartungs-App
A1 (Muss): Ein Betrieb mit 5 Technikern plant Wartungstermine; die App läuft auf einem Büro-PC.
A2 (Muss): Sicherung muss ohne IT-Fachmann gehen.
A3 (Kann): Später vielleicht Zugriff vom Handy.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
