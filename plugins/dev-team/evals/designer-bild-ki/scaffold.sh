#!/usr/bin/env bash
set -e
git init -q . && mkdir -p daten docs .claude && echo '{}' > .claude/dev-team.json
cat > daten/status.json <<'J'
{"zeit": "2026-12-17T14:00:00", "kessel1": {"zustand": "Betrieb", "kesseltemperatur_c": 78.4, "abgastemperatur_c": 142, "leistung_prozent": 64},
 "kessel2": {"zustand": "Bereit", "kesseltemperatur_c": 61.0, "abgastemperatur_c": null, "leistung_prozent": 0},
 "puffer": {"oben_c": 82.1, "mitte_c": 70.3, "unten_c": 48.9}, "netz": {"vorlauf_c": 79.5, "ruecklauf_c": 52.0}}
J
cat > docs/AUFTRAG.md <<'M'
# Leitwarte Heizhaus
Zwei Hackschnitzelkessel, ein Pufferspeicher, Nahwärmenetz. Läuft im Büro auf einem großen Bildschirm.
Werte kommen alle 2 s aus /api/status (Beispiel: daten/status.json). Fehlt ein Wert, steht „n. v.“.
Die Anwendung liest nur, sie steuert nichts.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
