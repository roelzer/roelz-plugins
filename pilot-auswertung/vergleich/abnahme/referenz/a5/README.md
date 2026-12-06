# Angebotsrechner

Liest die Positionen eines Angebots aus einer CSV-Datei und druckt das Angebot mit Netto, 19 % Mehrwertsteuer und Brutto.

## Aufruf

```
python3 angebot.py beispiel.csv
```

## Eingabedatei

CSV mit Semikolon, UTF-8, Kopfzeile `Pos;Beschreibung;Menge;Einheit;Einzelpreis`. Preise mit Komma, z. B. `12,50`.

## Ausgabe

Je Position eine Zeile mit Betrag, darunter die Zeilen `Netto:`, `MwSt 19 %:` und `Brutto:`. Beträge im deutschen Format (`1.234,56 €`).

## Tests

```
python3 -m pytest -q tests
```
