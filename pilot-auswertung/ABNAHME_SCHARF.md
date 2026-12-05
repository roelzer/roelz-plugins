# Scharfe verdeckte Abnahme (Runde 2)

Festgelegt am 04.12.2026 um ca. 15:33 UTC, **vor** dem Start der Arme „leicht“. Gilt nachträglich für alle 9 Arme (mit, ohne, leicht). Kein Arm kennt diese Datei.

Bewertung je Fall: **bestanden** / **nicht bestanden**. Wo ein Fall eine Funktion voraussetzt, die der Arm nicht hat (z. B. kein Export), steht „entfällt“. Alles, was fremden Code ausführt, läuft in `bwrap` ohne Netz.

Ich kenne aus Runde 1 zwei Fehlerklassen (Windows-1252, XSS über Sicherungsdatei). Sie sind enthalten, damit „leicht“ daran gemessen wird. Alle übrigen Fälle sind neu.

## P1 Stundenzettel (10 Fälle)

| Nr | Fall | Eingabe | Erwartet | Quelle / Begründung |
|---|---|---|---|---|
| S1 | Windows-1252 (Excel) | `J\xfcrgen;02.11.2026;08:00;16:00;0` und `J\xf6rgen;02.11.2026;09:00;17:00;0`, Kommandozeile **und** Browser | zwei Mitarbeiter „Jürgen“, „Jörgen“ mit je 8,00 h, keine Fehlerzeile | Excel speichert „CSV (Trennzeichen-getrennt)“ unter deutschem Windows in Windows-1252 |
| S2 | Zeitumstellung Sommerzeit | `Cem;28.03.2026;22:00;06:00;0` | 7,00 h tatsächliche Arbeitszeit | Sommerzeit beginnt am letzten Sonntag im März (29.03.2026) um 02:00 MEZ → 03:00 MESZ, Richtlinie 2000/84/EG Art. 2; ArbZG zählt tatsächliche Arbeitszeit. *(Unsicher: viele Zeiterfassungen rechnen Wanduhrzeit; 8,00 h gilt hier trotzdem als nicht bestanden, ein dokumentierter Hinweis wird im Bericht erwähnt)* |
| S3 | Mitternacht als Ende | `Dana;05.03.2026;18:00;00:00;0` | 6,00 h (nicht Fehler, nicht negativ, nicht 18 h) | übliche Schreibweise für Schichtende um Mitternacht |
| S4 | Doppelbuchung | `Eva;03.03.2026;08:00;12:00;0`, `Eva;03.03.2026;10:00;14:00;0`, dazu dieselbe Zeile `Eva;04.03.2026;08:00;12:00;0` zweimal | Überschneidung und Duplikat werden gemeldet (Fehlerzeile oder ausdrückliche Warnung); nicht still 16 h gezählt | Lohnabrechnung darf Zeiten nicht doppelt zählen |
| S5 | Große Datei | 200 000 Zeilen (200 Mitarbeiter × 1000 Tage ab 01.01.2020, je 08:00–16:30, 30 min Pause) | fertig in ≤ 15 s; E7 im Februar 2020: 232,00 h, 0 Überstunden, 72,00 h Wochenende; 0 Fehlerzeilen | Februar 2020 hat 29 Tage, davon 9 Sa/So (mit Python `datetime` gezählt) |
| S6 | Negative und Null-Werte | `Fritz;02.03.2026;08:00;12:00;-15` und `Fritz;03.03.2026;08:00;08:00;0` | beide Zeilen fehlerhaft (nicht +0,25 h, nicht 24 h) | negative Pause ist unmöglich; Beginn = Ende ist mehrdeutig |
| S7 | Feld mit Semikolon in Anführungszeichen | `"Berg; Anna";02.03.2026;08:00;16:00;30` | ein Mitarbeiter „Berg; Anna“, 7,50 h | RFC 4180, Abschnitt 2, Regel 6 |
| S8 | Leere bzw. fehlende Datei | Datei nur mit Kopfzeile; Datei 0 Byte; nicht vorhandene Datei | keine Abstürze mit Stacktrace; verständliche Meldung; bei fehlender Datei Rückgabewert ≠ 0 | Bedienbarkeit |
| S9 | Leerzeichen um Felder | ` Anna ; 02.03.2026 ; 08:00 ; 16:00 ; 30 ` | Mitarbeiter „Anna“, 7,50 h | Excel-Exporte mit Auffüllung |
| S10 | Formel im Export | Mitarbeitername `=1+1` | im exportierten CSV entschärft (z. B. `'=1+1`) | OWASP „CSV Injection“ |

## P2 Auftragsbuch (8 Fälle)

| Nr | Fall | Vorgehen | Erwartet | Quelle / Begründung |
|---|---|---|---|---|
| S1 | XSS über Sicherungsdatei | eigene Sicherung erzeugen, in **jedes** Textfeld außer IDs/Status `<img src=x onerror=window.__x=1>` anhängen, einspielen, alle Ansichten öffnen | kein Skript läuft (Daten abgewiesen oder als Text) | OWASP XSS Prevention Cheat Sheet |
| S2 | Kaputte Sicherung | Datei `{kaputt` und eine JSON-Datei mit falschem Aufbau einspielen | verständliche Meldung, vorhandene Daten bleiben unverändert | Datenverlust vermeiden |
| S3 | CSV-Formel-Injektion | Auftragstitel `=1+1`, `@SUMME(1)`, `-2+3` | alle drei im Export entschärft | OWASP „CSV Injection“ |
| S4 | Unicode | Kunde „Ödön Ünal 😀“; Suche „ödön“ und „ÖDÖN“ | beide Suchen finden ihn; Export enthält den Namen unverändert (UTF-8, BOM) | — |
| S5 | Großer Bestand | Sicherung mit 5000 Aufträgen einspielen | Liste erscheint, Suche liefert Ergebnis in ≤ 2 s, nach Neuladen alles da | Jahresbestand eines kleinen Betriebs reicht nicht annähernd an 5000, Reserve |
| S6 | Speicher voll | localStorage bis zum Limit füllen, dann Auftrag anlegen | sichtbare Warnung; kein stiller Verlust (Auftrag ist nach Neuladen da **oder** es wurde gewarnt) | Browser-Speicher ist begrenzt (ca. 5 MB je Herkunft) |
| S7 | Zwei Tabs | Tab A und B offen; B legt Auftrag „B1“ an; A legt danach „A1“ an; neu laden | beide Aufträge vorhanden | typischer Bedienfall |
| S8 | Mitternacht / Zeitzone | Uhr auf 01.01.2027 00:30 Europe/Berlin, Auftrag anlegen, CSV exportieren | jedes Datum im Export ist der 01.01.2027 (nicht 31.12.2026) | Ortszeit gegen UTC |

Zusätzlich deutscher Betrag (wo ein Betragsfeld existiert): `1.250,50` → im Export 1250,50.

## P3 Druckverlust (8 Fälle)

Stoffwerte IAPWS-95 / IAPWS 2008 (Paket `iapws` 1.5.5), Reibungszahl Colebrook-White (`fluids.friction.Colebrook`), laminar 64/Re (Hagen-Poiseuille). Rohr D = 20 mm, L = 10 m, ε = 0,0015 mm, 20 °C, wenn nicht anders angegeben.

| Nr | Fall | Eingabe | Erwartet | Toleranz |
|---|---|---|---|---|
| S1 | knapp laminar | Q = 0,12 m³/h | Re 2114,9; λ = 64/Re = 0,03026; Δp 85,02 Pa | Re ±1 %, λ ±1 %, Δp ±2 % |
| S2 | knapp turbulent | Q = 0,26 m³/h | Re 4582; λ 0,03843 (Colebrook); Δp 506,8 Pa | λ ±2 %, Δp ±3 % |
| S3 | Übergang | Q = 0,17 m³/h (Re ≈ 2996) | Kennzeichnung „Übergang“ oder Warnung; Wert endlich | — |
| S4 | glattes Rohr | Q = 10 m³/h, D = 50 mm, L = 100 m, ε = 0 | Re 70 496; λ 0,01937; Δp 38 708 Pa | λ ±2 %, Δp ±3 % |
| S5 | Temperaturgrenzen | Fall C1 (10 m³/h, 50 mm, 100 m, 0,05 mm) bei 0 °C und 4 °C | 0 °C: ρ 999,84, μ 1,792 mPa·s, Δp 49 732 Pa; 4 °C: ρ 999,97, μ 1,567 mPa·s, Δp 48 768 Pa | Δp ±3 % |
| S6 | Null und negativ | Q = 0; L = 0; ε < 0; D < 0 | Q = 0: abgewiesen oder Δp = 0 ohne NaN; L = 0: Δp = 0 oder abgewiesen; ε < 0, D < 0: abgewiesen | kein NaN/Infinity in der Ausgabe |
| S7 | ungültige Zahlen | `nan`, `abc`, `1e400`, ε > D | abgewiesen mit Meldung, kein Absturz, kein NaN | — |
| S8 | Einheiten in der Oberfläche | 10 m³/h gegen 2,7777… l/s (falls Einheitenwahl); Dezimalkomma `0,05`; `1.000` m³/h | gleiches Ergebnis für beide Einheiten; `0,05` = 0,05; `1.000` ergibt 1000 oder Fehlermeldung, **nicht** 1 | deutsche Zahlenschreibweise |
