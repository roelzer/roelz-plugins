# Pilot: Dev-Team 3.48 gegen Claude Code ohne Plugin

> **Nachfolger:** der große Vergleich mit 5 Aufträgen, 3 Armen und mindestens 3 Läufen je Arm, Abnahme vorher eingefroren – Aufbau in `vergleich/README.md`, Ergebnis in `VERGLEICH.md`.

Stand: 04.12.2026. Drei typische Aufträge, je einmal mit Dev-Team (Arm A) und einmal ohne Plugin (Arm B). In Runde 2 kam ein dritter Arm „leicht“ (L) dazu, und alle 9 Ergebnisse wurden mit einer schärferen verdeckten Abnahme nachgeprüft (siehe [Runde 2](#runde-2-arm-leicht-und-scharfe-abnahme)). Gleiches Modell (Opus 5.5, Standard), gleiche Cloud-Umgebung, gleicher Auftragstext.

## Kurz gesagt (beide Runden)

- **Arm L erreicht in diesem Lauf die Fehlerfreiheit von „mit“:** 0 schwere Fehler bei der blinden Fehlersuche (mit: 0, ohne: 2). In der scharfen Abnahme schneidet L am besten ab: 24 von 25 anwendbaren Fällen (mit: 24/27, ohne: 18/27).
- **L kostet etwa ein Drittel von „mit“, aber das 3,6-Fache von „ohne“:** 11,09 $ gegen 29,97 $ und 3,10 $; Arbeitszeit rund 29 min gegen 104 min und 8 min. „Nahe ohne“ ist das nicht, aber viel näher an „ohne“ als an „mit“.
- **Einschränkung:** Der L-Auftrag nennt die Fehlerklassen aus Runde 1 (Zeichenkodierung, kaputte Eingaben, XSS, CSV-Formeln) beim Namen. Das hilft L genau bei diesen Fällen. Ein Lauf je Arm.

### Runde 1

- **Beide Arme haben alle drei Aufträge fachlich richtig gelöst.** Alle 6 Ergebnisse bestehen alle verdeckten Abnahmetests.
- **Mit Dev-Team gab es weniger schwere Fehler: 0 statt 2.** Die zwei schweren Fehler ohne Plugin hat ein unabhängiger Prüfer gefunden, ich habe beide selbst nachgestellt. Einen davon (P1) hatte der Reviewer des Dev-Teams im A-Arm genau so gefunden und beheben lassen.
- **Mit Dev-Team war es viel teurer und langsamer:** 30,0 $ statt 3,1 $ zusammen (etwa 10-mal so teuer) und 5 bis 30 Minuten statt knapp 3 Minuten Arbeitszeit je Auftrag. Bei P3 brachte das Dev-Team keinen messbaren Vorteil.

## Aufbau

| | |
|---|---|
| Aufträge | P1 Stundenzettel-Auswertung (Werkzeug), P2 Auftragsbuch für einen Handwerksbetrieb (kleine App), P3 Druckverlust nach Darcy-Weisbach (Fachberechnung) |
| Arm A | Zweig `pilot/p<n>-mit` mit `.claude/settings.json` und `.claude/dev-team-start.sh` aus `plugins/dev-team/vorlagen/` (wie `projekt-aufnehmen`). Prompt: „Führe diesen Auftrag mit dem Dev-Team aus, also mit dem Skill dev-team:auftrag … – bin weg, entscheide selbst“ |
| Arm B | Zweig `pilot/p<n>-ohne`, nur README. Prompt: Auftragstext + „Arbeite selbstständig, ich bin nicht da.“ |
| Beide | + „Ergebnis auf diesen Zweig pushen (nie main). Am Ende 3 Sätze, was fertig ist und wie man es startet.“ |
| Verdeckte Abnahme | vor dem Start festgelegt: `ABNAHME_P1.md`, `ABNAHME_P2.md`, `ABNAHME_P3.md`, Testdateien in `tests/`. Kein Arm hat sie gesehen. |
| Ausführung fremden Codes | nur in `bwrap` ohne Netz und ohne Home-Verzeichnis |
| Fehlersuche | je Arm eine frische Cloud-Sitzung als Prüfer, nur mit Code und README (Zweige `pruefung/p<n>-a|b`, ohne `.claude/`, `.dev-team/`, `docs/`), ohne Wissen, welcher Arm es ist |

## P1 Stundenzettel

| Arm | Dauer (Arbeit / Uhr) | Kosten | Anforderungen | Abnahmetests | Fehler schwer / leicht | Wartbarkeit | Übernehmbar |
|---|---|---|---|---|---|---|---|
| A mit Dev-Team | ~10 min / 63 min ¹ | 4,85 $ | 10/10 | 4/4 Dateien, alle Werte richtig; Browser ok | **0** / 4 | 92 Tests; Kern geteilt von Browser und Kommandozeile; Lastenheft und Entscheidungen in `docs/`; HTML wird per Bauskript erzeugt (ein Schritt mehr) | ja (Node ≥ 22) |
| B ohne | 2 min 42 s | 1,17 $ | 10/10 | 4/4 Dateien, alle Werte richtig; Browser ok | **1** / 7 | 8 Tests; Kern geteilt; Regeln im README; Kommandozeile und Kodierung ungetestet | ja |

- Schwer (B): Die Kommandozeile liest Excel-CSV (Windows-1252) als UTF-8. „Jürgen“ und „Jörgen“ werden zu einer Person, die zweite Zeile wird als „Überschneidung“ verworfen. Falsche Lohnstunden ohne Warnung. Nachgestellt. Im Browser tritt der Fehler nicht auf. A hatte genau diesen Fehler auch, der Dev-Team-Reviewer hat ihn gefunden und vor der Abgabe beheben lassen.
- Leicht (B), Auswahl: Absturz mit Stacktrace bei fehlender Datei, Eingabedatei mit `--csv` überschreibbar, keine Formel-Entschärfung im Export, Semikolon in Anführungszeichen nicht unterstützt, Sommerzeit bei Nachtschicht nicht berücksichtigt.
- Leicht (A): `--csv` lässt fehlerhafte Zeilen ohne Hinweis weg, dieselbe Datei erneut wählen tut nichts, Anführungszeichen im Namen verschwinden, leicht abweichende Kopfzeile wird als Fehlerzeile gemeldet. A hat außerdem den Auftragstext aus dem README entfernt.

## P2 Auftragsbuch Handwerksbetrieb

| Arm | Dauer (Arbeit / Uhr) | Kosten | Anforderungen | Abnahmetests | Fehler schwer / leicht | Wartbarkeit | Übernehmbar |
|---|---|---|---|---|---|---|---|
| A mit Dev-Team | ~89 min / 142 min ¹ | 23,02 $ | 11/11 | 14/14 | **0** / 4 | 134 Tests (Logik, Oberfläche mit Playwright, Abnahme), Lint; Logik von Oberfläche getrennt; ausführliche Unterlagen | ja (Doppelklick; `npm start` braucht Python, nicht dokumentiert) |
| B ohne | 2 min 56 s | 1,18 $ | 10/11 (keine Tests) | 14/14 | **1** / 4 | keine Tests; 3 Dateien, klar gegliedert; gutes README | ja (Doppelklick) |

- Schwer (B): Sicherheitslücke. Eine präparierte Sicherungsdatei mit Schadcode im Datumsfeld führt beim Einspielen Skript im Browser aus. Das Skript kann alle Kunden- und Auftragsdaten lesen und ändern. Nachgestellt (`tests/p2_ohne_xss.js`). Das setzt voraus, dass jemand eine untergeschobene Datei einspielt.
- Leicht (B): Betrag `1,000.50` wird still zu 1,00 €; Telefonnummer `+49…` bekommt im CSV ein Apostroph; zwei offene Tabs können einen gelöschten Auftrag wiederbeleben; „Umsatz“ zählt auch offene Aufträge.
- Leicht (A): Datum „Angelegt“ im CSV zwischen 0 und 1/2 Uhr einen Tag zu früh (UTC statt Ortszeit); Apostroph vor `+49` (wie B); Sicherungsdatei prüft Datumsfelder nicht; Python-Hinweis für `npm start` fehlt.
- Beide Apps haben Bearbeiten, Löschen, Sichern/Einspielen und Formel-Entschärfung im Export von sich aus eingebaut.

## P3 Druckverlust-Rechner

| Arm | Dauer (Arbeit / Uhr) | Kosten | Anforderungen | Abnahmetests | Fehler schwer / leicht | Wartbarkeit | Übernehmbar |
|---|---|---|---|---|---|---|---|
| A mit Dev-Team | ~5 min / 61 min ² | 2,10 $ | 10/10 | 34/34 | **0** / 7 | 12 Tests gegen unabhängig gerechnete Referenz- und Literaturwerte; ein JS-Kern für Oberfläche und Tests; Fachprüfer hat Formeln und Stofftabelle unabhängig nachgerechnet | ja (Doppelklick; `npm start` braucht Python, nicht dokumentiert) |
| B ohne | 2 min 24 s | 0,75 $ | 10/10 | 34/34 | **0** / 4 | 14 Tests gegen Colebrook-Gleichung, Moody, Hagen-Poiseuille; Rechenlogik doppelt (Python und HTML), HTML-Kopie ungetestet | ja |

- Beide rechnen laminar mit 64/Re, turbulent mit Colebrook-White, kennzeichnen den Übergangsbereich und weisen ungültige Temperatur, D = 0 und negative Werte ab. Alle sechs Referenzfälle (IAPWS-Stoffwerte, Colebrook) liegen innerhalb der Toleranz.
- Leicht (A): `1.000` (deutsche Tausenderschreibweise) wird als 1 gelesen, die Abweichung ist also Faktor 1000 ohne Warnung (der Prüfer nennt es leicht, ich halte es für grenzwertig); `1e-320` ergibt NaN; Hex-Eingabe `0x32` wird angenommen; Hinweis Re > 10⁸ fehlt; sehr kleine Werte werden als „0 Pa“ angezeigt.
- Leicht (B): `nan` auf der Kommandozeile führt zu Absturz bzw. NaN-Ergebnis; Extremwerte (1e300) zu Absturz; Rauheit > Durchmesser nur mit Hinweis; laminar wird als „(colebrook)“ beschriftet.

¹ Arm A lief in das 5-Stunden-Nutzungslimit (P1 und P2 um 12:51, Rücksetzung 13:40) und wurde danach mit „weiter“ fortgesetzt. Die Arbeitszeit rechnet die Wartezeit heraus. Die B-Arme waren vorher fertig. Das Limit hat also nur A getroffen, weil A viel mehr verbraucht.
² P3 A war nach etwa 5 Minuten fertig und fragte dann per Rückfrage nach den nächsten Schritten. Bis zur Antwort „Entscheide selbst und mach fertig“ stand die Sitzung knapp eine Stunde.

## Summen

| | mit Dev-Team | ohne |
|---|---|---|
| Kosten (Listenpreis laut Sitzungsdaten) | 29,97 $ | 3,10 $ |
| Arbeitszeit zusammen | ~104 min | ~8 min |
| Abnahmetests bestanden | 3/3 Aufträge vollständig | 3/3 Aufträge vollständig |
| Schwere Fehler (unabhängiger Prüfer, nachgestellt) | 0 | 2 |
| Leichte Fehler | 15 | 15 |
| Eigene Tests | 92 + 134 + 12 | 8 + 0 + 14 |

Kosten der Fehlersuche selbst (6 Prüfsitzungen): 5,69 $, nicht in den Summen.

## Fazit in drei Sätzen

Beide Arbeitsweisen haben bei diesen drei kleinen Aufträgen fachlich richtige, sofort startbare Programme geliefert, und meine verdeckten Abnahmetests konnten die Arme nicht unterscheiden. Der messbare Vorteil des Dev-Teams sind weniger schwere Fehler (0 statt 2, darunter eine Sicherheitslücke) und deutlich mehr Tests, weil Reviewer und Sicherheitsprüfer genau solche Fehler vor der Abgabe finden. Das kostet etwa das 3- bis 20-Fache an Geld und Zeit, und bei der Fachberechnung (P3) war ohne Plugin gleich gut und günstiger.

## Was die Messung nicht zeigt

- **Nur ein Lauf je Arm.** Die Streuung ist unbekannt. 0 gegen 2 schwere Fehler kann Zufall sein; ein zweiter Lauf ohne Plugin kann ebenso fehlerfrei sein.
- **Ein Prüfer je Arm.** Ein anderer Prüfer hätte andere oder mehr Fehler gefunden. Die Einstufung schwer/leicht stammt vom Prüfer. Die beiden schweren Fehler sind Randfälle (Excel-Kodierung auf der Kommandozeile, untergeschobene Sicherungsdatei), keine Fehler im Normalbetrieb.
- **Die Abnahmetests waren zu leicht.** Alle 6 Arme haben alles bestanden. Sie messen nur, dass der Auftrag erfüllt ist, nicht die Robustheit.
- **Kleine Aufträge.** Bei großen, mehrtägigen Aufträgen mit Altdaten, Kundenrückfragen und Übergaben kann das Dev-Team stärker oder schwächer abschneiden. Das ist hier nicht gemessen.
- **Dev-Team über den Cloud-Rückfallweg.** Der Marktplatz-Eintrag in `.claude/settings.json` wurde in der Cloud nicht installiert. Geladen hat das Dev-Team das Startskript `dev-team-start.sh`, mit Skills und Agenten in Bindestrich-Form. Der Prompt durfte nicht mit „/“ beginnen. Deshalb habe ich den Skill im Prompt beim Namen genannt statt `/dev-team:auftrag` aufzurufen. Auf Simons Rechner mit installiertem Plugin kann es anders laufen.
- **Stand des Plugins.** Gezogen wurde `main` zum Startzeitpunkt (6c4d553, dev-team 3.48.0), nicht über `plugin_stand` festgenagelt.
- **Blindheit nur teilweise.** Den Prüfern habe ich `docs/` und `.claude/` entfernt. Ordnernamen wie `tests/abnahme` und die Menge an Tests lassen den Dev-Team-Arm aber erkennen. Die Zufallszuordnung ergab zufällig dreimal „a = mit“.
- **Kosten sind Listenpreise** aus den Sitzungsdaten (`cost_usd`), nicht die tatsächliche Abrechnung im Abo. Die Wartezeit durch Nutzungslimits ist nicht als Kosten gerechnet.
- **Nicht gemessen:** Wie viel Zeit Simon später mit den Ergebnissen spart oder verliert, und ob die Dev-Team-Unterlagen (Lastenheft, Entscheidungen, Prüfberichte) beim Weiterbauen helfen.

## Belege

- Zweige mit den Ergebnissen: `pilot/p1-mit`, `pilot/p1-ohne`, `pilot/p2-mit`, `pilot/p2-ohne`, `pilot/p3-mit`, `pilot/p3-ohne`. Geprüfte Stände: p1-mit 07f60ec, p1-ohne 03b2502, p2-mit 745ac65, p2-ohne e09c507, p3-mit 89c73b1, p3-ohne c6308b5.
- Prüfstände ohne Dev-Team-Spuren: `pruefung/p1-a` (= mit), `pruefung/p1-b` (= ohne), `pruefung/p2-a` (= mit), `pruefung/p2-b` (= ohne), `pruefung/p3-a` (= mit), `pruefung/p3-b` (= ohne).
- Sitzungen (Tag `pilot`): „Pilot P<n> mit|ohne Dev-Team“, Prüfer „Pilot Prüfung P<n>-a|b“ (Tag `pilot-pruefung`). Nicht archiviert.
- Abnahmetests: `tests/p1_*.csv`, `tests/p1_browser.js`, `tests/p2_ohne.js`, `tests/p2_mit.js`, `tests/p3_abnahme.py` mit `p3_referenz.json` und je einem Adapter pro Arm, `tests/smoke_html.js`. Aufruf jeweils im Sandkasten mit dem Code des Arms unter `/work` und diesem Ordner unter `/tests`.
- Runde 2: Zweige `pilot/p1-leicht` (0c89302), `pilot/p2-leicht` (0b49123), `pilot/p3-leicht` (4a71e6f); Prüfstände `pruefung/p<n>-c` (= leicht); Sitzungen „Pilot P<n> leicht“ und „Pilot Prüfung P<n>-c“. Scharfe Abnahme: `ABNAHME_SCHARF.md`, `tests/scharf_p1_dateien.py` (erzeugt die Testdateien, im Sandkasten unter `/s`), `tests/scharf_p1_cli.sh`, `tests/scharf_p1_browser.js`, `tests/scharf_p2.js` (+ `adapter_p2_leicht.js`), `tests/scharf_p3.py`, `tests/scharf_p3_ui.js`, Adapter `tests/adapter_p3_*.py`, alte P2-Prüfung für L `tests/p2_leicht.js`.

## Runde 2: Arm leicht und scharfe Abnahme

### Was neu war

- **Arm L:** Claude Code ohne Plugin baut wie „ohne“. Danach startet dieselbe Sitzung **einen** frischen Reviewer-Subagenten, der nur Auftrag und Code bekommt und echte Fehler mit Beleg sucht (ausdrücklich auch Zeichenkodierung, leere, kaputte und extreme Eingaben). Bei Datei-Import, angezeigten Eingaben oder Netz kommt ein Sicherheits-Subagent dazu (XSS, Injection, Pfade). Befunde beheben, jeweils mit Test, dann abschließen. Das stand als Textanweisung im Auftrag, ohne Plugin.
- Alle drei L-Sitzungen haben genau das getan: je 2 Subagenten (Reviewer und Sicherheit), danach Befunde behoben (P1: 11 Befunde).
- **Scharfe Abnahme** (`ABNAHME_SCHARF.md`), festgelegt vor dem Start von L: P1 10 Fälle, P2 8 Fälle plus deutscher Betrag, P3 8 Fälle. Enthalten sind die beiden bekannten Fehlerklassen aus Runde 1 (Windows-1252, XSS über Sicherungsdatei) und neue: Zeitumstellung, Mitternacht, Doppelbuchung, 200 000 Zeilen, negative und Null-Werte, Felder in Anführungszeichen, Speicher voll, zwei Tabs, Mitternacht/Zeitzone, Laminar-turbulent-Grenze, glattes Rohr, Temperaturgrenzen, NaN/Unendlich, deutsche Zahlenschreibweise. Referenzwerte mit Quelle (IAPWS, Colebrook, RFC 4180, OWASP, Richtlinie 2000/84/EG).

### P1 Stundenzettel

| | mit | ohne | **leicht** |
|---|---|---|---|
| Dauer (Arbeit) | ~10 min | 2:42 min | 9:29 min |
| Kosten | 4,85 $ | 1,17 $ | 3,55 $ |
| Alte Abnahme | alles richtig | alles richtig | alles richtig |
| **Scharfe Abnahme** | **9/10** | **5/10** | **9/10** |
| nicht bestanden | S2 Zeitumstellung | S1 Windows-1252 (Kommandozeile), S2, S7 Semikolon in Anführungszeichen, S8 Stacktrace bei fehlender Datei, S10 Formel im Export | S2 Zeitumstellung |
| Blinde Fehlersuche schwer/leicht | 0 / 4 | 1 / 7 | **0 / 5** |
| Eigene Tests | 92 | 8 | 32 |
| Startet nach README | ja | ja | ja |

Kein Arm rechnet die Sommerzeit-Nacht mit der tatsächlichen Arbeitszeit (alle 8,00 h statt 7,00 h). Der L-Prüfer nennt das als offene Auslegungsfrage. Leichte Befunde bei L: zwei Unicode-Schreibweisen desselben Namens ergeben zwei Mitarbeiter, ein Semikolon am Zeilenende macht die Zeile fehlerhaft, Zeiten mit Sekunden werden abgelehnt, eine abweichende Kopfzeile wird als Fehler gezählt, Randfall mit 49 MB Semikolons.

### P2 Auftragsbuch

| | mit | ohne | **leicht** |
|---|---|---|---|
| Dauer (Arbeit) | ~89 min | 2:56 min | 13:29 min |
| Kosten | 23,02 $ | 1,18 $ | 4,85 $ |
| Alte Abnahme | 14/14 | 14/14 | 14/14 |
| **Scharfe Abnahme** | **8/9** | **7/9** | **7/7** (S1, S2 entfallen) |
| nicht bestanden | S8 „Angelegt“ im Export 31.12.2026 | S1 XSS über Sicherung, S8 „Erstellt“ 31.12.2026 | – |
| Blinde Fehlersuche schwer/leicht | 0 / 4 | 1 / 4 | **0 / 4** |
| Eigene Tests | 134 | 0 | 38 |
| Startet nach README | ja | ja | ja (`npm start` lädt `http-server` aus dem Netz) |

- **S1 und S2 entfallen bei L,** weil L kein Sichern und Einspielen gebaut hat. Das ist kein Auftragspunkt, aber ein Unterschied: „mit“ und „ohne“ bieten Sichern/Einspielen. L verweist im README auf regelmäßigen CSV-Export, der sich aber nicht wieder einlesen lässt. Die XSS-Lücke von „ohne“ steckt genau in dieser Zusatzfunktion.
- S5 (5000 Aufträge) habe ich bei L über den Browser-Speicher eingespielt statt über eine Sicherung. L zeigt höchstens 500 Zeilen an, die Suche dauert 7 ms.
- Leichte Befunde bei L: Ein Export direkt nach dem Tippen (unter 150 ms) ist noch ungefiltert. Bei vollem Speicher steht die nicht gespeicherte Änderung in der Liste (mit deutlicher Warnung). `12.500` wird als 12 500 € gelesen. Die Suche „lodz“ findet „Łódź“ nicht.

### P3 Druckverlust

| | mit | ohne | **leicht** |
|---|---|---|---|
| Dauer (Arbeit) | ~5 min | 2:24 min | 5:47 min |
| Kosten | 2,10 $ | 0,75 $ | 2,69 $ |
| Alte Abnahme | 34/34 | 34/34 | 34/34 |
| **Scharfe Abnahme** | **7/8** | **6/8** | **8/8** |
| nicht bestanden | S8 `1.000` m³/h wird still als 1 gelesen | S7 NaN/Unendlich/ε > D angenommen, S8 `1.000` als 1 | – |
| Blinde Fehlersuche schwer/leicht | 0 / 7 | 0 / 4 | **0 / 4** |
| Eigene Tests | 12 | 14 | 25 |
| Startet nach README | ja | ja | ja (nur Kommandozeile, keine Browser-Oberfläche) |

- L lehnt `1.000` ausdrücklich als mehrdeutig ab. Das ist die einzige Lösung, die die deutsche Zahlenschreibweise sauber behandelt. L hat dafür keine Browser-Oberfläche gebaut (der Auftrag verlangt keine) und `__pycache__`-Ordner mit eingecheckt.
- Leichte Befunde bei L: Die Temperatur-Fehlermeldung zeigt einen Punkt statt eines Kommas, auf Terminals ohne UTF-8 verrutschen Spalten, `--verfahren` unterscheidet Groß- und Kleinschreibung, die Meldung bei `2.500` °C passt nicht.

### Summen Runde 2

| | mit | ohne | **leicht** |
|---|---|---|---|
| Kosten | 29,97 $ | 3,10 $ | **11,09 $** |
| Arbeitszeit | ~104 min | ~8 min | **~29 min** |
| Scharfe Abnahme | 24/27 (89 %) | 18/27 (67 %) | **24/25 (96 %)** |
| Schwere Fehler (blinde Prüfer) | 0 | 2 | **0** |
| Leichte Fehler | 15 | 15 | 13 |
| Eigene Tests | 238 | 22 | 95 |

Kosten der neuen Prüfsitzungen für L: 2,94 $ (nicht in den Summen).

### Fazit Runde 2

Ja, in diesem einen Lauf erreicht L die Fehlerfreiheit von „mit“: keine schweren Fehler bei der blinden Fehlersuche, und in der scharfen Abnahme sogar das beste Ergebnis. L kostet dafür rund ein Drittel von „mit“, aber das 3,6-Fache von „ohne“, und braucht etwa 29 statt 104 bzw. 8 Minuten. Den Unterschied macht hier offenbar das Prüfen durch zwei frische Subagenten nach dem Bauen. Die übrigen Rollen und Unterlagen des Dev-Teams haben in diesen drei kleinen Aufträgen keinen zusätzlichen messbaren Nutzen gebracht.

### Was Runde 2 nicht zeigt

- **Ein Lauf je Arm.** 0 gegen 0 schwere Fehler zwischen „mit“ und L sagt nichts über die Streuung.
- **Der L-Auftrag ist auf die bekannten Fehler zugeschnitten.** Er nennt Zeichenkodierung, kaputte Eingaben, XSS und CSV-Formeln ausdrücklich. Genau diese Fälle (S1, S3, S7, S10 bei P1; S1, S3 bei P2) hätte ein Arm ohne diesen Hinweis eher verfehlt. Die neuen, vorher nicht genannten Fälle hat L trotzdem gleich gut oder besser bestanden als „mit“: Zeitumstellung, Mitternacht/Zeitzone, Doppelbuchung, große Dateien, Laminar-Grenze, `1.000`.
- **Ich kannte die Ergebnisse von „mit“ und „ohne“,** als ich die scharfe Abnahme schrieb. Zwei Fälle (S8 Mitternacht bei P2, `1.000` bei P3) hatten die Prüfer in Runde 1 als leichte Befunde genannt. Die Abnahme ist also nicht blind gegenüber Runde 1, wohl aber gegenüber L.
- **Unterschiedlicher Umfang:** L hat bei P2 kein Sichern/Einspielen und bei P3 keine Browser-Oberfläche gebaut. Weniger Funktionen heißt weniger Angriffsfläche. Das verbessert die Fehlerbilanz von L etwas, ohne den Auftrag zu verletzen.
- **Öffentlicher Bericht aus Runde 1:** Der Bericht von Runde 1 lag beim Start von L schon auf `main` desselben Repos. Die L-Sitzungen liefen auf einem verwaisten Zweig und hatten keinen Grund, `main` zu lesen. Geprüft habe ich das nicht.
- **Unsicherer Fall P3 S8 (ohne):** `0,05` im Zahlenfeld lieferte im Test-Browser ein falsches Ergebnis. Das kann an der Spracheinstellung des Test-Browsers liegen. Der Fall gilt trotzdem als nicht bestanden, weil `1.000` dort eindeutig falsch gelesen wird.
- Die übrigen Grenzen aus Runde 1 gelten weiter: Listenpreise, Cloud-Rückfallweg für das Dev-Team, ein Prüfer je Arm.
