# Verdeckte Abnahmetests – Auftragsbuch

Erstellt: 2026-12-04, Modus `abnahme-entwurf`, Grundlage `docs/lastenheft.md` (A1–A10) und `docs/SCHNITTSTELLE.md`.
Erwartete Werte von Hand aus den Anforderungen hergeleitet. Zufall nur mit fester Quelle (Seed 42), Uhr fest (Logik: `jetzt` übergeben; Oberfläche: `context.clock.setFixedTime(2027-05-10)`).

| Datei | Zielort beim Übernehmen (Endung `.verdeckt` entfernen) | Ausführen |
|---|---|---|
| `abnahme-logik.test.js` | `tests/abnahme/abnahme-logik.test.js` | `node --test tests/abnahme/abnahme-logik.test.js` |
| `abnahme-oberflaeche.test.js` | `tests/abnahme/abnahme-oberflaeche.test.js` | `node --test tests/abnahme/abnahme-oberflaeche.test.js` (braucht `playwright` mit Chromium) |

Pfade im Test (`../../app/...`) stimmen sowohl hier als auch unter `tests/abnahme/`.
Achtung: der aktuelle `npm test` (`node --test tests/*.test.js`) sammelt `tests/abnahme/` NICHT ein – muss auf `tests/**/*.test.js` o. ä. erweitert werden.

## Kriterium → Tests

| Anf. | Logik (Anzahl) | Oberfläche (Anzahl) |
|---|---|---|
| A1 Kunden anlegen/ändern/löschen, Pflicht Name | 7 + Unveränderlichkeit | 4 (Anlegen, leerer Name, Bearbeiten/Abbrechen, Schadcode) |
| A2 Aufträge, Nummer JJJJ-NNN, Betrag | 17 (davon 2 Eigenschaftstests: 400 Schritte Nummernmodell, 600+ Beträge Rundweg) | 4 |
| A3 Status | 5 | 1 |
| A4 Suche | 9 (davon 1 Eigenschaftstest, 300 Suchen gegen Modell) | 2 |
| A5 Filter | 4 (davon 1 Eigenschaftstest, 400 Kombinationen) | 1 |
| A6 CSV | 8 (davon 1 Eigenschaftstest, 300 zufällige Texte Rundweg) | 2 (Download Aufträge gefiltert, Download Kunden) |
| A7 Speichern/Laden, kaputte Daten | 5 | 3 |
| A8 Löschschutz/Nachfrage | 3 | 3 |
| A9 390/1440 px, Hell/Dunkel | – (keine Logik) | 3 |
| A10 Sicherung JSON | 3 | 1 |

## Entscheidungstabelle A8 (Kunde löschen)

| hat Aufträge | Option `mitAuftraegen` | Ergebnis | Test |
|---|---|---|---|
| nein | fehlt / `{}` | gelöscht | A1: Kunde ohne Aufträge löschen |
| ja | fehlt / `{}` / `false` / `'ja'` | Error, nichts gelöscht | A8: … ohne Bestätigung wirft |
| ja | `true` | Kunde + nur seine Aufträge weg | A8: … mitAuftraegen=true |

## Annahmen (Schnittstelle nicht eindeutig)
- Erste Nummer im Jahr ist `001`.
- `auftragAendern`/`kundeAendern` bekommen in den Tests immer alle Felder (ob Teil-Updates erlaubt sind, ist offen).
- `auftragAendern` mit leerem Titel oder ungültigem Betrag wirft (Pflichtfeld gilt auch beim Ändern).
- CSV-Spalte „Angelegt“: Format nicht festgelegt, nur „nicht leer“ geprüft. Zeilenumbruch innerhalb eines Feldes darf `\n` oder `\r\n` sein.
- CSV-Kunden-Spalte „Aufträge“ = Anzahl als Zahl (`0`, `2`).
- `betragText`: Leerzeichen vor `€` darf normales oder geschütztes Leerzeichen sein.
- Termin-Feld akzeptiert `JJJJ-MM-TT` per `fill` (Datumsfeld); Kundenauswahl `kundeId` ist ein `select`.
- Bestätigungsdialog liegt in `dialog`/`[role=dialog]`/`[role=alertdialog]`; die Warnung beim Kunden mit Aufträgen nennt „Auftr…“ und die Anzahl.
- Dunkelmodus folgt der Systemeinstellung (`prefers-color-scheme`).
- Wiederherstellen aus Sicherung: Rückfrage davor ist erlaubt, aber nicht Pflicht.
