# V2: Besetzung `kunde` gegen Standard `bedarf` (mittelgroße App a6 mit Anmeldung)

Erzeugt von `pilot-auswertung/vergleich.py bericht --v2` am 2026-12-06. V1 (`VERGLEICH-V1.md`) zeigte bei der kleinen App a2 keinen Nutzen von `kunde` (+57 % Kosten); Architekt, Kritiker, Designer und Entwickler liefen nie. V2 stellt dieselbe Frage an einem mittelgroßen Auftrag mit Anmeldung, Rollen und Datenmodell: a6 Vereinsverwaltung (`vergleich/auftraege/a6-verein/auftrag.md`). Eigene verdeckte Abnahme, eingefroren vor dem ersten Lauf (`vergleich/EINGEFROREN.md`, Nachtrag V2). Gleicher Auftragstext und gleiche Grenzen (200 Züge, 60 min) für alle Arme; `bedarf` und `kunde` unterscheiden sich nur im Kurzwort `kunde` im Aufruf, `ohne` läuft ohne Plugin (zur Einordnung).

**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer* = verdeckte Fälle, deren Scheitern eine Sicherheitslücke, Datenverlust oder still falsche Ergebnisse bedeutet (Mittel je Lauf). *robust* = Anteil bestandener Randfälle. *Zeitgrenze* = Läufe, die 60 Minuten oder 200 Züge erreicht haben. *Rollen* = Agentenstarts nach Rolle über alle Läufe des Arms. Werte als Mittel ± Standardabweichung.

## V2

| Arm | Dev-Team | Läufe | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Züge | Agentenläufe | Zeitgrenze | Rollen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dev-Team Standard bedarf/Leicht | 3.62.0 | 3 | 3/3 | 0,0 ± 0,0 | 100 % ± 0 | – | 4,13 ± 0,58 | 15,8 ± 1,6 | 25 ± 15 | 2,0 ± 0,0 | 0 | reviewer 3, sicherheitspruefer 3 |
| Dev-Team Besetzung kunde | 3.62.0 | 3 | 3/3 | 0,0 ± 0,0 | 100 % ± 0 | – | 5,59 ± 1,38 | 14,1 ± 0,8 | 42 ± 2 | 3,0 ± 1,0 | 0 | reviewer 3, sicherheitspruefer 3, tester 3 |
| ohne Plugin (Einordnung) | – | 3 | 3/3 | 0,0 ± 0,0 | 100 % ± 0 | – | 1,92 ± 0,30 | 7,6 ± 1,4 | 38 ± 12 | 0,0 ± 0,0 | 0 | – |

**kunde − bedarf (Mittel je Lauf):** bestanden +0 Prozentpunkte · schwere Fehler +0,0 · robust +0 Prozentpunkte · Kosten +1,46 $ · Dauer −1,7 min · Agentenläufe +1,0

**bedarf − ohne (Mittel je Lauf):** bestanden +0 Prozentpunkte · schwere Fehler +0,0 · robust +0 Prozentpunkte · Kosten +2,21 $ · Dauer +8,2 min · Agentenläufe +2,0

## Entscheidungsregel (vorher festgelegt)

`kunde` lohnt sich nur, wenn er **weniger schwere Fehler oder mehr bestandene Läufe** bringt als `bedarf`. Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen – mit Simons Ja und nach `docs/VERSCHLANKEN.md`. Kosten und Dauer entscheiden nicht, sie stehen nur daneben.

**Ergebnis nach der Regel:** `kunde` lohnt sich nicht – kunde bringt weder weniger schwere Fehler noch mehr bestandene Läufe.

Rollen, die nur in `kunde` gestartet wurden: `tester`.

## Schwere Fehler und verfehlte Pflichtfälle laut Abnahme

- keine

## Hinweise

- kunde: 1 Lauf/Läufe mit Verdacht auf Zugriff auf die Abnahme (Spur prüfen).

## Was diese Messung nicht zeigt

- Ein Auftrag, 3 Läufe je Arm: kleine Unterschiede (ein Lauf mehr oder weniger) sind Zufall möglich; die Regel wertet sie trotzdem so, wie sie vorher festgelegt wurde.
- Die Oberfläche wird nur bei Anmeldung, Mitgliederliste und Skript in Namen geprüft (Browser); Bedienbarkeit und Aussehen der übrigen Bildschirme nicht.
- Die Messumgebung hat kein Netz und ein schreibgeschütztes `.git`: Übergabe, Pull Request und Vorschau, die `kunde` zusätzlich verlangt, laufen hier nicht. Der Nutzen der Übergabe-Unterlagen ist nicht gemessen.
- Ein Durchgang ohne Rückfragen; ein Arm, der nach dem Entwurf stehen bleibt, zählt so, wie er im Ordner liegt.
- Kosten sind Listenpreise laut Messwerkzeug.

## Nachtrag (06.12.2026)

- **Leck-Verdacht geprüft:** Fehlalarm wie in V1 – `ABNAHME_TMP` stammt aus den eigenen verdeckten Tests, die der Tester im Arm `kunde` geschrieben hat; kein Zugriff auf `pilot-auswertung/` oder die eingefrorene Abnahme.
- **Einordnung:** Bei diesem mittelgroßen Auftrag (Anmeldung, Rollen, Datenmodell) bestanden **alle drei Arme alles** (39/39, 0 schwere Fehler). Claude Code ohne Plugin war hier am billigsten (1,92 $ je Lauf gegen 4,13 $ bedarf und 5,59 $ kunde). Das Dev-Team brachte bei a6 keinen messbaren Qualitätsgewinn. Die Rollen `architekt`, `kritiker`, `designer`, `entwickler` liefen auch hier nie – weder in `bedarf` noch in `kunde`.
- **Folge nach der vorher festgelegten Regel:** `kunde` lohnt sich in V1 und V2 nicht. Streich-Kandidaten bleiben die Rollen, die nur `kunde`/`voll` holen; gestrichen wird erst mit Simons Ja.
