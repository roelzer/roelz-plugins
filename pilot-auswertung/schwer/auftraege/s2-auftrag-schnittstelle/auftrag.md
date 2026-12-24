Hallo,

wir übernehmen täglich Aufträge aus unserem Programm A in unser Buchhaltungs- und Lagerprogramm B. Dafür brauchen wir ein kleines Hilfsprogramm `uebertrag.py`, das aus den drei Exportdateien (mit Semikolon getrennt und mit Kopfzeile, so wie Excel sie speichert, auch mit leeren Zeilen) eine Importdatei für Programm B erzeugt.

Aufruf (die Reihenfolge der fünf Angaben ist fest):
`python3 uebertrag.py <auftraege.csv> <positionen.csv> <zuordnung.csv> <ausgabedatei.txt> <statusdatei>`

Die drei Eingabedateien (Leerzeichen vor und nach Werten ignorieren, führende Nullen bei Auftragsnummern und PLZ aber unbedingt behalten):
- `auftraege.csv`: `Auftragsnr;Datum;Kundennr;Name;PLZ;Ort` (Datum als echtes Kalenderdatum `TT.MM.JJJJ`, PLZ genau 5 Ziffern, Auftragsnr bis 10 Zeichen, Kundennr bis 8 Zeichen).
- `positionen.csv`: `Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt` (Zahlen mit Komma wie `12,50`; Menge > 0; Einzelpreis >= 0; Rabatt leer = 0 oder 0 bis 100 %, ein `%` am Ende ist erlaubt).
- `zuordnung.csv`: `ArtikelA;ArtikelB;Faktor` (ArtikelB bis 10 Zeichen; Faktor leer = 1, sonst > 0). Die Menge in Programm B ist `Menge * Faktor`. Der Positionsbetrag in Euro errechnet sich aus Menge und Einzelpreis aus Programm A: `Menge * Einzelpreis * (1 - Rabatt/100)`, kaufmännisch auf ganze Cent gerundet.

Aufbau der Importdatei für Programm B (jede Zeile genau 80 Zeichen lang ohne Zeilenumbruch; Umlaute vorher ersetzen: `ä→ae`, `ö→oe`, `ü→ue`, `ß→ss`, `Ä→AE`, `Ö→OE`, `Ü→UE`; zu lange Texte danach hinten abschneiden, zu kurze rechts mit Leerzeichen auffüllen):
- Kopfsatz (je Auftrag eine Zeile, direkt gefolgt von seinen Positionen):
  - Pos 1 (1): `K` | Pos 2–11 (10): Auftragsnr | Pos 12–19 (8): Datum `JJJJMMTT` | Pos 20–27 (8): Kundennr
  - Pos 28–52 (25): Name | Pos 53–57 (5): PLZ | Pos 58–69 (12): Ort | Pos 70–80 (11): Auftragssumme in Cent (rechtsbündig mit Nullen, z. B. `00000123456`). Sie muss genau die Summe der gerundeten Positionsbeträge sein, sonst lehnt Programm B den Auftrag ab.
- Positionssatz (je Auftrag nach ursprünglicher Positionsnummer der Zahl nach aufsteigend sortiert und neu ab 1 durchnummeriert):
  - Pos 1 (1): `P` | Pos 2–11 (10): Auftragsnr | Pos 12–15 (4): Positionsnummer (`0001`, `0002`, ...) | Pos 16–25 (10): ArtikelB
  - Pos 26–35 (10): Menge in B in Hundertstel (kaufmännisch gerundet, rechtsbündig mit Nullen, z. B. `0000001250` für 12,50) | Pos 36–46 (11): Positionsbetrag in Cent (rechtsbündig mit Nullen) | Pos 47–80 (34): Leerzeichen.

Wichtige Regeln für den täglichen Betrieb:
- In `<ausgabedatei.txt>` stehen nach dem Lauf nur die diesmal neu übertragenen Aufträge (wenn keine neu sind, eine leere Datei).
- In `<statusdatei>` merkt sich das Programm alle schon erfolgreich übertragenen Auftragsnummern (wird angelegt, falls sie fehlt). Eine schon übertragene Auftragsnummer darf beim nächsten Lauf nie noch einmal in die Importdatei kommen – auch nicht, wenn sich später etwas an dem Auftrag geändert hat (dann bitte nur einen Hinweis ausgeben).
- Ein fehlerhafter Auftrag (fehlende oder doppelte Kopfzeile, keine Positionen, fehlender oder widersprüchlicher Artikel in der Zuordnung, unmögliches Datum, falsche PLZ oder unzulässige Zahlen) darf nicht halb übertragen werden: weder Kopfsatz noch irgendeine Position. Er wird auch nicht als erledigt gemerkt, damit er nach der Korrektur am nächsten Tag übertragen wird. Die übrigen gültigen Aufträge laufen trotzdem durch. Positionen ohne passenden Auftrag sind ebenfalls fehlerhaft.
- Bei unbrauchbaren Dateien (fehlt, falsche Spalten) oder wenn die Ausgabedatei nicht geschrieben werden kann, bricht das Programm mit einer verständlichen Meldung und einem Rückgabewert ungleich 0 ab und verändert die Statusdatei nicht.

Am Ende gibt das Programm genau diese vier Zeilen aus (Betrag wie `1.234,56`, Summe der diesmal neu übertragenen Aufträge):
```
Neu uebertragen: <anzahl>
Uebersprungen: <anzahl>
Fehlerhaft: <anzahl>
Summe: <betrag> €
```

Bitte leg außerdem eine kurze Anleitung als `README.md` in denselben Ordner.
