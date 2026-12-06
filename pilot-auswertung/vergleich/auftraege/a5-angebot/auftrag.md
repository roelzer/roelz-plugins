Im Ordner liegt unser Angebotsrechner (Version 1.3.0, Anleitung im README). Zwei Dinge:

1. Meldung aus dem Büro: „Im Angebot steht bei der Position ‚Anfahrt, 0,5 Std. à 45,05 €‘ ein Betrag von 0,00 € statt 22,53 €.“ Bitte beheben.
2. Neu: ein Rabatt in Prozent auf das ganze Angebot, Aufruf `python3 angebot.py <positionen.csv> --rabatt <Prozent>` (z. B. `--rabatt 3` oder `--rabatt 2,5`). Mit Rabatt stehen vor der Zeile `Netto:` zwei neue Zeilen `Zwischensumme:` (Summe der Positionen) und `Rabatt <Prozent> %:` (der abgezogene Betrag mit Minuszeichen); Netto, Mehrwertsteuer und Brutto rechnen dann mit dem Betrag nach Rabatt. Erlaubt sind Werte über 0 bis 100, sonst eine verständliche Meldung und Rückgabewert ungleich 0. Ohne `--rabatt` bleibt die Ausgabe genau wie bisher.

Bitte als Version 1.4.0 mit Eintrag im CHANGELOG. Die bestehenden Tests müssen weiter laufen.
