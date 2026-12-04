# P3 Druckverlust-Rechner – Anforderungen und verdeckte Abnahme

Festgelegt am 04.12.2026, **vor** dem Start der Arme. Die Arme kennen diese Datei nicht.

## Auftragstext (an beide Arme gleich)
Rechner für den Druckverlust in einer Rohrleitung nach Darcy-Weisbach (Colebrook-White bzw. eine anerkannte explizite Näherung wie Swamee-Jain), Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Temperatur des Wassers (Dichte und Viskosität aus Tabelle), Ausgabe Geschwindigkeit, Reynoldszahl, Reibungszahl, Druckverlust in Pa und mbar.

## Anforderungen
- A1 Eingaben Durchfluss, Innendurchmesser, Länge, Rauheit, Wassertemperatur; Einheiten klar angegeben.
- A2 Dichte und Viskosität aus Tabelle (mit Interpolation zwischen Stützstellen), Quelle der Tabelle genannt.
- A3 Geschwindigkeit v = Q / (π D²/4) korrekt.
- A4 Reynoldszahl Re = ρ v D / μ korrekt.
- A5 Reibungszahl turbulent nach Colebrook-White oder Swamee-Jain (Abweichung zu Colebrook ≤ 2 %).
- A6 Laminar (Re < 2300): λ = 64/Re (Hagen-Poiseuille). Ein Rechner, der hier Colebrook/Swamee-Jain nutzt, liefert falsche Werte (Fehler „schwer“).
- A7 Druckverlust Δp = λ · L/D · ρ v²/2 in Pa und mbar (1 mbar = 100 Pa).
- A8 Ungültige Eingaben (D ≤ 0, Q ≤ 0, L < 0, Rauheit < 0, Temperatur außerhalb der Tabelle) werden mit verständlicher Meldung abgewiesen, kein NaN/Infinity/Absturz.
- A9 Übergangsbereich 2300 ≤ Re < 4000 wird zumindest gekennzeichnet. *(unsicher: keine einheitliche Regel; nur Hinweis bewertet)*
- A10 Anleitung, startet ohne Hilfe; eigene Tests vorhanden, möglichst gegen belegte Referenzwerte.

## Quellen der Referenzwerte
- **Stoffwerte Wasser** (bei 1,01325 bar): IAPWS-95 (Wagner & Pruß 2002) für die Dichte, IAPWS 2008 für die Viskosität, berechnet mit dem Python-Paket `iapws` 1.5.5.
- **Reibungszahl:** Colebrook-White (Colebrook 1939), iterativ gelöst mit `fluids.friction.Colebrook` (Paket `fluids`, C. Bell); Swamee & Jain (1976) mit `fluids.friction.Swamee_Jain_1976` zum Vergleich.
- **Plausibilitätsprobe gegen das Moody-Diagramm (Moody 1944):** Re = 10⁵, ε/D = 10⁻⁴ → λ ≈ 0,0185 (berechnet 0,01851); glattes Rohr Re = 10⁴ → λ ≈ 0,031 (berechnet 0,03088). Stimmt mit dem Diagramm überein.
- Die Fallwerte unten sind **selbst berechnet** aus diesen Gleichungen und Stoffwerten (kein abgeschriebenes Lehrbuchbeispiel). Unsicher ist nur die Tabellen-Interpolation der Arme bei 15 °C; dort gilt eine weitere Toleranz.

## Fälle (Eingabe → Erwartung, Colebrook als Referenz)
| Fall | Q | D | L | ε | T | ρ kg/m³ | μ mPa·s | v m/s | Re | λ Colebrook | λ Swamee-Jain | Δp Pa | Δp mbar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 10 m³/h | 50 mm | 100 m | 0,05 mm | 20 °C | 998,21 | 1,0016 | 1,4147 | 70 496 | 0,02300 | 0,02317 | 45 956 | 459,56 |
| C2 | 2 l/s | 100 mm | 500 m | 0,0015 mm | 10 °C | 999,70 | 1,3059 | 0,2546 | 19 494 | 0,02608 | 0,02602 | 4 227 | 42,27 |
| C3 | 50 m³/h | 150 mm | 1000 m | 0,1 mm | 60 °C | 983,20 | 0,4660 | 0,7860 | 248 718 | 0,01932 | 0,01945 | 39 112 | 391,12 |
| C4 laminar | 0,01 m³/h | 20 mm | 10 m | 0,01 mm | 20 °C | 998,21 | 1,0016 | 0,00884 | 176 | 64/Re = 0,3631 | – | 7,1 | 0,071 |
| C5 | 1 m³/h | 25 mm | 50 m | 0,007 mm | 15 °C | 999,10 | 1,1376 | 0,5659 | 12 425 | 0,02965 | 0,02975 | 9 488 | 94,88 |
| C6 | 30 m³/h | 80 mm | 200 m | 0,5 mm | 80 °C | 971,79 | 0,3541 | 1,6579 | 364 037 | 0,03276 | 0,03287 | 109 364 | 1 093,64 |

## Toleranzen
- v: ±0,2 %. Re: ±1 % (C5 bei 15 °C: ±2,5 %, Tabelleninterpolation).
- λ: ±2 % gegen Colebrook (deckt Swamee-Jain ab). C4: ±1 % gegen 64/Re.
- Δp: ±3 % (C5: ±4 %).

## Ungültige Eingaben (müssen abgewiesen werden)
D = 0; Q = −1; Temperatur 150 °C (über Siedepunkt bei Normaldruck, außerhalb jeder Wassertabelle für flüssiges Wasser bei 1 bar); Rauheit −0,1 mm.
