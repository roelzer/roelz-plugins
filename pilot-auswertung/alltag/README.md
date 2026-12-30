# Alltagsfragen: Skills, deren Ergebnis eine Antwort ist

30.12.2026. Bis dahin waren `wow`, `loesungsweg`, `rat`, `recherche` und die Skills `profi`, `scout` nie gegen „ohne Plugin“ gemessen. Werkzeug: `../alltag.py`. Aufgaben sind vor ihrem ersten Lauf eingefroren (`EINGEFROREN.sha256`); die mit 2 und 3 entstanden nach der ersten Messung, als Gegenprobe.

Je Zelle ein Lauf, zwei Urteile (Opus / Sonnet, Reihenfolge getauscht), Gesamtnote. „Ohne“ ist die Note der Vergleichsantwort im selben Urteil.

| Aufgabe | vorher (4.4.2) / ohne | nachher (4.5.0) / ohne |
|---|---|---|
| wow | 7 · 6 / 8,5 · 8 | 8,5 · 9 / 8 · 7; Endtext 8,5 · 8 / 8 · 7 |
| wow2 | 8 · 8 / 7 · 7 | 9 · 9 / 8 · 7 |
| wow3 | – | 8 · 7 / 7 · 8 |
| loesungsweg | 7 · 7 / 8 · 8 | 9 · 9 / 8 · 7 |
| loesungsweg2 | 8 · 7 / 7 · 8 | 7 · 7 / 8 · 8; nach Nachbesserung 8 · 7 / 8,5 · 8 |
| loesungsweg3 | – | 8 · 8,5 / 7 · 8; Endtext 8 · 7 / 7 · 8 |
| rat | 7 · 7 / 8 · 8 | 8 · 8 / 7 · 7 |
| rat2 | 7 · 7 / 8 · 9 | 8,5 · 8 / 7,5 · 7 |
| scout (unverändert) | 8 · 8 / 6 · 6; zweiter Lauf 8 · 8 / 6 · 6 | 8 · 5 / 6 · 8; zweiter Lauf 8 · 8 / 6 · 6 |
| profi (unverändert) | 8 · 8 / 7 · 6 | – |
| recherche | 7 · 6 / 8 · 8 | zwei neue Fassungen 7 · 7 / 8 · 7 und 7 · 7 / 8 · 8, **nicht übernommen** |
| recherche2 | – | neue Fassung 7,5 · 8 / 8 · 7, nicht übernommen |

**Ursachen vorher:** (1) Die Berichtsform (Ampel, fünf Punkte, Menü mit Bauzeiten) galt auch für Ideen und Ratschläge und strich das Konkrete. (2) Der Stop-Hook `naechste_schritte.py` sprang bei Wörtern wie „gebaut“ auch ohne Bau an und ersetzte die ganze Antwort durch eine Kurzfassung (belegt im Lauf wow). (3) Der Rat nannte keine Produkte, Fristen und Rechnung.

**Grenzen:** je ein Lauf, Noten schwanken um etwa einen Punkt. Urteile sind nicht ganz blind (eine Antwort nennt ihr Protokoll). `loesungsweg` liegt nur knapp vorn. Kosten je Antwort weiter etwa doppelt, beim Rat etwa siebenmal so hoch wie ohne. `recherche` bleibt hinter „ohne“ zurück bei doppelter Zeit (9 bis 10 gegen 4 bis 5 Minuten); ihr Nutzen, geprüfte Zahlen, ist hier nicht gemessen.
