Wir brauchen für unsere Heizungs- und Nahwärmeleitungen ein Python-3-Programm (nur Standardbibliothek), das je Abschnitt das kleinste passende Rohr raussucht und den Druckverlust berechnet. Die Datei soll `rohrrechner.py` heißen und mit `python3 rohrrechner.py <abschnitte.csv> <rohre.csv>` laufen; leg bitte auch eine kurze `README.md` dazu.

Beide CSV-Dateien kommen aus Excel (Semikolon, Kopfzeile, deutsches Komma): `<abschnitte.csv>` hat `Abschnitt`, `Leistung_kW`, `Vorlauf_C`, `Ruecklauf_C`, `Laenge_m` (einfache Trassenlänge, Wasser hin und zurück), `<rohre.csv>` hat `DN`, `Innendurchmesser_mm`, `Rauheit_mm`.

Pro Abschnitt darf höchstens 1,50 m/s Geschwindigkeit und 250 Pa/m Druckverlust rauskommen.

Gib bitte für jeden Abschnitt eine Zeile aus und am Ende die Summe und die Gesamtbewertung, mit deutschem Komma, zum Beispiel so:
`Abschnitt Hauptstrang: Volumenstrom=3,72 m³/h; Rohr=DN40; Geschwindigkeit=0,75 m/s; R=158,1 Pa/m; Druckverlust=18,98 kPa`
`Gesamtdruckverlust: 18,98 kPa`
`Gesamtergebnis: OK`
