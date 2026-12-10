# Regelkreis „richtiges Maß“

Simon, 10.12.2026: „nicht zu wenig, nicht zu viel“. Das Team pendelt sich an Messungen ein, nicht an Gefühl. Gilt für den Skill `agentenbauer` (Modi `effizienz`, `modellwechsel`, `pruefen`) und vor jeder Minor-Version.

## 1. Eingefrorene Prüfaufgaben
- **Prüfstein p1–p3** (fremde Aufgaben von Gemini, `pilot-auswertung/pruefstein/`) und **a3, a5** aus dem großen Vergleich (`pilot-auswertung/vergleich/`): verdeckte Abnahme ohne KI, Prüfsummen in `EINGEFROREN.md`.
- An diesen Aufgaben wird **nie nachgebessert**. Einmal im Quartal kommen neue fremde Aufgaben dazu (gegen Deckeneffekt und Überanpassung), wieder vorher eingefroren.
- Dazu die Kern-Fälle von `messen.py` (Verhalten: Werkstatt, Entwurf, Kaufen-oder-bauen …).

## 2. Messen
- Je Aufgabe **3 Läufe** je Seite, beide Seiten **gleichzeitig** (gleiche Last; 09.12.2026 verzerrte spätere Last die Kosten).
- Vergleichsseite: „ohne Plugin + Prüf-Prompt“ (Arm `pruef`) oder ein anderer Dev-Team-Stand (`--gegen`).
- Kennzahlen: Läufe mit schwerem Fehler (verdeckte Abnahme), Kosten je Lauf.
- Auswertung ohne KI: `python3 pilot-auswertung/regelkreis.py --version <x.y> [--gegen <x.y>]`.

## 3. Urteil je Aufgabe (das schlechteste zählt fürs Ganze)
| Urteil | wann | was folgt |
|---|---|---|
| **zu wenig Prüfung** | ein Lauf mit schwerem Fehler (Ziel: keiner) | Ursache im Transkript, Rolle hochstufen oder Regel schärfen (`agentenbauer`, erst roter Fall) |
| **zu viel Aufwand** | keine schweren Fehler, aber teurer als erlaubt: **+10 %** gegen den Vergleich, wenn der auch fehlerfrei ist; **+50 %**, wenn das Team Fehler verhindert, die der Vergleich macht | teuerste Rolle oder Regel dieser Aufgabe als Kandidat für Schritt 4 |
| **passt** | sonst | nichts ändern |
| zu wenig Läufe | unter 3 Läufen je Seite | nachmessen, nicht entscheiden |

## 4. Bleibt oder fliegt (Rolle, Regel, Untergrenze)
Messung mit und ohne sie auf den Aufgaben, die sie betreffen (Zweig mit Versionszusatz, z. B. `3.70.0+ohne-fachpruefer`, dann `--gegen`):
- **Fliegt**, wenn ohne sie kein zusätzlicher schwerer Fehler auftritt, die Kern-Fälle grün bleiben und es **mindestens 10 % billiger** ist.
- **Bleibt** sonst. Kein messbarer Gewinn heißt: bleibt, wie sie ist (keine Umbauten auf Verdacht).
- Nie ohne Messung gestrichen: Schranken ohne KI, ein `reviewer` vor `main`, Sicherheitsprüfung bei Risiko-Auslösern.
- Rollen und Regeln: Das Team entscheidet nach dieser Regel selbst und informiert Simon (Simon, 09.12.2026). Alles bleibt per Git umkehrbar.
- **Untergrenzen** (`wissen/grundgesetz/team.md`, von der Schranke `--rolle projektleiter` erzwungen) sind eine tragende Frage: Die Messung bereitet das Team vor, der **Rat** entscheidet, die Änderung kommt im selben PR in `team.md` und die Schranke, Simon wird informiert. Nie still im Auftrag weglassen.

## 5. Takt
- Vor jeder Minor-Version mit Regel- oder Rollenänderung: Schritt 2–3 auf den betroffenen Aufgaben.
- Nach jedem Modellwechsel und einmal im Monat: alle Aufgaben, Ergebnis als Zeile in `README.md`.
- Ein voller Lauf (5 Aufgaben × 2 Seiten × 3) kostet etwa 30 Läufe Abo-Kontingent; darum nur im Takt, nicht bei jeder Kleinigkeit.

## 6. Regel-Wächter (seit 3.75)
Simon, 10.12.2026: „ich kann doch nicht immer alles noch 10 mal kontrollieren“. `wissen/regeln.json` listet Simons gewichtige Regeln, je Regel ihr Nachweis (Sperre in `hooks.json` mit Test, Messfall in `evals/`). `scripts/regel_waechter.py` meldet je Regel 🟢 gesichert, 🟡 nie gemessen, 🔴 greift nicht (Messfall unter 75 %), 🔴 ungeprüft (nur Text), 🔴 Nachweis kaputt.
- `pruefe-plugin.sh` bricht ab, wenn ein Nachweis fehlt oder eine Sperre nicht mehr in `hooks.json` hängt.
- Der wöchentliche Messlauf misst mit `messen.py --regeln --json` auch die Regel-Messfälle (je 1 Lauf, bei Scheitern ein zweiter) und legt das Wächter-Ergebnis Simon vor: was greift nicht, was ist ungeprüft. Letzte Quoten der Nicht-Kern-Fälle stehen in `evals/regel-stand.json` (Kern weiter in `stand.json`).
- Greift eine Regel nicht: `agentenbauer` (roter Fall liegt schon vor) – Text allein wirkte bisher selten, zuerst an eine Sperre denken.

## Stand
- 10.12.2026, 3.69 gegen Prüf-Prompt: a3, p1–p3 **passt**, a5 **zu viel Aufwand** (+22 %). Ursache: Läufe mit `tester` + `fachpruefer` (Untergrenze „Berechnungen mit Geldfolgen“) kosten 1,94–2,19 $, Läufe nur mit `reviewer` 1,12–1,23 $; schwere Fehler in keinem der beiden. n=3 reicht nicht zum Streichen → nächster Schritt 4: a5 und a3 mit und ohne diese Untergrenze, danach der Rat.
- 10.12.2026, Schritt 4 für a5: 3.70.0 mit Untergrenze „Berechnungen mit Geldfolgen“ gegen eine Variante ohne sie, gleichzeitig je 3 Läufe. Beide 0 schwere Fehler, Kosten 1,38 $ gegen 1,39 $ je Lauf. Ohne die Untergrenze holte der Projektleiter einmal trotzdem den `fachpruefer`. Ergebnis: **bleibt** (nicht 10 % billiger), kein Rat nötig, weil sich nichts ändert. Neu gemessen ist a5 auf 3.70 gegen den Prüf-Prompt **passt** (−3 %); die +22 % vom 09.12. waren Streuung bei n=3. Lehre: Die Kosten schwanken vor allem mit der Länge eines Laufs (1,03–2,04 $ bei gleicher Besetzung), nicht mit der Regel.
