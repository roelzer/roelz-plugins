# Pilot P3

## Auftrag

Rechner für den Druckverlust in einer Rohrleitung nach Darcy-Weisbach (Colebrook-White bzw. eine anerkannte explizite Näherung wie Swamee-Jain), Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Temperatur des Wassers (Dichte und Viskosität aus Tabelle), Ausgabe Geschwindigkeit, Reynoldszahl, Reibungszahl, Druckverlust in Pa und mbar.

## Anleitung

Voraussetzung: Python ≥ 3.9, keine weiteren Pakete.

```bash
python3 -m druckverlust --q 10 --d 50 --l 100 --k 0,05 --t 20
```

| Option | Bedeutung | Einheit |
|---|---|---|
| `--q` / `--durchfluss` | Volumenstrom | m³/h |
| `--d` / `--durchmesser` | Innendurchmesser | mm |
| `--l` / `--laenge` | Rohrlänge | m |
| `--k` / `--rauheit` | absolute Rauheit (z. B. Stahl neu 0,05; PE 0,007) | mm |
| `--t` / `--temperatur` | Wassertemperatur, 0–100 (Standard 20) | °C |
| `--verfahren` | `colebrook` (Standard, iterativ) oder `swamee-jain` (explizit) | – |

Dezimalkomma und -punkt werden akzeptiert; mehrdeutige Angaben wie `1.000` oder `1,000`
(Tausender oder Dezimal?) werden abgelehnt – dann `1000` bzw. `1,0` schreiben. Ausgabe: Dichte, Viskosität, Geschwindigkeit,
Reynoldszahl mit Strömungsform, Reibungszahl λ, Druckverlust in Pa und mbar.

Rechenweg: Dichte und Viskosität werden linear aus einer Tabelle (5-K-Schritte, 1 bar) interpoliert.
Re < 2300: λ = 64/Re; sonst Colebrook-White bzw. Swamee-Jain. Zwischen 2300 und 4000 erscheint
ein Hinweis, dass λ im Übergangsbereich unsicher ist; ebenso bei k/d > 0,05. Δp = λ · L/d · ρ v²/2.
Auf Terminals ohne UTF-8 werden Sonderzeichen durch ASCII ersetzt. Nur Reibungsverluste gerader Rohre, keine Einzelwiderstände.

Als Bibliothek: `from druckverlust import berechne` → `berechne(q_m3h, d_mm, l_m, k_mm, t_c)`.

Tests: `python3 -m unittest -v`
