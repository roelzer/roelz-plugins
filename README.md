# Pilot P3

## Auftrag

Rechner für den Druckverlust in einer Rohrleitung nach Darcy-Weisbach (Colebrook-White bzw. eine anerkannte explizite Näherung wie Swamee-Jain), Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Temperatur des Wassers (Dichte und Viskosität aus Tabelle), Ausgabe Geschwindigkeit, Reynoldszahl, Reibungszahl, Druckverlust in Pa und mbar.

## Ergebnis

Druckverlust-Rechner für gerade Wasserleitungen (Darcy-Weisbach), in zwei Formen mit identischer Rechenlogik:

- **Browser:** `druckverlust.html` per Doppelklick öffnen – rechnet live bei jeder Eingabe, ohne Server und ohne Internet.
- **Kommandozeile (Python ≥ 3.9, keine Abhängigkeiten):**

  ```
  python -m druckverlust -q 10 -d 50 -l 100 -k 0.05 -t 20
  python -m druckverlust -q 10 -d 50 -l 100 -k 0.05 -t 20 -m swamee-jain
  ```

  `-q` Durchfluss m³/h, `-d` Innendurchmesser mm, `-l` Länge m, `-k` Rauheit mm, `-t` Wassertemperatur °C (0–100), `-m` `colebrook` (Standard) oder `swamee-jain`.

Ausgabe: Geschwindigkeit, Reynoldszahl (mit Strömungsbereich), Reibungszahl λ, Druckverlust in Pa und mbar, dazu die verwendeten Stoffwerte.

### Rechenweg

- `v = Q / (π d²/4)`, `Re = ρ v d / η`, `Δp = λ · L/d · ρ v²/2`, 1 mbar = 100 Pa
- Re < 2300: `λ = 64/Re` (laminar)
- Re > 4000: Colebrook-White iterativ (Startwert Swamee-Jain, Toleranz 1e-12) oder Swamee-Jain explizit
- 2300 ≤ Re ≤ 4000: lineare Interpolation zwischen beiden Grenzen, mit Warnhinweis
- Wasser bei 1,013 bar: Dichte und dynamische Viskosität aus Tabelle (0–100 °C in 5-K-Schritten), linear interpoliert
- Nur gerade Rohrstrecke, keine Einzelwiderstände (Bögen, Armaturen, Höhenunterschied)

### Beispiel

10 m³/h, d = 50 mm, L = 100 m, k = 0,05 mm, 20 °C → v = 1,415 m/s, Re = 70.468, λ = 0,02300, Δp = 45.941,6 Pa = 459,42 mbar.

### Tests

```
python -m unittest discover -s tests
```

Geprüft werden u. a. Tabellen-Interpolation, Erfüllung der Colebrook-Gleichung, Moody-Referenzwerte, exakte Übereinstimmung mit Hagen-Poiseuille im laminaren Bereich, Stetigkeit im Übergangsgebiet und Eingabeprüfung.
