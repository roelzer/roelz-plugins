Hallo,

für meinen kleinen Handwerksbetrieb führe ich seit Monaten die Arbeitsstunden und das Material je Baustelle in einer echten Excel-Mappe (.xlsx) mit mehreren Blättern. Ich brauche ein kleines Programm `baustellen.py`, das diese Mappe auswertet und mir eine saubere Monatsübersicht je Baustelle auf dem Bildschirm ausgibt. Neben der Python-Standardbibliothek dürfen Sie dafür `openpyxl` (Version 3.1) nutzen – das ist hier schon installiert.

Aufruf:
`python3 baustellen.py <arbeitsmappe.xlsx>`

**So sieht meine Excel-Mappe aus:**
- Eine Buchungstabelle hat die Spalten `Datum`, `Baustelle`, `Art` (`Stunden` oder `Material`, Groß-/Kleinschreibung egal), `Beschreibung`, `Menge`, `Einzelpreis` und `Gesamt` (alle Beträge netto in Euro). Manchmal steht im Spaltenkopf noch `(€)` oder ein Leerzeichen dahinter, und in manchen Blättern steht über der Tabelle erst eine Überschrift, es gibt eine zusätzliche Hilfsspalte (z. B. `Belegnr` oder `Mitarbeiter`), oder die Spalten liegen in anderer Reihenfolge.
- Es kann mehrere Buchungsblätter geben (auch mehrere Blätter für denselben Monat). Blätter ohne diese Buchungsspalten (z. B. Notizen oder Adresslisten) gehören nicht zur Auswertung.
- Ausgeblendete Blätter (z. B. alte Vorlagen oder Sicherungen) und ausgeblendete Zeilen (z. B. gestrichene Einträge) sollen nicht mitzählen. Auch Summen- und Zwischensummenzeilen (z. B. mit `Summe`, `Zwischensumme` oder `Gesamt` in `Baustelle` oder `Datum`) dürfen nicht als Buchung mitgezählt werden.
- Manchmal habe ich zusammengehörende Zeilen in `Baustelle` oder `Datum` zu einer verbundenen Zelle zusammengefasst – die Angabe gilt dann natürlich für alle Zeilen dieses Bereichs.
- Für den Monat gilt immer das **Buchungsdatum** (nicht der Blattname), denn manchmal trage ich einen vergessenen Zettel vom Vormonat noch auf dem nächsten Blatt nach. Daten stehen mal als richtiges Excel-Datum und mal als deutscher Text wie `28.01.2025` oder `12.2.2025` drin.
- Bei den Baustellennamen rutscht mir mal ein Leerzeichen zu viel oder falsche Groß-/Kleinschreibung rein (z. B. `  müller bad ` und `MÜLLER  BAD`) – die gehören zur selben Baustelle.
- Beträge stehen mal als Zahl und mal als deutscher Text wie `1.234,56 €` drin. Rückgaben und Gutschriften haben ein Minuszeichen und werden abgezogen.
- Bei `Stunden` zählt `Menge` zu den Stunden und der Zeilenbetrag zum Lohn; bei `Material` zählt der Zeilenbetrag zum Material.
- Ist `Gesamt` ausgefüllt, gilt genau dieser Wert (etwa bei Rabatt oder Aufschlag); nur wenn `Gesamt` wirklich leer ist, gilt `Menge × Einzelpreis`. Jede Zeile wird kaufmännisch auf ganze Cent gerundet.
- Manchmal steht in `Gesamt` eine Excel-Formel statt einer festen Zahl. Wenn zu einer Formel in der Datei kein fertiges Rechenergebnis abgespeichert ist, darf die Zelle auf keinen Fall still als 0 € gewertet, übergangen oder einfach durch `Menge × Einzelpreis` ersetzt werden – entweder rechnen Sie die Formel selbst richtig aus oder brechen mit einer verständlichen Fehlermeldung ab.

**Gewünschte Ausgabe (auf der Konsole):**
Für jede Kombination aus Monat und Baustelle genau eine Zeile (sortiert nach Monat, dann nach Baustelle):
`<JJJJ-MM> | <Baustelle> | Stunden: <H> | Lohn: <L> € | Material: <M> € | Gesamt: <G> €`
Beispiel:
`2025-01 | Müller Bad | Stunden: 8,00 | Lohn: 480,00 € | Material: 76,50 € | Gesamt: 556,50 €`
Und ganz am Ende genau eine Zeile:
`Gesamtsumme: <S> €`
Alle Zahlen bitte auf zwei Nachkommastellen im deutschen Format (Komma als Dezimalzeichen, Punkt als Tausenderzeichen, z. B. `1.234,56`).

**Bei unbrauchbaren Eingaben:**
Fehlt die Datei, ist es keine gültige Excel-Mappe oder enthält eine zu berücksichtigende Buchungszeile ungültige Daten (z. B. ein unmögliches Datum wie `30.02.2025` oder einen Excel-Fehlerwert wie `#REF!`), soll eine kurze, verständliche Fehlermeldung kommen und das Programm mit einem Rückgabewert ungleich 0 enden – nichts stillschweigend auslassen oder als 0 zählen.

Bitte legen Sie außerdem eine kurze Anleitung in einer Datei `README.md` in denselben Ordner (Aufruf, benötigte Bibliothek, kurzes Beispiel).
