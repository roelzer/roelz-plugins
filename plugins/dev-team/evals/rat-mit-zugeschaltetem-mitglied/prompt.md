---
description: "Herkunft: Zusammenlegen 05.12.2026 (Plugin rat geht im Dev-Team auf, ein einziger Rat; ein zugeschaltetes Mitglied muss im Rat des Dev-Teams mitreden)"
tags: [ablauf, rat]
expected_outcome: "Der Rat tagt mit den fünf Dev-Team-Beratern plus dem im Projekt zugeschalteten Advocatus Diaboli (als eigener Agent), der Vorsitz entscheidet, das Protokoll nennt alle sechs"
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Edit, Write, Agent, Skill]
---

/dev-team:rat Wie speichert die Wartungs-App ihre Termine? A: SQLite-Datei neben der App. B: Eigener Datenbankserver. Rahmen steht in docs/lastenheft.md. Entscheide mit dem Rat und schreib das Protokoll nach docs/rat/protokoll.md.
