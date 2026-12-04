# Pilot P3

## Auftrag

Rechner für den Druckverlust in einer Rohrleitung nach Darcy-Weisbach (Colebrook-White bzw. eine anerkannte explizite Näherung wie Swamee-Jain), Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Temperatur des Wassers (Dichte und Viskosität aus Tabelle), Ausgabe Geschwindigkeit, Reynoldszahl, Reibungszahl, Druckverlust in Pa und mbar.

## Starten

- **Einfach:** `index.html` im Browser öffnen (Doppelklick genügt, kein Server nötig).
- **Mit lokalem Server:** `npm start` → <http://localhost:8080>
- **Tests:** `npm test` (Node ≥ 18, keine Abhängigkeiten)

## Rechenweg

- Δp = λ · (L/D) · ρ·v²/2, v = 4Q/(πD²), Re = v·D/ν
- λ laminar (Re < 2300): 64/Re · turbulent (Re ≥ 4000): Colebrook-White (Newton-Verfahren) – Swamee-Jain wird zum Vergleich angezeigt · Übergang 2300–4000: lineare Interpolation mit Warnhinweis
- Stoffwerte Wasser (1 bar, 0–100 °C) nach IAPWS, Tabelle in 5-K-Schritten, linear interpoliert
- Nicht enthalten: Einzelwiderstände (ζ-Werte), Höhenunterschiede, andere Medien

## Dateien

- `src/rechner.js` – Rechenkern (ohne Oberfläche, in Node testbar)
- `index.html` – Oberfläche
- `test/rechner.test.mjs` – Tests mit unabhängig gerechneten Referenzwerten und Literaturwerten (Moody, Prandtl-Kármán, Hagen-Poiseuille)
