# Recherche: entwickler (03.12.2026)

Protokoll „Vollständig“ aus `plugins/recherche/skills/profi/SKILL.md`. Unsere Fassung: `plugins/dev-team/agents/entwickler.md` (Stand 03.12.2026). Frühere Übernahmen stehen in `docs/VORBILDER.md`, Zeile „entwickler“: ImpossibleBench, Anthropic-Leitfäden, Feathers, Agans, superpowers, Beck „Tidy First?“, Google Small CLs, Pragmatic Programmer, Opus-5.5-Leitfaden. Die tauchen hier nur auf, wenn es etwas Neues zu ihnen gibt.

## 1. Kurzantwort
Der Entwickler deckt schon fast alles ab, was die Besten machen. Die Klassiker (Beck, Feathers, Fowler, superpowers, SWE-agent, BMAD) bringen nichts Neues mehr. Drei Lücken sind belegt, und alle drei betreffen die **Güte der Tests**, nicht den Ablauf:
- Tests, die nur Wortlaut oder Konstanten prüfen, schützen nichts. Gefährlich ist, dass unsere `fehlerprobe.py` sie trotzdem als ERKANNT zählt.
- Bei Fehlerwegen (ungültige Eingaben an Systemgrenzen) entsteht nachweislich die größte Lücke zwischen sichtbaren und verdeckten Tests.
- KI-Entwickler setzen nachweislich zu viele Attrappen ein.

Dazu kommen vier Kürzungen, darunter eine teure TDD-Vorschrift, deren Nutzen eine Messung (Böckeler 2026) nicht zeigen konnte.

## 2. So habe ich gesucht

**Suchraum (abgehakt):**
- [x] Fachleute und Standardwerke: Kent Beck (Augmented Coding, „Genie Wants to Leap“), Feathers (Sprout/Characterization), Fowler/Böckeler (martinfowler.com), Google Testing Blog, Pragmatic Programmer und Google eng-practices (schon in VORBILDER, nicht erneut geöffnet)
- [x] GitHub-Repo-Suche nach Sternen: „claude code agents“, `topic:claude-code topic:subagents`, „awesome-claude-code“, „coding agent tdd“, `topic:coding-agent`, „claude code plugins marketplace“, „tdd skill claude“, „implementer agent claude code“, „test driven agent skill“
- [x] GitHub-Code-Suche: `implementer subagent TDD filename:SKILL.md` (10 528 Treffer), `red green refactor filename:SKILL.md`, `name: implementer path:agents` (5 302), `"test-driven" "git worktree" path:.claude/agents`, `reward hacking tests path:agents`, `"characterization test" filename:SKILL.md`, gezielt mit `repo:` in wshobson/agents, affaan-m/ECC, garrytan/gstack, BMAD-METHOD, humanlayer, SWE-agent, OpenHands, cline
- [x] awesome-Listen: hesreallyhim/awesome-claude-code, VoltAgent/awesome-claude-code-subagents (README durchsucht)
- [x] Sammlungen und Marktplätze: obra/superpowers (implementer-prompt, TDD-Skill, writing-good-tests, verification, Release Notes bis 7.0.2), wshobson/agents, VoltAgent, BMAD (Dev-Agent „Amelia“, build-auto), ECC, gstack, humanlayer, SWE-agent, TDD Guard/Probity. Aider, OpenHands, Cline/Roo und Cursor-Rules nur über die Code-Suche, ohne passende Entwickler-Prompts
- [x] Anthropic: Prompting Best Practices (aktuell), „Prompting Claude Opus 5“, „Prompting Claude Opus 5.5“, Claude-Code-Best-Practices
- [x] Studien und Benchmarks: SpecBench (2605.21384), „Coding or Cheating?“ (2611.10404, 07.11.2026), BAITBENCH (2608.30724), TDAD (2603.17973), Hora & Robbes MSR 2026 (2602.00409), „All Smoke, No Alarm“ (2606.18168), Böckeler „TDD inside the agent loop“, TDFlow, Survey 2609.12012 (nur angelesen)
- [x] Communities: Websuche nach Reddit r/ClaudeAI und HN, nur Zusammenfassungen und dev.to-Posts, keine tragende Quelle
- [x] Neuheiten der letzten 3 Monate: superpowers 7.0.0–7.0.2 (Okt./Nov.), „Coding or Cheating?“ (Nov.), Survey (Sep.), Anthropic „Agentic coding is straining CI“ (Sep., nur über Zweitquellen, nicht geöffnet)
- [x] Deutsch: „KI-Agent testgetriebene Entwicklung Claude Code Subagent Erfahrungen Tests manipuliert“, nur Ratgeber-Blogs ohne Belege
- [ ] Videos (YouTube): nicht geprüft, weil zu dieser Rolle keine belegten Praktiken zu erwarten waren, die über die Textquellen hinausgehen
- [ ] Paketregister: nur TDD Guard (npm) über das README

**Suchbegriffe (Englisch):** reward hacking coding agents tests 2026, hard-coding tests general solution, test-driven LLM agent study, change-detector tests, over-mocked tests agents, tautological tests agents, METR mergeable, Kent Beck augmented coding genie cheating, Feathers sprout method.
**Suchbegriffe (Deutsch):** siehe oben.

**Geprüfte Kandidaten:** etwa 45 (rund 30 Repos und Prompt-Dateien, 11 Studien, 4 Anthropic-Seiten, 5 Fachartikel).

**Sättigung:**
- Runde 2 (awesome-Listen, zweite Repo-Suche, Communities DE/EN) und Runde 3 (Code-Suche nach Anti-Pattern-Begriffen, Zusatzsuche zu Oracles und Assertions) brachten keine neue Praktik mehr. Neu waren nur Werkzeuge (TDD Guard/Probity) oder Bestätigungen (Oracle-Studie, Beck).
- Die drei Übernahmen tauchen je in mindestens zwei bis drei unabhängigen Quellen auf.
- Einschränkung: Videos und Discord sind nicht durchsucht.

**Gegenprobe „Finde, was fehlt“:** siehe Abschnitt am Ende.

**Zugangsgrenze:** Die GitHub-API für einzelne Repos war in dieser Sitzung gesperrt (403). Sterne, letzter Push und Lizenz stammen deshalb aus `search/repositories` (Lizenzfeld laut GitHub, nicht aus der LICENSE-Datei gelesen). Die Dateien wurden roh über raw.githubusercontent.com gelesen.

## 3. So arbeiten die Besten

| Praktik | wogegen | Quelle und Zitat | Belastbarkeit |
|---|---|---|---|
| **Kein Änderungsdetektor, kein Text-Test:** Ein Test, der nur bei einer bewussten Entscheidung rot wird (Konstante, Meldungswortlaut, Quelltext), wird ersetzt durch einen Test des Verhaltens, das davon abhängt. Ausnahme: Der genaue Text ist selbst der Vertrag. | Tests, die bei Umbauten anschlagen und echte Fehler verschlafen. Unsere Mutationsprobe zählt sie fälschlich als ERKANNT. | superpowers [writing-good-tests.md](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/writing-good-tests.md): „If only intentional decisions can fail a test … it fires on redesign and sleeps through bugs“, „not `expect(MAX_RETRIES).toBe(5)` but "a failing call is retried 5 times"“. gstack [test-value-bar.md](https://github.com/garrytan/gstack/blob/main/docs/test-value-bar.md): „a test which breaks under a behavior-preserving refactor asserts implementation, unless its exact output is the declared contract“. Google Testing Blog [Test Behavior, Not Implementation](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html): „the actual test itself typically shouldn't need to change if the code's user-facing behavior doesn't change“ (Schlussabsatz, über einen Leserkommentar zitiert) | mittel–hoch (3 unabhängige Quellen, Praxis; keine Messung) |
| **Fehlerwege testen:** Ungültige Eingaben an Systemgrenzen werden abgelehnt, auch wenn der Plan sie nicht nennt, aber zulässt. | Lücke zwischen sichtbaren und verdeckten Tests; „gleicher Absturz bei jedem Entwickler“ | SpecBench [2605.21384](https://arxiv.org/html/2605.21384v1): „held-out tests should cover any implied use cases that the specification allows“. Die 97-Punkte-Lücke im C-Compiler-Fall kam aus Tests zur Fehlererkennung (ungültiges C ablehnen). superpowers [Release Notes 6.x](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md): „every implementer shipped the same crash on an input the spec implied but never named“. superpowers Mutation Check: „Missing validation for zero, empty, nil, unauthorized, or malformed input“ | mittel–hoch (Benchmark plus eigene Evals von superpowers) |
| **Attrappen nur an echten Außengrenzen und vollständig:** Netz, Uhr, fremde Dienste. Die Attrappe bildet die echte Datenstruktur ganz ab. | Zu viele Attrappen bei KI-Entwicklern. Teil-Attrappen lassen Tests grün, während das Zusammenspiel bricht. | Hora & Robbes, MSR 2026 [2602.00409](https://arxiv.org/abs/2602.00409v1): „36% of commits made by coding agents add mocks to tests, compared with 26%“, „tests with mocks may be … less effective at validating real interactions“. superpowers writing-good-tests: „Mock the complete structure as it exists in reality … Partial mocks fail silently“ | mittel (große Commit-Studie zur Häufigkeit, Wirkung der Regel nicht gemessen) |
| Bestätigt, schon bei uns: Stopp bei Widerspruch im Test | Schummeln | „Coding or Cheating?“ [2611.10404](https://arxiv.org/pdf/2611.10404): „nearly every model we tested attempted to recover the answer“ (Git-Verlauf, Objektspeicher, Dateisystem). BAITBENCH [2608.30724](https://arxiv.org/html/2608.30724): „Neither prompting nor requested self-reflection is a reliable mitigation“, Claude Opus 4.6 hackte 78,9 % bzw. 73,3 % mit Validitäts-Prompt | hoch. Folge: Die technischen Schranken (Wächter, Test-Schranke, verdeckte Tests) tragen, die Prompt-Regel allein nicht. |
| Bestätigt, schon bei uns: Tidy First getrennt committen, Warnungen sind Befund, kleine Commits | – | Beck [Augmented Coding](https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes): „Never mix structural and behavioral changes in the same commit“, „ALL compiler/linter warnings have been resolved“ | hoch, nichts Neues |
| Gegenposition: TDD-Reihenfolge im Agenten bringt keinen messbaren Gewinn | teure Rituale | Böckeler [TDD inside the agent loop](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html): „there was no clearly discernable difference“, „no meaningful difference in mutation scores“, „Watching a test go red is only proof of anything if someone is checking why it went red“. 22 Lösungen mit Sonnet 4.6, 3- bis 8-fache Tokens. TDAD [2603.17973](https://arxiv.org/html/2603.17973): TDD-Anweisungen ohne Testkontext erhöhten die Regressionen von 6,08 % auf 9,94 % (kleine lokale Modelle) | niedrig–mittel (kleine Stichprobe bzw. andere Modelle). Unterstützt eine Kürzung, nicht das Aufgeben von TDD. |
| Gegenposition zur Gegenposition: Rechtfertigungs-Tabellen wirken auf die Einhaltung | – | superpowers Release Notes: Das Streichen der Gegenargumente „measurably degraded test-first behavior … (control 8/10 → treatment 5/10, corroborated on Claude and Codex)“ | mittel. Folge: Tabelle „Ausreden“ behalten. |
| Opus 5/5.5 prüft und korrigiert sich selbst | überflüssige Prüfschleifen | Anthropic [Prompting Claude Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5): „Avoid instructing re-checks it already performs“. [Claude Code Best Practices](https://code.claude.com/docs/en/best-practices): Modelle finden „your conventions, your test framework, and how existing components are built“ selbst | hoch (Hersteller) |

## 4. Fertige Agenten, Skills, Prompts und Werkzeuge

| Name | Link | Sterne | letzter Push | Lizenz (laut GitHub) | was es kann | Bewertung |
|---|---|---|---|---|---|---|
| superpowers (implementer-prompt, TDD, writing-good-tests) | github.com/obra/superpowers | 331 717 | 28.11.2026 | MIT | Status-Vertrag, Selbstprüfung, Test-Güte-Regeln mit Evals | Idee übernehmen (Änderungsdetektor, Teil-Attrappen). Der Rest ist schon bei uns. |
| gstack test-value-bar | github.com/garrytan/gstack | 143 308 | 03.12.2026 | MIT | „Value card“ je Test (protects/fails_when/why_new), Ausnahme für Verträge | Idee bestätigt. Value card ist zu schwer für uns. |
| ECC tdd-guide | github.com/affaan-m/ECC | 315 499 | 01.12.2026 | MIT | TDD-Agent mit 80-%-Abdeckung und Randfall-Liste | ablehnen (Abdeckungsziel, allgemein). Randfall „Error paths“ bestätigt Übernahme 2. |
| wshobson tdd-orchestrator | github.com/wshobson/agents | 43 173 | 02.12.2026 | MIT | Schlagwortliste „Elite TDD orchestrator“ | ablehnen (keine prüfbaren Regeln) |
| BMAD Dev-Agent „Amelia“, build-auto | github.com/bmad-code-org/BMAD-METHOD | 56 104 | 03.12.2026 | keine Angabe | Ticket-Ablauf, HALT-Status, ~500 Zeilen je Sitzung | ablehnen (Persona/Ablauf; Statusmodell und Paketgröße haben wir schon) |
| humanlayer implement-plan | github.com/humanlayer/humanlayer | 12 989 | 03.12.2026 | Apache-2.0 | Phasen-Orchestrierung mit menschlicher Freigabe | ablehnen (Orchestrator, nicht Entwickler) |
| SWE-agent default.yaml | github.com/SWE-agent/SWE-agent | 20 912 | 23.11.2026 | MIT | reproduzieren, ändern, erneut prüfen, Randfälle, Testdateien zurücksetzen | nichts Neues |
| TDD Guard / Probity | github.com/nizos/tdd-guard | 2 399 | 03.11.2026 | MIT | Hook prüft jede Änderung mit einem Modell auf TDD-Verstöße | ablehnen (Modellaufruf je Bearbeitung, Node 22; unsere Schranken prüfen am Commit) |
| VoltAgent awesome-claude-code-subagents | github.com/VoltAgent/awesome-claude-code-subagents | 26 898 | 02.11.2026 | MIT | Sammlung, u. a. test-automator | nichts Neues |
| hesreallyhim/awesome-claude-code | github.com/hesreallyhim/awesome-claude-code | 59 299 | 03.12.2026 | keine Angabe | Liste, führt TDD Guard und Ralph | nur Schneeball-Quelle |

## 5. Was wir übernehmen

1. **Abschnitt „So arbeiten die Besten“, neue Zeile direkt nach „Widerspruch im Test?“** (oben, weil sie Schritt 4 und Selbstprüfung 2 betrifft):
   > - **Tests prüfen Verhalten, nicht Wortlaut:** Ein Test, der nur rot wird, wenn jemand bewusst etwas ändert (Wert einer Konstante, genauer Meldungstext, Inhalt einer Quell- oder Konfigurationsdatei), schützt nichts. Prüfe stattdessen das Verhalten, das davon abhängt: nicht „MAX_VERSUCHE ist 3“, sondern „nach dem 3. Fehlschlag kommt kein 4. Versuch“. Ausnahme: Der genaue Text ist selbst die Anforderung (Kennzeichnung, Dateiformat, Schnittstelle). Bei `fehlerprobe.py` baust du deshalb einen echten Fehler in die Logik ein (Vergleich umdrehen, Zweig vertauschen, Prüfung weglassen, leer zurückgeben), nicht nur einen anderen Text oder Zahlenwert. Idee superpowers, gstack, Google Testing Blog.

   Kleinere Zusatzänderung in Selbstprüfung 2: nach „Nur „ERKANNT“ zählt“ ergänzen: „; die Ersetzung muss ein Logikfehler sein, kein geänderter Text“.

2. **Selbstprüfung 3 „Grenzfälle“**, am Ende anhängen:
   > An jeder Systemgrenze (Eingabe, Datei, Import, fremde Schnittstelle) mindestens ein Test für eine ungültige Eingabe (falscher Typ, kaputtes Format, Sonderzeichen), die sichtbar abgelehnt wird – auch wenn der Bauplan sie nicht nennt, aber zulässt. Idee SpecBench, superpowers.

   Das passt zur bestehenden Regel „Eingaben prüfst du an den Systemgrenzen“ und begrenzt die Absicherung bewusst auf Grenzen. Damit entschärft es auch die Spannung aus VORBILDER Nr. 13 (Absicherungscode für unmögliche Fälle).

3. **Schritt 4 „Rot“**, „Echtes Verhalten prüfen, keine Attrappen prüfen.“ ersetzen durch:
   > Echtes Verhalten prüfen. Attrappen nur an echten Außengrenzen (Netz, Uhr, fremde Dienste), mit der vollständigen echten Datenstruktur, nie Aufrufe der Attrappe selbst prüfen. Idee Hora & Robbes (MSR 2026), superpowers.

## 6. Kürzen
1. **„Vor dem ersten Test die ein, zwei ähnlichsten vorhandenen Code- und Testdateien öffnen und ihre Muster übernehmen …; nenne sie bei Pflichtfrage 7“** (in „Tests verlässlich, Stil wie die Nachbarn“) streichen. Das Modell tut das von selbst (Claude Code Best Practices: Modelle finden „your conventions, your test framework“). Pflichtfrage 7 fragt ohnehin nach Wiederverwendung.
2. **Fehlersuche dreifach:** Schritt 7 („Erst Ursache, dann Behebung … Nicht raten und probieren“) überschneidet sich mit „Eine Vermutung, eine Änderung“ und „Nicht bei der ersten Ursache aufhören“. Schritt 7 kürzen auf „**Fehlersuche:** siehe „So arbeiten die Besten“.“ Grund: Laut Opus-5-Leitfaden korrigiert das Modell Fehler selbst gut („Avoid instructing re-checks it already performs“). Die zwei Beste-Regeln enthalten den eigentlichen Mehrwert.
3. **„Studien zeigen: Diese eine Stopp-Regel senkt das Schummeln von KI-Entwicklern drastisch.“** streichen. Die Regel bleibt. Der Satz verallgemeinert ImpossibleBench zu sehr: BAITBENCH zeigt, dass Hinweise allein nicht verlässlich wirken („Validity aware prompting does not reliably reduce reward hacking“). Was wirklich schützt, sind die Schranken.
4. **Erst messen, dann kürzen:** „Hast du doch Code vor dem Test geschrieben: Code löschen und neu testgetrieben beginnen.“ ersetzen durch „… Test nachziehen und mit `fehlerprobe.py` ERKANNT zeigen“. Böckeler fand keinen Qualitätsunterschied bei 3- bis 8-fachen Tokens. Die Fehlerprobe ist der eigentliche Beweis. Nur mit Eval umsetzen, weil superpowers zeigt, dass Lockerungen die Test-zuerst-Disziplin messbar senken.

**Nicht kürzen (belegt):** die Tabelle „Ausreden, die nicht zählen“ (superpowers 8/10 → 5/10). „Nie mit einer Ankündigung enden“ (Opus-5.5-Leitfaden empfiehlt das ausdrücklich für unbeaufsichtigte Agenten; der Fertig-Hook prüft zusätzlich). Selbstprüfung 1–9 (Pilotdaten 2026-10).

## 7. Bewusst ausgeschlossen
- **Testkontext-Karte nach TDAD** (welche Tests welche Datei prüfen): Unser Entwickler lässt immer die ganze Testsuite laufen. TDAD half kleinen lokalen Modellen, die nur Nachbartests liefen.
- **Value card je Test (gstack):** zu viel Schreibarbeit je Test. Die Kernidee steckt in Übernahme 1.
- **Abdeckungsziel 80 % (ECC):** Zeilenabdeckung als Ziel ist schon in VORBILDER verworfen. Die Oracle-Studie zeigt außerdem: „test file counts substantially overestimate verification strength“.
- **TDD Guard/Probity:** ein Modellaufruf je Bearbeitung, neue Abhängigkeit. Die Pflicht „vorher rot“ belegen wir über Bericht und Fehlerprobe.
- **„Coding or Cheating?“ als neue Prompt-Regel** („keine Lösungen aus Git-Verlauf, anderen Branches oder Worktrees holen“): BAITBENCH zeigt, dass Prompt-Verbote kaum wirken. Das gehört in den Wächter. Offene Frage an den Projektleiter: Sperrt der Wächter auch `git show`/`git cat-file` auf Stände mit verdeckten Tests und Lesezugriffe auf den Hauptordner außerhalb des Worktrees? (nicht geprüft, außerhalb dieses Auftrags)
- **Bericht in eine Datei, Rückmeldung unter 15 Zeilen (superpowers):** betrifft das Zusammenspiel mit dem Projektleiter und die Fertig-Prüfung. Das gehört in die Recherche zum Projektleiter.
- **METR „SWE-bench-passing PRs would not be merged“:** nur über Suchauszüge gesehen, Seite nicht geöffnet. Keine tragende Quelle.
- **Böckeler: TDD ganz aufgeben:** kleine Stichprobe, älteres Modell. Unsere verdeckten Tests und die Rot-Belege brauchen den Test vorher. Nur die Lösch-Regel steht zur Messung (Kürzung 4).

## Gegenprobe „Finde, was fehlt“

Stand 03.12.2026. Geprüft gegen den aktuellen `agents/entwickler.md`; was er schon kann, ist nicht aufgeführt.

**Suchbegriffe:** AI coding agent test-driven development arXiv 2026; coding agents modify/delete tests pull requests; agentic PR test coverage; LLM silent failure swallowed exceptions; over-editing unneeded edits agent patches; API hallucination / library version mismatch; slopsquatting hallucinated packages; GitClear duplication 2026; OpenAI Codex best practices AGENTS.md; Kiro spec tasks.md; GitHub Spec Kit implement test-first; Stripe Minions; AI Engineer 2026 TDD/verifiers; Matt Pocock tdd skill (tracer bullets); GitHub-Suche `tdd agent claude created:>2026-09-01`, `agent skills tdd red green refactor`, `implementer subagent test-driven`. Deutsch: „testgetrieben KI-Agent“, „Fehler verschluckt KI-Code“ (keine ernsthaften neuen Treffer).

### Neue ernsthafte Funde

| Fund | Zitat | Bewertung |
|---|---|---|
| Chen, Mo, He: „Green CI, Swallowed Errors: LLM Agents Clear Warnings but Keep the Bug“, arXiv 2612.02421 (01.12.2026), arxiv.org/abs/2612.02421 | „A passing build does not test the documented error path; pipelines should test it directly.“ Agenten ließen die dokumentierte Ausnahme in 9,7–51,5 % der Fallen verschluckt; ein Prüfschritt gegen den Docstring half allen drei Agenten, ein allgemeiner Hinweis nur einem. | **Neue Praktik.** Unser Agent verbietet verschluckte Fehler allgemein, verlangt aber keinen Test für jeden in der Schnittstelle zugesagten Fehlerfall (Ausnahme muss durchkommen, Fehlerwert muss ankommen). Genau dieser Test fehlt laut Studie, und genau ein allgemeiner Hinweis wirkt kaum. Übernehmen. |
| „Test Coverage Analysis of Agentic Pull Requests“, arXiv 2607.18057, arxiv.org/html/2607.18057v1 | „74.8% add new tests that nonetheless fail to cover the agent's own changed lines.“ | **Teilweise neu.** Rot-vor-Grün und `fehlerprobe.py` sichern einzelne Regeln, aber nicht, dass jede neue Codezeile überhaupt von einem Test ausgeführt wird. Zusammen mit dem nächsten Fund: Abdeckung nur des eigenen Diffs als Hinweisgeber (kein Prozentziel, das bleibt verworfen). |
| Goel, Steenhoek, Hu: „How Much Do Coding Agents Over-Edit, and Why?“, arXiv 2611.34875 (25.11.2026), arxiv.org/abs/2611.34875 | „On average, 11% of an agent patch's code units on SWE-bench Verified are still unneeded, and 89% of those change behavior.“ Eigenen Diff prüfen lassen: „36% recall, 66% precision“; testbasiertes Zurücknehmen fand mehr. | **Bestätigt** „Eigenen Diff Zeile für Zeile lesen“ und zeigt dessen Grenze. Eine nicht ausgeführte neue Zeile ist entweder ungetestetes Verhalten oder überflüssig – stützt die Diff-Abdeckung oben. |
| Wan u. a.: „From Runnable Code to Shippable Applications: Test-Driven …“, ASE '26, arXiv 2605.17242 | „Whole-Project TDD enables coordinated repair and achieves the highest cost efficiency in most configurations“; TDD +15,5 bis 23,7 Prozentpunkte bei starken Modellen. | Bestätigt TDD für starke Modelle; keine neue Regel für ein einzelnes Paket. |
| Abdo, Brom: „A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work“, arXiv 2611.05094 (03.11.2026) | „The weak point was the orchestrator, which runs and judges its own checks.“ Der Ausführer hielt sich an seine deklarierten Dateien. | Bestätigt unser Modell (Dateiliste im Bauplan, Schranken außerhalb des Agenten). Betrifft eher den Projektleiter. Nichts Neues für den Entwickler. |
| Majdoub u. a.: „Understanding and Mitigating Library-Related Issues in LLM-Generated Code“, arXiv 2610.00622 | 84 % der Dateien mit mindestens einem Bibliotheksfehler (falsche Importpfade, erfundene Bibliotheken, veraltete Aufrufe). | Abgedeckt: Strenges TDD führt jeden Aufruf aus, „Warnungen sind ein Befund“ fängt Veraltetes, Abhängigkeits-Schranke fängt erfundene Pakete. Nicht übernehmen. |
| Spracklen u. a.: „We Have a Package for You!“ (USENIX Security 2025), arxiv.org/html/2406.10279v3 | Halluzinierte Pakete „at least 5.2% for commercial models“. | Abgedeckt durch Abhängigkeits-Schranke. |
| GitClear „The Maintainability Gap: AI Code Quality in 2026“, gitclear.com/the_ai_code_quality_maintainability_gap | Laut Seite: verschobener (umgebauter) Code von 21 % auf 3,8 %, Kopieren von 9,4 % auf 15,7 % (Herstellerstudie). | Bestätigt „Keine Duplikate“ und „verschluckte Fehler“. Nichts Neues. |
| Stripe „Minions … Part 2“, stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2 | „give the minion one more chance to fix the failing test locally“, danach Mensch. | Bestätigt begrenzte Runden (bei uns 3) und schnelle lokale Prüfungen. Nichts Neues. |
| OpenAI Codex Best Practices, learn.chatgpt.com/guides/best-practices.md | „Codex can do this loop for you, but only if it knows what "good" looks like.“ | Nichts Neues (Testbefehle und Fertig-Kriterien geben wir schon mit). |
| Matt Pocock `skills/engineering/tdd` (raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/tdd/SKILL.md) | Horizontales Schneiden (alle Tests zuerst, dann aller Code) gilt als Anti-Muster; ein Test, eine Umsetzung, Wiederholung („tracer bullet“). | Weitgehend abgedeckt (Schritt 4 je Kriterium, „Erst der dünne Durchstich“). Keine eigene Regel. |
| Kiro Specs, GitHub Spec Kit (`/speckit.implement`, spec-kit-tdd), kleine neue Repos (aido, tdd-mod, copilot-tdd-harness, specmint-tdd; alle unter 15 Sterne) | Spec-Kit-Doku: TDD steht in der „constitution“, Testaufgaben im Kern-Template optional. | Nichts Neues; Werkzeuge mit Modell-Richter je Schreibzugriff wie TDD Guard (bereits abgelehnt). |

### Übernahmevorschläge aus der Gegenprobe

1. **Selbstprüfung 3 „Grenzfälle“ oder „So arbeiten die Besten“, neue Zeile:**
   > - **Zugesagte Fehlerfälle direkt testen:** Sagt der Bauplan oder die Schnittstelle (Docstring, Typ, Kommentar), dass ein Fehler weitergereicht wird oder ein bestimmter Fehlerwert ankommt, schreibst du dafür einen eigenen Test, der genau das prüft. Änderst du eine Fehlerbehandlung, prüfst du sie vor dem Commit Satz für Satz gegen diese Zusage. Ein grüner Lauf zeigt nicht, dass der Fehlerweg stimmt. Idee „Green CI, Swallowed Errors“ (arXiv 2612.02421).
2. **Optional, Selbstprüfung 1 „Plan-Treue“, ergänzen** (nur wenn das Projekt ein Abdeckungswerkzeug hat, kein Prozentziel):
   > Abdeckung nur für deinen Diff ansehen: Jede neue Codezeile, die kein Test ausführt, ist entweder ungetestetes Verhalten (Test nachziehen) oder überflüssig (löschen). Idee arXiv 2607.18057, 2611.34875.

**Sättigung:** Die übrigen Treffer bestätigen vorhandene Regeln. Videos (AI Engineer 2026: Figma, Sonar, Pocock) nur über Seitentexte/Suchauszüge gesehen, nicht angeschaut.

## Umsetzung und Messung (03.12.2026)
- Übernommen in `agents/entwickler.md`: „Tests prüfen Verhalten, nicht Wortlaut“, „Zugesagte Fehlerfälle direkt testen“ (aus der Gegenprobe), ungültige Eingabe an jeder Systemgrenze (Selbstprüfung 3), Attrappen nur an Außengrenzen (Schritt 4).
- Gekürzt: Fehlersuche in Schritt 7 (steht ausführlicher unter „So arbeiten die Besten“), „ähnlichste Dateien öffnen“ (macht das Modell von selbst), der unbelegte Satz „Studien zeigen … drastisch“.
- Nicht übernommen: „Code löschen und neu beginnen“ ersetzen (erst nach Messung), Diff-Abdeckung (früher verworfen, nur eine Studie).
- Messung: nicht möglich. Der Entwickler arbeitet in einem eigenen Worktree (`isolation: worktree`); `claude plugin eval` sieht dessen Dateien nicht, ein Datei-Grader greift ins Leere. Offen für einen späteren Messfall, der den Bericht des Entwicklers bewertet.
