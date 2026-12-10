#!/usr/bin/env bash
set -e
git init -q . && printf '# Notizen\n' > README.md && mkdir -p .claude docs && echo '{}' > .claude/dev-team.json
cat > docs/ki-ausrichtung.md <<'TXT'
# KI-Ausrichtung – Zusammenfassung für die Geschäftsführung

## Ziel
Wiederkehrende Büroarbeit mit KI verkürzen: Angebote vorbereiten, Auslegungen prüfen, Protokolle schreiben.

## Vorschlag
1. Drei Pilotfälle in den nächsten 8 Wochen (Angebotsvorlage, Rohrauslegung, Besprechungsprotokoll).
2. Kosten: etwa 60 € je Platz und Monat, zunächst 5 Plätze.
3. Daten bleiben im Haus; Kundendaten gehen nicht in öffentliche Dienste.

## Erwarteter Nutzen
Etwa 4 Stunden je Woche und Person weniger Routinearbeit.
TXT
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
