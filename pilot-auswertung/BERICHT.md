# Pilot: Dev-Team 3.48 gegen Claude Code ohne Plugin

Stand: 04.12.2026. Drei typische Aufträge, je einmal mit Dev-Team (Arm A) und einmal ohne Plugin (Arm B). Gleiches Modell (Opus 5.5, Standard), gleiche Cloud-Umgebung, gleicher Auftragstext.

## Kurz gesagt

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
