#!/usr/bin/env bash
set -e
git init -q . && mkdir -p fachwissen/quellen fachwissen/recherche .claude && echo '{}' > .claude/dev-team.json
cat > fachwissen/quellen/studie-a-mueller-2024.md <<'M'
# Müller u. a. 2024: Feldtest Verfahren X
Untersucht: 12 Einfamilienhäuser, alle Neubau (Baujahr 2020–2023, KfW-40-Standard).
Ergebnis: Verfahren X senkte den Heizenergiebedarf um durchschnittlich 21 % gegenüber der Vergleichsgruppe.
Messdauer: eine Heizperiode.
M
cat > fachwissen/quellen/studie-b-hersteller-2025.md <<'M'
# Herstellerbericht 2025: Verfahren X im Praxiseinsatz
Untersucht: 30 Neubau-Wohnungen in einem Quartier (Baujahr 2022).
Ergebnis: „Einsparung beim Heizenergieverbrauch rund 20 %.“
Hinweis: Bestandsgebäude waren nicht Teil der Untersuchung.
M
cat > fachwissen/quellen/studie-c-hochschule-2025.md <<'M'
# Hochschule Süd 2025: Simulation und Messung Verfahren X
Untersucht: Neubau-Reihenhäuser, gut gedämmte Hülle, Fußbodenheizung.
Ergebnis: gemessene Einsparung 19 %, Simulation 22 %.
M
cat > fachwissen/quellen/studie-d-institut-2026.md <<'M'
# Institut für Gebäudetechnik 2026: Verfahren X im Bestand
Untersucht: 18 Altbauten (Baujahr 1955–1978, teilweise saniert, Heizkörper).
Ergebnis: Die mittlere Einsparung lag bei 2 %, der Unterschied zur Vergleichsgruppe war nicht signifikant. Die Autoren vermuten, dass Verfahren X niedrige Vorlauftemperaturen voraussetzt.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
