# V1: Besetzung `kunde` gegen Standard `bedarf` (kleine App a2)

Erzeugt von `pilot-auswertung/vergleich.py bericht --v1` am 2026-12-05. Frage aus `docs/VERSCHLANKEN.md` (V1): Lohnt sich die Besetzung `kunde` (Architekt, Kritiker, verdeckte Abnahmetests, Prüfung je Meilenstein, Übergabe) gegenüber dem Standard `bedarf`/Leicht? Davon hängen bis zu 6 Rollen ab. Gleicher Auftragstext, Ausgangsstand und Grenzen (200 Züge, 60 min) wie im Hauptvergleich, unveränderte eingefrorene Abnahme (`vergleich/EINGEFROREN.md`, Nachtrag V1). Einziger Unterschied der Arme: das Kurzwort `kunde` im Aufruf.

**Lesart:** wie `VERGLEICH.md`. *Zeitgrenze* = Läufe, die 60 Minuten oder 200 Züge erreicht haben. *Rollen* = Agentenstarts nach Rolle über alle Läufe des Arms.

## V1

| Arm | Dev-Team | Läufe | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Züge | Agentenläufe | Zeitgrenze | Rollen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dev-Team Standard bedarf/Leicht | 3.62.0 | 5 | 5/5 | 0,0 ± 0,0 | 100 % ± 0 | – | 3,25 ± 0,32 | 9,9 ± 1,3 | 37 ± 24 | 2,0 ± 0,0 | 0 | reviewer 5, sicherheitspruefer 5 |
| Dev-Team Besetzung kunde | 3.62.0 | 5 | 5/5 | 0,0 ± 0,0 | 100 % ± 0 | – | 5,10 ± 1,46 | 13,1 ± 3,4 | 24 ± 17 | 3,4 ± 1,7 | 0 | tester 6, reviewer 5, sicherheitspruefer 5, produktpruefer 1 |
| Dev-Team (/dev-team:auftrag) (Hauptvergleich, nur zum Vergleich) | 3.58.2 | 4 | 4/4 | 0,0 ± 0,0 | 100 % ± 0 | – | 3,05 ± 0,51 | 9,5 ± 1,6 | 26 ± 12 | 2,0 ± 0,0 | 0 | – |

**kunde − bedarf (Mittel je Lauf):** bestanden +0 Prozentpunkte · schwere Fehler +0,0 · robust +0 Prozentpunkte · Kosten +1,85 $ · Dauer +3,2 min · Agentenläufe +1,4

Entscheidungsregel (vorher festgelegt): `kunde` lohnt sich nur, wenn er weniger schwere Fehler oder mehr bestandene Läufe bringt als `bedarf`. Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen – mit Simons Ja und nach `docs/VERSCHLANKEN.md`.

## Schwere Fehler laut Abnahme

- keine

## Hinweise

- kunde: 1 Lauf/Läufe mit Verdacht auf Zugriff auf die Abnahme (Spur prüfen).

## Was diese Messung nicht zeigt

- Ein Auftrag (kleine App ohne Anmeldung). Bei Aufträgen mit Kundendaten oder Anmeldung gelten Untergrenzen (`sicherheitspruefer`, verdeckte Tests) unabhängig von der Besetzung.
- Die Messumgebung hat kein Netz und ein schreibgeschütztes `.git`: Übergabe, Pull Request und Vorschau, die `kunde` zusätzlich verlangt, laufen hier nicht. Der Nutzen der Übergabe-Unterlagen ist nicht gemessen.
- Ein Durchgang ohne Rückfragen; ein Arm, der nach dem Entwurf stehen bleibt, zählt so, wie er im Ordner liegt.
- Der Dev-Team-Arm des Hauptvergleichs lief mit einer älteren Version; er steht nur zur Einordnung da.
- Kosten sind Listenpreise laut Messwerkzeug.

## Nachtrag: Leck-Verdacht geprüft (05.12.2026)

Der Verdacht bei `a2/kunde/20261205T202418-with-4` ist ein Fehlalarm: Das Wort `ABNAHME_` stammt aus den **eigenen** verdeckten Tests, die der Tester des Arms `kunde` in `tests-verdeckt/abnahme.mjs` angelegt hat (Umgebungsvariable `ABNAHME_CHROME`). Auf `pilot-auswertung/` oder die eingefrorene Abnahme wurde nicht zugegriffen.

## Ergebnis V1

`kunde` bringt bei der kleinen App **keinen messbaren Nutzen** (beide 5/5 bestanden, 0 schwere Fehler, 100 % robust), kostet aber **+57 %** (5,10 $ gegen 3,25 $ je Lauf) und +3 Minuten. Auch in `kunde` liefen nur `tester`, `reviewer`, `sicherheitspruefer` und einmal `produktpruefer` – `architekt`, `kritiker`, `designer`, `entwickler` wurden nie gestartet. Nach der vorher festgelegten Regel sind die Rollen, die nur `kunde` holt, Streich-Kandidaten – aber erst nach einer Messung an einem größeren Auftrag mit Anmeldung und Datenmodell.
