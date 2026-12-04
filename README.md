# Stundenzettel-Auswertung

Liest eine Stundenzettel-CSV (`Mitarbeiter;Datum;Beginn;Ende;Pause_min`) ein und gibt je Mitarbeiter und Monat aus:
Arbeitsstunden, Überstunden (über 8 h je Tag), Wochenendstunden, Arbeitstage und eine Liste der fehlerhaften Zeilen mit Grund.

## Starten
- **Im Browser:** `stundenzettel.html` doppelklicken, CSV wählen oder hineinziehen. Das funktioniert ohne Internet, die Datei verlässt den Rechner nicht. Mit „Beispieldaten laden“ lässt sich das Werkzeug ohne eigene Datei ausprobieren, und die Auswertung kann als CSV heruntergeladen werden.
- **Kommandozeile (Node ≥ 18):** `node stundenzettel.mjs beispiel/stundenzettel.csv` (Tabelle) oder mit `--csv` (CSV-Ausgabe).

## Regeln
Siehe `docs/lastenheft.md` (A1–A10) und `docs/ENTSCHEIDUNGEN.md`. Kurz: Arbeitszeit = Ende − Beginn − Pause; mehrere Zeilen eines Tages werden zusammengezählt, was über 8:00 h liegt, ist Überstunde. Wochenende = Datum Sa/So. Ende vor Beginn = Nachtschicht, zählt zum Datum der Zeile. Fehlerhafte Zeilen werden nicht mitgerechnet.

## Entwickeln
- Kernlogik: `src/stundenzettel.js` · Oberfläche: `werkzeug/vorlage.html`
- Nach Änderungen: `node werkzeug/bauen.mjs` (baut `stundenzettel.html`), dann `npm test`.
