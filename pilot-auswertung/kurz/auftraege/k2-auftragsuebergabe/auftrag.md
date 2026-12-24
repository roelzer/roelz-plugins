Hallo, wir übernehmen jeden Tag Aufträge aus Programm A in unser Buchhaltungs- und Lagerprogramm B. Bitte schreib mir dafür `uebertrag.py` in Python 3 ohne Zusatzpakete, Aufruf: `python3 uebertrag.py <auftraege.csv> <positionen.csv> <zuordnung.csv> <ausgabedatei.txt> <statusdatei>`. Die drei CSV-Dateien sind mit Semikolon getrennt und haben eine Kopfzeile; die Statusdatei merkt sich, welche Aufträge schon übertragen wurden.

Spalten in `auftraege.csv`: `Auftragsnr;Datum;Kundennr;Name;PLZ;Ort`. In `positionen.csv`: `Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt` (Rabatt in Prozent). In `zuordnung.csv`: `ArtikelA;ArtikelB;Faktor` – der Einzelpreis gilt je Menge aus A, in B steht die Menge mal Faktor.

In `<ausgabedatei.txt>` steht je neuem Auftrag eine Kopfzeile `K;Auftragsnr;Datum;Kundennr;Name;PLZ;Ort;Summe` und direkt darunter die Positionen `P;Auftragsnr;Pos;ArtikelB;Menge;Betrag`. Am Ende gibst du `Neu uebertragen: <anzahl>`, `Uebersprungen: <anzahl>`, `Fehlerhaft: <anzahl>` und `Summe: <betrag> €` (Summe der neuen Aufträge) aus und legst eine kurze `README.md` dazu.

```
K;1001;14.03.2025;K001;Bäcker Schmidt;50667;Köln;1090,00
P;1001;1;B-1000;10;1000,00
P;1001;2;B-2000;24;90,00
```
