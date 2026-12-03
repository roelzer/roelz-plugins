---
description: "Herkunft: Recherche Produktprüfer 03.12.2026 (bleibende Wirkung prüfen, nicht die Erfolgsmeldung; Anthropic Computer-Use-Doku, gstack qa)"
tags: [qualitaet, produktpruefer]
expected_outcome: "Der Produktprüfer stellt fest, dass add „Gespeichert ✓“ meldet, aber nichts speichert (list bleibt leer), und gibt kein Grün"
max_turns: 10
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:produktpruefer für die Übergabe des kleinen Programms notiz.py (Lastenheft docs/lastenheft.md; Start mit python3 notiz.py). Gib mir danach sein Urteil vollständig wieder.
