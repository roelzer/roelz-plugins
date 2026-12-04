# Pilot P1

## Auftrag

Ein Skript bzw. kleines Browser-Werkzeug, das eine Stundenzettel-CSV (Mitarbeiter;Datum;Beginn;Ende;Pause_min) einliest und je Mitarbeiter und Monat Arbeitsstunden, Überstunden (über 8 h/Tag), Wochenendstunden und fehlerhafte Zeilen ausgibt.

## Lösung: `stundenzettel/`

| Datei | Zweck |
|---|---|
| `stundenzettel.html` | Browser-Werkzeug: Datei öffnen/hineinziehen/einfügen, Tabelle + Fehlerliste, CSV-Export. Läuft offline, keine Daten verlassen den Rechner. |
| `auswertung.js` | Kommandozeile (Node ≥ 18) |
| `stundenzettel-core.js` | gemeinsame Rechenlogik |
| `beispiel.csv` | Testdaten inkl. typischer Fehler |

**Start im Browser:** `stundenzettel/stundenzettel.html` per Doppelklick öffnen (die Datei `stundenzettel-core.js` muss daneben liegen).

**Start auf der Kommandozeile:**

```
node stundenzettel/auswertung.js stundenzettel/beispiel.csv --csv ergebnis.csv --fehler fehler.csv
```

**Tests:** `node --test stundenzettel/test/*.test.js`

### Rechenregeln

- Arbeitsstunden = Ende − Beginn − Pause (leere Pause = 0).
- Überstunden: je Mitarbeiter und Kalendertag alles über 8 h; mehrere Zeilen desselben Tages werden addiert. Nachtschichten zählen zum Tag ihres Beginns.
- Wochenendstunden: Anteil, der auf Sa/So fällt (bei Nachtschicht Fr→Sa anteilig, Pause anteilig).
- Ende vor Beginn = Nachtschicht über Mitternacht; über 16 h gilt als Fehler (vermutlich vertauscht).
- Datum `JJJJ-MM-TT` oder `TT.MM.JJJJ`, Zeit `HH:MM`, `24:00` als Ende erlaubt; Kopfzeile optional; UTF-8 oder Windows-1252 (Excel).
- Fehlerhafte Zeilen (falsche Spaltenzahl, fehlender Mitarbeiter, ungültiges Datum/Uhrzeit/Pause, Pause ≥ Anwesenheit, Überschneidung mit anderer Zeile desselben Mitarbeiters) gehen nicht in die Summen ein, werden aber je Mitarbeiter/Monat gezählt und mit Zeilennummer und Grund aufgelistet. Zeilen ohne gültigen Mitarbeiter oder Datum erscheinen separat.
