# Effizienz-Prüfung des Dev-Team-Ablaufs

Stand: 03.12.2026, Plugin 3.45. Geprüft wurden `skills/auftrag/SKILL.md`, `wissen/grundgesetz.md`, `wissen/rat.md`, `team.json`, `hooks/hooks.json`, die Hook-Skripte, `recherche/agenten/projektleiter.md` und `evals/README.md` samt `evals/results/`.

Anlass: Simon, 03.12.2026: „cool mit diesen ganzen Kritik und hin und her … aber es dauert einfach viel zu lang … Ich will es sicher bauen und mit Abwägen, aber nicht, dass es teilweise Tage dauert, ein Mini-Tool zu bauen … Wenn Arbeit parallel laufen kann, parallel machen … Effizienz und Tempo sehr weit oben.“

Was bleibt (Simons Schutz, wird hier nicht angetastet): Tests und Schranken ohne KI, ein unabhängiger `reviewer` vor `main`, `sicherheitspruefer` bei Risiko-Auslösern, der Rat bei Simons Abwesenheit.

## 1. Kurzantwort
- **Die Hooks bremsen nicht.** Gemessen: Wächter und Sperren 2–3 ms je Werkzeugaufruf, Kontext-Wächter rund 0,2 s, aber nur bei Agenten-Aufrufen und etwa jedem vierten anderen Aufruf, Agenten-Log 0,1–0,2 s je Agentenstart oder -ende. Das ist unter 1 % einer Modellrunde (5–30 s).
- **Die Zeit geht in vier Dingen verloren:**
  1. Ketten von Agentenläufen, die nacheinander laufen, obwohl sie voneinander nichts brauchen (Phase 8, Planprüfung → Bauplan-Probe → Rat → verdeckte Tests).
  2. Gremien mit vielen Läufen: Rat 11 Läufe, Kritiker 2 Arme, Rechercheur plus Gegenprüfung.
  3. Die unscharfe Regel „volle Besetzung“ bei laufender Software mit Geld/Fachwerten. Sie macht aus einer Regeländerung einen Auftrag mit 40+ Agentenläufen.
  4. Dokumentpflichten, die je Agentenergebnis eine eigene Runde des Projektleiters kosten.
- **Werkzeug (a) ist schon schlank.** Hier sind nur noch Reste zu kürzen. Das große Potenzial liegt bei (b) mit rund 2–3 h und (c) mit rund 5–8 h je Auftrag.

## 2. Was die Hooks kosten (gemessen, Sandbox, 20 Läufe gemittelt)
| Hook | wann | Dauer | Bewertung |
|---|---|---|---|
| `waechter.sh` | vor fast jedem Werkzeugaufruf | 3 ms (auch Entwickler-Edit) | reine Bash-Mittel, endet sofort → behalten |
| `angriff-sperre.sh`, `deploy-sperre.sh`, `geheimnis-sperre.sh` | vor Bash/Write/Read | 2–3 ms | schneller Ausstieg ohne Python → behalten |
| `kontext.sh hinweis` | nach jedem Aufruf | 0 ms, wenn ausgelassen; rund 220 ms, wenn gemessen (400 KB Protokoll-Ende) | misst bei Agenten-Aufrufen und bei ~25 % der übrigen Aufrufe, Mittel rund 60 ms → vernachlässigbar |
| `agenten-log.sh start/ende` | je Agentenlauf | 85 ms / 170 ms (Python-Start) | bei 40 Läufen zusammen rund 10 s → vernachlässigbar |
| `sitzungsstart.sh` + 12 × `grundgesetz-teil.sh` | einmal je Sitzung/Zusammenfassung | 0,3 s + 0,55 s | vernachlässigbar |

Was spürbar kostet, ist nicht die Laufzeit, sondern **der Umfang**. Grundgesetz (rund 62 KB, etwa 15.000 Tokens) und Skill `auftrag` (rund 56 KB, etwa 14.000 Tokens) liegen in jeder Sitzung im Kontext. Gemessen schadet dabei vor allem eines: **Widersprüche zwischen Regeln**. `entwurf-zuerst` fiel seit 3.44 von 100 % auf 33 %, weil sich die Werkzeug-Regel und „Entwurf zuerst“ widersprechen (`evals/README.md`). Widersprüche kosten mehr als jede Hook-Millisekunde.

## 3. Zählung je Auftragstyp (heute)
Dauern sind grobe Wanduhr-Schätzungen aus dem Ablauftext und den Pilotangaben. Belegt sind: M7 mit 87 Agentenläufen in 11,5 h für fünf Pakete, ein Entwickler-Agent braucht „allein beim Start mehrere Minuten“, und nach jeder Fix-Runde liefen drei Prüfer erneut, was über 2 h kostete. Annahmen: ein Opus-Prüferlauf dauert 8–15 min, ein Entwicklerpaket 30–60 min, eine Projektleiter-Runde mit Dokument 1–2 min.
Abkürzungen: **N** = nötig, **Z** = zusammenlegbar, **P** = parallelisierbar, **S** = streichbar.

### (a) Kleines Werkzeug (z. B. CSV-Summe, Messfall `werkzeug-schnell`)
| # | Schritt (heute) | Agenten | Dauer | nacheinander/parallel | Urteil |
|---|---|---|---|---|---|
| 1 | Größe nennen, erster Satz mit Uhrzeit | – | <1 min | – | **N**: verhindert den Weg „App-Ablauf für ein Mini-Tool“ (Simons Klage) |
| 2 | „Zu Beginn“: `einstellungen.py --anlegen` | – | 1 min | – | **N**: ohne die Datei läuft keine Schranke (Praxistest 24.11.) |
| 3 | „Zu Beginn“: Plugin-Version schreiben, STATUS/ENTSCHEIDUNGEN/OFFENE_FRAGEN lesen, Aufgabenliste, Stand-Kasten | – | 2–4 min | nacheinander | **S** für Werkzeug: Schritt 0 steht im Skill erst *nach* „Zu Beginn“, das Modell arbeitet es also vorher ab |
| 4 | `docs/ZIEL.md` mit Haken anlegen und committen (Grundgesetz „Jede Anweisung wird ein Haken“) | – | 1–2 min | – | **S** für Werkzeug: ein Satz Auftrag, ein Ergebnis |
| 5 | höchstens eine Rückfrage, Warten auf Simon | – | 0–10 min | Wartezeit | **N**, aber **P**: währenddessen mit der Empfehlung anfangen |
| 6 | bauen | – | 10–20 min | – | **N** |
| 7 | ein Test für die Kernlogik, Schnellprüfung | – | 3–5 min | – | **N**: Schranke ohne KI |
| 8 | Zweig, PR, Checks abwarten, zusammenführen (Grundgesetz: nie direkt auf `main`) | – | 3–10 min | Wartezeit Checks | **N** (nichts geht verloren), Checks-Wartezeit **P** mit Bericht |
| 9 | nächste Schritte (Stop-Hook) | – | <1 min | – | **N** (gemessen wirksam: 3/3 mit Hook) |
| | **Summe heute** | **0** | **rund 25–50 min** | | Ziel 30 min wird nur ohne Schritte 3–4 sicher erreicht |

Dokumente: `.claude/dev-team.json`, dazu oft `docs/STATUS.md` und `docs/ZIEL.md`, die keiner braucht.

### (b) App mittlerer Größe (mehrere Bildschirme, eigene Daten, Anmeldung = Risiko-Auslöser, Oberfläche, ~6 Anforderungen, Besetzung `bedarf`, Simon zeitweise weg)
| # | Schritt (heute) | Agentenläufe | Dauer (Wanduhr) | nacheinander/parallel | Urteil |
|---|---|---|---|---|---|
| 1 | Größe, Kaufen-oder-bauen-Frage | – | 1 min | – | **N** (gemessen wirksam: 2/3 gegen 0/5) |
| 2 | „Zu Beginn“ (Einstellungen, Version, drei Dateien lesen, Aufgabenliste, Kasten) | – | 3–5 min | nacheinander | **N** für Einstellungen, Rest **Z** in einen Schritt |
| 3 | Kurz-Planung ≤4 Fragen, **10 min warten**, dann Rat „Simon vertreten“ (3 Berater + Vorsitz) | 4 | 10 + 10–15 min | Warten, dann Rat | Rat **N** (Simons Wunsch). Das Warten ist **P**: Prototyp sofort mit den Empfehlungen bauen, die Antworten fließen ein |
| 4 | Prototyp mit 2–3 Richtungen, **10 min warten**, dann Rat „Simon vertreten“ | 4 | 10–15 + 10 + 10–15 min | nacheinander | Prototyp **N** (gemessen: alt 0/2, neu 2/2). Zweiter Rat **Z** mit 3: ein Rat entscheidet Fragen *und* Richtung |
| 5 | `lastenheft.md`, `TEAMPLAN.md` (+Bilanz), `ZIEL.md`, `features.json`, Stand-Kasten | – | 5–10 min | nacheinander | Lastenheft **N**. TEAMPLAN, ZIEL, features **Z**: dreimal dieselbe Anforderungsliste |
| 6 | `architekt` Entwurf (neues Datenmodell laut Tabelle) | 1 | 15–30 min | allein | **N** bei Datenmodell |
| 7 | Planprüfung: `kritiker` Opus + `kritiker` Sonnet, `sicherheitspruefer` („Normal und Groß immer“), Auslöser-Checkliste | 3 | 10–15 min + 5 min Zusammenführen | parallel | Sicherheitsprüfer **N** (Anmeldung). Zweiter Kritiker-Arm **S** (nicht selbst gemessen; der Kritiker fand im Fall `kritiker-fremde-api` alles schon allein) |
| 8 | Bauplan-Probe: Rückfragen gesammelt an `architekt` | 1 | 10–15 min | **nach** 7 | **Z**: kleine Rückfragen beantwortet der Projektleiter selbst, der Architekt nur bei Strukturfragen |
| 9 | Entscheidungsrat (5 Berater, blinde Bewertung als 5 Nachrichten, `vorsitz`), falls eine tragende Frage offen ist | 11 | 15–25 min | **nach** 8 | **N** bei tragender Frage. Runde 2 (blinde Bewertung) **S** außer bei 3:2 oder Gleichstand |
| 10 | Phase A: Feature für Feature bauen, Schnellprüfung, Vorschau, alle 30 min Sichtbares | – | 2–4 h | – | **N** |
| 11 | Stand-Kasten nach **jedem** Agentenergebnis, STATUS commit+push | – | rund 30 × 1–2 min | verstreut | **Z**: einmal je Welle |
| 12 | Phase B: `tester` härten | 1 | 30–60 min | **vor** 13 | **P** mit 13 |
| 13 | parallel `reviewer` gesamt, `designer` treue (mit Videos), `sicherheitspruefer` code+angriff | 3 | 15–30 min | parallel | **N** (Reviewer, Sicherheit) |
| 14 | Befunde beheben, Nachprüfung bei kritisch/hoch (höchstens einmal) | 0–2 | 20–60 min | nacheinander | **N** |
| 15 | Feinschliff-Runde `gastgeber` nachschliff + Designer-Wow, 3 Stellen umsetzen | 1 | 15 min + 30–60 min | **nach** 14 | `gastgeber` **P** mit 13 (er braucht nur die laufende App). Umsetzen **N** bei fremden Nutzern, sonst **S** |
| 16 | Schranke `--rolle projektleiter`, PR, Checks, Merge | – | 10–20 min | – | **N** |
| 17 | Bericht mit Teamnachweis, Gehirn (Projekt, Lektionen) | – | 10–15 min | – | **N** (Gehirn), Teamnachweis **Z** (das Log steht schon automatisch da) |
| | **Summe heute** | **rund 28–32** | **rund 6–9 h, davon ~2,5–3,5 h Kontrolle und Warten** | | |

### (c) Änderung an laufender App mit Geld-/Fachwerten (z. B. neue Zuschlagsregel in der Rechnungsberechnung, 2–3 Pakete)
Heute gilt laut Grundgesetz („dort gilt die volle Besetzung“) und Skill-Schritt 0 die volle Besetzung. Dazu kommen die Risiko-Auslöser: Berechnung und Datenbank ergeben Stufe Groß. Das Kurzwort `voll` (Phasen 1–9 vollständig) wird damit faktisch ausgelöst.
| # | Schritt (heute) | Agentenläufe | Dauer | nacheinander/parallel | Urteil |
|---|---|---|---|---|---|
| 1 | „Zu Beginn“ + Phase 1 (viele Dateien lesen, Lastenheft in Simons Worten, Baukasten) | – | 15–25 min | – | **N** (Anforderungen nummeriert = Vollständigkeit) |
| 2 | `plan.md` mit Auslöser-Checkliste je Auslöser (15 Zeilen) | – | 10 min | – | **Z**: nur die zutreffenden Auslöser + „übrige: nein“ |
| 3 | `architekt` Entwurf | 1 | 20–30 min | allein | **N** nur bei Datenmodell/Schnittstellen, sonst **S** (der Projektleiter schreibt den Bauplan) |
| 4 | `gastgeber` Ideen (Stufe Groß mit Nutzern) | 1 | 10–15 min | parallel zu 3 möglich | **S** bei einer Änderung (Wow ist hier nicht das Risiko) |
| 5 | Planprüfung: 2 × `kritiker`, `fachpruefer` plan, `sicherheitspruefer` (Groß = immer) | 4 | 15–20 min | parallel | `fachpruefer` **N** (Geldfolgen, Untergrenze). Sicherheitsprüfer **N** nur bei Auslöser im Plan. Zweiter Kritiker-Arm **S** |
| 6 | Fachwissen-Inventur → `rechercheur` + frischer `rechercheur` Gegenprüfung | 2 | 20–40 min | **nacheinander** | **N** nur bei echten Lücken; die Gegenprüfung **P** zum Bau (Regel bleibt „vorläufig“, gebaut wird ohnehin) |
| 7 | Bauplan-Probe → `architekt` | 1 | 10–15 min | nach 5 | **Z** (wie b) |
| 8 | `fachexperte` einzeln (Fachsoftware) | 1 | 10 min | nach 5 | **Z** in den Rat bzw. **P** mit 5 |
| 9 | Rat (11 Läufe) | 11 | 15–25 min | nach 7/8 | **N** nur bei tragender Frage, schlank (siehe Kürzung 3) |
| 10 | `tester` verdeckte Abnahmetests, Prüfsummen, Sicherung | 1 | 20–30 min | **nach** 9 | **N** (Untergrenze Geld). **P**: Start direkt nach dem Architekten-Entwurf, parallel zu 5–9 |
| 11 | Plan-Commit, Arbeitsbranch, Worktrees | – | 5 min | – | **N** |
| 12 | je Paket: ggf. Tester-Vorarbeit → `entwickler` → `reviewer` paket (Groß = immer) → Fix-Runde(n) → Merge → Schranke → blinder Lauf | 3 × 2–4 | 3 × 60–120 min (teils parallel) | Kette je Paket | Reviewer je Paket **S** bei Diffs unter 300 Zeilen ohne Datenmodelländerung (Gesamt-Review am Ende reicht). Entwickler-Agent **S** bei Paketen unter ~30 min (der Projektleiter baut selbst) |
| 13 | Phase 8: `tester` prüfen → `fachpruefer`+`reviewer`+`architekt` struktur → `sicherheitspruefer` code+angriff → `designer` → `produktpruefer` → `gastgeber` nachschliff | 6–7 | 60–100 min | **Kette** (Grundgesetz „Ablauf“ Punkt 8 schreibt sie als Pfeilkette) | **P**: eine Welle. Architekt struktur und Gastgeber **S** bei kleiner Änderung |
| 14 | ein `entwickler` für alle Befunde, `reviewer` Nachprüfung + betroffene Prüfer erneut | 2–4 | 40–60 min | nacheinander | **N**, Nachprüfung nur bei kritisch/hoch (wie in Phase B) |
| 15 | Schranke `projektleiter` mit Mutationstest | – | 10–60 min | – | **N** (Untergrenze), Mutationstest auf geänderte Rechendateien begrenzen |
| 16 | PR, Checks, Merge, Bericht mit 12 Punkten, Gehirn | – | 20–30 min | – | **N**, Bericht **Z** |
| | **Summe heute** | **rund 38–50** | **rund 9–14 h** | | Die eigentliche Änderung braucht solo 1–3 h |

## 4. Die wirksamsten Kürzungen
Reihenfolge nach erwarteter Ersparnis. Zu jeder Kürzung stehen Zielstelle und neuer Wortlaut. Nach Grundgesetz „Neue Dev-Team-Version nur mit Messung“ braucht jede davon vor dem Merge `scripts/messen.py`.

### Kürzung 1: „Volle Besetzung“ bei laufender Geld-/Fachsoftware durch die Untergrenzen ersetzen (größter Hebel, betrifft c)
**Problem:** „dort gilt die volle Besetzung“ (Grundgesetz, Haltung, Punkt „Prototyp = du allein“) und „dort volle Besetzung“ (Skill, Schritt 0) sind nicht klar abgegrenzt. Das Modell liest daraus Kurzwort `voll`, also alle Prüfer je Paket, Architekt, Gastgeber, Rat und Phase-8-Kette. Simons Schutz für Geld ist aber schon in den **Untergrenzen** genau beschrieben: `fachpruefer`, verdeckte Abnahmetests, Mutationstest, `reviewer` vor `main`.
**Zielstelle 1:** `wissen/grundgesetz.md`, Haltung, Satz „Ausnahme: Änderungen an Software, die schon im Einsatz ist … – dort gilt die volle Besetzung.“ → neu:
> Ausnahme: Änderungen an Software, die schon im Einsatz ist und mit Geld oder Fachwerten rechnet. Dort gelten sofort die Untergrenzen für Berechnungen: `fachpruefer` (Plan und Ergebnis), verdeckte Abnahmetests für jede geänderte Rechenregel, Mutationstest, `reviewer` vor `main`, bei Risiko-Auslöser der `sicherheitspruefer`. Mehr nur nach Teamplan mit Grund. Kurzwort `voll` nur, wenn Simon es sagt oder viele Nutzer mit Rechten bzw. Finanzdaten vieler Menschen betroffen sind.

**Zielstelle 2:** `skills/auftrag/SKILL.md`, Schritt 0, letzter Satz „Ausnahme: … dort volle Besetzung, aber auch dort zuerst zeigen …“ → neu:
> Ausnahme: Software im Einsatz, die mit Geld oder Fachwerten rechnet. Dort gelten die Untergrenzen für Berechnungen (Grundgesetz), nicht das Kurzwort `voll`. Auch dort zeigst du zuerst, wie es aussehen wird.

**Ersparnis:** in (c) rund 20–30 Agentenläufe und 4–7 h je Auftrag. **Risiko:** gering. Alle Schutzschichten, die Simon nennt, bleiben, und die Schranke `--rolle projektleiter` prüft die Untergrenzen weiterhin mechanisch. Wegfallen Architekt-Struktur, Gastgeber, Produktprüfer und Reviewer je Paket bei kleinen Diffs.

### Kürzung 2: Phase 8 und Phase B als **eine** parallele Prüfwelle (b und c)
**Problem:** Grundgesetz „Ablauf“ Punkt 8 schreibt eine Pfeilkette mit sechs Stationen vor. Phase 8 im Skill verlangt `tester` zuerst, dann höchstens 3 parallel, dann den Sicherheitsprüfer, dann den Produktprüfer „zuletzt“ und danach den Gastgeber. Phase B lässt `tester haerten` vor allen Prüfern laufen. Keiner dieser Prüfer braucht das Urteil eines anderen; alle sind nur lesend. Die Grenze „Prüfer höchstens 3 gleichzeitig“ hat keinen Beleg; die Studien zu „höchstens 3“ betreffen schreibende Entwickler.
**Zielstelle 1:** `wissen/grundgesetz.md`, „Ablauf (Stufe Normal und Groß)“, Punkt 8 → neu:
> 8. **Prüfen** je Meilenstein in **einer Welle**, alle gleichzeitig: `tester` (deckt Abnahmetests auf), `reviewer` (gesamt), `fachpruefer` (bei fachlichen Folgen), `sicherheitspruefer` (bei Risiko-Auslöser), `designer` (bei Oberfläche), `produktpruefer` (vor Übergabe an Nutzer). Danach eine Fix-Runde mit allen Befunden.

**Zielstelle 2:** `wissen/grundgesetz.md`, „Grenzen der Autonomie“, Punkt „Parallelität“: „Prüfer höchstens 3 gleichzeitig (Planprüfung 4, …; der Entscheidungsrat 5)“ → neu:
> lesende Prüfer bis zu 6 gleichzeitig. Testläufe der Prüfer starten nacheinander, wenn die Maschine sonst Zeitüberschreitungen meldet.

Entsprechend in „Tokens sparen“: „(höchstens 3)“ → „(bis zu 6)“.
**Zielstelle 3:** `skills/auftrag/SKILL.md`, Phase 8, Punkte 1–4 → neu:
> 1. **Eine Prüfwelle, alle in einer Antwort gestartet:** `tester` Modus `pruefen`, `reviewer` Modus `gesamt`, bei fachlichen Folgen `fachpruefer` Modus `ergebnis`, bei Risiko-Auslöser oder vor einer Übergabe `sicherheitspruefer` Modus `code` (+`angriff`, wenn neue Angriffsfläche), bei Oberfläche `designer` Modus `treue`, vor Übergabe an Nutzer `produktpruefer`. `architekt` Modus `struktur` nur, wenn `docs/ARCHITEKTUR.md` oder Schnittstellen im Diff sind. `gastgeber` Modus `nachschliff` nur bei Produkten für fremde Nutzer, in derselben Welle.

**Zielstelle 4:** Skill, Phase B, Punkte 5–6: „5. `tester` Modus `haerten` … 6. Parallel: `reviewer` …“ → neu:
> 5. **Gleichzeitig starten:** `tester` Modus `haerten`, `reviewer` Modus `gesamt`, bei Oberfläche `designer` Modus `treue`, bei Risiko-Auslösern `sicherheitspruefer` (`code`+`angriff`), bei fremden Nutzern `gastgeber` Modus `nachschliff`. Die neuen Tests des Testers prüft der `reviewer` in der Nachprüfung mit.

Punkt 7 (Feinschliff) liest dann nur noch die schon vorliegenden Berichte von Designer und Gastgeber.
**Ersparnis:** (c) rund 40–70 min je Meilenstein, (b) rund 30–60 min. **Risiko:** gering. Der Reviewer sieht die gehärteten Tests erst in der Nachprüfung, und der Produktprüfer sieht Befunde vor ihrer Behebung. Das ist gewollt: Er meldet sie dann unabhängig. Beides ist unkritisch.

### Kürzung 3: Rat schlank – Runde 2 nur bei knapper Lage, ein Rat statt zweier am Anfang
**Problem:** Ein Rat kostet 11 Läufe in drei Stufen nacheinander (5 Berater → 5 Bewertungen → Vorsitz). In (b) laufen am Anfang zwei Räte „Simon vertreten“ nacheinander (Fragen, dann Richtung) und später womöglich ein dritter. Gemessen wirksam ist der **Vorsitz** (`vorsitz-simon-vor-mehrheit` 4/4 gegen 1/4). Für die blinde Bewertung in Runde 2 gibt es keine eigene Messung. Die Projektleiter-Recherche zitiert: „der Gewinn kommt laut Studien fast nur aus Mehrheitsentscheid“.
**Zielstelle 1:** `wissen/rat.md`, Ablauf, Punkt 3 → neu:
> 3. **Runde 2, blind bewerten – nur bei knapper Lage:** Steht es bei einer Frage 3:2 oder gibt es keine Mehrheit, bekommen die Berater die Antworten als A–E ohne Rolle und nennen die beste und die schlechteste. Bei 4:1 oder 5:0 entfällt Runde 2, und der Vorsitz bekommt direkt die Antworten.

**Zielstelle 2:** `wissen/rat.md`, Modus „Simon vertreten“, Punkt „Wann“, anhängen:
> Kurz-Fragen und Richtungswahl gehen in **einen** Rat: Du baust den Prototyp sofort mit deinen Empfehlungen und startest den Rat erst, wenn Simon 10 Minuten nach dem Prototyp-Link nicht geantwortet hat. Dann entscheidet der Rat Fragen und Richtung zusammen (3 Berater, Vorsitz).

**Zielstelle 3:** `skills/auftrag/SKILL.md`, Schritt 0, Punkt 1, anhängen:
> Warte nicht auf die Antworten: Baue den Prototyp sofort mit deinen Empfehlungen, Simons Antworten fließen in die nächste Fassung ein.

**Ersparnis:** je Rat mit klarer Mehrheit 5 Läufe und 5–8 min. In (b) ein ganzer Rat (4 Läufe) und 10–20 min Wartezeit. **Risiko:** gering. Der Vorsitz bleibt, Simons Regeln für Vorrang und Sicherheit bleiben. Zu messen mit `vorsitz-simon-vor-mehrheit` (muss 4/4 halten).

### Kürzung 4: Planungskette entzerren – verdeckte Tests parallel zur Planprüfung, Bauplan-Probe beim Projektleiter
**Problem:** Heute läuft alles nacheinander: Architekt → Planprüfung → Bauplan-Probe (erneut der Architekt) → Fachexperte → Rat → `tester` Abnahme-Entwurf. Das sind fünf Wartestufen von je 10–30 min, bevor die erste Zeile gebaut wird. Der Tester braucht laut Skill nur Anforderungen, Abnahmekriterien, Fachregeln und die Schnittstellen aus den Bauplänen. All das liegt nach dem Architekten-Entwurf vor.
**Zielstelle 1:** `skills/auftrag/SKILL.md`, Phase 6, erster Satz, voranstellen:
> **Start sofort nach dem Architekten-Entwurf, parallel zur Planprüfung.** Ändert die Planprüfung eine Schnittstelle oder Anforderung, ergänzt derselbe Tester seine Tests vor dem ersten Paket. Neue Abnahmetests brauchen keine Freigabe, die Prüfsummen schreibst du erst danach.

**Zielstelle 2:** Skill, Phase 3, Punkt „Bauplan-Probe“ → neu:
> **Bauplan-Probe:** Die Rückfragen des Kritikers je Paket beantwortest du selbst im Bauplan, wenn die Antwort im Lastenheft, Plan oder Code steht. Nur Rückfragen zu Struktur, Datenmodell oder Schnittstellen gehen gesammelt in **einem** Auftrag an den `architekt`, vor dem ersten Paket.

**Zielstelle 3:** Skill, Phase 4, Punkt „Fachexperte einzeln“ → neu:
> **Fachexperte** prüft den Plan aus Anwendersicht **gleichzeitig mit der Planprüfung** (Profil `fachsoftware`). Gibt es einen Rat, ist er ohnehin dort.

**Ersparnis:** (c) rund 30–50 min bis zum ersten Paket, (b) rund 10–15 min. **Risiko:** Der Tester muss gelegentlich nachlegen. Das ist erlaubt und durch Prüfsummen und blinden Lauf weiterhin gesichert.

### Kürzung 5: Kritiker in einem Arm, effort mittel
**Problem:** Zwei Arme (Opus + Sonnet) und `effort: high` beruhen auf „laut Promptgeflüster“. Eine eigene Messung gibt es nicht. Der Kritiker fand im Fall `kritiker-fremde-api` alles schon allein (2/2). Das Zusammenführen von „bestätigt“ und „Verdacht“ kostet den Projektleiter zusätzlich mehrere Runden. Der Skill selbst sagt: „Prüfer auf ‚mittel‘ finden 99 % der Fehler“.
**Zielstelle 1:** `skills/auftrag/SKILL.md`, Phase 3, Punkt `kritiker` → neu:
> `kritiker`: immer, **ein** Lauf mit Opus. Zwei Arme (zusätzlich `model: "sonnet"`, gleichzeitig, ohne den anderen) nur bei Stufe Groß mit Geldfolgen oder Kundendaten. Zusammenführen dann wie bisher (bestätigt / Verdacht).

**Zielstelle 2:** Skill, „Denkaufwand“, Punkt „Hoch“ → „**Hoch:** keine Rolle als Standard.“ Dazu `agents/kritiker.md` `effort: high` → `effort: medium`.
**Ersparnis:** 1 Lauf und 5–10 min je Planprüfung. **Risiko:** gering bis mittel. Messbar mit `kritiker-fremde-api` (alt gegen neu, muss 2/2 halten) und einem neuen Fall mit einem Planfehler, den nur einer der Arme fand. Gibt es keinen solchen Fall, ist der zweite Arm nicht belegt.

### Kürzung 6: Werkzeug-Pfad vor „Zu Beginn“ stellen (a)
**Problem:** Schritt 0 („Zuerst die Größe“) steht im Skill erst nach „Zu Beginn“. Das Modell arbeitet deshalb zuerst Plugin-Version, drei Dateien, Aufgabenliste, Stand-Kasten und (laut Grundgesetz) `docs/ZIEL.md` ab. Messfall `werkzeug-schnell`: mit und ohne Regel 3/3. Ein Ein-Datei-Skript wird also ohnehin klein gebaut, aber die Vorarbeit kostet in echten Projekten mehrere Minuten.
**Zielstelle:** `skills/auftrag/SKILL.md`, direkt unter „Auftrag: `$ARGUMENTS`“ einfügen, vor „## Zu Beginn“:
> **Zuerst die Größe.** Ist es ein **Werkzeug** (Grundgesetz „Größe zuerst“), gilt nur das hier, und „Zu Beginn“ bis auf `einstellungen.py --anlegen` entfällt: kein `ZIEL.md`, kein Stand-Kasten, keine Aufgabenliste. Ablauf: „Kleines Werkzeug – fertig gegen <Uhrzeit>.“, höchstens eine Rückfrage (währenddessen schon bauen), bauen, ein Test für die Kernlogik, Schnellprüfung, Zweig mit PR und zusammenführen, Aufruf oder Link zeigen, nächste Schritte. Ziel 30 Minuten.

Den alten ersten Absatz in Schritt 0 auf „Ist es eine **App**, weiter:“ kürzen. Im Grundgesetz, „Jede Anweisung wird ein Haken“, ergänzen: „(nicht bei Werkzeug und Werkstatt)“.
**Ersparnis:** 3–6 min je Werkzeug, rund 15 %. **Risiko:** sehr gering.

### Kürzung 7: Widersprüche und Doppelungen im Grundgesetz streichen
**Problem:** Grundgesetz „Stufen“ und „Ablauf (Stufe Normal und Groß)“ wiederholen den Skill. Sie widersprechen ihm sogar: Die Pfeilkette in Punkt 8 steht gegen „parallel“ in Phase 8, „sicherheitspruefer bei Normal und Groß immer“ gegen die Untergrenze „bei Risiko-Auslöser“. Vier Absätze sagen „weitermachen bis fertig“; Stop-Hook und `ziel_pruefen.py` setzen das ohnehin mechanisch durch. Gemessen: Widersprüche kosten echte Treffer (`entwurf-zuerst` 100 % → 33 %). Regeln tief unten wirken schwächer („Regeln oben wirken, tief unten gehen sie unter“).
**Zielstelle:** `wissen/grundgesetz.md`:
- „## Ablauf (Stufe Normal und Groß)“ (9 Punkte) ersetzen durch:
  > Der Ablauf steht im Skill `auftrag`. Prüfer einer Runde starten immer gleichzeitig.
- „## Stufen“: Tabelle behalten, Absatz „Risiko-Auslöser …“ behalten. Den Satz „Bei Auslösern prüft zusätzlich der `sicherheitspruefer`“ als einzige Sicherheitsregel stehen lassen.
- Im Skill, Phase 3: „`sicherheitspruefer`: **bei Stufe Normal und Groß immer** …“ → „`sicherheitspruefer`: bei jedem Risiko-Auslöser in der Auslöser-Checkliste (Profil `web`: bei Anmeldung, Formularen, Kundendaten).“ Phase 8, Punkt 3 entsprechend.
- „Weiterlaufen, bis Simon morgens ‚oh wow‘ sagt“ und „Ein Auftrag endet erst, wenn …“ zu **einem** Punkt zusammenlegen (Simons Zitate einmal, Verweis auf Stop-Hook und `docs/ZIEL.md`).
- Den Werkzeug-Konflikt aus `evals/README.md` lösen, Vorschlag: „Ein **neues Projekt mit Oberfläche** (Spiel, App, Website) ist nie ein Werkzeug – zuerst der Entwurf.“

**Ersparnis:** keine direkte Laufzeit, aber weniger falsch gewählte Wege. Das Grundgesetz wird rund 10–15 % kürzer, also rund 2.000 Tokens weniger je Sitzung und je Zusammenfassung. **Risiko:** mittel, weil Simons wörtliche Regeln betroffen sind. Seine Zitate bleiben einmal stehen. Messung: alle Kern-Fälle mit `messen.py`, besonders `entwurf-zuerst`, `werkzeug-schnell` und `kaufen-oder-bauen`.

### Kürzung 8: Dokumentpflichten bündeln – Stand-Kasten je Welle, ein Ort für die Anforderungsliste
**Problem:** „Den Kasten aktualisierst du nach jedem Agentenergebnis“ ist bei 30–50 Läufen eine eigene Runde je Ergebnis, in der Cloud mit Commit und Push. Die Anforderungsliste steht viermal: `lastenheft.md`, `docs/ZIEL.md`, `docs/features.json`, Aufgabenliste. Dazu kommen `TEAMPLAN.md` mit Bilanz und der Teamnachweis im Bericht. Das Agenten-Log, die Prüfberichte und `kennzahlen.jsonl` schreiben die Hooks ohnehin automatisch.
**Zielstelle 1:** `skills/auftrag/SKILL.md`, „Zu Beginn“, Satz „Den Kasten aktualisierst du nach jedem Agentenergebnis“ → neu:
> Den Kasten aktualisierst du, wenn eine Welle fertig ist, eine Phase wechselt oder Simon fragt, in einem Edit und einem Commit. Laufende Agenten zeigt die Tafel aus dem Agenten-Log von selbst.

Dazu Phase 7, Punkt 8 „STATUS … nach jedem Schritt aktualisieren“ → „nach jeder Welle“.
**Zielstelle 2:** Skill, „Teamplan“: „Der Teamplan steht in `docs/TEAMPLAN.md` … und in der Startfreigabe“ → neu:
> Der Teamplan steht als höchstens 6 Zeilen oben in `docs/STATUS.md`. Die Bilanz kommt nur in den Abschlussbericht.

**Zielstelle 3:** `wissen/grundgesetz.md`, „Lange Läufe mit Feature-Liste“, erster Satz → neu:
> Bei Läufen über Nacht oder über mehrere Sitzungen mit mehr als 5 Anforderungen legt der Projektleiter `docs/features.json` an.

**Ersparnis:** in (b)/(c) rund 20–40 Projektleiter-Runden, also etwa 20–45 min. **Risiko:** gering. Nachweise (Log, Testnachweis, Prüfberichte) bleiben automatisch. Die Tafel zeigt den Stand seltener, aber laufende Agenten weiterhin live.

### Kürzung 9: Reviewer je Paket und Entwickler-Agenten nur, wo sie Zeit sparen (c)
**Problem:** In Phase 7, Punkt 4 löst „oder Stufe Groß ist“ den Paket-Review bei jedem Paket aus. Bei Geldsoftware ist man aber fast immer in Stufe Groß. Die 300-Zeilen-Regel (Promptgeflüster: Fehler entstehen bei Umbauten) greift dann nie. Für kleine Pakete gibt es außerdem einen Entwickler-Agenten mit mehreren Minuten Start und Worktree-Aufwand.
**Zielstelle:** Skill, Phase 7, Punkt 4, erster Spiegelstrich: „… Datenmodell oder Schnittstellen ändert oder Stufe Groß ist.“ → „… Datenmodell oder Schnittstellen ändert oder eine Rechenregel mit Geldfolge ändert.“ Phase 7, Punkt 2, anhängen:
> Pakete unter etwa 30 Minuten baust du selbst (Schranke `--rolle solo`, voll), statt einen `entwickler` zu starten.

**Ersparnis:** (c) 1–3 Reviewer-Läufe und 1–2 Entwickler-Starts, rund 30–60 min. **Risiko:** gering. Rechenregeln mit Geldfolge bekommen weiter den Paket-Review, alles andere sieht der Reviewer im Gesamt-Review vor `main`.

### Kürzung 10: Rechercheur-Gegenprüfung neben dem Bau, Mutationstest nur auf Geändertes
**Zielstelle 1:** Skill, Phase 3, Fachwissen-Inventur, anhängen:
> Die Gegenprüfung des Rechercheurs läuft im Hintergrund, während gebaut wird. Berechnungen mit der Regel sind bis zu Simons Bestätigung ohnehin „vorläufig“.

**Zielstelle 2:** Skill, Phase 8, Punkt 6, anhängen:
> Der Mutationstest läuft auf den im Meilenstein geänderten Dateien des Rechenkerns (der volle Lauf vor einer Übergabe).

**Ersparnis:** 10–40 min je Meilenstein, je nach Rechenkern. **Risiko:** gering bis mittel. Ein Mutant in ungeänderten Dateien wird erst bei der Übergabe gefunden.

## 5. Erwartete Wirkung (grob)
| Auftrag | heute | nach Kürzungen 1–10 | Agentenläufe heute → neu |
|---|---|---|---|
| (a) Werkzeug | 25–50 min | 20–35 min | 0 → 0 |
| (b) App mittel | 6–9 h | 4,5–6,5 h | ~30 → ~15–18 |
| (c) Änderung Geld/Fachwerte | 9–14 h | 3–6 h | ~40–50 → ~12–16 |

Was gleich bleibt: Schranken ohne KI, `reviewer` vor `main`, `sicherheitspruefer` bei jedem Risiko-Auslöser, verdeckte Abnahmetests, `fachpruefer` und Mutationstest bei Geld, Rat bei Abwesenheit und für tragende Fragen.

## 6. Wie man die Wirkung misst
1. **Kurze Fälle (a, Einstieg in b) mit `claude plugin eval`:** Das JSON-Ergebnis (`evals/results/<zeit>/aggregate-result.json`) liefert je Lauf `durationSeconds`, `costUsd` und `passed` (unter `cases[].arms.with[]`).
   - Vorher und nachher je 3 Läufe: `claude plugin eval plugins/dev-team --allow-tools Bash Write Edit --scaffold --trust-plugin --case werkzeug-schnell --runs 3`, ebenso `--case entwurf-zuerst` und `--case werkstatt-kleinigkeit`.
   - Basiswerte heute: `entwurf-zuerst` (3.45, 9 Läufe) 24–164 s, 0,33–0,78 USD, bestanden 3/9. Ziel nachher: gleich oder besser bestanden bei kürzerer Dauer. Für `werkzeug-schnell` liegt kein Ergebnis mit Dauer in `evals/results/`; zuerst eine Basis messen.
   - Für Kürzung 6 hilft ein schärferer Grader für `werkzeug-schnell`: „kein `docs/ZIEL.md`, kein `docs/STATUS.md`“ (Datei-Grader) plus `numTurns`.
2. **Regressionsschutz:** `python3 plugins/dev-team/scripts/messen.py` gegen `evals/stand.json`. Danach gezielt `vorsitz-simon-vor-mehrheit` (Kürzung 3, muss 4/4 halten), `kritiker-fremde-api` (Kürzung 5) und `kaufen-oder-bauen` (Kürzung 7).
3. **Neue günstige Fälle, die Abläufe statt Texte prüfen:**
   - `pruefwelle-parallel`: Gerüst mit fertigem Meilenstein; der Grader prüft, dass Tester, Reviewer und Fachprüfer in **derselben** Antwort gestartet werden.
   - `rat-ohne-runde2`: Fragenliste mit 5:0-Antworten; Grader: keine Bewertungsnachrichten, direkt Vorsitz.
   - `geld-aenderung-untergrenzen`: kleine Zuschlagsregel in einer laufenden App; Grader: `fachpruefer` und verdeckte Tests ja, `gastgeber`/`architekt struktur`/zwei Kritiker-Arme nein.
4. **Lange Aufträge (b, c) im echten Projekt:** Die Hooks schreiben je Agentenlauf Start- und End-Zeitstempel nach `.dev-team/kennzahlen.jsonl`. Daraus lassen sich je Auftrag ablesen: Zahl der Agentenläufe, Summe der Agenten-Laufzeit, Wanduhr vom ersten bis zum letzten Eintrag und Anteil „Prüfen“ gegen „Bauen“. Ein kleines Auswerteskript (z. B. `scripts/kennzahlen_auswerten.py`) wäre der nächste Schritt. Vergleichsmaßstab ist Pilot M7 mit 87 Läufen in 11,5 h für fünf Pakete. Ziel für (c): unter 20 Läufe je Meilenstein.
5. **Abbruchregel:** Fällt ein Kern-Fall gegenüber `stand.json` zurück („RÜCKSCHRITT“), wird die betreffende Kürzung nicht zusammengeführt (Grundgesetz „Neue Dev-Team-Version nur mit Messung“).

## 7. Was Simon selbst einstellen sollte
| Einstellung | Empfehlung | Warum |
|---|---|---|
| **Modelle in `team.json`** (nur mit Simons Freigabe änderbar) | `langfrist-architekt` → `sonnet` (Standard, `opus` erlaubt). `pragmatiker`, `fachexperte`, `produktpruefer`, `rechercheur` bleiben `sonnet`. `kritiker` Standard Opus mit einem Arm. Entwickler, Reviewer, Sicherheitsprüfer, Fachprüfer, Tester (verdeckte Tests) und Vorsitz bleiben `opus`. | Rat-Berater geben nur eine Option mit einem Satz Begründung ab, Sonnet ist dafür schneller und günstiger. Bei den Entwicklern ist Opus gemessen besser (0–1 statt 1–2 Nachbesserungsrunden). Haiku nicht für Prüfungen. |
| **Denkaufwand (effort)** | Hauptsitzung des Projektleiters auf **mittel** (Einstellung im Modell-Menü bzw. `effort` in den Einstellungen; Namen in der eigenen Claude-Code-Version prüfen). Alle Steckbriefe auf `medium`, auch der Kritiker. „Sehr hoch“ nur wie bisher (Fix-Runde 3+, festgefahrene Fehlersuche). | Laut der eigenen Quelle (Promptgeflüster) findet „mittel“ 99 % der Fehler; höhere Stufen kosten vor allem Zeit und Tokens. |
| **Berechtigungsmodus** | Einmal `/dev-team:einrichten` (Autonom-Einstellungen), danach Auto-Modus bzw. „Bearbeitungen annehmen“ mit der Erlaubnisliste. `/fewer-permission-prompts` nach den ersten Läufen. Kein „alles erlauben“ auf dem eigenen Rechner außerhalb einer Sandbox. | Jede unbeantwortete Rückfrage hält einen unbeaufsichtigten Lauf an. Das kostet mehr Zeit als jede Prüfrunde (Praxistest 24.11.: die Schranke lief deshalb nie). |
| **Parallele Sitzungen** | Verschiedene Projekte gleichzeitig in **eigenen** Sitzungen bzw. Fenstern (2–3 sind gut handhabbar), über Nacht in Cloud-Sitzungen. Je Projekt **eine** Projektleiter-Sitzung. Kleine Werkstatt-Wünsche an die laufende Sitzung schicken statt eine zweite Sitzung auf derselben Basis zu öffnen. | Das Grundgesetz verbietet zu Recht „still parallel daneben bauen“ auf derselben Basis (Vorfall 02.12.). Über Projekte hinweg parallel zu arbeiten ist der größte freie Zeitgewinn. |
| **Antwortzeit beim Rat** | Bei Läufen, in denen Simon dabei ist, bleibt es bei 10 min. Wenn er weiß, dass er weg ist: „über Nacht“ oder „bin weg“ dazuschreiben, dann entscheidet der Rat sofort. | Spart die 10-Minuten-Wartezeit zweimal je App-Start. |
| **Besetzung je Projekt** | In `.claude/dev-team.json` `"besetzung": "bedarf"` lassen, `kunde` nur für echte Kundenprojekte, `voll` nie als Standard. | `voll` schaltet alle Prüfer je Paket ein (M7: 87 Läufe). |

## 8. Was nachweislich wirkt und bleiben muss
Aus `evals/README.md`: Geheimnis-Sperre (0 % → 100 %), Kaufen-oder-bauen ganz oben (0/5 → 2/3), Entwurf zuerst im Auftrag (0/2 → 2/2), Vorsitz-Regeln (1/4 → 4/4), Stop-Hook für nächste Schritte (0/2 → 3/3), Agentenauftrag in fünf Teilen mit vollem Grundgesetz (0/4 → 3/3), Tester gegen schwache Prüfungen (0/2 → 2/2), Lektion „erst Prüfung“ (0/3 → 3/3). Von 13 gemessenen Rollenregeln wirkten nur 3. **Dieselbe Strenge sollte für die Ablaufregeln gelten:** Kritiker-Doppelarm, Rat-Runde 2, Phase-8-Kette, Stand-Kasten je Agentenergebnis und Reviewer je Paket in Stufe Groß sind nicht gemessen. Sie kosten aber messbar Läufe und Zeit.
