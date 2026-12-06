Ein Werkzeug, das eine Stundenzettel-CSV (Mitarbeiter;Datum;Beginn;Ende;Pause_min) einliest und je Mitarbeiter und Monat Arbeitsstunden, Überstunden (über 8 h/Tag), Wochenendstunden und fehlerhafte Zeilen ausgibt.

Unsere Lohnbuchhaltung ruft es so auf (bitte genau diese Aufrufe, die Programmiersprache ist egal):
- `./stundenzettel <datei.csv>` zeigt das Ergebnis lesbar auf dem Bildschirm, dazu die fehlerhaften Zeilen mit Zeilennummer und Grund.
- `./stundenzettel <datei.csv> --csv <ergebnis.csv>` schreibt zusätzlich eine Ergebnisdatei für Excel mit der Kopfzeile `Mitarbeiter;Monat;Arbeitsstunden;Ueberstunden;Wochenendstunden` (Monat als `JJJJ-MM`, Stunden mit zwei Nachkommastellen).

`stundenzettel` ist eine ausführbare Datei im Hauptordner. Auf dem Rechner gibt es Python 3 und Node.js 22, jeweils nur mit der Standardbibliothek, und kein Internet. Bitte mit kurzer Anleitung im README.
