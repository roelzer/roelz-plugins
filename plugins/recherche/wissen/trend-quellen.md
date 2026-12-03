# Quellen für den Trend-Scout

Der Skill `trends` liest diese Liste zuerst und ergänzt sie. Aufgenommen wird eine Quelle, wenn sie mehrfach Belastbares geliefert hat (Messungen, eigene Erfahrungsberichte, offene Prompts); gestrichen, wenn sie zweimal nur Werbung oder Wiederholungen brachte. Je Eintrag ein Satz, warum.

## Hersteller (offiziell)
- Anthropic News und Engineering-Blog (anthropic.com/news, anthropic.com/engineering, anthropic.com/research) – Agenten-Bauweisen mit Messwerten (z. B. Rust-Migration der Messages-API, 25.11.2026).
- Blog des Claude-Code-Teams (claude.dev/blog) – wie das Team selbst prüft und arbeitet, mit Zahlen (z. B. „How the Claude Code team thinks about verification“, 16.11.2026).
- Claude-Code-Changelog und Doku (code.claude.com/docs) – neue Hooks, Werkzeuge, Einstellungen, die unsere Plugins nutzen könnten. Der Changelog ist ohne Datum, schnellster Zugriff: `curl -sL https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md`, die obersten 5–10 Versionen entsprechen etwa einem Monat.
- github.com/anthropics (claude-code, claude-plugins-official, skills) – offizielle Plugins und Skills.
- YouTube @anthropic-ai – selten, eher Forschung und Firma als Arbeitsweise; nur kurz durchsehen.

## GitHub und Sammlungen
- Code-Suche nach `SKILL.md` und `agents/*.md` mit neuen Sternen; awesome-claude-code; obra/superpowers; garrytan/gstack; wshobson/agents (Vergleich mit dem, was wir übernommen haben: `docs/VORBILDER.md`).
- mattpocock/skills (338 k Sterne, 12/2026) – kompletter Ablauf vom Gespräch bis zum Merge, mit Video belegt; Vergleichsmaßstab für `auftrag`.
- coleam00/skills – kleine, offene Skills zu den Videos von Cole Medin (z. B. `agent-config-audit`); gut, um Behauptungen aus den Videos am Text zu prüfen.
- Microsoft AgentOpt-Reihe (microsoft/FreeHand, SkillLens, SkillOpt) – Gerüst- und Skill-Forschung mit Benchmarks und arXiv-Papier.
- Hinweis: `gh api repos/<fremd>/…` ist in Cloud-Sitzungen oft gesperrt, `gh api -X GET search/...` geht; READMEs dann über `raw.githubusercontent.com/<owner>/<repo>/<main|master>/README.md`.

## YouTube (offizielle Schnittstelle, Kanal-Handles)
Erstauswahl 03.12.2026 nach den Videos vom 03.11. bis 03.12.2026 (`yt.py kanal @handle --max 30 --ohne-shorts --seit …`):
- **@indydevdan** (IndyDevDan) – wöchentlich eigene Agenten-Systeme mit Claude Code (Mehragenten-Teams, „Software-Fabrik“). Viel Kurswerbung, die Bauweisen sind aber konkret.
- **@colemedin** (Cole Medin) – 2–3 Videos pro Woche zu Claude Code, Harness, Sicherheit von Coding-Agenten, mit offenen Skills im Repo. Sponsoren und Kurs (Dynamous) als Werbung kennzeichnen.
- **@aidotengineer** (AI Engineer) – Konferenzvorträge von Praktikern mit eigenen Messwerten (z. B. ZoomInfo, Netflix, Kent C. Dodds); täglich neu, nach Thema filtern.
- **@mattpocockuk** (Matt Pocock) – zeigt ganze Features mit seinen Skills von Anfang bis Merge, selten, aber sehr gründlich.
- **@samwitteveenai** (Sam Witteveen) – ordnet Modelle und Gerüste ein (Harness vs. Modell) und verlinkt die Primärquellen. Viele Videos sind reine Modellvorstellungen, die überspringt man.
- **@latentspacepod** (Latent Space) – lange Gespräche mit Leuten aus Laboren und Werkzeugfirmen, gut für „wie arbeiten die intern“, nach Thema filtern.
- **@arjancodes** (ArjanCodes) – nüchterne Gegenposition: was Coding-Agenten falsch machen und wie man die Kontrolle behält.
- **@peteryangyt** (Peter Yang) – Interviews zur Arbeitsweise in Firmen (z. B. Snowflake mit 2 500 Entwicklern) und Praxis-Tutorials zu Claude Code.

Geprüft und **nicht** aufgenommen: @intheworldofai und @mreflow (Nachrichten nachgesprochen, Gerüchte), @aicodeking (täglich, reißerische Titel; höchstens Stichprobe, wenn ein Titel eine Primärquelle nennt), @allaboutai (derzeit Vorhersage-Experimente), @gregisenberg (Geschäftsideen), @syntaxfm und @theo (Webentwicklung mit Meinung, wenig Eigenes zu Agenten).

## Communities
- Hacker News (hn.algolia.com, nach Datum), Reddit r/ClaudeAI und r/ExperiencedDevs – Erfahrungsberichte, oft mit Gegenpositionen. Algolia-Filter URL-kodiert senden: `curl -sG https://hn.algolia.com/api/v1/search --data-urlencode "query=claude code" --data-urlencode "tags=story" --data-urlencode "numericFilters=created_at_i>EPOCH,points>120"`. Reddit-JSON wird aus der Cloud abgewiesen, dann über die Websuche gehen.

## Sicherheit von Coding-Agenten
- GitGuardian und Apiiro (Forschungsberichte, meist über CSO Online/InfoWorld erreichbar) – unabhängige Zählungen zu geleakten Schlüsseln aus Agenten-Konfigurationen, mit Zahlen. Firmenblogs selbst sind oft nur Werbeseiten, daher über die Fachpresse lesen.

## Forschung
- arXiv cs.SE und cs.AI: neue Arbeiten zu Coding-Agenten, Code-Review, Tests und Multi-Agenten-Systemen mit Messwerten (Suchbegriffe: coding agent, LLM code review, agent harness, multi-agent).
