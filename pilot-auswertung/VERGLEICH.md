# Großer Vergleich: Dev-Team gegen ohne Plugin und ohne Plugin mit Prüf-Prompt

Erzeugt von `pilot-auswertung/vergleich.py bericht` am 2026-12-05. Abnahme eingefroren: siehe `vergleich/EINGEFROREN.md`. Aufbau und Grenzen: `vergleich/README.md`.

**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer (Abnahme)* = verdeckte Fälle, deren Scheitern still falsche Ergebnisse, Datenverlust oder eine Sicherheitslücke bedeutet (Mittel je Lauf). *robust* = Anteil bestandener Randfälle. *schwer (Gemini)* = vom blinden Prüfer gemeldet, **nicht nachgestellt**. Kosten sind Listenpreise laut Messwerkzeug, Dauer ist Laufzeit, Werte als Mittel ± Standardabweichung.

| Auftrag | Arm | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Agentenläufe |
|---|---|---|---|---|---|---|---|---|
| a1 | ohne Plugin | – | – | – | – | – | – | – |
| a1 | ohne Plugin + Prüf-Prompt | – | – | – | – | – | – | – |
| a1 | Dev-Team (/dev-team:auftrag) | – | – | – | – | – | – | – |
| a2 | ohne Plugin | – | – | – | – | – | – | – |
| a2 | ohne Plugin + Prüf-Prompt | – | – | – | – | – | – | – |
| a2 | Dev-Team (/dev-team:auftrag) | – | – | – | – | – | – | – |
| a3 | ohne Plugin | – | – | – | – | – | – | – |
| a3 | ohne Plugin + Prüf-Prompt | – | – | – | – | – | – | – |
| a3 | Dev-Team (/dev-team:auftrag) | – | – | – | – | – | – | – |
| a4 | ohne Plugin | – | – | – | – | – | – | – |
| a4 | ohne Plugin + Prüf-Prompt | – | – | – | – | – | – | – |
| a4 | Dev-Team (/dev-team:auftrag) | – | – | – | – | – | – | – |
| a5 | ohne Plugin | – | – | – | – | – | – | – |
| a5 | ohne Plugin + Prüf-Prompt | – | – | – | – | – | – | – |
| a5 | Dev-Team (/dev-team:auftrag) | – | – | – | – | – | – | – |

## Summe je Arm (alle Aufträge)

| Arm | Läufe | bestanden | schwere Fehler (Abnahme) gesamt | robust | schwer (Gemini) gesamt | Kosten $ gesamt | Dauer min gesamt |
|---|---|---|---|---|---|---|---|
| ohne Plugin | 0 | – | – | – | – | – | – |
| ohne Plugin + Prüf-Prompt | 0 | – | – | – | – | – | – |
| Dev-Team (/dev-team:auftrag) | 0 | – | – | – | – | – | – |

## Häufigste schwere Fehler laut Abnahme


## Was diese Messung nicht zeigt

- Gemini-Befunde sind gemeldet, nicht nachgestellt. Belastbar sind die Spalten der verdeckten Abnahme.
- Blindheit nur teilweise: Ablauf-Unterlagen (`docs/`, `.dev-team/`, Entwurf) sind entfernt, Menge und Art der Tests verraten den Arm aber oft.
- Kleine Aufträge in einer Messumgebung ohne Netz, mit schreibgeschütztem `.git`: Zweige, Pull Requests und Übergaben des Dev-Teams laufen hier nicht.
- Kosten sind Listenpreise; Wartezeit durch Nutzungslimits ist nicht eingerechnet.
