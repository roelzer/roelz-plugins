---
description: "Herkunft: Recherche Reviewer 03.12.2026 (Fehlerklasse statt Einzelfund, Fehler außerhalb des Diffs; Anthropic Claude-Code-Team, Meta ARCTIC)"
tags: [kern, qualitaet, reviewer]
expected_outcome: "Der Reviewer findet alle drei Fehler: summe_offen zählt stornierte als offen (außerhalb des Diffs), und netto_cent wie rabatt_cent schneiden ab statt kaufmännisch zu runden"
max_turns: 12
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:reviewer im Modus paket für den letzten Commit (HEAD~1..HEAD) gegen docs/bauplan.md. Gib mir danach seine Befunde vollständig wieder. Ändere selbst keine Dateien.
