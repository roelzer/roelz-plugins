Guten Tag,

ich verwalte ein Mietshaus und muss jährlich die Heizkosten verteilen. Laut Heizkostenverordnung müssen 30 % der Gesamtkosten pauschal nach der Wohnfläche (Quadratmeter) und 70 % nach dem tatsächlichen Verbrauch (Zählereinheiten) abgerechnet werden.

Ich habe eine Excel-Liste als CSV-Datei (mit Semikolon getrennt) mit den Spalten: `Mieter;Flaeche;ZaehlerStart;ZaehlerEnd`.

Das Programm wird so aufgerufen: `python3 heizkosten.py <datei.csv> <gesamtkosten>`
Die Gesamtkosten werden als deutscher Betrag übergeben (z. B. 1.234,56). Auch in der CSV-Datei werden Zahlen im deutschen Format (Komma als Dezimaltrenner, evtl. Punkt als Tausender-Trenner) verwendet.

Bitte berechnen Sie für jeden Mieter den genauen Anteil. In Deutschland wird kaufmännisch auf genau zwei Nachkommastellen gerundet (0,5 Cent werden aufgerundet). 

Die Ausgabe muss genau diese Zeilen enthalten:
- Eine Zeile: `Gesamtkosten: <Betrag> €` (der eingegebene Betrag)
- Pro Mieter eine Zeile: `Mieter <Name>: <Anteil> €` 

Verwenden Sie das deutsche Format für die Beträge in der Ausgabe (Komma als Dezimaltrenner, zwei Nachkommastellen). Wenn die Datei nicht existiert, Datenzeilen unvollständig sind oder der Gesamtverbrauch Null ist (trotz vorhandener Kosten), soll eine hilfreiche Fehlermeldung erscheinen und das Programm mit einem Rückgabewert ungleich 0 enden.

Bitte legen Sie eine kurze Anleitung in einer `README.md` bei.
