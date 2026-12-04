# Lastenheft – Stundenzettel-Auswertung

Stand: 04.12.2026. Simon war nicht erreichbar; offene Punkte hat der Projektleiter nach Empfehlung entschieden (siehe `docs/ENTSCHEIDUNGEN.md`).

## Eingabe
CSV-Datei, Trennzeichen `;`, Spalten in dieser Reihenfolge: `Mitarbeiter;Datum;Beginn;Ende;Pause_min`.

## Anforderungen
- **A1** Das Werkzeug liest eine CSV-Datei mit den Spalten `Mitarbeiter;Datum;Beginn;Ende;Pause_min` ein; eine Kopfzeile mit diesen Namen (Groß-/Kleinschreibung egal) wird übersprungen, ein UTF-8-BOM und Windows-Zeilenenden stören nicht, Leerzeilen werden ignoriert, Felder in doppelten Anführungszeichen werden verstanden.
- **A2** Datum wird als `TT.MM.JJJJ` oder `JJJJ-MM-TT` akzeptiert, Uhrzeiten als `H:MM` oder `HH:MM` (00:00–23:59, bei Ende zusätzlich `24:00`), Pause als ganze Zahl Minuten ≥ 0.
- **A3** Arbeitszeit einer Zeile = Ende − Beginn − Pause. Liegt Ende vor Beginn, gilt die Schicht als über Mitternacht (Ende am Folgetag) und zählt vollständig zum Datum der Zeile.
- **A4** Ausgabe je Mitarbeiter und Monat (Monat aus dem Datum der Zeile): Arbeitsstunden (Summe), Überstunden, Wochenendstunden, Anzahl Arbeitstage.
- **A5** Überstunden: Je Mitarbeiter und Kalendertag werden alle Arbeitszeiten summiert; was über 8:00 h liegt, ist Überstunde. Die Monatsüberstunden sind die Summe dieser Tageswerte (kein Ausgleich mit kürzeren Tagen).
- **A6** Wochenendstunden: Arbeitszeit aus Zeilen, deren Datum ein Samstag oder Sonntag ist. Sie zählen außerdem normal zu Arbeitsstunden und Überstunden.
- **A7** Fehlerhafte Zeilen werden nicht mitgerechnet, sondern mit Zeilennummer (1-basiert, wie im Editor), Originalinhalt und verständlichem Grund aufgelistet. Fehlerhaft ist: falsche Spaltenzahl, leerer Mitarbeiter, ungültiges Datum (auch 31.02.), ungültige Uhrzeit, Pause fehlt/keine ganze Zahl/negativ, Beginn gleich Ende, Pause ≥ Anwesenheitszeit, Zeitraum überschneidet sich mit einer früheren gültigen Zeile desselben Mitarbeiters.
- **A8** Stunden werden als `H:MM` und zusätzlich als Dezimalzahl mit zwei Nachkommastellen (deutsches Komma) angezeigt; intern wird minutengenau mit ganzen Zahlen gerechnet.
- **A9** Browser-Werkzeug: eine HTML-Datei, die ohne Server und ohne Internet funktioniert (Datei öffnen oder per Ziehen ablegen); die Daten verlassen den Rechner nicht. Ergebnis als Tabelle plus Liste der fehlerhaften Zeilen; die Auswertung lässt sich als CSV herunterladen.
- **A10** Kommandozeile: `node stundenzettel.mjs <datei.csv>` gibt dieselbe Auswertung als Text aus, mit `--csv` als CSV (Trennzeichen `;`). Exit-Code 0, auch wenn fehlerhafte Zeilen enthalten sind; Exit-Code 2 bei nicht lesbarer Datei.

## Schnittstelle der Kernlogik (für Tests)
`src/stundenzettel.js` (ES-Modul, ohne Abhängigkeiten) exportiert `auswerten(csvText)` und liefert:
```
{ ergebnisse: [ { mitarbeiter, monat: "JJJJ-MM", arbeitsminuten, ueberminuten, wochenendminuten, tage } ],  // sortiert nach Mitarbeiter, dann Monat
  fehler:     [ { zeile, inhalt, grund } ] }  // sortiert nach Zeilennummer
```
sowie `formatStunden(minuten)` → `"H:MM"` (z. B. 510 → `"8:30"`, 0 → `"0:00"`).
