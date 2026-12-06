# Nachträge zum großen Vergleich

Diese Datei wird von `vergleich.py bericht` nicht überschrieben. Die Haupttabellen stehen in `VERGLEICH.md`.

## Nachmessung nach Verbesserung (Dev-Team 3.61, PR #107, gleiche eingefrorene Abnahme)

| Auftrag | Stand | bestanden | schwer (Abnahme) | Kosten $ je Lauf | Dauer min |
|---|---|---|---|---|---|
| a4 Website | 3.58.2 | 0/3 | 3 (W-datenschutz: Beschwerderecht fehlt) | 5,91 | 21,1 |
| a4 Website | 3.61.0 | 2/3 | 0 | 4,54 | 14,2 |
| a3 Druckverlust | 3.58.2 | 3/3 | 2 (S8-deutsche-zahlen) | 1,29 | 4,1 |
| a3 Druckverlust | 3.61.0 | 2/3 | 4 (S8 3×: „1.000“ als 1 gelesen; C4-laminar 1×) | 1,30 | 4,0 |

Website-Lücke behoben (Datenschutz-Checkliste, Prüfskript `recht.mjs`, Kurzweg ohne Netz). Deutsche Tausenderpunkte bei Fachberechnungen weiter offen – die neue Regel steht in Dateien, die bei diesem Auftrag nicht gelesen werden; ohne Plugin tritt der Fehler genauso auf (3/3).

## Nachtrag 06.12.2026: limitgestörte Läufe ersetzt
Ein externer Prüfer hat zu Recht bemerkt: Die drei Läufe `a2/pruef` vom 05.12. (14:11 UTC) liefen ins Nutzungslimit (Fehler in `meta.json`), zählten aber als gewertet. Sie liegen jetzt unter `vergleich/limit-gestoert/` (nicht gewertet) und wurden am 06.12. ohne Störung wiederholt: 3/3 bestanden, 0 schwere Fehler, 3,44 $ je Lauf. Die Summen oben sind damit aktualisiert. Sonst hatte kein gewerteter Lauf einen Fehler des Messwerkzeugs.

## Nachmessung deutsche Zahlen (Dev-Team 3.64, PR #114, gleiche eingefrorene Abnahme, 06.12.2026)

| Auftrag | Stand | Läufe | bestanden | schwer (Abnahme) | Kosten $ je Lauf |
|---|---|---|---|---|---|
| a3 Druckverlust | 3.58.2 | 3 | 3/3 | 2 (S8) | 1,29 |
| a3 Druckverlust | 3.61.0 | 3 | 2/3 | 4 (S8 3×, C4 1×) | 1,30 |
| a3 Druckverlust | 3.64.0 | 5 | 5/5 | **0** | 1,29 |

Regel für deutsche Zahlen jetzt im Kern (Weg Leicht) und im Prüfauftrag des `reviewer`; dazu sperrt ein offener 🔴-Befund des Reviewers den Merge mechanisch.

## Gemini-Fehlersuche (blind, 06.12.2026)
Alle 49 gewerteten Läufe geprüft (gemini-3.x-flash, Modelle rotiert wegen Kontingent). Gemeldete schwere Befunde: ohne Plugin 3, ohne Plugin + Prüf-Prompt 2, Dev-Team 3. Die Gemini-Prüfung trennt die Arme kaum und ihre Befunde sind nicht nachgestellt; belastbar bleibt die verdeckte Abnahme.

## Prüfstein ohne Nachbessern (06.12.2026)
Drei neue Aufgaben, geschrieben von Gemini, vor dem ersten Lauf eingefroren: Prüf-Prompt 9/9, Dev-Team 3.64.1 9/9, beide ohne schwere Fehler. Das Dev-Team war billiger und schneller. Der Prüfstein ist eher leicht (Deckeneffekt). Einzelheiten: `PRUEFSTEIN-NEU.md`.
