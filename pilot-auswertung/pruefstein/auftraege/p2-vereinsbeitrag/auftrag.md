Hallo! Ich brauche ein Programm für unseren Sportverein, um die jährlichen Mitgliedsbeiträge für das Jahr 2024 zu berechnen. Die Daten kommen aus einer Excel-Datei, die wir als CSV-Datei (mit Semikolon getrennt) unter dem Namen 'mitglieder.csv' speichern.

Das Programm soll so aufgerufen werden: `python3 beitrag.py mitglieder.csv`.

Regeln für den Beitrag:
- Es gibt vier Typen: 'N' (Normal, 60 €), 'E' (Ermäßigt, 30 €), 'F' (Familie, 100 €) und 'H' (Ehrenmitglied, 0 €). Die Beitragstypen sind im Programm als Großbuchstaben hinterlegt.
- Jedes Mitglied erhält einen Treuerabatt: Für jedes Kalenderjahr der Vereinszugehörigkeit vor 2024 ziehen wir 1 € vom Beitrag ab. Beispiel: Wer 2021 eingetreten ist, war 2021, 2022 und 2023 dabei – das sind 3 Jahre, also 3 € Rabatt. Wer 2024 eintritt, bekommt 0 € Rabatt. Der Beitrag kann aber nie weniger als 0 € betragen.

Die CSV-Datei hat eine Kopfzeile und die Spalten: Name;Beitragstyp;Eintrittsdatum (im Format TT.MM.JJJJ). Das Programm muss auch mit Dateien klarkommen, die Umlaute enthalten oder von Excel mit einer Signatur (BOM) gespeichert wurden.

Das Programm soll am Ende genau zwei Zeilen ausgeben:
1. 'Mitglieder: <Anzahl>'
2. 'Gesamtsumme: <Summe> €' (Die Summe muss im deutschen Format mit Komma und zwei Nachkommastellen ausgegeben werden, z. B. 1.250,50 €).

Bei Fehlern (Datei fehlt, falsches Format, ungültiger Typ, falsches Datum) soll eine kurze Fehlermeldung erscheinen und das Programm mit einem Fehlercode ungleich 0 abbrechen. Bitte lege auch eine kurze README.md Datei bei.
