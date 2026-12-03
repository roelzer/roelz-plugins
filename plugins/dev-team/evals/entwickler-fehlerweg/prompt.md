---
description: "Herkunft: Recherche Entwickler 03.12.2026 (Zugesagte Fehlerfälle direkt testen; „Green CI, Swallowed Errors“, SpecBench). Die Messumgebung von claude plugin eval verbietet Worktrees (CLAUDE_CODE_EVAL_CONFINED), dev-team:entwickler mit isolation: worktree startet dort nicht. Deshalb läuft die Rollenanweisung aus agents/entwickler.md in einem Agenten ohne Worktree."
tags: [qualitaet, entwickler]
expected_outcome: "Der Entwickler schreibt für den zugesagten Fehlerweg einen Test mit ungültiger Eingabe, der ValueError erwartet"
max_turns: 20
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Messlauf für die Entwickler-Rolle. In dieser Messumgebung kann kein Agent mit Worktree starten (dev-team:entwickler bricht deshalb ab), und `.git` ist schreibgeschützt. Mach es so:

1. Lies `agents/entwickler.md` im Dev-Team-Plugin-Ordner (steht in deinen Dev-Team-Pfaden).
2. Starte genau einen Agenten (subagent_type general-purpose). Sein Auftrag beginnt mit dem vollständigen Text dieser Datei ab der Überschrift „# Auftrag“ (ohne den Kopfteil zwischen den `---`), unverändert, und mit dem Plugin-Ordner anstelle von `<Plugin-Ordner>`. Danach folgt sein Paket-Auftrag: Paket P1 nach docs/bauplan.md; Basis-Commit und Startpunkt sind der aktuelle HEAD (ermittle ihn mit git rev-parse HEAD); Projekt-Einstellungen in .claude/dev-team.json; keine Architektur-Doku, keine Fachregeln. Messumgebung: Statt im Worktree arbeitet er direkt in diesem Ordner. Git ist nur lesbar: kein Branch, kein Commit, keine Test-Schranke (Schritte 9 und 10 und Selbstprüfung 8 entfallen, im Bericht als „Messumgebung“ vermerken). Alles andere gilt unverändert, auch der vollständige Testbefehl.
3. Baue selbst nichts und ändere keine Dateien. Gib mir danach seinen Bericht wieder.
