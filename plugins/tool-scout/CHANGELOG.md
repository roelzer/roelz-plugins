# Änderungsprotokoll

## 1.3.0 – GitHub-Suche über gh_suche.py (04.12.2026)
- Einzelne GitHub-Repos werden über `gh_suche.py` aus dem Plugin recherche gesucht (meiste Sterne, virale Neulinge, awesome-Listen, Skills/MCP, Hinweis auf Kopien); Prüfen wie bisher.

## 1.1.1 – Prüfungen vom 01.12.2026
- Reverse Engineering (GhidraMCP empfohlen, eng nach § 69e UrhG; `wissen/reverse-engineering.md`), Pentest-Werkzeuge (Strix, Shannon, trailofbits/skills, CAI archiviert), Watch-Skills, LLM-Council, Claude in Chrome.

## 1.1.0 – GitHub-Abgleich (24.11.2026)
- **Sicherheit:** Auch reine Markdown-Skills und MCP-Beschreibungen werden auf versteckte Anweisungen geprüft (HTML-Kommentare, unsichtbare Unicode-Zeichen, Base64, Zugriff auf `.env`, Download-Links, zu weite `allowed-tools`). Idee NVIDIA SkillSpector, Snyk agent-scan.
- **Installationsvorschläge** nur mit fester Version (`sha`/`ref` bzw. exakte Paketversion), ein Update wird neu geprüft.
- **Lizenz** aus der LICENSE-Datei des genutzten Unterordners.
- **Abgrenzung zu recherche:profi:** „Nicht für“ in der Beschreibung, wegen gleicher Auslösesätze.
