# Arme des großen Vergleichs

Alle Arme bekommen denselben Auftragstext (`../auftraege/<auftrag>/auftrag.md`), denselben Ausgangsstand und am Ende denselben Absatz `gemeinsam.md`. Gleiches Modell, gleiche Grenzen (Züge, Zeit, Werkzeuge).

| Arm | Plugin | Prompt |
|---|---|---|
| `ohne` | keins (leeres Mess-Plugin) | Auftrag + `gemeinsam.md` |
| `pruef` | keins (leeres Mess-Plugin) | Auftrag + `pruef-prompt.md` + `gemeinsam.md` |
| `devteam` | Dev-Team (Kopie von `plugins/dev-team`, unverändert) | `/dev-team:auftrag ` + Auftrag + `gemeinsam.md` |

`pruef-prompt.md` nennt mit Absicht nur allgemeine Prüfpunkte, keine Fehlerklassen der verdeckten Abnahme (anders als Arm „leicht“ im Pilot). Damit misst der Vergleich, ob das Plugin mehr bringt als ein guter allgemeiner Prompt.
