# Tester – Härten (Fertigstellung), 04.12.2026

🟡 **124 Tests, 123 grün, 1 absichtlich rot (echter Fehler, siehe unten).** Die verdeckten Abnahmetests sind aufgedeckt, 30 neue Härtungstests schließen die Lücken aus dem Abnahme-Bericht. Dabei kam ein neuer Fehler heraus: Mit einer manipulierten Sicherungsdatei friert die App beim Anlegen eines Auftrags ein.

Geprüfter Stand: Commit `3e3e111` (enthält die Korrekturen aus `07003ef` und `3d6189d`) plus die neuen Testdateien.

## 1. Aufdecken
- `.dev-team/verdeckt/abnahme-logik.test.js`, `abnahme-oberflaeche.test.js`, `LIESMICH.md` → **unverändert** nach `tests/abnahme/` kopiert. Die Dateien sind byte-gleich (`cmp`), und die Prüfsummen stimmen mit `docs/ABNAHME_PRUEFSUMMEN.txt` überein (c4cfb19a…, 81f916a4…).
- `npm test` sammelt sie ein: 94 Tests mit `tests/logik.test.js` zusammen, alle grün. Getestet vor den Härtungstests.

## 2. Neue Tests (nur Testdateien)
- `tests/haerten-logik.test.js`: 16 Tests (zwei Eigenschaftstests mit festem Zufall, Seed 42)
- `tests/haerten-oberflaeche.test.js`: 14 Ende-zu-Ende-Tests (Playwright, Konsolen-Wächter, feste Uhr, Sicherungen als Puffer im Speicher statt gemeinsamer Dateien)

| Lücke aus dem Abnahme-Bericht | Test(s) | Ergebnis |
|---|---|---|
| Ungültige Sicherung in der Oberfläche (`sicherung-fehler`) | 4 Fälle: kein JSON, falsche Version, Auftrag ohne Kunde, leere Datei. Dazu eine Gegenprobe mit gültiger Sicherung (kein Fehler) | grün |
| Formelschutz für Tab/CR am Feldanfang | 3 feste Tests (Aufträge, Kunden, normale Eingabe) + Eigenschaftstest mit 408 Feldern | grün |
| Nummer nach 999 | 1001 Aufträge (001…999, 1000, 1001, nichts doppelt), 999 löschen → nächste 1000. Unsinnige Zähler in der Sicherung. Vorhandene 999 ohne Zähler | 3 grün, **1 rot** (riesiger Zähler) |
| Doppelklick auf Speichern | Doppelklick → genau 1 Auftrag, Zähler 2; zweimal Absenden im selben Augenblick → genau 1 Kunde | grün |
| Browserspeicher voll / gesperrt | Voll beim Anlegen: Fehlermeldung, keine Erfolgsmeldung, Sicherung lässt sich trotzdem herunterladen. Voll beim Statuswechsel. Gesperrt: Start ohne Absturz, Warnung, Kunde anlegbar | grün |
| Zweiter Tab (storage-Ereignis) | Kunde aus Tab 2 erscheint in Tab 1 und geht nicht verloren; abwechselnd in zwei Tabs angelegt → keine Nummer doppelt | grün |
| Kunde mit sehr langem Namen bei 390 px | 300 Zeichen ohne Leerzeichen: Auftragsliste, Kundenfilter, Kundenliste, Formular, Löschknopf erreichbar | grün |
| Sicherung mit Fremdfeldern / `__proto__` | Nur Felder des Datenmodells werden übernommen; keine Prototype-Pollution (Logik und Seite); Kunden-Verweis auf `constructor`/`toString`/`__proto__` … wird abgelehnt; Kunde mit Kennung `__proto__` funktioniert; doppelte Kennungen werden nicht übernommen; 200 zufällige Zustände überstehen Sichern und Wiederherstellen unverändert | grün |

## 3. Befund (rot gelassen, nicht behoben)
**Riesiger Nummernzähler in der Sicherungsdatei → falsche Nummer oder die App friert ein**
- **Test:** `tests/haerten-logik.test.js`, Test „A2: Sicherung mit riesigem Zähler (1e21, 2^53) …“
- **Schritte:** Eine Sicherung mit `"naechsteNummer": {"2027": 1e21}` wiederherstellen und einen Auftrag anlegen. Oder mit `{"2027": 9007199254740992}` (2^53) wiederherstellen und zwei Aufträge anlegen.
- **Erwartet:** Die Datei wird abgelehnt, oder die Aufträge bekommen gültige, verschiedene Nummern im Format `JJJJ-NNN…`.
- **Tatsächlich:** Bei 1e21 bekommt der erste Auftrag die Nummer `2027-1e+21`. Bei beiden Werten läuft der **zweite** Auftrag in eine Endlosschleife; im Browser friert der Tab ein. Im Test bricht der eigene Prozess nach 8 Sekunden ab: „Zähler 1e+21: Anlegen hängt“ und „Zähler 9007199254740992: Anlegen hängt“. Von Hand nachgestellt mit `timeout 10 node -e …`, Exit 124.
- **Ursache (gelesen):** `zaehlerPruefen` in `app/logik.js` nimmt jede ganze Zahl ≥ 1 an, auch sehr große. Ab 2^53 ändert `lfd++` den Wert nicht mehr, deshalb findet die Schleife keine freie Nummer.
- **Schwere:** mittel. Es braucht eine manipulierte oder beschädigte Datei; dann ist aber jedes neue Anlegen blockiert, bis die Daten ersetzt sind. **Sicherheit:** 90.
- Der Test ist dreimal rot (stabil) und auch auf dem Basis-Commit `46c04b5` rot.
- Vorschlag an den Projektleiter: Den Zähler in `zaehlerPruefen` nach oben begrenzen, z. B. höchstens 1.000.000.

## 4. Fehlerproben (in einer Kopie im Scratchpad, `app/` unverändert)
`mutationstest.py` kann nur Python, deshalb habe ich `fehlerprobe.py` in einer git-Kopie des Projekts unter `/tmp/claude-0/s/500948861385/scratchpad/kopie` laufen lassen. „Alt“ heißt: nur die vorhandenen Tests und die Abnahmetests. „Neu“ heißt: die Härtungstests.

| Probe | Eingebauter Fehler | alt | neu |
|---|---|---|---|
| P1 | Formelschutz ohne Tab/CR | NICHT ERKANNT | ERKANNT |
| P2 | Nummer 1000 → „000“ (führt zur Endlosschleife) | NICHT ERKANNT | ERKANNT |
| P3 | Kunden-Prüfung mit normalem Objekt (`constructor` rutscht durch) | NICHT ERKANNT | ERKANNT |
| P4 | Zähler aus der Sicherung ungeprüft übernommen | NICHT ERKANNT | ERKANNT |
| P5 | doppelte Kennungen erlaubt | NICHT ERKANNT | ERKANNT |
| P6 | Fremdfelder der Kunden behalten | NICHT ERKANNT | ERKANNT |
| U1 | `sicherung-fehler` fehlt | NICHT ERKANNT | ERKANNT |
| U2 | Doppeltes Absenden möglich | NICHT ERKANNT | ERKANNT |
| U3 | storage-Ereignis abgeschaltet | NICHT ERKANNT | ERKANNT |
| U4 | Erfolgsmeldung trotz Speicherfehler (Kunde) | – | ERKANNT |
| U5 | Speicher-Warnung abgeschaltet | – | ERKANNT |
| U8 | Status-Erfolgsmeldung trotz Speicherfehler | – | ERKANNT |
| U9 | CSS: lange Kundenangaben ohne Kürzung (`.meta span`) | – | ERKANNT |
| U6 | CSS `.karte-haupt` min-width auto | NICHT ERKANNT | NICHT ERKANNT – gleichwertig: Das Raster `minmax(0, 1fr)` begrenzt die Spalte schon, gemessen 390 px wie im Original |
| U7 | CSS `.feld select` ohne Breitenregeln | – | NICHT ERKANNT – gleichwertig: Die Auswahl ist gemessen gleich breit (rechter Rand 353 px), also begrenzt eine andere Regel sie bereits |

Zusätzlich habe ich die Härtungstests gegen den Stand **vor** den Korrekturen (`46c04b5`) laufen lassen. In der Logik waren dort 5 Tests rot (Zähler, `__proto__` ×2, `constructor`-Verweis, doppelte Kennungen), in der Oberfläche 3 (Speicher voll ×2, Speicher gesperrt). Die Tests hätten diese Fehler also gefunden.

## 5. Pflichtfragen
1. **Jede Anforderung getestet?** Ja. A1–A10 durch die Abnahmetests (Tabelle in `tests/abnahme/LIESMICH.md`), dazu die Härtung für A1, A2, A6, A7, A9 und A10 (Tabelle oben).
2. **Fall-Matrix (nur Ergänzungen):**

| Anf. | Normal | leer | Grenze | ungültig | fremde Daten | gleichzeitig | Fehlschlag |
|---|---|---|---|---|---|---|---|
| A1 | Abnahme | Abnahme | 300 Zeichen | Abnahme | entfällt (ein Nutzer) | doppelt absenden | Speicher voll |
| A2 | Abnahme | – | 999 → 1000 | Zähler kaputt/riesig | entfällt | Doppelklick, zwei Tabs | Speicher voll (Status) |
| A6 | Abnahme | – | Tab/CR am Anfang | – | entfällt | entfällt | entfällt (Download ohne Fehlerpfad) |
| A7 | Abnahme | Abnahme | – | `__proto__` im Speicher | entfällt | zweiter Tab | voll / gesperrt |
| A9 | Abnahme | – | 300-Zeichen-Wort bei 390 px | – | entfällt | entfällt | entfällt |
| A10 | Abnahme | leere Datei | – | kein JSON, falsche Version, verwaister Auftrag, Fremdfelder, `__proto__`, doppelte Kennungen | entfällt | entfällt | Lesefehler der Datei nicht geprüft (lässt sich in Playwright nicht auslösen) |

3. **Zusammenspiel:** Ja. Wiederherstellen und danach Anlegen (Nummer 2027-002), zwei Tabs mit gemeinsamem Speicher, Speicher voll und dann eine Sicherung herunterladen, 200 zufällige Abläufe aus Anlegen, Status, Löschen, Sichern und Wiederherstellen.
4. **Fachregeln:** Für dieses Projekt sind keine bestätigt. Die Nummernvergabe ist der Rechenkern. Dafür gibt es eine Plausibilitätslücke: Der Zähler hat keine Obergrenze (Befund oben).
5. **Testlauf:** `npm test` → 124 Tests, 123 bestanden, 1 fehlgeschlagen (Befund oben), 0 übersprungen, 0 abgebrochen. Vor dem neuen Befundtest war der Lauf dreimal 123/123 grün, ohne Wackler. `npx eslint --max-warnings 0 .` → ohne Fehler.
6. **Test-Schranke:** siehe Abschnitt 7.
7. **Tests, die nie scheitern können?** Jeder neue Test hat mindestens eine Fehlerprobe, die ihn rot macht, oder ist gegen den Stand vor den Korrekturen rot (Tabelle 4). Vier Tests erlauben bewusst zwei Ausgänge, weil die Schnittstelle offen lässt, ob abgelehnt oder bereinigt wird: unsinniger Zähler, riesiger Zähler, doppelte Kennungen, Rückfrage beim Wiederherstellen. Der falsche Ausgang macht sie trotzdem rot (P4, P5 und der Befund belegen das).
8. **Nicht getestet:**
   - Lesefehler beim Öffnen der Sicherungsdatei (`FileReader.onerror`), lässt sich in Playwright nicht zuverlässig auslösen
   - Jahreswechsel um Mitternacht und Zeitzonen
   - Reihenfolge bei gleicher Anlegezeit (siehe unten)
   - Löschen im zweiten Tab per `localStorage.clear()`: Das Ereignis wird bewusst ignoriert, ein Test dafür fehlt

## Unsichere Beobachtungen (Sicherheit unter 80)
- (40) Bei gleicher Anlegezeit sortiert die Auftragsliste nach der Nummer als Text: „2027-999“ steht dann vor „2027-1000“. Im echten Betrieb haben zwei Aufträge praktisch nie dieselbe Millisekunde.
- (50) Ändert ein zweiter Tab die Daten in etwas Unlesbares, ignoriert Tab 1 das still und überschreibt es beim nächsten Speichern. Vorher wird aber eine Kopie der beschädigten Daten abgelegt.

## Testlücken nach Wichtigkeit
- 8: riesiger Zähler (Test ergänzt, rot)
- 5: Lesefehler der Datei, Jahreswechsel
- 3: Sortierung bei gleicher Zeit

## Für künftige Aufbau-Runden
Der `schnelltestbefehl` ist schon gesetzt (`node --test tests/logik.test.js`). Vorschlag zum Erweitern, läuft unter 5 Sekunden: `node --test tests/logik.test.js tests/haerten-logik.test.js tests/abnahme/abnahme-logik.test.js`.

## 7. Schranke und Commit
`bash …/scripts/pruefe-tests.sh --basis 3e3e111 --rolle tester` → **NICHT OK**. Gründe:
- Testbefehl Exit 1: Das ist der absichtlich rote Befundtest (Abschnitt 3).
- „Eingriff in das Testwerkzeug“ in beiden `tests/abnahme/*.test.js` wegen `const assert = require('node:assert/strict');`. Das ist ein **Fehlalarm** der Schranke: Das Muster `assert\s*=` in `pruefe_tests.py` (TESTWERKZEUG_JS) trifft jede Zuweisung an `assert`, also auch den normalen Import. Die Dateien dürfen nicht geändert werden, weil die Prüfsummen festgehalten sind. Bitte an den Projektleiter: Den Fehlalarm bewerten, z. B. für `require(...)` eine Ausnahme im Muster.
- Eine Meldung zu `process.exit` im Kindprozess-Code von `tests/haerten-logik.test.js` habe ich behoben (Code ohne `process.exit` umgeschrieben).

Alle übrigen Prüfungen der Schranke sind OK: Sicherheit, Prüfsummen der Abnahmetests, 123 bestandene Tests, ESLint.
