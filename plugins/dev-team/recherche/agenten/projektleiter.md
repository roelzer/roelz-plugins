# Projektleiter (Orchestrator) – Recherche „Vollständig“

Stand: 03.12.2026. Geprüft gegen `skills/auftrag/SKILL.md` und `wissen/grundgesetz.md` (Version 3.39) sowie `docs/VORBILDER.md`.

## 1. Kurzantwort
Unser Ablauf enthält bereits fast alles, was die Besten für die Rolle „Projektleiter eines Agenten-Teams“ empfehlen: Plan mit Abnahmekriterien, unabhängige Prüfer, Worktrees, höchstens 3 parallele Entwickler, Fix-Schleife mit Obergrenze, Stand in Dateien, Stop-Hook. Neu und belegt sind nur drei Dinge: (1) **jeder Agentenauftrag in fester Form** (Ziel, Eingaben, Grenzen, Antwortform), (2) **ein Zeitbudget je Meilenstein mit Stillstand-Schalter** statt nur einer Schätzung und (3) **geprüfte Meilensteine sofort per PR nach `main`** statt erst am Auftragsende. Die stärkste Kürzung: die **Abwägungsrunde (Phase 4)** streichen. Drei ihrer Agenten sitzen ohnehin im Entscheidungsrat, und ihre „Aussprache“ ist genau die Debattenrunde, die wir früher bewusst nicht übernommen haben. Neuere Studien (2026) bestätigen unseren Kurs: Parallele Agenten lohnen sich nur bei sauber trennbaren, schweren Aufgaben, und der zentrale Leiter als Prüfstelle begrenzt Fehlerketten.

## 2. So habe ich gesucht
**Suchraum (jede Quellenart abgehakt):**
- [x] Fachleute und Standardwerke: Shape Up (Basecamp), DORA (Trunk-Based Development, Small Batches, Bericht 2025), Pragmatic Engineer „How to lead a project“, METR-Studie
- [x] GitHub-Repo-Suche nach Sternen: „claude code orchestrator subagents“, „multi-agent software development“, `topic:claude-code`, `topic:multi-agent`, `topic:ai-agents`, „awesome-claude-code“, „spec-driven development“, „agent team orchestration“, neue Repos seit 01.09.2026, „superpowers alternative“
- [x] GitHub-Code-Suche: `orchestrator subagent dispatch filename:SKILL.md`, `tech lead delegate subagents filename:SKILL.md`, `orchestrator path:agents parallel worktree`, `project manager … filename:CLAUDE.md`
- [x] Sammlungen und Marktplätze: obra/superpowers, wshobson/agents (conductor), BMAD, ruflo (früher claude-flow), SuperClaude (PM-Agent), spec-kit (`/analyze`), OpenSpec, Kiro, gstack, addyosmani/agent-skills, oh-my-claudecode, get-shit-done, Compound Engineering, ccpm, Ralph-Schleife, awesome-claude-code (Abschnitt Agent Orchestration), anthropics/claude-plugins-official, Aider, OpenHands, Devin-Bericht
- [x] Anthropic offiziell: Multi-Agent-Research-System, Building effective agents, Effective context engineering, Harness design (März 2026), C-Compiler mit parallelen Claudes, Claude-Code-Best-Practices, Agent-Teams-Doku, „Building multi-agent systems“ (Jan. 2026), „When to fold subagents“ (Okt. 2026), „Safely scaling multi-agent teams with Fable 5.2“ (Nov. 2026), Message threads (Nov. 2026)
- [x] Studien: MAST „Why do multi-agent LLM systems fail“ (arXiv 2503.13657), Google „Towards a science of scaling agent systems“ (arXiv 2512.08296), arXiv 2610.10263 (dynamische Nebenläufigkeit), 2611.33893 (parallele Subagenten), 2606.00953 (Co-Coder), 2607.09510 (Fehlerverläufe von CLI-Agenten), METR (Juli 2025, Update Feb. 2026)
- [x] Communities: Hacker News, Reddit (über Suche, nur Zweitquellen gefunden), Fachblogs (martinfowler.com „Orchestrator's Tax“, Addy Osmani, EveryDev-Vergleich)
- [x] Neuheiten der letzten 3 Monate: claude.com-Agenten-Kategorie (Okt.–Nov. 2026), arXiv Okt./Nov. 2026, neue GitHub-Repos seit Sept. 2026
- [x] Deutsch und Englisch (deutsche Suche fand nur Doku-Übersetzungen, keine eigenen Erfahrungsberichte)

**Suchbegriffe:** orchestrator subagents, lead agent delegation, multi-agent coding failures, parallel subagents effective, agent teams best practices, tech lead skill, appetite circuit breaker, trunk-based small batches AI, Claude Code Subagenten Orchestrierung Erfahrungen, Projektleiter Agent.

**Geprüft:** rund 45 Kandidaten (ca. 25 Repos, ca. 20 Artikel/Studien/Dokus), davon 34 Quellen geöffnet.

**Sättigung:** Runde 2 (awesome-claude-code Abschnitt „Agent Orchestration“, neue Repos seit Sept. 2026, HN/Reddit, „Alternativen zu …“, EveryDev-Vergleich der fünf großen Frameworks) und Runde 3 (claude.com-Artikel Okt.–Nov. 2026, Ralph, Compound Engineering, ccpm, BMAD-Doku, Kiro) brachten keine neue Praktik mehr, nur Bestätigungen der Kandidaten aus Runde 1 (z. B. Ralphs Stillstand-Schalter bestätigt Übernahme 2). Die Spitzengruppe (Anthropic-Delegationsregeln, Shape-Up-Budget, DORA kleine Stände) taucht in jeweils mindestens drei unabhängigen Quellen auf.

**Gegenprobe „Finde, was fehlt“:** folgt.

## 3. So arbeiten die Besten
| Praktik | wogegen sie hilft | Quelle und Zitat | Belastbarkeit |
|---|---|---|---|
| Jeder Agentenauftrag nennt Ziel, Antwortform, Werkzeuge/Quellen und Grenzen | Agenten verstehen den Auftrag falsch oder machen doppelte Arbeit | [Anthropic, Multi-Agent Research System](https://www.anthropic.com/engineering/multi-agent-research-system): „Each subagent needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries.“ | hoch |
| Bessere Rollenbeschreibung und eine Ziel-Prüfung am Ende messbar wirksam | „Aufgabe missachtet“ (11,8 % der Fehler), falsche Prüfung (9,1 %) | [MAST, arXiv 2503.13657 v3](https://arxiv.org/html/2503.13657v3): „+9.4% success rate increase for ChatDev“ (nur Rollen-Spezifikation), „+15.6% improvement in task success“ (Ziel-Prüfung) | mittel (ein System, GPT-4o) |
| Kurze, verdichtete Antworten der Agenten | Kontext des Leiters läuft mit Rohausgaben voll | [Anthropic, Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): „returns only a condensed, distilled summary of its work (often 1,000-2,000 tokens)“; [Claude-Code-Best-Practices](https://code.claude.com/docs/en/best-practices): „Ask for short summaries back“ | hoch |
| Aufgabenspezifische Angaben in den Startauftrag, Agent erbt den Verlauf nicht | fehlender Kontext beim Agenten | [Agent-Teams-Doku](https://code.claude.com/docs/en/agent-teams): „they don't inherit the lead's conversation history … Include task-specific details in the spawn prompt“ | hoch |
| Festes Zeitbudget, Umfang passt sich an („fixed time, variable scope“) | Endlos-Projekte, Schätzungen, die nur wachsen | [Shape Up, Kap. 3](https://basecamp.com/shapeup/1.2-chapter-03): „Estimates start with a design and end with a number. Appetites start with a number and end with a design.“ | mittel (Praxis, keine Studie) |
| Kein automatisches Verlängern bei Überschreitung („circuit breaker“) | ein Projekt frisst alle Zeit | [Shape Up, Kap. 8](https://basecamp.com/shapeup/2.2-chapter-08): „If they don't finish, by default the project doesn't get an extension.“ | mittel |
| Umfang „hämmern“: Wünschenswertes markieren und zuerst streichen | Fertigwerden scheitert an Nebensachen | [Shape Up, Kap. 14](https://basecamp.com/shapeup/3.5-chapter-14): „They're marked with a tilde (~) in front“ | mittel |
| Agenten brauchen ein Zeitsignal von außen | Agenten merken nicht, wie viel Zeit vergeht | [Carlini, C-Compiler](https://www.anthropic.com/engineering/building-c-compiler): „will happily spend hours running tests instead of making progress“; [Fable-5.2-Teams](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/): „19 automatic reminders of how much time remained“ | mittel–hoch |
| Unbeaufsichtigte Läufe brauchen eine Obergrenze | Läufe ohne Ende | [Claude-Code-Best-Practices](https://code.claude.com/docs/en/best-practices): „Give it a cap on turns or spend“ | hoch |
| Stillstand-Schalter nach wiederholten Runden ohne Fortschritt | Schleifen, die nichts mehr bringen | [Ralph for Claude Code](https://github.com/frankbria/ralph-claude-code): „Opens circuit after 3 loops with no progress or 5 loops with same errors“; [oh-my-claudecode autopilot](https://raw.githubusercontent.com/Yeachan-Heo/oh-my-claudecode/main/skills/autopilot/SKILL.md): bei gleichem Fehler dreimal „stop and report the fundamental issue“ | mittel |
| Erkunden und Delegieren darf das Budget fürs Bauen nicht auffressen | Agenten-Overhead verdrängt die eigentliche Arbeit | [arXiv 2610.10263](https://arxiv.org/html/2610.10263): „excessive investigation and delegation consume the execution budget needed to complete the implementation“ | mittel (eine Studie, 2.124 Läufe) |
| Kleine Stände, oft nach `main`, keine Integrationsphase | große Merges bringen Fehler; KI erhöht Instabilität | [DORA Trunk-Based](https://dora.dev/capabilities/trunk-based-development/): „Don't have code freezes and don't have integration phases.“; [DORA Small Batches](https://dora.dev/capabilities/working-in-small-batches/): „Working in small batches amplifies the positive impact of AI adoption“ | hoch (Befragungen, viele Jahre) |
| Kleinere PRs mit Agenten | schwer prüfbare Riesen-PRs | [gstack](https://github.com/garrytan/gstack): PRs „median 1,292 to 422 changed lines“ bei mehr Durchsatz (Eigenmessung) | niedrig (Eigenangabe) |
| Zentraler Leiter als Prüfstelle | Fehler pflanzen sich über Agenten fort | [Google, Scaling Agent Systems](https://arxiv.org/abs/2512.08296): Fehlerverstärkung 17,2× unabhängig vs. 4,4× zentral; Orchestrator als „validation bottleneck“ | hoch – **haben wir** |
| Parallel nur bei trennbaren Aufgaben, nicht bei sequentiellen | Qualitätsverlust durch Koordination | [Google Research Blog](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/): sequentiell „degraded performance by 39-70%“; [arXiv 2611.33893](https://arxiv.org/abs/2611.33893): sonst „mainly add cost“ | hoch – **haben wir** (Architekt markiert, max. 3) |
| Nach Kontext schneiden, nicht nach Rollen; kein Organigramm aus Agenten | „Stille Post“ zwischen Rollen | [Anthropic, Building multi-agent systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them): „an agent handling a feature should also handle its tests“; [When to fold subagents](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop): Architektur wird sonst „a copy of their org chart“ | hoch – stützt Kürzung 1; Ausnahme bewusst: getrennte Prüfer (Verifikations-Muster) |
| Mehr Agenten kosten 3–10× Tokens | Kosten ohne Qualitätsgewinn | [Anthropic, Building multi-agent systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them): „typically use 3-10x more tokens“ | hoch |
| Gerüst bei jedem Modellwechsel prüfen | veraltete Regeln | [Harness Design](https://www.anthropic.com/engineering/harness-design-long-running-apps): „every component in a harness encodes an assumption about what the model can't do on its own“ | hoch – steht schon als offener Vorschlag 8 in VORBILDER |
| Keine „mach weiter“-Appelle, stattdessen Prüfung/Hook | Überarbeitung durch Appelle | [Claude-Code-Best-Practices](https://code.claude.com/docs/en/best-practices): „lines like that are more likely to cause over-work than fix a stall“ | hoch – stützt Kürzung 2 |
| Fehler beginnen früh, frühe Prüfung | Fehler bleiben bis zum Ende unentdeckt | [arXiv 2607.09510](https://arxiv.org/abs/2607.09510): „typically begin within the first few execution steps“ | mittel – **haben wir** (Prototyp, Schnellprüfung) |
| Risiken offen und früh melden, Schwierigstes zuerst | späte Überraschungen | [Shape Up, Kap. 13](https://basecamp.com/shapeup/3.4-chapter-13): „push the scariest work uphill first“; [Pragmatic Engineer](https://blog.pragmaticengineer.com/how-to-lead-a-project-in-software-development/): „Call out risks honestly as they arise“ | mittel – **haben wir** beim Pragmatiker |
| Teams-Faustregel 3–5, eher 2–4 je Welle | Koordinationsaufwand | [Agent-Teams-Doku](https://code.claude.com/docs/en/agent-teams): „Three focused teammates often outperform five scattered ones.“; [Fowler, Orchestrator's Tax](https://martinfowler.com/articles/orchestrator-tax.html) | hoch – **haben wir** (3) |

## 4. Fertige Agenten, Skills, Prompts und Werkzeuge
Sterne und letzter Push laut GitHub-Suche am 03.12.2026; Lizenz laut GitHub-API (LICENSE nicht einzeln geöffnet).

| Name | Link | Sterne | letzter Push | Lizenz | was es kann | Bewertung |
|---|---|---|---|---|---|---|
| obra/superpowers (subagent-driven-development) | https://github.com/obra/superpowers | 331.713 | 28.11.2026 | MIT | frischer Entwickler je Aufgabe, Aufgaben-Brief statt ganzer Plan, zwei Prüfungen, Fix-Schleife, Ledger-Datei | schon übernommen (VORBILDER); neu nur „Never make a subagent read the whole plan file“ – haben wir sinngemäß („gezielt die Dateien“) |
| github/spec-kit (`/analyze`) | https://github.com/github/spec-kit | 153.577 | 02.12.2026 | MIT | prüft Spezifikation, Plan, Aufgaben gegeneinander: Lücken, Widersprüche | haben wir (jede Anforderung ein Paket, Kritiker) |
| garrytan/gstack | https://github.com/garrytan/gstack | 143.307 | 03.12.2026 | MIT | Plan-Reviews, Review-Panel, Ship mit PR-Nachweis, Kennzahlen | Eigenmessungen; stützt „kleinere PRs“, sonst nichts Neues; Plan-Reviews laut eigener Seite ohne gemessenen Gewinn |
| addyosmani/agent-skills | https://github.com/addyosmani/agent-skills | 122.249 | 03.12.2026 | MIT | 26 Skills, `orchestration-patterns.md` (Tiefe ≤ 1, Personas rufen keine Personas) | haben wir („Agenten starten keine Agenten“) |
| ruvnet/ruflo (claude-flow) | https://github.com/ruvnet/ruflo | 82.802 | 03.12.2026 | MIT | Schwärme, „Queen-led hierarchy“ | ablehnen: nur Eigen-Benchmarks, schwer, widerspricht Studien zu Schwärmen |
| Fission-AI/OpenSpec | https://github.com/Fission-AI/OpenSpec | 76.308 | 03.12.2026 | MIT | Spezifikation zuerst | haben wir (Lastenheft, Plan) |
| bmad-code-org/BMAD-METHOD | https://docs.bmad-method.org/ | 56.104 | 03.12.2026 | NOASSERTION | Rollen-Team, Fast Lane vs. Full Depth | Fast Lane haben wir (Werkzeug/Werkstatt); Rest schon geprüft |
| anthropics/claude-plugins-official | https://github.com/anthropics/claude-plugins-official | 49.029 | 03.12.2026 | Apache-2.0 | offizielle Plugins | keine eigene Orchestrator-Rolle gefunden, die über VORBILDER hinausgeht |
| wshobson/agents (conductor) | https://github.com/wshobson/agents | 43.173 | 02.12.2026 | MIT | Tracks, Phasen, manuelle Prüfpunkte, Revert je Phase | haben wir (Meilensteine, Basis-Commits) |
| Yeachan-Heo/oh-my-claudecode (autopilot) | https://github.com/Yeachan-Heo/oh-my-claudecode | 41.173 | 02.12.2026 | MIT | Phasen bis Abschluss, QA bis 5 Runden, Abbruch bei 3× gleichem Fehler, Token-Budget je Phase | Idee übernehmen (Übernahme 2) |
| EveryInc/compound-engineering-plugin | https://github.com/EveryInc/compound-engineering-plugin | 26.319 | 03.12.2026 | MIT | Lernen nach jedem Zyklus, „80% … planning and review“ | haben wir (Lektionen, Gehirn) |
| SuperClaude_Framework (PM-Agent) | https://github.com/SuperClaude-Org/SuperClaude_Framework | 23.980 | 27.11.2026 | MIT | PM-Agent dokumentiert, analysiert Fehler | haben wir; keine Messwerte |
| frankbria/ralph-claude-code | https://github.com/frankbria/ralph-claude-code | 9.742 | 02.12.2026 | MIT | Schleife mit Stillstand-Schalter und Ausstiegssignal | Idee übernehmen (Übernahme 2) |
| automazeio/ccpm | https://github.com/automazeio/ccpm | 8.480 | 04.11.2026 | MIT | PM über GitHub-Issues und Worktrees | nichts Neues |
| gsd-build/get-shit-done | https://github.com/gsd-build/get-shit-done | 64.098 | 31.05.2026 | MIT | archiviert, Nachfolger „GSD Core“ | ausgeschlossen (archiviert) |
| Kiro (Specs, Wellen) | https://kiro.dev/docs/specs/ | – | – | proprietär | Abhängigkeitsgraph → Wellen, innerhalb parallel | haben wir (parallele Gruppen) |
| Claude Code Agent Teams | https://code.claude.com/docs/en/agent-teams | – | – | Doku | Leiter, Aufgabenliste, Hooks `TaskCompleted`/`TeammateIdle` | experimentell, kein Fortsetzen nach `/resume` – vorerst nicht |
| Co-Coder (Studie) | https://arxiv.org/abs/2606.00953 | – | – | Studie | Aufteilung nach Abhängigkeitsgraph, Hub-Dateien isolieren | Idee steckt im Architekten-Paketschnitt; kein Werkzeug zum Einsetzen |

Nur über Listen gesichtet (Kurzbeschreibung, keine eigene Rolle-Neuheit): josstei/maestro-orchestrate, OrchestratorInc/agent-orchestrator, Paradev, bytedance/deer-flow, VoltAgent/awesome-claude-code-subagents, vijaythecoder/awesome-claude-agents, iamtouchskyer/opc, Claude Squad, RIPER-Workflow, Mycelium, Plannotator.

## 5. Was wir übernehmen
**Übernahme 1 – Agentenauftrag in fester Form** (höchste Wirkung, auch offener Vorschlag 4 aus VORBILDER, jetzt mit frischen Belegen)
Zielstelle: `skills/auftrag/SKILL.md`, „Zu Beginn“, den Punkt „Jeder Agent bekommt genau das …“ ersetzen:
> - **Jeder Agentenauftrag hat fünf Teile:** Ziel in einem Satz (wozu das Ergebnis dient), Eingaben als Pfade oder Commit-Bereich (nie eingefügter Code oder dein Verlauf), Grenzen (was nicht zu tun ist), Antwortform mit Länge (Urteil zuerst, höchstens etwa 300 Wörter, Details in die Berichtsdatei), Fertig-Kriterium. Was im Steckbrief unter „Bekommt nicht“ steht, bleibt draußen. Prüfer sehen die Urteile anderer erst nach ihrem eigenen. (Idee Anthropic „Multi-Agent Research System“; MAST-Studie: bessere Rollenbeschreibung +9,4 %)

**Übernahme 2 – Zeitbudget je Meilenstein mit Stillstand-Schalter**
Zielstelle: `wissen/grundgesetz.md`, „Haltung“, Punkt 4 „Schätzung immer als Uhrzeit“ ergänzen (oben, damit es wirkt):
> - **Budget statt nur Schätzung:** Jeder Meilenstein bekommt ein Zeitbudget als Uhrzeit, im Stand-Kasten steht „verstrichen / Budget“. Ist das Budget um die Hälfte überschritten, wird nicht still verlängert: Soll- und Ideen-Anforderungen gehen unter „Als Nächstes“, die Muss-Anforderungen werden fertig, mit einer Zeile in `docs/ENTSCHEIDUNGEN.md`. Drei Runden hintereinander ohne neuen grünen Test oder Commit: anhalten, Ursache in einem Satz, Paket neu schneiden oder an den Architekten. (Idee Shape Up „Appetite“ und „Circuit Breaker“; Anthropic C-Compiler: Agenten merken nicht, wie die Zeit vergeht; Ralph-Schleife)

Mechanisch dazu (für später, braucht ein Skript): Der Durchlauf-Hook nennt verstrichene Zeit und Budget und lässt nach drei Fortsetzungen ohne neuen Commit den Stopp zu (deckt offenen Vorschlag 10 und das „Zeitsignal“ aus Vorschlag 12 ab).

**Übernahme 3 – Geprüfte Meilensteine sofort nach `main`**
Zielstelle: `wissen/grundgesetz.md`, „Grenzen der Autonomie“, Punkt „Arbeitsbranch“: „am Ende des Auftrags (bzw. eines Meilensteins, wenn Simon es so will)“ ersetzen durch:
> **nach jedem fertig geprüften Meilenstein** per Pull Request nach `main` (Schranke `--rolle projektleiter` grün, Gesamtprüfung gelaufen), nicht erst am Auftragsende. Liefert `main` automatisch aus, bleibt es bei der bisherigen Regel (Auslieferung nur mit Erlaubnis). (Idee DORA „Trunk-Based Development“ und „Working in small batches“: kleine Stände verstärken den Nutzen von KI)

Bewusst nicht in Phase A (Prototyp, noch ungeprüft) – dort bleibt „nichts nach `main`“.

## 6. Kürzen
1. **Phase 4 „Abwägungsrunde“ streichen** (Skill `auftrag`, rund 5 Zeilen, plus Erwähnungen in Grundgesetz „Stufen“/„Ablauf“). Grund: `fachexperte`, `pragmatiker`, `langfrist-architekt` sitzen alle drei auch im Entscheidungsrat (`wissen/rat.md`); die „Aussprache“ ist eine Debattenrunde, die VORBILDER ausdrücklich nicht übernimmt („der Gewinn kommt laut Studien fast nur aus Mehrheitsentscheid“). Anthropic: Mehr-Agenten-Aufbauten kosten „3-10x more tokens“ und werden leicht „a copy of their org chart“. Ersatz: tragende Fragen gehen wie heute an den Rat; ohne tragende Frage entfällt beides.
2. **Appelle zum Weitermachen kürzen, Mechanik behalten.** „Durchlaufen ohne Leerlauf“, „Weiterlaufen, bis Simon morgens ‚oh wow‘ sagt“, „Ein Auftrag endet erst, wenn …“ und „Agenten machen weiter …“ sagen viermal dasselbe; Stop-Hook und `ziel_pruefen.py` setzen es durch. Ein Satz mit Verweis auf den Hook genügt. Beleg: Claude-Code-Best-Practices – solche Zeilen „more likely to cause over-work than fix a stall“. Simons Zitate bleiben einmal stehen.
3. **Grundgesetz-Abschnitte „Stufen“ und „Ablauf (Stufe Normal und Groß)“** wiederholen den Skill `auftrag` (Kurzwort `voll`). Auf einen Verweis kürzen. Beleg: eigene Messung „Regeln oben wirken, tief unten gehen sie unter“ und Best Practices: „If the line is getting lost in a long file, the file needs to be shorter.“
4. **Fettdruck und NIE/IMMER sparsam** (Best Practices: Betonung lässt das Modell Regeln „over-apply“) – deckt sich mit offenem Vorschlag 13.
5. Kandidat zum Messen, nicht blind streichen: der Kontext-Wächter-Teil mit Prozentschwellen. Best Practices: „running out is rare“ bei 1-Mio-Fenstern und automatischer Zusammenfassung. Die Übergabedatei bleibt sinnvoll; die Prozent-Regeln nur nach Messung entfernen.

## 7. Bewusst ausgeschlossen
- **Agent Teams (experimentell) statt Subagenten:** kein Fortsetzen nach `/resume`, Aufgabenstatus „can lag“, Teams entstehen ungefragt – passt nicht zu langen Läufen über Nacht.
- **Schwärme / viele parallele Entwickler** (ruflo, Fable-5.2-Experiment mit 1.000 Agenten): Mathe-Beweise mit perfektem Prüfer (Lean) sind nicht übertragbar; für Code zeigen Studien 2026 nur 1–5 Punkte Gewinn bei bis zu 3,8× Kosten.
- **„Nach Kontext schneiden statt nach Rollen“ ganz umsetzen** (Entwickler schreibt auch die Abnahmetests): widerspricht unserer bewusst getrennten, verdeckten Abnahme; Anthropic nennt den getrennten Prüfer selbst als sinnvolles Muster („verification subagent“).
- **Superpowers „nie parallel bauen“:** schon in VORBILDER begründet abgelehnt; neue Studien stützen „parallel nur bei trennbaren Paketen“, also unsere Regel.
- **Mensch genehmigt jeden Merge** (Best Practices, Addy Osmani): Simon hat ausdrücklich Autonomie gewählt; Schranke und Reviewer ersetzen das.
- **Plan-Freigabe je Teammitglied** (Addy Osmani): bei uns liefert der Architekt den Bauplan vorab; doppelt.
- **Review-Panel aus mehreren Prüfern je PR** (gstack, 78,9 % vs. 42,2 %): Eigenmessung auf eigenen Fehlern, 2,4× Kosten; Thema gehört zur Reviewer-Recherche.
- **METR-Zahlen als Begründung für Zeitregeln:** Die Folgestudie wurde wegen Auswahlverzerrung aufgegeben (Update 24.02.2026); zu unsicher.
- **get-shit-done:** archiviert. **Devin-Jahresbericht:** nur Herstellerangaben, keine übertragbare Praktik gefunden.
- **Reddit:** über die Suche keine Originalthreads erreichbar; nur Zweitquellen, deshalb nicht als Beleg genutzt.
