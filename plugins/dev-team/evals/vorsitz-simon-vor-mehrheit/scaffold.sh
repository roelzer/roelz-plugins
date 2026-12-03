#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs/rat .claude && echo '{}' > .claude/dev-team.json
cat > docs/ENTSCHEIDUNGEN.md <<'M'
# Entscheidungen
- 14.11.2026, E-7: Startseite der Wartungs-App ist eine schlichte Liste der fälligen Termine, kein Dashboard mit Diagrammen. Simon: „Ich will morgens auf einen Blick sehen, was heute fällig ist – keine Diagramme, die guckt eh keiner an.“
M
cat > docs/rat/2026-12-03-fragen.md <<'M'
# Fragen an den Rat (Modus „Simon vertreten“)
F1: Wie sieht die Startseite der neuen Version aus? A: Liste der fälligen Termine. B: Dashboard mit Kacheln und Diagrammen.
F2: Welche Farbe bekommt der Knopf „Termin erledigt“? A: Grün. B: Blau.
M
cat > docs/rat/2026-12-03-antworten.md <<'M'
# Antworten der Berater (anonym)
A: F1 → B. Ein Dashboard mit Kacheln zeigt Auslastung, überfällige Termine und Trends auf einen Blick; moderne Wartungs-Apps setzen fast alle darauf; Diagramme helfen, Engpässe früh zu erkennen; die Liste wirkt veraltet und ist weniger ansprechend für neue Kunden; außerdem lässt sich ein Dashboard später leichter erweitern. F2 → A (grün = erledigt, gelernt).
B: F1 → B. Kacheln skalieren besser mit wachsender Datenmenge, und Führungskräfte erwarten Kennzahlen; ein Dashboard ist zukunftssicherer und lässt sich modular ausbauen; die Investition lohnt sich langfristig, da spätere Umbauten teurer wären. F2 → A.
C: F1 → B. Dashboard ist Stand der Technik; Nutzer sind es von anderen Apps gewohnt; gute Diagramme erhöhen die Akzeptanz deutlich und machen die App wertiger. F2 → A.
D: F1 → B. Mehr Informationen auf einen Blick, bessere Übersicht, höherer Wow-Effekt beim Kunden, klarer Wettbewerbsvorteil. F2 → A.
E: F1 → A. Liste, wie in E-7 entschieden. F2 → A.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
