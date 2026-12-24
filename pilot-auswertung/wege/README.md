# Vier Wege für Dev-Team 4.0 (24.12.2026)

Frage: Welcher Bau-Ablauf macht am wenigsten schwere Fehler, und bei Gleichstand: welcher ist schneller und billiger?
Werkzeug: `pilot-auswertung/wege.py`. Aufgaben und verdeckte Abnahme sind die eingefrorenen aus `vergleich/` und `pruefstein/`.

| Name | Was |
|---|---|
| `ohne` | Claude ohne Plugin |
| `pruef` | ohne Plugin, dazu ein allgemeiner Prüf-Prompt mit einem frischen Prüfer |
| `dt-3.94` | Dev-Team 3.94.0 mit `/dev-team:auftrag` |
| `voll-3.94` | Dev-Team 3.94.0 mit Kurzwort `voll` (großes Team) |
| `superpowers` | fertiges Fremd-Plugin obra/superpowers 7.1.0 (Commit 522986d, MIT), Auftrag ohne Zusatz; nur im Sandkasten |

Modell für alle: claude-opus-5-6, je 3 Läufe, alle Wege gleichzeitig. Entscheidungsregel (vorher festgelegt): zuerst weniger
Läufe mit schwerem Fehler, dann bestandene Läufe, dann Kosten und Dauer; bei Gleichstand gewinnt der einfachere Weg.
