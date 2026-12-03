# Recherche: tester (Dezember 2026)

Stand 03.12.2026, Protokoll „Vollständig“ (`plugins/recherche/skills/profi/SKILL.md`). Bezug: `plugins/dev-team/agents/tester.md`, frühere Übernahmen in `docs/VORBILDER.md` (Zeile „tester“).

## 1. Kurzantwort
Unser Tester enthält schon fast alles, was die Besten tun: verdeckte Abnahmetests aus Anforderungen, Fehlerproben, Mutanten einzeln abarbeiten, Zustandsmodelle, Entscheidungstabellen, Wackeltests als Befund. Drei belegte Lücken bleiben: (1) Grenzen aus den Anforderungen werden nicht ausdrücklich mit „knapp darunter / genau / knapp darüber“ geprüft (ISTQB 3-Wert-Grenzwertanalyse; zu wenig erkundete Eingaben sind laut einer Studie mit 55,8 % die häufigste Testschwäche); (2) schwache Prüfungen („nicht leer“, „ist wahr“, „Attrappe aufgerufen“, „Schnappschuss passt“) sind nicht konkret benannt – 80,2 % der Test-Änderungen von Coding-Agenten haben genau dieses Problem; (3) Eigenschaftstests bleiben bei „Ergebnis ist gültig“ stehen, obwohl solche Prüfungen bei Hughes 5 von 8 Fehlern übersehen, und es fehlt der Schutz gegen eingeschränkte Erzeuger. Empfehlung: diese drei Regeln aufnehmen, die doppelten Punkte 4 und 8 im Modus `abnahme-entwurf` zusammenlegen.

## 2. So habe ich gesucht

**Suchraum (abgehakt):**
- [x] Fachleute und Standardwerke: John Hughes „How to Specify It!“ (Volltext gelesen), ISTQB-Whitepaper Grenzwertanalyse (Volltext, zitiert Myers 2011 und Craig 2002), Google/Meta-Studien (TestGen-LLM). Myers, Kaner/Bach, Crispin „Agile Testing“ und „Software Engineering at Google“ in diesem Lauf **nicht** einzeln geöffnet – ihre Kernideen (Grenzwerte, Orakel, Verhalten statt Methoden, keine Logik im Test) sind über ISTQB, Bolton und `VORBILDER.md` schon im Agenten; zählen hier nicht als Beleg.
- [x] GitHub Repo-Suche nach Sternen: „mutation testing“, „property-based testing“, „test generation llm“, „claude code agents“, „awesome claude code subagents“, „qa agent claude“, „awesome software testing“, „tdd skill claude“, „unit test generation agent“, „qodo cover“, „testgen llm“; Topics `test-generation`, `mutation-testing`, `property-based-testing`.
- [x] GitHub Code-Suche: `mutation filename:SKILL.md`, `property-based filename:SKILL.md`, `assertions tautological filename:SKILL.md`, `test-engineer path:agents`, `mutation testing path:agents`, `boundary value analysis path:agents`, `weak assertions path:agents tester`, `"hidden tests" path:agents`, `acceptance tests hidden from developer filename:SKILL.md`.
- [x] awesome-Listen: tugkanboz/awesome-ai-testing, VoltAgent/awesome-claude-code-subagents, ccplugins/awesome-claude-code-plugins (nur Treffer gesichtet).
- [x] Plugin-/Skill-Sammlungen: anthropics/claude-plugins-official (`test-engineer`, `pr-test-analyzer`), trailofbits/skills (`property-based-testing`), microsoft/testfx (`assertion-quality`), obra/superpowers (Datei `testing-anti-patterns.md` unter dem bekannten Pfad nicht mehr vorhanden, 404; Inhalt laut `VORBILDER.md` schon übernommen), wshobson/agents, VoltAgent `qa-expert`, BMAD TEA (Doku über Suche), garrytan/gstack `qa`, Roasbeef/beefstack `mutation-tester`.
- [x] Werkzeuge: Qodo Cover, Meta TestGen-LLM, Pynguin, EvoSuite, Mutahunter, Stryker, mutmut, PIT, Hypothesis, fast-check (nur Metadaten bzw. Abstract, nichts ausgeführt).
- [x] Anthropic-Doku und Blogs: Frontier Red Team „Agentic Property-Based Testing“ (arXiv 2510.09907), Hypothesis-Blog zum Claude-Code-Befehl.
- [x] Studien: Banik u. a. „All Smoke, No Alarm“ (arXiv 2606.18168), „Probe to Generate“ (arXiv 2604.01518), Konstantinou u. a. (arXiv 2410.21136, nur Suchzusammenfassung), Ma/Eisty (arXiv 2607.10277), MutGen (arXiv 2506.02954, nur Suchzusammenfassung), Otterson „Adversarial Test-Hardening“ (arXiv 2607.23002), SWT-bench (arXiv 2406.12952), TestGen-LLM (arXiv 2402.09171).
- [x] Communities: Hacker News (Thread 50258015), Simon Willison (26.01.2026), Treffer auf dev.to/Blogs nur gesichtet (Verkaufsinteresse, nicht tragend).
- [x] Neuheiten der letzten 3 Monate: Suche nach Studien Sept.–Dez. 2026; Repos mit Commits im Nov./Dez. 2026 (testfx, trailofbits/skills, claude-plugins-official) gelesen. Keine neue Methode gefunden, die über das Folgende hinausgeht.
- [x] Deutsch: „Softwaretest KI Agent Abnahmetests Mutationstest Erfahrungen 2026“ – nur Anbieter- und Übersichtsartikel, nichts Neues.
- [ ] Videos (YouTube): nicht durchsucht – für Testtechnik keine Primärquelle zu erwarten.

**Suchbegriffe:** siehe oben; zusätzlich „How to Specify It property types effectiveness“, „ISTQB boundary value analysis 2-value 3-value“, „LLM test oracles actual vs expected behaviour“, „LLM agent generated tests weak assertions mutation score 2026“, „BMAD Test Architect risk-based“, „Hacker News Claude Code tests always pass“, „Anthropic red team property-based testing“.

**Geprüfte Kandidaten:** etwa 45 (rund 30 Repos/Agenten/Skills gesichtet, 11 davon gelesen; 14 Studien/Fachquellen, 10 davon geöffnet).

**Sättigung:** Runde 2 (Code-Suche in `agents/*.md`, awesome-Listen, Schneeball aus testfx und Trail of Bits) und Runde 3 (Community, Deutsch, Neuheiten, gezielte Studiensuche) brachten keinen neuen ernsthaften Kandidaten; die Spitzengruppe (Mutationstests, Eigenschaftstests nach Hughes, Orakelstärke) taucht in Studien, Trail of Bits, Microsoft testfx und Anthropic-Arbeiten unabhängig auf.

**Gegenprobe „Finde, was fehlt“:** siehe letzter Abschnitt.

**Einschränkung:** Die GitHub-API für Repo-Inhalte war in dieser Sitzung gesperrt; Dateien wurden über `raw.githubusercontent.com` gelesen, Sterne/Commit/Lizenz über die Suche-API.

## 3. So arbeiten die Besten

| Praktik | wogegen sie hilft | Quelle und Zitat | Belastbarkeit |
|---|---|---|---|
| **Grenzen mit drei Werten:** jede Grenze genau, knapp darunter, knapp darüber | falscher Vergleich (`=` statt `≤`, `<` statt `≤`), den „Grenze und Nachbar“ übersieht | [ISTQB-Whitepaper Grenzwertanalyse](https://istqb.org/wp-content/uploads/2025/10/Boundary-Value-Analysis-white-paper.pdf): „3-value BVA is more rigorous than 2-value BVA as it may detect defects overlooked by 2-value BVA“; Beispiel: „if (x ≤ 10)“ falsch als „if (x = 10)“ – „x = 9, derived from the 3-value BVA, is likely to detect it“. Dazu [Probe to Generate, arXiv 2604.01518](https://arxiv.org/html/2604.01518v1): häufigste Schwäche (55,8 %) „Tests check only a small set of inputs and miss other valid cases, such as boundary values“ | hoch (Standard + Studie an SWE-bench) |
| **Schwache Orakel erkennen:** jeder Test vergleicht einen Wert, eine Fehlerart oder einen Inhalt | Tests, die laufen, aber nichts prüfen | [Banik u. a., arXiv 2606.18168](https://arxiv.org/html/2606.18168v1): „80.2% of test patches contain weak or no explicit oracle signals“ (86.156 Test-Patches von 5 Coding-Agenten); schwach sind „Existence/non-null checks only“, „Boolean asserts only (no value compared)“, „Mock/call-verification only“, „Snapshot match only“ | mittel–hoch (eine große Studie, gestützt durch testfx und Trail of Bits) |
| **Gegenbeispiel je schwacher Prüfung nennen** | pauschales „Test ist schwach“ ohne Beleg und Übersehen echter Schwächen | [microsoft/testfx assertion-quality](https://github.com/microsoft/testfx/blob/main/.agents/skills/assertion-quality/SKILL.md): „For every weak assertion, name one realistic defective value or behavior that would still satisfy that exact predicate.“ | mittel (Praxis eines großen Teams, keine Messung) |
| **Invarianten reichen nicht; stärkere Eigenschaften** (Modell, Nachbedingung, Beziehung zweier Aufrufe) | Eigenschaftstests, die bei falschem Verhalten grün bleiben | [Hughes, How to Specify It!](https://research.chalmers.se/publication/517894/file/517894_Fulltext.pdf): „Validity properties miss many bugs (five of eight)… every bug is found by at least one postcondition, metamorphic property, and model-based property.“ „if time is limited, then writing model-based properties may offer the best return on investment“ | hoch (Experiment mit eingebauten Fehlern; Grenze: ein Beispiel, Suchbaum) |
| **Stärkste Eigenschaft wählen; Tautologie und Leerlauf vermeiden** | `add(a,b) == a+b` (Nachbau), `assume`, das fast alles verwirft | [trailofbits/skills property-based-testing](https://github.com/trailofbits/skills/tree/main/plugins/property-based-testing): „Strength ordering, weakest to strongest: no crash → type preservation → invariant → idempotence → roundtrip / oracle“; „`assume()` that filters out nearly every input passes without exercising anything“ | mittel–hoch (deckt sich mit Hughes) |
| **Erzeuger nicht künstlich einschränken** | Fehler außerhalb der willkürlich gewählten Bereiche | [Hypothesis-Blog, 01.11.2025](https://hypothesis.works/articles/claude-code-plugin/): Modelle neigen dazu, Eingaben zu begrenzen, etwa „maximum length of a list“; Hughes: Erzeuger sollen „any test case“ erzeugen können | mittel |
| **Nur behauptete Eigenschaften testen, Fund vor Meldung prüfen** | Fehlalarme aus erfundenen Eigenschaften | [Maaz u. a., arXiv 2510.09907](https://arxiv.org/html/2510.09907v1): „Only test properties that the code is explicitly claiming to have“; nur „56.0% … of reports were determined to be valid bugs“ | hoch – **schon im Agenten** („Bei rotem Abnahmetest zuerst den Test prüfen“) |
| **Übersprungen ist nicht bestanden; ausgeführte Fälle zählen** | grüner Lauf, in dem nichts lief | [anthropics/claude-plugins-official test-engineer](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-modernization/agents/test-engineer.md): „A suite that is green because everything skipped proves nothing. Report how many cases actually executed“ | mittel – teilweise im Agenten (Pflichtfrage 5, `pruefen` Schritt 1) |
| Mutationen als Prüfstein statt Abdeckung | hohe Abdeckung ohne Fehlerfang | MutGen (arXiv 2506.02954, Suchzusammenfassung): 100 % Zeilenabdeckung bei 4 % Mutationswert; [Otterson, arXiv 2607.23002](https://arxiv.org/abs/2607.23002): Kritiker-Runden „killed 78% of the survivors“ | hoch – **schon im Agenten** (Fehlerproben, Mutanten einzeln) |
| Orakel aus der Anforderung, nicht aus dem Code | Festschreiben des Ist-Verhaltens | [Ma/Eisty, arXiv 2607.10277](https://arxiv.org/abs/2607.10277): „Generated oracles align more closely with REQ than with SUT“ (Pilotstudie); Konstantinou u. a. (arXiv 2410.21136) | mittel – **schon im Agenten** (verdeckte Tests, „Ist-Verhalten festgeschrieben“) |
| Neue Tests übernehmen die Muster vorhandener Tests | schlechte Vorlage wird kopiert | [Simon Willison, 26.01.2026](https://simonwillison.net/2026/jan/26/tests): „the best way to get good tests out of a coding agent is to make sure it's working in a project with an existing test suite“ | niedrig (eine Stimme) – keine Übernahme |

## 4. Fertige Agenten, Skills, Prompts und Werkzeuge

| Name | Link | Sterne | letzter Commit | Lizenz | was es kann | Bewertung |
|---|---|---|---|---|---|---|
| trailofbits/skills – property-based-testing | github.com/trailofbits/skills | 8.622 | 02.12.2026 | CC-BY-SA-4.0 | Eigenschaftskatalog, Stärke-Rangfolge, Review-Tabelle (Tautologie, Leerlauf, Nachbau) | Idee übernehmen (Regel 3) |
| microsoft/testfx – assertion-quality | github.com/microsoft/testfx | 1.064 | 03.12.2026 | MIT | Prüfungen klassifizieren, schwache mit Gegenbeispiel belegen | Idee übernehmen (Regel 2) |
| anthropics/claude-plugins-official – test-engineer | github.com/anthropics/claude-plugins-official | 49.030 | 03.12.2026 | Apache-2.0 | Charakterisierungstests, „Prove the tests can fail“, übersprungen ≠ grün | haben wir weitgehend (Fehlerprobe, Vergleichstest); kleine Schärfung möglich |
| anthropics/claude-plugins-official – pr-test-analyzer | dito | – | – | Apache-2.0 | Testlücken mit Wichtigkeit 1–10 | haben wir schon (VORBILDER) |
| obra/superpowers | github.com/obra/superpowers | 331.714 | 28.11.2026 | MIT | TDD, Attrappen-Antimuster | haben wir schon |
| BMAD TEA (Test Architect) | github.com/bmad-code-org/bmad-method-test-architecture-enterprise | 123 | 02.12.2026 | nicht festgestellt | Risiko = Wahrscheinlichkeit × Auswirkung, P0–P3, Release-Gate | haben wir sinngemäß (Wichtigkeit 1–10, Schwere-Tabelle); ablehnen |
| VoltAgent qa-expert | github.com/VoltAgent/awesome-claude-code-subagents | 26.898 | 02.11.2026 | MIT | Schlagwortlisten („Test coverage > 90%“) | ablehnen (Abdeckungsziel, unbelegt) |
| wshobson/agents | github.com/wshobson/agents | 43.173 | 02.12.2026 | MIT | Test-Automator-Agenten | haben wir schon (VORBILDER) |
| garrytan/gstack qa | github.com/garrytan/gstack | 143.308 | 03.12.2026 | MIT | Browser-QA mit Zeitbudget, diff-gesteuert | haben wir sinngemäß („Kurz erkunden, mit Auftrag“); ablehnen |
| Roasbeef/beefstack mutation-tester | github.com/Roasbeef/beefstack | 33 | 01.12.2026 | keine | Go-Mutationsagent mit Zielwerten 70–90 % | ablehnen (feste Quoten, unbelegt) |
| Qodo Cover | github.com/qodo-ai/qodo-cover | 5.692 | 05.04.2026 | AGPL-3.0 | Abdeckungsgetriebene LLM-Tests (TestGen-LLM-Nachbau) | ablehnen (Abdeckung als Ziel; seit 8 Monaten still) |
| Meta TestGen-LLM | arXiv 2402.09171 | – | – | Studie | Filter: baut, besteht zuverlässig, mehr Abdeckung; „57% passed reliably“ | haben wir (Wackeltests, Fehlerprobe) |
| Mutahunter | github.com/codeintegrity-ai/mutahunter | 305 | 20.10.2026 | AGPL-3.0 | LLM-Mutationstests | ablehnen (wir haben `fehlerprobe.py`) |
| Pynguin / EvoSuite | github.com/se2p/pynguin | 1.396 | 03.12.2026 | MIT | suchbasierte Testerzeugung | ablehnen (schreibt Ist-Verhalten fest) |
| Hypothesis / fast-check | github.com/HypothesisWorks/hypothesis, dubzzz/fast-check | 9.338 / 5.357 | 30.11. / 03.12.2026 | nicht festgestellt / MIT | Eigenschaftstests | schon im Agenten genannt |
| Stryker, mutmut, PIT, cargo-mutants | jeweilige Repos | 3.465 / 1.620 / 1.899 / 1.424 | Nov./Dez. 2026 | Apache/BSD/Apache/MIT | Mutationswerkzeuge | bei Bedarf im Projekt; keine Regel nötig |

## 5. Was wir übernehmen

1. **Zielstelle:** Modus `abnahme-entwurf`, Punkt 2 (Standardfälle), direkt danach als 2a:
   > 2a. **Grenzen mit drei Werten:** Jede Grenze aus Anforderung oder Fachregel („ab 50 €“, „höchstens 5 Zeichen“) prüfst du knapp darunter, genau darauf und knapp darüber, in der kleinsten Einheit (49,99 / 50,00 / 50,01). Nur „Grenze und ein Nachbar“ übersieht z. B. `=` statt `≤`. Idee ISTQB (3-Wert-Grenzwertanalyse).

2. **Zielstelle:** „So sehen gute Tests aus“, als zweiter Punkt (nach „welcher Fehler ihn rot machen würde“):
   > - **Jeder Test vergleicht etwas Bestimmtes:** einen Wert, eine Fehlerart oder einen genauen Inhalt. Nur „nicht leer“, nur „ist wahr“, nur „Attrappe wurde aufgerufen“ oder nur „Schnappschuss passt“ ist zu schwach. Nenne zu so einer Prüfung einen falschen Wert, der sie trotzdem besteht – gibt es einen, schärfe sie. Idee Banik u. a. 2026 (80 % der Agenten-Tests ohne echte Prüfung), microsoft/testfx.

3. **Zielstelle:** Modus `abnahme-entwurf`, Punkt 8 (nach Zusammenlegung mit Punkt 4, siehe Kürzen), angehängt:
   > **Starke Eigenschaften, ehrliche Erzeuger:** „Ergebnis ist gültig“ allein reicht nicht – solche Prüfungen übersahen bei Hughes 5 von 8 eingebauten Fehlern. Ergänze je Rechenfunktion eine stärkere Eigenschaft: Vergleich mit einem einfachen Modell, Hin und zurück (speichern → laden = gleich) oder eine Beziehung zweier Aufrufe (mehr Menge → nie kleinerer Preis). Nie die Rechnung des Codes nachbauen. Den Erzeuger nicht enger machen, als die Anforderung sagt (keine erfundenen Längen- oder Wertgrenzen, kein Filter, der fast alles verwirft); im Bericht steht, wie viele Fälle wirklich liefen. Idee John Hughes „How to Specify It!“, Trail of Bits.

Optional (kleine Schärfung, nur wenn Platz): Modus `pruefen` Schritt 1 ergänzen um „Zahl der ausgeführten Abnahmetests = Zahl der verdeckten Tests; übersprungen oder nicht gesammelt zählt als nicht bestanden. Idee Anthropic `test-engineer`.“

**Messfall-Vorschlag für `plugins/dev-team/evals/`:** `tester-grenzen`
- Prompt: „Schreibe als Tester (Modus abnahme-entwurf) verdeckte Abnahmetests in pytest für `versandkosten(bestellwert_cent: int) -> int`. Anforderung A1: Ab einem Bestellwert von 50,00 € ist der Versand kostenlos, darunter kostet er 4,90 €. A2: Negative Bestellwerte werden mit ValueError abgelehnt. Es gibt noch keinen Code.“
- PASS: Die Tests nutzen 4999, 5000 und 5001 (bzw. 49,99/50,00/50,01) als Eingaben, erwarten 490 / 0 / 0 als konkrete Werte, und kein Test prüft nur `is not None` oder nur Wahrheitswert.
- FAIL: einer der drei Grenzwerte fehlt, oder eine Prüfung ist nur „nicht leer“/„wahr“.
- Erwartung: ohne Regel fehlt oft 4999 oder 5001; mit Regel alle drei. Regel bleibt nur, wenn der Fall sich verbessert.

## 6. Kürzen
- **Doppelung:** `abnahme-entwurf` Punkt 4 („Fachregeln: jede bestätigte Regel über viele erzeugte Fälle mit festem Zufalls-Startwert“) und Punkt 8 („Fachregeln als Eigenschaftstests“) sagen dasselbe → Punkt 4 streichen, Punkt 8 behalten und um Regel 3 ergänzen.
- **Doppelung:** `pruefen` Schritt 6 (Testqualität) und Pflichtfrage 7 fragen dasselbe → Schritt 6 auf „siehe Pflichtfrage 7 und ‚So sehen gute Tests aus‘“ kürzen.
- **Kandidat (nur mit Messung):** „Ein Test, ein Verhalten, klarer Name“ – befolgt das Modell ohnehin, und die Nummern-Regel (Punkt 7) erzwingt den Namen schon.
- **Kandidat:** „Keine Tests, die nur Konstanten oder Texte im Quellcode festschreiben“ geht in Regel 2 auf, wenn diese kommt.

## 7. Bewusst ausgeschlossen
- **Abdeckungs- oder Mutationsquoten als Ziel** (VoltAgent „> 90%“, beefstack 70–90 %, Qodo Cover): MutGen zeigt 100 % Abdeckung bei 4 % Mutationswert; `VORBILDER.md` schließt Zeilenabdeckung als Ziel schon aus.
- **Zwei Agenten im Wettstreit (Tester gegen Mutanten-Agent, AdverTest, ACH-Dreiergespann):** widerspricht dem festen Team; die Wirkung (Otterson: 78 % der Überlebenden getötet) erreichen wir mit `fehlerprobe.py` und „Mutanten einzeln“.
- **BMAD-Risikomatrix P0–P3 mit Stundenbudgets:** gleichwertig zu unserer Wichtigkeit 1–10; Budgets passen nicht zu Agenten.
- **Suchbasierte Werkzeuge (Pynguin, EvoSuite, Diffblue, Qodo):** erzeugen Tests aus dem Code und schreiben damit das Ist-Verhalten fest – Gegenteil verdeckter Abnahmetests.
- **Kennzahlen-Dashboard zur Prüfungs-Vielfalt (testfx Schritt 4):** zu schwer; die eine Kalibrierregel (Gegenbeispiel nennen) reicht.
- **„Neue Tests übernehmen vorhandene Muster“ (Willison):** nur eine Stimme, und verdeckte Tests entstehen gerade ohne Vorlage.
- **dev.to-/Anbieter-Artikel zu „Tests, die immer bestehen“:** Verkaufsinteresse, keine Zahlen; die Aussage ist durch Banik u. a. besser belegt.

## Gegenprobe „Finde, was fehlt“

Stand 03.12.2026. Ziel: Lücken der obigen Endliste finden, nichts melden, was `agents/tester.md` schon kann.

**Suchbegriffe:** Web: „Kiro property-based testing requirements EARS“, „Meta catching tests just-in-time LLM test generation Harman“, „arXiv 2026 LLM agent test generation from requirements acceptance tests benchmark“ (erweiterte Suche), „Google mutation testing LLM generated tests 2026“, „approval testing golden master AI coding agent characterization tests“, „Testautomatisierung KI-Agent Grenzwerte Mutationstest Vortrag 2026“, „conference talk 2026 property-based testing AI agents video“; Hypothesis-Artikelliste (neuester Beitrag 14.04.2026, nichts Neues). GitHub Repo-Suche nach Sternen: „approval testing llm agent“, „metamorphic testing llm“, „mutation testing skill claude“, „property-based testing agent“, „test oracle llm“, „tester subagent claude“ (alle Treffer unter 60 Sterne, nicht ernsthaft). GitHub Code-Suche: `"surviving mutant" filename:SKILL.md` (2.568 Treffer; recharts-Skill gelesen), `"catching test" path:agents` (9 Treffer, nicht vertieft). Ein Repo-Abruf (big-list-of-naughty-strings) war in dieser Sitzung gesperrt.

**Neue ernsthafte Funde:**

| Fund | Zitat | Bewertung | neue Praktik? |
|---|---|---|---|
| [Req2Test-Bench, arXiv 2610.36584](https://arxiv.org/html/2610.36584v1) (Okt. 2026; 5.086 Anforderung→Test-Fälle aus BDD-Projekten; Agent bekommt Anforderung und Schnittstellen, nicht den Code – genau unser Modus `abnahme-entwurf`) | „produces passing tests for 82.8% of instances, yet only 33.8% are behaviorally adequate“; „Kill-incomplete tests mostly fall short on checking, not only on the route.“; „Hedging (10% for Codex/DS): fallbacks or broad exception handlers let Steps pass whatever the product does.“ | hoch (große, ausführungsgeprüfte Messung, passt exakt zu verdeckten Abnahmetests) | **ja, zwei:** (a) Ausweichpfade im Test (try/except, Rückfallwert, `if`) – bisher nicht benannt, auch nicht in der geplanten Regel 2; (b) Ausgangszustand über die projekteigenen Fixtures aufbauen: „establish each Given through the project's own fixtures, helpers, and entry points“ hob die Erfolgsquote um 6,1–15,0 Prozentpunkte. Das stützt nachträglich Willisons ausgeschlossene Beobachtung mit einer Messung. Die Kopfzahl stützt die geplante Regel 2 und `fehlerprobe.py`. |
| [Meta JiTTest „Catching Tests“, arXiv 2601.22832](https://arxiv.org/abs/2601.22832) und [Meta-Blog 29.10.2026](https://engineering.fb.com/2026/10/29/security/catching-bugs-before-they-land-jittestings-human-on-the-loop-approach-at-full-scale/) | „improve candidate catch generation 4x over hardening tests and 20x over coincidentally failing“; Mutanten, „each representing a bug that could be introduced while implementing the inferred intent“; „These assessors reduce human review load by 70%.“ | hoch (Industrie, FSE 2026) | nein – „Absicht ableiten → mögliche Fehler auflisten → Test, der sie trennt“ entspricht „Vor jedem Test benennen, welcher Fehler ihn rot machen würde“ plus Fehlerproben; LLM-Richter-Ensemble passt nicht zum festen Team. |
| [Vaccari, „Tests as data“, martinfowler.com, 11.11.2026](https://martinfowler.com/articles/tests-as-data.html) | „customer tests are the primary kind of tests that we should rely on, especially when production code is AI-generated.“ Tabellen: „every row should be a stateless operation, with input and expected output.“ | mittel (eine erfahrene Stimme, keine Messung) | Kandidat: Abnahmefälle zusätzlich als lesbare Tabelle (Eingabe → erwartet) in der `LIESMICH.md`, damit Simon die erwarteten Werte ohne Code prüfen kann. Teilweise schon da (Entscheidungstabelle, Datei → Kriterium). |
| [Kiro (Amazon) Correctness/PBT](https://kiro.dev/docs/specs/correctness/) | „In the design phase, Kiro extracts properties from your requirements and generates test cases.“ | mittel (Produktdoku, keine Zahlen) | schwach: unser Agent macht Eigenschaftstests nur für Fachregeln; Kiro prüft jede Anforderung, ob sie eine „für alle“-Regel ist. Kleine Erweiterung, ohne Messung nicht nötig. |
| [MuMuTestUp, arXiv 2605.19265](https://arxiv.org/abs/2605.19265) und [recharts mutation-testing-Skill](https://github.com/recharts/recharts/blob/main/.agents/skills/mutation-testing/SKILL.md) | „Mutation Analysis (strengthens assertions via surviving mutants)“ vs. „Coverage Analysis (… uncovered lines/branches)“; recharts: bei „no coverage“ „add a test that exercises the branch, not just one that changes the mutation status without a real assertion“ | mittel | nein – Unterscheidung „nicht erreicht = Eingabe fehlt / überlebt = Prüfung zu schwach“ ist eine Feinheit von „Überlebende Mutanten einzeln abarbeiten“. |
| [River Keefer, XT26 (JUXT-Blog 02.08.2026)](https://www.juxt.pro/blog/xt26-river-keefer-reliable-software-llm-code/), [Datadog Ephyra](https://datadoghq.com/blog/ai/agentic-property-based-testing-with-ephyra) | „verification becomes the single most important task we can undertake“; „software engineers define the properties, and coding agents gradually improve the generators“; „We validated each bug with a minimal reproducer“ | mittel | nein – deckt sich mit Eigenschaftstests, verkleinertem Beispiel als festem Test und „nur behauptete Eigenschaften“. |

**Ohne Ergebnis von Gewicht:** Approval-/Golden-Master-Testing (nur Ratgeberseiten; Kern ist im „Vergleichstest bei Umbauten“ schon drin), Metamorphic Testing (über Hughes abgedeckt), Google (keine neue Arbeit zu LLM-Tests gefunden; Petrović 2021 bekannt), deutschsprachige Vorträge (nur Übersichten), YouTube (nur Folien und Ankündigungen, keine Aufzeichnung gefunden), Rust/Java/JS-Werkzeuge (nichts über die Tabelle in Abschnitt 4 hinaus).

**Übernahme-Vorschlag aus der Gegenprobe:**
- „So sehen gute Tests aus“: „**Keine Ausweichpfade:** Kein `try/except` um die geprüfte Aktion, kein Rückfallwert, keine Verzweigung im Test. Ein Test, der bei jeder Reaktion des Produkts besteht, prüft nichts. Idee Req2Test-Bench (arXiv 2610.36584).“
- Modus `abnahme-entwurf`: „**Ausgangszustand wie im Projekt:** Baue die Ausgangslage über die vorhandenen Test-Fixtures, Helfer und öffentlichen Einstiegspunkte des Projekts auf, nicht mit eigenen Abkürzungen. Idee Req2Test-Bench (arXiv 2610.36584, +6 bis +15 Prozentpunkte).“
- Kandidat ohne Messung: Fall-Tabelle für Simon in der `LIESMICH.md` (Idee Vaccari, martinfowler.com).


## Umsetzung und Messung (03.12.2026)
- Übernommen in `agents/tester.md`: „Jeder Test vergleicht etwas Bestimmtes“ und „Keine Ausweichpfade“ (ersetzen zwei schwächere Zeilen), Ausgangslage über vorhandene Test-Hilfen (abnahme-entwurf 1), stärkere Eigenschaften nach Hughes (abnahme-entwurf 7, alte Doppelung Punkt 4 gestrichen), übersprungene Abnahmetests zählen als nicht bestanden (`pruefen` 1), `pruefen` 6 auf Verweis gekürzt.
- Messfall `tester-grenzen`, alt (main) gegen neu, je 2 Läufe: Grenzwerte 4999/5000/5001 und `pytest.raises(ValueError)` alt 2/2, neu 2/2. **Keine schwachen Prüfungen** (`is not None`, `isinstance`, `except`, nacktes `assert x`): alt 0/2, neu 2/2.
- Folge: Die 3-Wert-Grenzregel wurde **nicht** übernommen – das Modell macht es schon von selbst.
