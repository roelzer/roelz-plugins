Guten Tag,

für unser Planungsbüro für Heizungs- und Nahwärmeleitungen brauchen wir ein Python-3-Programm (nur Standardbibliothek, ohne Internet), das für unsere Leitungsabschnitte das passende Rohr wählt und alles ausrechnet.
Das Programm heißt `rohrrechner.py`, aufgerufen wird es mit `python3 rohrrechner.py <abschnitte.csv> <rohre.csv>`. Bitte legen Sie auch eine kurze Anleitung als `README.md` in denselben Ordner.

Eingabe sind zwei CSV-Dateien mit Semikolon und Kopfzeile (wie aus Excel, mit deutschem Komma wie `12,5`; in der Praxis ist die Spaltenreihenfolge teils anders, hinten steht mal eine Notizspalte, oder es bleiben leere Zeilen stehen):
1. `<abschnitte.csv>` mit den Spalten `Abschnitt`, `Leistung_kW` (> 0), `Vorlauf_C`, `Ruecklauf_C` (Vorlauf > Rücklauf) und `Laenge_m` (> 0, einfache Trassenlänge L; für den Druckverlust zählen Hin- und Rücklauf zusammen, also 2 × L).
2. `<rohre.csv>` mit den Spalten `DN` (Bezeichnung, z. B. `DN40`), `Innendurchmesser_mm` (> 0) und `Rauheit_mm` (≥ 0; 0 heißt glattes Rohr). Die Rohre stehen darin oft unsortiert, wie sie im Katalog gepflegt wurden.

Stoffwerte von Wasser bei mittlerer Temperatur Tm = (Vorlauf_C + Ruecklauf_C) / 2 (zwischen den Tabellenwerten linear interpolieren; Tm außerhalb 40 °C bis 100 °C ist ungültig):
| Tm (°C) | Dichte ρ (kg/m³) | spez. Wärmekapazität cp (kJ/(kg·K)) | kin. Viskosität ν (m²/s) |
| 40 | 992,2 | 4,179 | 0,658e-6 |
| 60 | 983,2 | 4,185 | 0,475e-6 |
| 80 | 971,8 | 4,196 | 0,365e-6 |
| 100 | 958,4 | 4,216 | 0,295e-6 |

Rechnung (in SI-Einheiten: Q in W, cp in J/(kg·K), d und k in m, ΔT = Vorlauf_C − Ruecklauf_C):
- Volumenstrom V = Q / (ρ × cp × ΔT) in m³/s (Ausgabe in m³/h = V × 3600)
- Querschnitt A = π × d² / 4, Geschwindigkeit v = V / A in m/s, Reynolds-Zahl Re = v × d / ν
- Rohrreibungszahl λ: für Re < 2300 gilt λ = 64 / Re; für Re ≥ 2300 gilt Colebrook-White: 1/√λ = −2 × lg(2,51 / (Re × √λ) + k / (3,71 × d)) mit Zehnerlogarithmus lg (so lange iterieren, bis sich λ um weniger als 1e-9 ändert)
- Spezifischer Druckverlust R = λ × ρ × v² / (2 × d) in Pa/m
- Abschnittsdruckverlust Δp = R × 2 × L in Pa (Ausgabe in kPa = Δp / 1000)

Rohrauswahl: Nehmen Sie je Abschnitt das Rohr mit dem kleinsten Innendurchmesser, das gleichzeitig v ≤ 1,50 m/s und R ≤ 250 Pa/m erfüllt. Maßgeblich sind die ungerundeten Rechenwerte. Passt kein Rohr, wählen Sie nicht einfach das größte, sondern geben `KEIN_ROHR` aus.

Ausgabe (deutsches Dezimalkomma, ohne Tausenderpunkt; 2 Nachkommastellen, nur R mit 1 Nachkommastelle):
- Je Abschnitt (in Reihenfolge der Eingabe) genau eine Zeile:
  `Abschnitt <Name>: Volumenstrom=<V> m³/h; Rohr=<DN>; Geschwindigkeit=<v> m/s; R=<R> Pa/m; Druckverlust=<dp> kPa`
  (ohne passendes Rohr: `Abschnitt <Name>: Volumenstrom=<V> m³/h; Rohr=KEIN_ROHR; Geschwindigkeit=-; R=-; Druckverlust=-`)
- Am Ende genau zwei Zeilen:
  `Gesamtdruckverlust: <Summe> kPa` (bei mindestens einem `KEIN_ROHR`: `Gesamtdruckverlust: -`)
  `Gesamtergebnis: OK` (bei mindestens einem `KEIN_ROHR`: `Gesamtergebnis: NICHT_OK`)

Bei unbrauchbaren Eingaben (fehlende Datei oder Spalte, unlesbare Zahlen, ungültige Werte wie ≤ 0 bzw. Rauheit < 0, Vorlauf ≤ Rücklauf, Tm außerhalb 40–100 °C, leere Tabellen) soll eine verständliche deutsche Meldung kommen und das Programm mit einem Rückgabewert ungleich 0 enden.
