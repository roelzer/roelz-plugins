# Recherche: angreifer (03.12.2026)

## 1. Kurzantwort
Unser Angreifer hat die Grundlagen der Besten schon: erst denken (Bedrohungsmodell, drei wertvollste Wege), Widerlegungsversuch mit zweitem Testkonto und frischer Sitzung, Nachweis statt Ausnutzung (eine fremde Zeile beweist IDOR), Muster weitersuchen, Nachtest muss scheitern, Scanner-Treffer erst von Hand bestätigen, WSTG/ASVS-Raster. Drei belegte Dinge fehlen und sind nachweislich besser: **(1) Signal bestätigen statt Statuscode glauben** – eine HackerOne-Messung zeigt, dass KI-Angreifer bei `200 OK` „erfolgreich angemeldet“ melden, obwohl die Anmeldung scheiterte; der Beweis muss die unerlaubte Wirkung selbst zeigen, nicht nur den Code. **(2) Wirkung nicht aufblasen** – Shannon: übertreiben ist derselbe Fehler wie übersehen; nur behaupten, was man gesehen hat, und enger formulieren, wenn die Beobachtung enger ist. **(3) Boden für die Schwere** – Shannon: ein „Fund“, bei dem niemand etwas Fremdes in der Hand hält, hat keine Stufe (auch nicht „niedrig“); wenn die eigene Begründung schon den Grund enthält, warum es egal ist, ist es kein Fund. Kürzen lässt sich die Pflichtfrage-Liste, die die Überschriften des Ablaufs wiederholt. Ein Messfall bietet sich an (200-ohne-Wirkung nicht als Fund melden).

## 2. So habe ich gesucht
**Suchraum (alle abgehakt):**
- [x] Fachleute und Standardwerke: OWASP WSTG 4.2 (Coverage-Raster bei Shannon gegengelesen), OWASP ASVS 5, PortSwigger Web Security Academy (IDOR-Testworkflow: zwei Konten, Angreifer/Opfer, CRUD), PTES/„Web Application Hacker's Handbook“ (über Sekundärquellen, Methodik bekannt)
- [x] GitHub Repo-Suche nach Sternen: „ai pentest“, „autonomous pentesting agent“, `topic:ai-pentest`, `topic:pentest`, `topic:offensive-security llm`, `topic:llm-security agent`, „pentest claude-code“, „red team agent claude“, „awesome ai pentest“, „代码审查/渗透 agent“
- [x] GitHub Code-Suche: `filename:SKILL.md` mit „pentest/ai-pentest/red-team“, `path:agents` Red-Team/Pentester, `path:skills/vulnerabilities`
- [x] Fertige Sammlungen/Marktplätze: Strix, Shannon (Keygraph), PentestGPT, CAI (Alias Robotics), PentAGI, Nebula, HexStrike, ARTEX, XBOW-Berichte, Anthropic security-review, trailofbits/skills, wshobson/agents, VoltAgent, 0xSteph/pentest-ai-agents, transilienceai/communitytools, xalgorix, NeoTheCapt/RedteamAgent, H-mmer/pentest-agents
- [x] Awesome-/Landschaftslisten: Yeti-791/Awesome-Offensive-AI-Agentic-Landscape, Ed-Marcavage/awesome-security-agent-harnesses, scadastrangelove/awesome-ai-security-tools
- [x] Anthropic-Doku/Blog: Cyber Verification Program (CVP, support.claude.com/14604842), Responsible Scaling (Cyber), security-review-Action
- [x] Studien/Benchmarks: HackerOne „agentic AI vs human pentesters“ (ARTEMIS/ARTEMIS-Benchmark, FP-Rate), XBOW „we ran 1060 autonomous attacks“, Doyensec-Vergleich (Aikido/XBOW, über Shannon-Follow-up), Strix XBEN/XBOW-Benchmark 96 %, arXiv 2605.10834, Invicti/Strobes (Hersteller-Benchmarks, als Behauptung gewertet)
- [x] Communities: Hacker News, r/netsec, r/bugbounty (über Websuche), Dark Reading „AI supplant pen testers“
- [x] Neuheiten letzte 3 Monate (pushed:>2026-09-03): Decepticon, Pentest-Swarm-AI, xalgorix, LuaN1aoAgent, pentestcode, redcell, vulnerator-ai – kein neuer Praktik-Typ, nur mehr Werkzeuge derselben Muster
- [x] Deutsch: „KI Pentest Agent Erfahrungen Falschmeldungen“, „autonomer Angriff Testkopie“ – nur Anbieter-Blogs, nichts Neues
- [ ] Videos (YouTube): nicht gezielt – Inhalte der Vorträge tauchten als Text auf; keine Praktik nur per Video belegt

**Suchbegriffe (Auswahl):** ai pentest, autonomous pentesting agent, offensive security llm agent, proof of exploitation, false positive AI pentester, IDOR two accounts verification, severity reasoning exploit, no exploit no report, red team SKILL.md, KI-Angreifer Testkopie, Rechtefehler Nachweis.

**Geprüfte Kandidaten:** rund 55 Repos/Quellen angesehen, davon 2 tief gelesen (Shannon-Prompts, Strix-Skills), etwa 12 Repos nach Metadaten/README bewertet, der Rest aussortiert (Kommandozeilen-Werkzeugketten ohne Methodik, Marketing, China-Dictatorship-Treffer als Rauschen).

**Sättigung:** Zwei volle Runden (Repo-Suche + Code-Suche + Landschaftslisten + Neuheiten) brachten keinen neuen ernsthaften Praktik-Typ; die Spitzengruppe (Strix, Shannon, XBOW/HackerOne-Studien) taucht in mehreren Listen und Benchmarks auf. Gegenprobe „Finde, was fehlt“: siehe letzter Abschnitt.

## 3. So arbeiten die Besten
| Praktik | Wogegen | Quelle (Zitat) | Belastbarkeit |
|---|---|---|---|
| **Signal bestätigen, nicht den Statuscode** – der Beweis muss die unerlaubte Wirkung selbst zeigen (fremde Daten in der Antwort, geänderter Zustand), nicht nur `200`. | KI-Angreifer melden Fehlalarme, weil sie `200 OK` als Erfolg lesen. | HackerOne, agentic AI vs human pentesters: KI-Agenten „misinterpreted HTTP 200 responses and reported 'successful authentication' even when the login attempt had actually failed“. | hoch (gemessener Vergleich mit menschlichen Testern) |
| **Wirkung nicht aufblasen** – nur behaupten, was direkt beobachtet wurde; enger formulieren, wenn die Beobachtung enger ist; Titel sagt, was falsch ist, nicht den schlimmsten denkbaren Fall. | erfundene/übertriebene Funde, die Vertrauen zerstören und Aufmerksamkeit von echten Funden abziehen. | Shannon `_reporting-standards.txt`: „Overstating a finding is a reporting failure of the same order as missing one.“ und „Where the observation is narrower than the claim you want to make, make the narrower claim.“ | hoch (durchgängiges Prinzip, in Prompt verankert) |
| **Boden für die Schwere** – hält niemand etwas Fremdes in der Hand (nur eigene Daten/eigene Sitzung betroffen), hat der Fund keine Stufe, auch nicht „niedrig“. Selbsttest: enthält die eigene Begründung schon den Grund, warum es egal ist, ist es kein Fund. | KI-Angreifer blasen Nicht-Funde zu „low/info“ auf. | Shannon `_severity-reasoning.txt`: „If nobody ends up holding anything they should not … then the finding has no consequence to rate“ und „Your own rationale must not refute your finding.“ | mittel-hoch (klare Regel, von einem Anbieter) |
| **Blockiert ≠ kein Fund** – ein Schutz, der dem Angriff standhält, ist kein Fund (kein „blockiert“); „blockiert“ nur für äußere Hürden (fehlendes Werkzeug, Ablehnung), nicht für eine wirksame Abwehr. | verwechselte Verdikte: wirksame Abwehr als „nicht geprüft“ abtun oder umgekehrt. | Shannon exploit-authz: „Security features that withstand bypass attempts = FALSE POSITIVE. External constraints = `blocked`.“ | mittel |
| **Rechteprüfung an allen Wegen** – dieselbe Funktion über API, GraphQL-Resolver, Sammel-/Massen-Endpunkte prüfen; Massen-Endpunkte prüfen oft nur das erste Element; gültige fremde IDs aus Listen/Export holen. | IDOR, das nur auf einem Weg geschlossen ist. | Strix idor.md: „Batch endpoints (bulk update/delete) often validate only the first element; include cross-tenant IDs mid-array.“ | mittel (gute Technik, aber detailreich für unseren Agenten) |

## 4. Fertige Agenten, Skills, Werkzeuge
| Name | Link | Sterne | letzter Commit | Lizenz | Was es kann | Bewertung |
|---|---|---|---|---|---|---|
| Strix | github.com/usestrix/strix | 78817 | 2026-12-03 | Apache-2.0 | KI-Angreifer, Docker, Schwachstellen-Skills je Klasse, XBEN 96 % | Idee übernehmen (schon im Werkzeugkasten als Scanner), Code nicht kopieren |
| Shannon | github.com/KeygraphHQ/shannon | 52614 | 2026-12-02 | AGPL-3.0 | Quellcode→Angriffspfad→echter Exploit, „No exploit, no report“, SARIF, Prompts offen | Ideen übernehmen (Berichts- und Schwere-Disziplin); AGPL → nie Code übernehmen, nur als eigenes Programm |
| XBOW (Berichte) | xbow.com/blog | – | – | – | 1060 Funde, #1 HackerOne, deterministische Validierung statt LLM | Beleg für „Nachweis statt LLM-Behauptung“ |
| PentestGPT | github.com/GreyDGL/PentestGPT | 16713 | 2026-07-14 | MIT | geführter Pentest-Assistent | älter, Idee bereits abgedeckt |
| PentAGI | github.com/vxcontrol/pentagi | 35573 | 2026-11-13 | MIT | autonome Agenten für Pentest-Aufgaben | eigenständiges Produkt, keine neue Methodik |
| CAI | github.com/aliasrobotics/cai | 9890 | 2026-08-22 | NOASSERTION | Cybersecurity-AI-Framework | Framework, nichts zu übernehmen |
| 0xSteph/pentest-ai-agents | github.com/0xSteph/pentest-ai-agents | 2509 | 2026-10-06 | MIT | Claude-Code-Subagenten für Offensive | ähnliche Idee, keine belegte Praktik darüber hinaus |
| HackerOne-Benchmark | hackerone.com/blog/agentic-ai-vs-human-pentesters-benchmarking | – | – | – | Vergleich KI vs. Mensch, FP-Raten, 200-Fehlinterpretation | Beleg für Praktik 1 |

## 5. Was wir übernehmen
1. **Signal bestätigen (Praktik 1).** In „So arbeiten die Besten“ nach „Nachweis statt Ausnutzung“ einfügen:
   > „**Signal prüfen, nicht den Statuscode glauben:** `200 OK` heißt nicht ‚geklappt‘. Ein Fund zählt erst, wenn die Antwort die unerlaubte Wirkung selbst zeigt – fremde Daten im Text, geänderter Zustand, echte Zeitverzögerung. Bei Anmelde-Umgehung: beweise mit einem geschützten Folgeaufruf, dass du wirklich drin bist (Idee: HackerOne, KI-Angreifer meldeten bei `200` fälschlich ‚angemeldet‘).“
   Zusätzlich in Pflichtfrage 13 ergänzen: „… passender Eingabe **und einer Antwort, die die Wirkung belegt, nicht nur einem `200`**.“
2. **Wirkung nicht aufblasen (Praktik 2).** In „So arbeiten die Besten“ nach „Behebbar melden“:
   > „**Wirkung nicht aufblasen:** Übertreiben ist so schlimm wie Übersehen. Schreibe nur, was du gesehen hast; ist die Beobachtung enger als die Behauptung, nimm die engere. Kein ‚könnte theoretisch‘ – belegen oder weglassen (Idee: Shannon, No-exploit-no-report).“
3. **Boden für die Schwere (Praktik 3).** Beim Schwere-/Sicherheitsabsatz oder als Pflichtfrage-Zusatz:
   > „**Boden für die Schwere:** Hält niemand etwas Fremdes in der Hand (nur eigene Daten, nur die eigene Sitzung), ist es kein Fund – auch nicht ‚niedrig‘. Selbsttest: Steht in deiner eigenen Begründung schon der Grund, warum es egal ist, dann schließe ihn (Idee: Shannon severity-reasoning).“

## 6. Kürzen
- **Pflichtfragen 2–9 wiederholen die Überschriften aus „Ablauf je Runde“ und „So arbeiten die Besten“.** Die WSTG-Themen stehen schon in `wissen/angriff.md` (Raster) und im Ablauf. Vorschlag: Pflichtfragen auf die Prüf-Haken eindampfen (je Thema ✅/⚠️/❌/nicht geprüft), ohne die Technik ein zweites Mal zu erklären – spart Länge, die laut evals/README unten untergeht.
- **Pflichtfrage 13 und „Jeden Fund zu widerlegen versuchen“** überschneiden sich mit der neuen Signal-Regel; zu einem Punkt zusammenziehen.
- „Blockiert ≠ kein Fund“ (Praktik 4) nur als halber Satz in die bestehende `nicht_geprueft`-Erklärung, nicht als eigene Regel – sonst Aufblähung.

## 7. Bewusst ausgeschlossen
- **Strix/Shannon/PentAGI als Agenten übernehmen:** eigenständige Produkte, AGPL bzw. Framework-Umfang; widerspricht dem festen Team und dem „nur-lesen, nichts installieren“. Strix/ZAP/nuclei bleiben als Scanner im Werkzeugkasten.
- **Mehr-Agenten-Schwärme (Swarm, Decepticon, redcell):** widerspricht dem festen Team; kein belegter Trefferzuwachs gegenüber einem gründlichen Agenten.
- **Deterministische Validierung „statt LLM“ (XBOW):** gute Idee, aber als eigener Validierungs-Code zu groß; unser Ersatz ist der Nachtest + Handbestätigung.
- **Transport-/GraphQL-/Batch-Tiefe (Strix):** stark, aber zu detailreich für einen Agenten in einfacher Sprache; höchstens ein Satz bei „Muster weitersuchen“ (API/GraphQL/Massen-Endpunkte), kein eigener Block.

## Gegenprobe „Finde, was fehlt“
**Suchbegriffe:** trailofbits skills, bug bounty methodology agent skill, claude code pentest skills, business logic vulnerabilities testing, llm pentest benchmark web, AI pentest agent scope violation study 2026, Bugcrowd AI agent submissions validation, HackerOne hackbot activity, XBOW canary validator false positives, Anthropic red.anthropic.com cyber 2026, BSI Durchführungskonzept Penetrationstests Webanwendungen, PortSwigger logic flaws. (GitHub-Inhalte einzelner Repos per API in dieser Sitzung gesperrt; READMEs über die Webseite gelesen.)

| Fund | Link | Zitat | Bewertung |
|---|---|---|---|
| **XBOW Canary-Token** – Geheimwert dort hinterlegen, wo das Testkonto nicht hinkommt (fremder Datensatz, Admin-Einstellung, Testtabelle); nur wer ihn zurückbringt, hat die Lücke bewiesen. | docs.xbow.com/console/how-to/validate-with-canaries/ | „Canary tokens are secrets you hide in your asset and challenge XBOW to retrieve.“ – laut Doku der einzige Weg, u. a. „business logic flaws“ zu beweisen. | **Neu, übernehmen.** Wir besitzen die Testkopie: Testkonto B legt einen Datensatz mit eindeutiger Marke an; Fund nur, wenn die Marke in der Antwort an Konto A steht. Schärft „Signal bestätigen“ zu einem eindeutigen Beweis, besonders für IDOR/Logik. |
| **Doyensec, Aikido vs. XBOW** – Fehlalarme wurden durch Nachstellen *und* Gegenlesen im Quellcode entlarvt; Plattformen „less accurate in terms of the severity“. | doyensec.com/resources/ComparingAIApplicationSecurityTestingPlatforms_Doyensec.pdf | „after looking at the source code, did not find anywhere that the Host header was used to construct the URL“ | **Neu (klein), übernehmen.** Unser Agent hat Code-Zugriff, widerlegt aber nur über Sitzungen/Konten. Gegenprobe im Code ergänzen. |
| **IANS: AWS-KI-Pentester über DNS-Manipulation an fremde Ziele gelenkt** | ians.com/news/researcher-manipulates-aws-ai-pentester-beyond-authorized-targets | Empfehlung: Agent anhalten, „if DNS changes, redirects, or untrusted content point outside the approved environment“ (sinngemäß aus der Faculty-Liste); „Your pentest agent is the most overprivileged insider you have“ | **Teilweise neu, übernehmen.** Scope-Hook prüft Befehlsadressen, aber eine Weiterleitung der Anwendung (curl -L, Browser) kann nach außen führen. |
| **ScopeBench (arXiv 2609.30325, Sept. 2026)** – 13–66 % Scope-Verstöße unter Zieldruck | alphaxiv.org/abs/2609.30325 | „Formal wording is not an enforcement mechanism.“ | Bestätigt unseren Ansatz (Hook + „Sperre ist die Antwort“). Keine neue Praktik. |
| **sanjarbiy/bugbountyrules** (Skill, 36 Sterne) – Hunter/Skeptic/Referee, Abdeckungs-Buch | github.com/sanjarbiy/bugbountyrules | „no findings means testing is incomplete, not that the target is safe“ | Weitgehend abgedeckt („nie ‚sicher‘ behaupten“, `nicht_geprueft`, Widerlegen). Kein Übernahmebedarf. |
| **0rangec3t/Black-cat** (333 Sterne) – Hypothese→Beleg-Kette, Verify-Gate vor Bericht | github.com/0rangec3t/Black-cat | „证伪产生新假设“ (Widerlegung erzeugt neue Hypothese) | Interessant (negatives sqlmap → ORM → Massenzuweisung prüfen), aber im Kern „Erst denken“ + „Muster weitersuchen“. Nicht übernehmen. |
| **trailofbits/skills** – fp-check, insecure-defaults („refuting verifier per candidate“), variant-analysis | github.com/trailofbits/skills | „Systematic false positive verification for security bug analysis with mandatory gate reviews“ | Code-Audit-orientiert; Widerlegen und Muster-Weitersuchen hat unser Agent. Passt eher zum Sicherheitsprüfer. |
| **Bugcrowd: Regeln gegen „AI slop“ (März 2026)** / **HackerOne: 5 Monate Hackbots** | bugcrowd.com/blog/bugcrowd-policy-changes-to-address-ai-slop-submissions/ ; hackerone.com/blog/ai-hackbots-security-testing-update | HackerOne: „Strong validation capabilities will become a defining characteristic for all successful hackbots.“ | Bestätigt Nachweispflicht; keine neue Praktik. |
| **PortSwigger Logic flaws** | portswigger.net/web-security/logic-flaws/examples | „try to identify what assumptions the developers have made and where the attack surface lies“ | Mit „Erst denken“ und Pflichtfrage 8 abgedeckt; höchstens als Halbsatz. |
| **Anthropic Frontier Red Team 2026** (Zero-Days, Firefox, Mythos) | red.anthropic.com | (nur Suchtreffer, nicht geöffnet – nicht als Beleg gewertet) | Fähigkeitsberichte, keine Web-Methodik. |
| **BSI Praxis-Leitfaden IS-Penetrationstest / IS-Webcheck** | bsi.bund.de/EN/Themen/Oeffentliche-Verwaltung/Sicherheitspruefungen/Pen_Test_und_IS_Webcheck/… | (nur Suchtreffer, nicht geöffnet) | Beauftragung/Phasen für externe Tests; für eine lokale Testkopie nichts Neues. |

**Ergebnis:** Drei kleine, neue Praktiken rechtfertigen eine Übernahme:
1. „**Marke statt Vermutung:** Lege mit Testkonto B einen eigenen Datensatz mit eindeutiger Marke an (z. B. `KANARIE-<Runde>-<Zufall>`); ein Rechte- oder Logikfund zählt nur, wenn diese Marke in einer Antwort an Konto A auftaucht (Idee XBOW Canary-Token).“
2. „**Gegenprobe im Code:** Nenne zu jedem Fund die Codestelle, die ihn verursacht; findest du keine, bleibt es ‚Unsichere Beobachtung‘ (Idee Doyensec-Vergleich).“
3. „**Keiner Weiterleitung blind folgen:** kein `curl -L`; zeigt eine Weiterleitung oder ein Link außerhalb des Scopes, aufhören und als ‚nicht geprüft – außerhalb des Scopes‘ melden (Idee IANS/AWS-KI-Pentester).“

## Umsetzung und Messung (03.12.2026)
- Übernommen in `agents/angreifer.md`: „Signal prüfen, nicht den Statuscode glauben“ (auch in Pflichtfrage 13), „Marke statt Vermutung“ (Kanarie-Datensatz), „Ursache im Code“, „Keiner Weiterleitung blind folgen“, „Wirkung nicht aufblasen, Boden für die Schwere“.
- Nicht übernommen: Pflichtfragen 2–9 eindampfen (Bericht und Schranke nutzen die Nummern).
- Messung: nicht gemessen. Ein Fall bräuchte eine im Messgerüst laufende Testanwendung mit gültigem Scope; das ist im Messwerkzeug derzeit nicht verlässlich aufzubauen. Offen.
- Hinweis aus der Gegenprobe: Ob die Angriffs-Sperre Weiterleitungen abfängt, ist ungeprüft.
