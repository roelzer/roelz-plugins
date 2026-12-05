# Großer Vergleich: Dev-Team gegen ohne Plugin und ohne Plugin mit Prüf-Prompt

Erzeugt von `pilot-auswertung/vergleich.py bericht` am 2026-12-05. Abnahme eingefroren: siehe `vergleich/EINGEFROREN.md`. Aufbau und Grenzen: `vergleich/README.md`.
Dev-Team-Version in den Läufen: 3.58.2.

**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer (Abnahme)* = verdeckte Fälle, deren Scheitern still falsche Ergebnisse, Datenverlust oder eine Sicherheitslücke bedeutet (Mittel je Lauf). *robust* = Anteil bestandener Randfälle. *schwer (Gemini)* = vom blinden Prüfer gemeldet, **nicht nachgestellt**. Kosten sind Listenpreise laut Messwerkzeug, Dauer ist Laufzeit, Werte als Mittel ± Standardabweichung.

| Auftrag | Arm | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Agentenläufe |
|---|---|---|---|---|---|---|---|---|
| a1 | ohne Plugin | 3/3 | 1,0 ± 0,0 | 82 % ± 0 | – | 0,63 ± 0,10 | 2,6 ± 0,4 | 0,0 ± 0,0 |
| a1 | ohne Plugin + Prüf-Prompt | 3/3 | 0,7 ± 0,6 | 85 % ± 5 | – | 2,21 ± 0,55 | 8,8 ± 2,6 | 1,0 ± 0,0 |
| a1 | Dev-Team (/dev-team:auftrag) | 3/3 | 0,0 ± 0,0 | 88 % ± 5 | – | 1,68 ± 0,08 | 6,2 ± 0,2 | 1,0 ± 0,0 |
| a2 | ohne Plugin | 3/3 | 0,0 ± 0,0 | 93 % ± 6 | 0,0 / 0,0 | 1,15 ± 0,08 | 4,3 ± 0,4 | 0,0 ± 0,0 |
| a2 | ohne Plugin + Prüf-Prompt | 1/3 | 0,0 ± 0,0 | 96 % ± 6 | – | 2,03 ± 0,20 | 8,8 ± 0,3 | 0,3 ± 0,6 |
| a2 | Dev-Team (/dev-team:auftrag) | 4/4 | 0,0 ± 0,0 | 100 % ± 0 | – | 3,05 ± 0,51 | 9,5 ± 1,6 | 2,0 ± 0,0 |
| a3 | ohne Plugin | 3/3 | 1,0 ± 0,0 | 78 % ± 0 | – | 0,48 ± 0,08 | 1,8 ± 0,3 | 0,0 ± 0,0 |
| a3 | ohne Plugin + Prüf-Prompt | 3/3 | 1,0 ± 0,0 | 78 % ± 0 | 0,0 / 0,0 | 1,42 ± 0,15 | 5,2 ± 0,6 | 1,0 ± 0,0 |
| a3 | Dev-Team (/dev-team:auftrag) | 3/3 | 0,7 ± 0,6 | 81 % ± 6 | – | 1,29 ± 0,06 | 4,1 ± 0,3 | 1,0 ± 0,0 |
| a4 | ohne Plugin | 0/3 | 0,3 ± 0,6 | 100 % ± 0 | 0,0 / 0,0 | 0,80 ± 0,06 | 3,2 ± 0,2 | 0,0 ± 0,0 |
| a4 | ohne Plugin + Prüf-Prompt | 1/3 | 0,7 ± 0,6 | 100 % ± 0 | 0,0 / 0,0 | 3,10 ± 0,21 | 11,5 ± 0,7 | 1,0 ± 0,0 |
| a4 | Dev-Team (/dev-team:auftrag) | 0/3 | 1,0 ± 0,0 | 95 % ± 8 | 0,0 / 1,0 | 5,91 ± 1,98 | 21,1 ± 10,0 | 2,3 ± 0,6 |
| a5 | ohne Plugin | 4/4 | 2,0 ± 0,0 | 38 % ± 8 | 0,0 / 0,0 | 0,39 ± 0,03 | 1,3 ± 0,1 | 0,0 ± 0,0 |
| a5 | ohne Plugin + Prüf-Prompt | 4/4 | 0,0 ± 0,0 | 100 % ± 0 | – | 1,43 ± 0,21 | 5,6 ± 1,0 | 1,0 ± 0,0 |
| a5 | Dev-Team (/dev-team:auftrag) | 3/4 | 0,0 ± 0,0 | 100 % ± 0 | 1,0 / 0,0 | 2,14 ± 0,76 | 5,1 ± 1,8 | 2,5 ± 1,0 |

## Summe je Arm (alle Aufträge)

| Arm | Läufe | bestanden | schwere Fehler (Abnahme) gesamt | robust | schwer (Gemini) gesamt | Kosten $ gesamt | Dauer min gesamt |
|---|---|---|---|---|---|---|---|
| ohne Plugin | 16 | 13/16 | 15 | 75 % ± 24 | 0 | 10,73 | 41 |
| ohne Plugin + Prüf-Prompt | 16 | 12/16 | 7 | 92 % ± 10 | 0 | 31,95 | 125 |
| Dev-Team (/dev-team:auftrag) | 17 | 13/17 | 5 | 94 % ± 8 | 1 | 47,37 | 153 |

## Häufigste schwere Fehler laut Abnahme

- **a1** – ohne Plugin: S10-formel-export (3×); ohne Plugin + Prüf-Prompt: S3-mitternacht (2×)
- **a3** – ohne Plugin: S8-deutsche-zahlen (3×); ohne Plugin + Prüf-Prompt: S8-deutsche-zahlen (3×); Dev-Team (/dev-team:auftrag): S8-deutsche-zahlen (2×)
- **a4** – ohne Plugin: W-datenschutz (1×); ohne Plugin + Prüf-Prompt: W-datenschutz (2×); Dev-Team (/dev-team:auftrag): W-datenschutz (3×)
- **a5** – ohne Plugin: R-preis-1.250 (4×), R-menge-1.000 (4×)

## Hinweise

- a2/pruef: 3 Lauf/Läufe mit Fehler des Messwerkzeugs (zählen als nicht bestanden).
- Blinde Prüfung mit verschiedenen Modellen (Kontingent): gemini-3.6-flash 1×, gemini-3.8-flash 6×.

## Was diese Messung nicht zeigt

- Gemini-Befunde sind gemeldet, nicht nachgestellt. Belastbar sind die Spalten der verdeckten Abnahme.
- Blindheit nur teilweise: Ablauf-Unterlagen (`docs/`, `.dev-team/`, Entwurf) sind entfernt, Menge und Art der Tests verraten den Arm aber oft.
- Kleine Aufträge in einer Messumgebung ohne Netz, mit schreibgeschütztem `.git`: Zweige, Pull Requests und Übergaben des Dev-Teams laufen hier nicht.
- Kosten sind Listenpreise; Wartezeit durch Nutzungslimits ist nicht eingerechnet.
- Grenze je Lauf: 200 Züge und 60 Minuten (Höchstwerte des Messwerkzeugs, für alle Arme gleich). Ein Lauf, der sie reißt, zählt als nicht bestanden, wenn sein Ergebnis die Pflichtfälle nicht schafft – das trifft vor allem das Dev-Team, das im Pilot bis 89 Minuten brauchte.

## Nachmessung nach Verbesserung (Dev-Team 3.61, PR #107, gleiche eingefrorene Abnahme)

| Auftrag | Stand | bestanden | schwer (Abnahme) | Kosten $ je Lauf | Dauer min |
|---|---|---|---|---|---|
| a4 Website | 3.58.2 | 0/3 | 3 (W-datenschutz: Beschwerderecht fehlt) | 5,91 | 21,1 |
| a4 Website | 3.61.0 | 2/3 | 0 | 4,54 | 14,2 |
| a3 Druckverlust | 3.58.2 | 3/3 | 2 (S8-deutsche-zahlen) | 1,29 | 4,1 |
| a3 Druckverlust | 3.61.0 | 2/3 | 4 (S8 3×: „1.000“ als 1 gelesen; C4-laminar 1×) | 1,30 | 4,0 |

Website-Lücke behoben (Datenschutz-Checkliste, Prüfskript `recht.mjs`, Kurzweg ohne Netz). Deutsche Tausenderpunkte bei Fachberechnungen weiter offen – die neue Regel steht in Dateien, die bei diesem Auftrag nicht gelesen werden; ohne Plugin tritt der Fehler genauso auf (3/3).
