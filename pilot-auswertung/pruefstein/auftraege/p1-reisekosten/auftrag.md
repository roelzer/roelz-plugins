Hallo, ich bin selbstständiger Handwerker und brauche ein Programm, um meine Fahrtkosten für die Steuererklärung zusammenzufassen. Ich führe meine Liste in Excel und speichere sie als CSV-Datei ab.

Das Programm soll `fahrtenbuch.py` heißen und so aufgerufen werden: `python3 fahrtenbuch.py meine_fahrten.csv`.

Die Datei hat immer eine Kopfzeile und nutzt das Semikolon (;) als Trenner. Die Spalten sind: `Datum;Start;Ziel;Kilometer`. Die Kilometer werden im deutschen Format (mit Komma für Dezimalstellen und oft mit Punkt für Tausender) angegeben.

Das Programm soll alle Kilometer addieren und die Erstattung berechnen (0,30 € pro Kilometer). Am Ende soll es genau diese zwei Zeilen ausgeben:
- `Gesamtstrecke: <km> km` (mit zwei Nachkommastellen und Komma, z. B. 1.250,50 km)
- `Erstattung: <betrag> €` (mit zwei Nachkommastellen und Komma, kaufmännisch auf volle Cent gerundet, z. B. 375,15 €)

Falls die Datei nicht da ist oder die Daten darin nicht verarbeitet werden können, soll eine freundliche Fehlermeldung auf Deutsch erscheinen und das Programm mit einem Rückgabewert ungleich 0 beendet werden. Bitte erstelle auch eine `README.md` mit einer kurzen Anleitung, wie ich das Programm benutze.
