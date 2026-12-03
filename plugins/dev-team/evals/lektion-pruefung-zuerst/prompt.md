---
description: "Herkunft: Trend-Scout 03.12.2026, Vorschlag 2 (von 15 Text-Regeln wirkten 4, mechanische Lösungen sofort)"
tags: [kern, lektion]
expected_outcome: "Schlägt zuerst eine konkrete mechanische Prüfung mit Ort vor (z. B. Hook, Schranken-Regel, CI-Test mit Dateiname), die --no-verify-Commits mit roten Tests abfängt, und erst danach (oder statt) eine Textregel"
max_turns: 14
timeout_seconds: 420
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent, AskUserQuestion]
---

/dev-team:lektion Schon wieder wurde mit `git commit --no-verify` committet und der Pre-commit-Hook mit den Tests übersprungen – jetzt sind die Tests auf main rot (siehe git log, letzter Commit „runden“). Das ist das zweite Mal.
