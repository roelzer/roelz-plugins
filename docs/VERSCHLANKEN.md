# Verschlanken nach Zahlen (Phase C) – Bestandsaufnahme Dev-Team

Stand 05.12.2026, Dev-Team 3.61.0 → 3.62.0. Anlass: Audit vom 05.12.2026 (`docs/AUDIT-2026-12-05.md`, Einfachheit 3/10: „22 Agenten, 23 Skills, 36 Hooks, über 500 KB Regeltext; 10 von 13 neuen Regeln wirkten nicht“).

## Kurz gesagt

- **Genutzt wird ein kleiner Kern.** In den 17 Dev-Team-Läufen des großen Vergleichs liefen nur 5 von 22 Agenten (`reviewer` in 14 Läufen, `sicherheitspruefer` 4, `website-kritiker` 3, `tester` 3, `fachpruefer` 3) und nur 2 von 23 Skills (`auftrag` in allen 17, `website` in 3). 17 Agenten und 21 Skills liefen kein einziges Mal.
- **Der Nutzen kommt aus „ein frischer Prüfer nach dem Bauen“.** Schwere Fehler laut verdeckter Abnahme: ohne Plugin 15, ohne Plugin mit Prüf-Prompt (ein einziger Prüf-Subagent) 7, Dev-Team 5. Kosten: 10,73 $ / 31,95 $ / 47,37 $. Der Mehrwert des Plugins über einen guten Prüf-Prompt sind also 2 schwere Fehler weniger in 17 Läufen bei rund 50 % mehr Kosten. Das ist klein und bei 3 Läufen je Auftrag nicht sicher von Zufall zu trennen.
- **Für die meisten Rollen gibt es keinen Beleg – weder dafür noch dagegen.** Sie werden nur in den Wegen `kunde` und `voll` gerufen, und diese Wege sind nie gegen den Weg `bedarf`/Leicht gemessen worden. „Streichen“ wäre deshalb genauso geraten wie „behalten“. Der richtige nächste Schritt ist eine Messung (Abschnitt 6), keine Streichliste.
- **Die Zahl „36 Hooks“ im Audit ist ein Zählfehler.** `hooks.json` hat 18 Einträge (14 Skripte); gezählt wurden die Zeilen mit `"command"`, und jeder Eintrag hat zwei davon (`"type": "command"` und `"command": …`). Einer der 18 gab nie etwas aus und ist jetzt entfernt (17).
- **Tote Dateien gibt es kaum.** Jedes Skript, jede Vorlage und jede Wissensdatei hat mindestens einen Aufrufer (Prüfung mit `grep` über das ganze Repo, Abschnitt 5). Sicher kürzbar war deshalb wenig: ein leerer Hook, ein veralteter Verweis, veraltete Stellen in der Anleitung.

## 1. Datengrundlage und Grenzen

| Quelle | Was sie zeigt |
|---|---|
| Großer Vergleich, Zweig `claude/vergleich-gross`, `pilot-auswertung/VERGLEICH.md` | 49 Läufe (16 ohne Plugin, 16 ohne Plugin + Prüf-Prompt, 17 Dev-Team 3.58.2), 5 kleine Aufträge a1–a5, verdeckte Abnahme vor dem ersten Lauf eingefroren |
| `pilot-auswertung/vergleich/laeufe/*/*/*/trace.jsonl` und `meta.json` | welche Agenten (`Agent`/`Task` mit `subagent_type`) und Skills (`Skill`) je Lauf liefen; ausgewertet mit einem Skript über alle 49 Spuren |
| `pilot-auswertung/BERICHT.md` | Pilot Runde 1 und 2 (je 1 Lauf je Arm, Dev-Team 3.48/3.49) |
| `plugins/dev-team/evals/README.md` | Messtabelle der Einzelfälle (meist 1–4 Läufe je Fall, alt gegen neu) |

Grenzen, ehrlich:
- Alle Vergleichsaufträge sind **klein** (1–20 Minuten). Das Dev-Team wählte dort immer den Weg Leicht/`bedarf`. Über die Rollen der Wege `kunde` und `voll` sagt der Vergleich deshalb **nichts** – weder Nutzen noch Schaden.
- Hook-Ausführungen stehen in den Spuren nur für den Sitzungsstart. Ob Wächter, Sperren oder Kontext-Wächter in einem Lauf eingegriffen haben, ist nicht sichtbar; einzige Ausnahme: der Stopp-Hook „nächste Schritte“ hat in 2 Läufen nachgefordert.
- `/dev-team:auftrag` wurde als Eingabe-Befehl gestartet, nicht über das Skill-Werkzeug; er zählt trotzdem als genutzt (17/17).
- Messfälle in `evals/` laufen meist mit 1–4 Läufen. „Belegt“ heißt hier: alt gegen neu mit klarer Richtung; „kein Unterschied“ heißt: das Modell kann es auch ohne die Regel.

## 2. Zahlen vorher / nachher

| Größe | vorher (3.61.0) | nachher (3.62.0) |
|---|---|---|
| Agenten | 22 (237.890 Zeichen) | 22 (237.890) |
| Skills | 23 (`SKILL.md` 221.532 Zeichen; mit Abschnitts-Dateien 283.275) | 23 (unverändert) |
| Hooks (Einträge in `hooks.json`) | 18 (14 Skripte; das Audit zählte 36) | **17** |
| Regeltext Agenten + Skills + `wissen/` | 670.803 Zeichen | 670.814 (+11: Verweis korrigiert) |
| dazu Fachwissen `fach/*/` (nur bei Fach-Aufträgen gelesen) | 307.960 Zeichen | unverändert |
| Start-Kontext: Name + Beschreibung aller Agenten und aufrufbaren Skills | 12.698 Zeichen (~3.970 Tokens bei 3,2 Zeichen je Token) | unverändert |
| Start-Kontext: Grundgesetz-Kern in 2 Teilen (Cloud-Sitzung) | 14.554 Zeichen (~4.550 Tokens) | unverändert |
| Start-Kontext: Sitzungsstart-Hinweise | je nach Projekt ~3.000 Zeichen (~950 Tokens) | unverändert |
| **Start-Tokens zusammen** | **~9.450** | **~9.450** |
| Hook-Prozesse beim Sitzungsstart | 4 | 3 |

Die Start-Tokens ändern sich nicht: Der entfernte Hook gab nie etwas aus. Spürbar kleiner wird das Dev-Team erst mit den Vorschlägen in Abschnitt 6 – und die brauchen vorher eine Messung.

## 3. Agenten (22)

Spalte „Vergleich“: in wie vielen der 17 Dev-Team-Läufe der Agent mindestens einmal lief. „Zeichen“: Größe der Agentendatei.

| Agent | Zeichen | Vergleich | Messfall | Ergebnis |
|---|---|---|---|---|
| `reviewer` | 17.216 | **14/17** | `reviewer-fehlerklasse` neu 3/3 gegen alt 2/3 (Tendenz); `leicht-reviewer` 2/2 gegen 0/2; Vergleich a1: 0 schwere Fehler gegen 1,0 ohne Plugin (Formel-Export), a5: 0 gegen 2,0; Pilot: fand den Kodierungsfehler, den „ohne“ ausgeliefert hat | **behalten** – der einzige Agent mit klarem Beleg |
| `sicherheitspruefer` | 17.340 | 4/17 (nur a2) | `sicherheit-falsches-objekt`: alt 2/2 = neu 2/2 (kann er schon); Vergleich a2: 0 schwere Fehler in **allen** drei Armen, also kein Unterschied messbar; Pilot: im Arm mit Prüf-Prompt fand ein Sicherheits-Subagent die XSS-Lücke, die „ohne“ hatte | **behalten** (Pflicht-Prüfer laut Audit-Kern; Beleg nur aus dem Pilot, 1 Lauf) |
| `tester` | 16.273 | 3/17 (nur a5) | `tester-grenzen`: „keine schwachen Prüfungen“ neu 2/2 gegen alt 0/2; `betriebsprobe` 3/3 (ohne Vergleichsarm). Vergleich a5: die Läufe mit Tester bestanden 2/3, der Lauf ohne Tester 1/1; der Prüf-Prompt-Arm ohne Tester 4/4 | behalten, **Nutzen im Leicht-Weg unklar** – a5 zeigt keinen Vorteil gegenüber einem einzigen Prüfer |
| `fachpruefer` | 8.309 | 3/17 (nur a5) | `fachpruefer-gleicher-irrtum`: alt 2/2 = neu 2/2. Vergleich: in a3 (Fachberechnung Druckverlust) **nicht** gerufen – dort blieb der schwere Fehler „1.000 als 1 gelesen“ in 2 von 3 Läufen | **unklar (Messung nötig)** |
| `website-kritiker` | 10.997 | 3/17 (a4, 7 Aufrufe) | `website-*`-Fälle (21); Vergleich a4 mit 3.58: 0/3 bestanden, Beschwerderecht in der Datenschutzerklärung fehlte trotz 2–3 Kritiker-Läufen je Lauf; behoben in 3.61 durch Checkliste und Skript `recht.mjs`, nicht durch den Kritiker | behalten (Fach-Prüfer, viele Fälle), aber: seine Wirkung ist nicht von der des Skills getrennt gemessen |
| `ci-kritiker` | 10.857 | 0 | `ci-*`-Fälle (10; vorher 3 grün, nachher ohne Rückschritt) | behalten (Fach-Prüfer, Fälle vorhanden) |
| `ci-blindtest` | 3.834 | 0 | in den `ci-*`-Fällen mit enthalten | **zusammenlegen-Kandidat** mit `ci-kritiker` (zwei Prüfer für ein Fach) – Messung nötig |
| `spiele-pruefer` | 6.295 | 0 | `spiel-*`-Fälle (20) | behalten (Fach-Prüfer, Fälle vorhanden) |
| `video-kritiker` | 4.768 | 0 | `video-*`-Fälle (14) liefen **nie** (HyperFrames fehlt in der Messumgebung), nur Unit-Tests | **streichen-Kandidat bzw. auslagern**, solange Video „zurückgestellt“ ist – unklar, nie gemessen |
| `entwickler` | 19.329 | 0 | `entwickler-fehlerweg` 2/2 nur über einen Ersatz-Agenten (startet im Messwerkzeug nicht); im Leicht-Weg baut der Projektleiter selbst | **unklar (Messung nötig)** – zentrale Rolle der Wege `kunde`/`voll`, Nutzen gegen „Projektleiter baut selbst“ nie gemessen |
| `architekt` | 18.648 | 0 | `architekt-doku-drift`: alt 2/2 = neu 2/2; Pilot: „übrige Rollen ohne messbaren Zusatznutzen“ | **unklar (Messung nötig)** |
| `designer` | 15.971 | 0 | `designer-token-treue`: alt 2/2 (kann er schon) | **unklar (Messung nötig)** |
| `kritiker` | 9.988 | 0 | `kritiker-fremde-api`: alt 2/2 (Regel entfernt) | **unklar (Messung nötig)** |
| `gastgeber` | 10.032 | 0 | `gastgeber-beispieldaten` neu 2/2 gegen 1/2 (leichte Tendenz) | **unklar (Messung nötig)** |
| `produktpruefer` | 9.341 | 0 | `produktpruefer-erfolgsmeldung` neu 2/4 gegen alt 3/4 (Regel entfernt) | **unklar (Messung nötig)** |
| `rechercheur` | 10.759 | 0 | `rechercheur-nicht-glaetten`: kein Unterschied; „Rechercheur-Regeln bleiben ungemessen“ | **zusammenlegen-Kandidat** mit dem Plugin `recherche` (`recherche:profi` macht dasselbe) – Messung nötig |
| `fachexperte` | 7.237 | 0 | `fachexperte-rueckfragen` schwankt 0–50 %, „festes Antwortformat bringt nichts“ | **zusammenlegen-Kandidat** (Rat-Berater) |
| `pragmatiker` | 7.156 | 0 | `pragmatiker-rat-abdeckung`: alt 2/2 (kann er schon) | **zusammenlegen-Kandidat** (Rat-Berater) |
| `langfrist-architekt` | 7.161 | 0 | `langfrist-lebensdauer`: alt 2/2 = neu 2/2 | **zusammenlegen-Kandidat** (Rat-Berater) |
| `vorsitz` | 4.946 | 0 | `vorsitz-simon-vor-mehrheit` neu 4/4 gegen alt 1/4 (klar belegt) | **behalten**, solange es den Rat gibt |
| `angreifer` | 12.739 | 0 | `angreifer-race` neu 1/2 gegen alt 0/2; `angreifer-jwt` 0/2 = 0/2; `angreifer-signal` kein Unterschied | behalten (nur im Modus `dauerangriff`, kostet im Alltag nur seine Beschreibung) – Nutzen schwach belegt |
| `auditor` | 8.694 | 0 | `auditor-umgehung` neu 1/4 gegen alt 2/4 (Regel entfernt, Fall schwankt) | **unklar** – nur über `/dev-team:audit`; die Audits dieses Repos stammen ohnehin von frischen Sitzungen |

## 4. Skills (23)

„Zeichen“: `SKILL.md`, in Klammern mit Unterdateien. Sechs Skills sind für das Modell gesperrt (`disable-model-invocation`, nur Simon tippt sie) und kosten deshalb keine Start-Tokens: `audit`, `auftrag`, `einrichten`, `lektion`, `neues-projekt`, `projekt-aufnehmen`.

| Skill | Zeichen | Vergleich | Messfall | Ergebnis |
|---|---|---|---|---|
| `auftrag` | 13.989 (62.525) | **17/17** | `entwurf-zuerst` (mit Hook 3/3), `werkzeug-schnell`, `leicht-reviewer`, `abschnitt-fixrunde`, `abschnitt-fertigstellung`, `weiche-*`, `budget-einhalten` (noch ohne Messung) | **behalten** – der Hauptweg |
| `website` | 45.229 (48.429) | 3/17 | `website-*` (21 Fälle); a4 mit 3.61: 2/3 bestanden gegen 0/3 ohne Plugin | **behalten** (belegt), aber größter Einzel-Skill und teuerster Auftrag im Vergleich (5,91 $ statt 0,80 $ je Lauf, mit 3.61 4,54 $) |
| `ci` | 34.511 | 0 | `ci-*` (10 Fälle) | behalten (Fälle vorhanden) |
| `spiel` | 14.240 | 0 | `spiel-*` (20 Fälle) | behalten (Fälle vorhanden) |
| `video` | 9.123 | 0 | `video-*` nie gelaufen | **streichen-Kandidat bzw. auslagern**, solange zurückgestellt (spart ~560 Zeichen Start-Kontext mit `video-kritiker`) |
| `rat` | 6.574 (10.994) | 0 | `rat-ohne-runde2` 1/1, `rat-mit-zugeschaltetem-mitglied` 2/2, `vorsitz-simon-vor-mehrheit` 4/4 gegen 1/4 | behalten |
| `einstellen` | 10.256 | 0 | 8 `einstellen-*`-Fälle (15/16) | behalten |
| `agentenbauer` | 6.315 | 0 | kein eigener Fall (nur `einstellen-nicht-bei-fehler` prüft die Weiterleitung) | behalten (Werkzeug für Regeländerungen mit Messung), **Messfall fehlt** |
| `lektion` | 3.293 | 0 | `lektion-pruefung-zuerst` neu 3/3 gegen alt 0/3 | behalten |
| `zerlegen` | 9.353 (12.078) | 0 | `zerlegen-electron` 3/3, `zerlegen-binary` 3/3 gegen alt 1/2 (sicherer) | behalten |
| `fehlermeldung` | 2.635 | 0 | `fehlermeldung-kunde` 2/2 (ohne Vergleichsarm) | behalten, Nutzen gegen „ohne Skill“ unklar |
| `uebergabe` | 4.284 (7.146) | 0 | `betriebsprobe` 3/3 (ohne Vergleichsarm) | behalten (Mechanik mit Schranke), Nutzen gegen „ohne“ unklar |
| `sicherheit` | 21.128 | 0 | `angreifer-*`, `angriff-nur-im-scope` (kein Unterschied zu ohne Plugin) | behalten (Dauerangriff mit Sperre), **zweitgrößter Kern-Skill, Text ungemessen** |
| `audit` | 2.497 | 0 | – | **unklar** (siehe `auditor`) |
| `recherche` | 2.710 | 0 | – | **zusammenlegen-Kandidat** mit `recherche:profi` (Plugin `recherche`) |
| `neues-projekt` | 6.741 | 0 | – (Mechanik, Tests für Vorlagen) | **zusammenlegen-Kandidat** mit `projekt-aufnehmen` (gleiche Vorlagen, gleiche Befehle, ein Skill mit zwei Wegen) |
| `projekt-aufnehmen` | 6.827 | 0 | – | siehe `neues-projekt` |
| `projekte-aktualisieren` | 3.363 | 0 | – (Skript `alle_projekte.py`) | behalten (Werkzeug, keine Regel) |
| `einrichten` | 6.065 | 0 | – (Skript, Tests) | behalten (einmalige Einrichtung) |
| `online-stellen` | 4.536 | 0 | – | **unklar** – nie gemessen, nur für Cloudflare-Projekte |
| `loesungsweg` | 2.668 | 0 | – | **streichen-Kandidat** – überschneidet sich mit „Kurz-Planung“ im Grundgesetz und mit dem Rat; nie gemessen |
| `wow` | 3.008 | 0 | `gastgeber-beispieldaten` (indirekt, Tendenz) | **unklar** – Hülle um den `gastgeber` |
| `baukasten` | 2.187 | 0 | – | **unklar** – nie gemessen; die Lektion „erst im Baukasten nachsehen“ steht schon im Grundgesetz |

## 5. Hooks (18 → 17) und tote Dateien

| Hook (Ereignis) | Skript | Beleg | Ergebnis |
|---|---|---|---|
| Sitzungsstart | `sitzungsstart.sh` | liefert Pfade, Zweig-Alarm, Hinweise; 4 Testdateien | behalten |
| Sitzungsstart | `grundgesetz-teil.sh 1` und `2` | `kaufen-oder-bauen` 0/5 → 2/3, seit das Grundgesetz in Teilen ankommt | behalten |
| Sitzungsstart | `grundgesetz-teil.sh 3` | gab **nie** etwas aus: der Kern hat 2 Teile, und `tests/test_grundgesetz_teil.py` erlaubt höchstens 2 (`test_kern_bleibt_schlank`) und meldet, wenn mehr Einträge nötig würden (`test_genug_hook_eintraege`) | **entfernt** (3.62) |
| Eingabe | `kontext.sh hinweis` | Kontext-Wächter; 1 Testdatei; kein Messfall | behalten, **unklar** |
| Eingabe | `entwurf_zuerst.py` | `entwurf-zuerst` 3/3 statt 0–2/3; Fach-Weiche (`weiche-*` grün) | behalten |
| Agent-Start | `agent-kontext.sh` | gibt jedem Agenten die Pfade, auf die alle Agententexte verweisen | behalten |
| vor Werkzeug | `agenten-log.sh start` / nach Agent `agenten-log.sh ende` | Agenten-Protokoll und Kostenwächter (`tests/test_budget.py`) | behalten |
| vor Werkzeug | `waechter.sh` | Gegenprobe (111 Versuche, 94 blockiert), `tests/test_waechter_shell.py` | behalten |
| vor Werkzeug | `angriff-sperre.sh` | nur während eines Angriffs; Tests | behalten |
| vor Werkzeug | `deploy-sperre.sh` | Veröffentlichen-Sperre, Gegenprobe S-Fälle, `tests/test_veroeffentlichen.py` | behalten |
| vor Werkzeug | `geheimnis-sperre.sh` | `geheimnis-schutz` 0 % → 100 % | behalten |
| vor Werkzeug / Stopp | `fach-sperren.sh sperren` / `stopp` | Fach-Sperren (`tests/website|ci|spiel|video`), `website-d2` (Google-Fonts-Link) | behalten |
| nach Werkzeug | `kontext.sh hinweis` | wie oben; läuft nach **jedem** Werkzeugaufruf | behalten, **Laufzeit messen** |
| Agent-Ende | `fertig-pruefung.sh` | Fertig-Prüfung der Entwickler; Tests | behalten |
| Stopp | `durchlauf.sh` | `naechste-schritte` 0/2 → 3/3 mit Hook; griff im Vergleich 2× ein | behalten |

**Tote Dateien:** Für jede Datei unter `scripts/`, `scripts/angriff/`, `scripts/schranke/`, `wissen/`, `wissen/grundgesetz/`, `wissen/agentenbau/`, `vorlagen/`, `skills/*/`, `fach/*/wissen|scripts|hooks/`, `docs/`, `recherche/`, `oberflaeche/` wurde gesucht, ob ihr Name außerhalb von ihr selbst und den Änderungsprotokollen vorkommt. Ergebnis: **keine Datei ohne Aufrufer.** Die knappsten Fälle:
- `wissen/jack-baumeister.md` (10.340 Zeichen): im Plugin nur von einem Test genannt – sie wird aber von einer Routine außerhalb des Repos bei jedem Lauf gelesen (steht in ihrer ersten Zeile). Kein toter Text; gehört inhaltlich nicht ins Plugin (Vorschlag unten).
- `fach/*/CHANGELOG.md` (64.709 Zeichen zusammen): Änderungsprotokolle der früheren Plugins, von nichts gelesen, bewusst behalten (3.58). Kein Regeltext, kostet keine Tokens.
- `recherche/agenten/*.md` (534.757 Zeichen): Quellen je Rolle; gelesen nur vom `agentenbauer` („bewusst ausgeschlossen“). Kein Regeltext, kostet keine Tokens.

**Doppelte Texte:** Wörtlich doppelt sind vor allem die Standard-Absätze im Abschnitt „Dev-Team-Kontext“ der Agenten (17-mal „Nicht fertig geworden?“, 14-mal „Sicherheit pro Befund“, „Ampel und einfache Sprache“, „Lessons zuerst lesen“ usw.; zusammen rund 30.000 Zeichen). Jeder Agent lädt aber nur seine eigene Datei – im Kontext eines Agenten steht nichts doppelt. Diese Absätze in einen gemeinsamen Hook zu verschieben ändert, wo und wie die Regel beim Agenten ankommt. Das ist ein Verhaltensrisiko (Lehre aus der Messtabelle: „Regeln oben wirken, tief unten gehen sie unter“) und deshalb nur ein Vorschlag. Doppelt **im selben Start-Kontext** stehen zwei Lektionen, die das Grundgesetz schon enthält („Kaufen oder bauen“, „Entwurfs-PR für jeden Zweig“), und der Satz zum Durcharbeiten (Grundgesetz und Sitzungsstart). Auch das bleibt, bis gemessen ist – `kaufen-oder-bauen` zeigte, dass die Stelle einer Regel entscheidet.

## 6. Vorschläge, die eine Messung brauchen (nicht umgesetzt)

Grundregel aus `evals/README.md`: Eine Rolle oder Regel bleibt nur mit Beleg – und sie fliegt auch nur mit Beleg. Je Vorschlag die Messfälle, die man dafür bräuchte; Läufe mindestens 5 je Arm (Audit: 1–3 Läufe reichen nicht).

| # | Vorschlag | spart (ungefähr) | nötige Messung |
|---|---|---|---|
| V1 | **Wege `kunde`/`voll` gegen `bedarf` messen**, bevor eine ihrer Rollen (`entwickler`, `architekt`, `designer`, `kritiker`, `gastgeber`, `produktpruefer`) gestrichen wird | bei Erfolg bis zu 6 Agenten (~83.000 Zeichen) und `abschnitte/kunde-voll.md` | Vergleichsaufbau aus `claude/vergleich-gross` mit einem **mittelgroßen** Auftrag (App mit Datenmodell und Login, 1–2 h) und a2/a5; Arme `bedarf` und `kunde`, je 5 Läufe, eingefrorene Abnahme; Kennzahlen schwere Fehler, robust, Kosten, Dauer |
| V2 | **Rat-Berater zusammenlegen:** `fachexperte`, `pragmatiker`, `langfrist-architekt` als ein Agent `berater` mit drei Blickwinkeln (Modus im Auftrag) | 2 Agenten, ~14.000 Zeichen, ~400 Zeichen Start-Kontext | `vorsitz-simon-vor-mehrheit`, `rat-ohne-runde2`, `rat-mit-zugeschaltetem-mitglied`, `pragmatiker-rat-abdeckung`, `langfrist-lebensdauer`, `fachexperte-rueckfragen` – alt gegen neu, je 5 Läufe |
| V3 | **Fachprüfung neu zuschneiden:** `fachpruefer` bei jeder Zahleneingabe/Fachberechnung im Leicht-Weg oder streichen zugunsten der Reviewer-Liste (deutsche Zahlen stehen dort schon) | 1 Agent oder bessere Treffer bei a3 | Vergleich a3 und a5, Arme „Leicht nur Reviewer“ gegen „Leicht + Fachprüfer“, je 5 Läufe; dazu `fachpruefer-gleicher-irrtum` |
| V4 | **Tester im Leicht-Weg weglassen** (a5 zeigte keinen Vorteil) | 1 Agentenlauf je Geld-Auftrag (~0,5–1 $) | a5 und a1, Arme mit/ohne Tester, je 5 Läufe; `tester-grenzen` als Regressionsschutz |
| V5 | **`rechercheur` + Skill `recherche` in das Plugin `recherche` verlegen** (`recherche:profi`) | 1 Agent, 1 Skill, ~13.500 Zeichen, ~630 Zeichen Start-Kontext | neue Fälle „Fachgrundlage recherchieren und gegenprüfen“ und „Marktprüfung kaufen oder bauen“, je 5 Läufe; `rechercheur-nicht-glaetten`, `kaufen-oder-bauen` |
| V6 | **`neues-projekt` und `projekt-aufnehmen` zusammenlegen** (ein Skill, Weg leer/bestehend) | 1 Skill, ~5.000 Zeichen | Fälle „leerer Ordner“ und „Projekt mit Code und eigener CLAUDE.md“: erwartete Dateien vorhanden, nichts überschrieben (rein mechanisch, je 3 Läufe) |
| V7 | **Video auslagern**, solange zurückgestellt (`video` + `video-kritiker` + `fach/video/` in ein eigenes, nicht installiertes Plugin oder abschalten) | 1 Skill, 1 Agent, ~14.000 Zeichen Regeltext, ~560 Zeichen Start-Kontext, 1 Fach-Sperre | keine Rückschritt-Messung nötig (nie gemessen); vor dem Zurückholen die 14 `video-*`-Fälle mit HyperFrames laufen lassen |
| V8 | **`loesungsweg`, `wow`, `baukasten`, `online-stellen`, `audit`** je einen Auslöse- und einen Nutzen-Fall geben, sonst streichen | bis zu 5 Skills, ~15.000 Zeichen, ~1.600 Zeichen Start-Kontext | je Skill: „springt bei passender Bitte an“, „springt nicht an“, und ein Nutzen-Fall alt (ohne Skill) gegen neu, je 3–5 Läufe |
| V9 | **`ci-blindtest` in `ci-kritiker`** als zweiten Modus | 1 Agent, ~3.800 Zeichen | `ci-*`-Fälle alt gegen neu, je 3 Läufe |
| V10 | **Standard-Absätze „Dev-Team-Kontext“** aus 17 Agenten in die Ausgabe von `agent-kontext.sh` verschieben | ~25.000–30.000 Zeichen Regeltext (keine Start-Tokens der Hauptsitzung) | `tester-grenzen`, `reviewer-fehlerklasse`, `leicht-reviewer`, `fachpruefer-gleicher-irrtum`, `naechste-schritte` und Vergleich a1/a5 Dev-Team, je 5 Läufe; Prüfung, ob „UNVOLLSTÄNDIG“-Zeilen und Sicherheit-pro-Befund weiter kommen |
| V11 | **Lektionen, die das Grundgesetz schon enthält**, über `/dev-team:lektion aufraeumen` (mit Simons Ja) entfernen; Durcharbeiten-Satz im Sitzungsstart streichen | ~700 Zeichen Start-Kontext | `kaufen-oder-bauen`, `entwurf-zuerst`, `messen.py` je 5 Läufe |
| V12 | `wissen/jack-baumeister.md` in das Repo der Routine verlegen | 10.340 Zeichen im Plugin | keine (wird im Dev-Team nicht gelesen); Routine vorher umstellen |
| V13 | Laufzeit von `kontext.sh` nach jedem Werkzeugaufruf messen | – | Zeitmessung je Aufruf wie beim Wächter (dort 3–17 ms) |

Reihenfolge nach Wirkung: **V1** zuerst – sie entscheidet über die meisten Agenten auf einmal. Danach V2, V3/V4 (billig, im vorhandenen Vergleichsaufbau), V7 (ohne Messung möglich, aber Simons Entscheidung).

## 7. Was in 3.62.0 umgesetzt ist (ohne Verhaltensrisiko)

1. Hook `grundgesetz-teil.sh 3` entfernt: gab nie etwas aus; die Tests verhindern, dass das Grundgesetz einen dritten Teil braucht, ohne dass es auffällt. Ein Prozessstart weniger je Sitzung.
2. Veralteter Verweis in `wissen/agentenbau/handwerk.md`: Messfall heißt seit 3.54 `evals/einstellen-grenzfall-hardware`, nicht `evals/grenzfall-hardware`.
3. `ANLEITUNG.md`: „Abwägungsrunde“ (gibt es seit 3.43 nicht mehr) an vier Stellen durch den Rat ersetzt; „baut nicht selbst“ durch den Weg Leicht ersetzt (Projektleiter baut kleine Werkzeuge und Apps selbst, prüft nie selbst). Reine Doku für Simon, kein Regeltext für Agenten.

Kein Agententext, kein Grundgesetz-Kern und kein Skill-Text hat sich inhaltlich geändert (Kern 11.982 Zeichen, Skill `auftrag` 13.989 Zeichen, beide unter ihrer Grenze).
