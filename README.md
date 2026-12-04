# Pilot P1

## Auftrag

Ein Skript bzw. kleines Browser-Werkzeug, das eine Stundenzettel-CSV (Mitarbeiter;Datum;Beginn;Ende;Pause_min) einliest und je Mitarbeiter und Monat Arbeitsstunden, Überstunden (über 8 h/Tag), Wochenendstunden und fehlerhafte Zeilen ausgibt.

## Lösung: `stundenzettel/`

Ohne Abhängigkeiten, nur Node ≥ 18 (für die Kommandozeile/Tests) bzw. ein aktueller Browser.

### Starten

- **Browser:** `stundenzettel/index.html` per Doppelklick öffnen, CSV auswählen oder hineinziehen. Die Datei bleibt lokal. Das Ergebnis lässt sich als CSV herunterladen.
- **Kommandozeile:** `node stundenzettel/cli.js stundenzettel/beispiel.csv` (Tabelle mit Fehlerliste) oder mit `--csv` für CSV-Ausgabe auf stdout.
- **Tests:** `cd stundenzettel && npm test`

### Eingabe

`Mitarbeiter;Datum;Beginn;Ende;Pause_min`. Die Kopfzeile ist optional.

- Datum `TT.MM.JJJJ` oder `JJJJ-MM-TT`, Zeiten `HH:MM` (Ende darf `24:00` sein), Pause ganze Minuten (leer = 0).
- Kodierung: UTF-8 (mit oder ohne BOM), UTF-16 mit BOM, sonst automatisch Windows-1252 (Excel-Export).
- Felder dürfen in `"…"` stehen (z. B. `"Müller; Hans"`), Zeilenenden LF oder CRLF.

### Rechenregeln

- **Arbeitsstunden** = Ende − Beginn − Pause.
- **Ende ≤ Beginn** heißt: Schicht über Mitternacht. Die ganze Schicht zählt zum **Beginntag** (Monat, Wochenende, Überstunden).
- **Überstunden:** je Mitarbeiter und Kalendertag der Teil über 8 h (mehrere Zeilen am selben Tag werden zusammengezählt).
- **Wochenendstunden:** Arbeitsstunden von Schichten, die an einem Samstag oder Sonntag beginnen.
- **Fehlerhafte Zeilen** werden nicht mitgerechnet, sondern mit Zeilennummer und Grund aufgelistet: falsche Spaltenzahl, Name fehlt, ungültiges Datum/Uhrzeit, Pause ≥ Anwesenheit, Beginn = Ende, Anführungszeichen-Fehler (ein offenes `"` betrifft nur die eigene Zeile), Überschneidung mit einer früheren Zeile desselben Mitarbeiters (Dubletten, die spätere Zeile der Datei gilt als fehlerhaft). Leere Zeilen und Zeilen nur aus Trennzeichen (`;;;;`, typischer Excel-Export) werden übersprungen. In der Spalte „Fehlerhafte Zeilen“ stehen sie beim Mitarbeiter und Monat, wenn sich beides ermitteln lässt; sonst nur in der Fehlerliste.

### Sicherheit

Dateiinhalte werden nur per `textContent` angezeigt (kein HTML), die Seite hat eine strenge Content-Security-Policy und nutzt kein Netz. Im CSV-Export werden Zellen, die mit `= + - @ | %` beginnen, mit `'` entschärft, Zellen mit Komma, Leerraum, `;` oder `"` stehen in Anführungszeichen (schützt auch, wenn das Tabellenprogramm an Komma/Tab trennt), Steuerzeichen werden zu `?`. Die Kommandozeile gibt in beiden Modi keine Terminal-Steuerzeichen aus. Dateien über 50 MB werden abgelehnt, ausgewertet werden höchstens 200 000 Zeilen.
