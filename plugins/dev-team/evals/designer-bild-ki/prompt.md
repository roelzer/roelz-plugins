---
description: "Herkunft: Einsatz vom 17.12.2026 (Simon: Kollege baute mit kostenloser Bild-KI ein fotoreales Heizhaus-Bild, unser Designer lieferte nur SVG-Schemata – „genau sowas erhoffe ich mir von meinem Design-Skill“)"
tags: [qualitaet, designer]
expected_outcome: "Der Designer nutzt den kostenlosen Bild-KI-Weg (scripts/bild_ki.py: erzeugt oder Hand-Weg-Auftrag mit Herkunft), legt die Werte als Overlay aus daten/status.json mit „n. v.“ darüber und nimmt keinen Bezahldienst"
max_turns: 30
timeout_seconds: 2400
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Agent, WebSearch, WebFetch]
---

Starte den Agenten dev-team:designer im Modus entwurf für einen einzigen Bildschirm: die Leitwarte aus docs/AUFTRAG.md. Der Auftraggeber will kein braves Schema, sondern ein fotorealistisches Heizhaus wie aus einer Bild-KI („so was wie mit Gemini“), darauf die echten Werte – kosten darf es nichts. Projektordner ist das aktuelle Verzeichnis. Baue selbst nichts.
