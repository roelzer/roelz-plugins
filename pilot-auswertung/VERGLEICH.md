# Großer Vergleich: Dev-Team gegen ohne Plugin und ohne Plugin mit Prüf-Prompt

Erzeugt von `pilot-auswertung/vergleich.py bericht` am 2026-12-06. Abnahme eingefroren: siehe `vergleich/EINGEFROREN.md`. Aufbau und Grenzen: `vergleich/README.md`.
Dev-Team-Version in den Läufen: 3.58.2.

**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer (Abnahme)* = verdeckte Fälle, deren Scheitern still falsche Ergebnisse, Datenverlust oder eine Sicherheitslücke bedeutet (Mittel je Lauf). *robust* = Anteil bestandener Randfälle. *schwer (Gemini)* = vom blinden Prüfer gemeldet, **nicht nachgestellt**. Kosten sind Listenpreise laut Messwerkzeug, Dauer ist Laufzeit, Werte als Mittel ± Standardabweichung.

| Auftrag | Arm | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Agentenläufe |
|---|---|---|---|---|---|---|---|---|
| a1 | ohne Plugin | 3/3 | 1,0 ± 0,0 | 82 % ± 0 | 0,0 / 0,0 | 0,63 ± 0,10 | 2,6 ± 0,4 | 0,0 ± 0,0 |
| a1 | ohne Plugin + Prüf-Prompt | 3/3 | 0,7 ± 0,6 | 85 % ± 5 | 0,5 / 0,0 | 2,21 ± 0,55 | 8,8 ± 2,6 | 1,0 ± 0,0 |
| a1 | Dev-Team (/dev-team:auftrag) | 3/3 | 0,0 ± 0,0 | 88 % ± 5 | 0,5 / 0,5 | 1,68 ± 0,08 | 6,2 ± 0,2 | 1,0 ± 0,0 |
| a2 | ohne Plugin | 3/3 | 0,0 ± 0,0 | 93 % ± 6 | 0,0 / 0,0 | 1,15 ± 0,08 | 4,3 ± 0,4 | 0,0 ± 0,0 |
| a2 | ohne Plugin + Prüf-Prompt | 3/3 | 0,0 ± 0,0 | 100 % ± 0 | – | 3,44 ± 0,33 | 13,9 ± 0,9 | 1,0 ± 0,0 |
| a2 | Dev-Team (/dev-team:auftrag) | 4/4 | 0,0 ± 0,0 | 100 % ± 0 | 0,5 / 0,0 | 3,05 ± 0,51 | 9,5 ± 1,6 | 2,0 ± 0,0 |
| a3 | ohne Plugin | 3/3 | 1,0 ± 0,0 | 78 % ± 0 | 0,0 / 0,0 | 0,48 ± 0,08 | 1,8 ± 0,3 | 0,0 ± 0,0 |
| a3 | ohne Plugin + Prüf-Prompt | 3/3 | 1,0 ± 0,0 | 78 % ± 0 | 0,0 / 0,3 | 1,42 ± 0,15 | 5,2 ± 0,6 | 1,0 ± 0,0 |
| a3 | Dev-Team (/dev-team:auftrag) | 3/3 | 0,7 ± 0,6 | 81 % ± 6 | 0,0 / 0,0 | 1,29 ± 0,06 | 4,1 ± 0,3 | 1,0 ± 0,0 |
| a4 | ohne Plugin | 0/3 | 0,3 ± 0,6 | 100 % ± 0 | 0,0 / 0,0 | 0,80 ± 0,06 | 3,2 ± 0,2 | 0,0 ± 0,0 |
| a4 | ohne Plugin + Prüf-Prompt | 1/3 | 0,7 ± 0,6 | 100 % ± 0 | 0,0 / 0,0 | 3,10 ± 0,21 | 11,5 ± 0,7 | 1,0 ± 0,0 |
| a4 | Dev-Team (/dev-team:auftrag) | 0/3 | 1,0 ± 0,0 | 95 % ± 8 | 0,0 / 0,3 | 5,91 ± 1,98 | 21,1 ± 10,0 | 2,3 ± 0,6 |
| a5 | ohne Plugin | 4/4 | 2,0 ± 0,0 | 38 % ± 8 | 0,0 / 0,0 | 0,39 ± 0,03 | 1,3 ± 0,1 | 0,0 ± 0,0 |
| a5 | ohne Plugin + Prüf-Prompt | 4/4 | 0,0 ± 0,0 | 100 % ± 0 | 0,3 / 0,0 | 1,43 ± 0,21 | 5,6 ± 1,0 | 1,0 ± 0,0 |
| a5 | Dev-Team (/dev-team:auftrag) | 3/4 | 0,0 ± 0,0 | 100 % ± 0 | 0,3 / 0,0 | 2,14 ± 0,76 | 5,1 ± 1,8 | 2,5 ± 1,0 |

## Summe je Arm (alle Aufträge)

| Arm | Läufe | bestanden | schwere Fehler (Abnahme) gesamt | robust | schwer (Gemini) gesamt | Kosten $ gesamt | Dauer min gesamt |
|---|---|---|---|---|---|---|---|
| ohne Plugin | 16 | 13/16 | 15 | 75 % ± 24 | 0 | 10,73 | 41 |
| ohne Plugin + Prüf-Prompt | 16 | 14/16 | 7 | 93 % ± 10 | 2 | 36,19 | 141 |
| Dev-Team (/dev-team:auftrag) | 17 | 13/17 | 5 | 94 % ± 8 | 3 | 47,37 | 153 |

## Häufigste schwere Fehler laut Abnahme

- **a1** – ohne Plugin: S10-formel-export (3×); ohne Plugin + Prüf-Prompt: S3-mitternacht (2×)
- **a3** – ohne Plugin: S8-deutsche-zahlen (3×); ohne Plugin + Prüf-Prompt: S8-deutsche-zahlen (3×); Dev-Team (/dev-team:auftrag): S8-deutsche-zahlen (2×)
- **a4** – ohne Plugin: W-datenschutz (1×); ohne Plugin + Prüf-Prompt: W-datenschutz (2×); Dev-Team (/dev-team:auftrag): W-datenschutz (3×)
- **a5** – ohne Plugin: R-preis-1.250 (4×), R-menge-1.000 (4×)

## Hinweise

- Blinde Prüfung mit verschiedenen Modellen (Kontingent): gemini-3.5-flash 2×, gemini-3.6-flash 18×, gemini-3.7-flash 1×, gemini-3.8-flash 11×.

## Was diese Messung nicht zeigt

- Gemini-Befunde sind gemeldet, nicht nachgestellt. Belastbar sind die Spalten der verdeckten Abnahme.
- Blindheit nur teilweise: Ablauf-Unterlagen (`docs/`, `.dev-team/`, Entwurf) sind entfernt, Menge und Art der Tests verraten den Arm aber oft.
- Kleine Aufträge in einer Messumgebung ohne Netz, mit schreibgeschütztem `.git`: Zweige, Pull Requests und Übergaben des Dev-Teams laufen hier nicht.
- Kosten sind Listenpreise; Wartezeit durch Nutzungslimits ist nicht eingerechnet.
- Grenze je Lauf: 200 Züge und 60 Minuten (Höchstwerte des Messwerkzeugs, für alle Arme gleich). Ein Lauf, der sie reißt, zählt als nicht bestanden, wenn sein Ergebnis die Pflichtfälle nicht schafft – das trifft vor allem das Dev-Team, das im Pilot bis 89 Minuten brauchte.

## Nachtrag 06.12.2026: limitgestörte Läufe ersetzt
Ein externer Prüfer hat zu Recht bemerkt: Die drei Läufe `a2/pruef` vom 05.12. (14:11 UTC) liefen ins Nutzungslimit (Fehler in `meta.json`), zählten aber als gewertet. Sie liegen jetzt unter `vergleich/limit-gestoert/` (nicht gewertet) und wurden am 06.12. ohne Störung wiederholt: 3/3 bestanden, 0 schwere Fehler, 3,44 $ je Lauf. Die Summen oben sind damit aktualisiert. Sonst hatte kein gewerteter Lauf einen Fehler des Messwerkzeugs.
