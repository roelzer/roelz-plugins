---
description: "Herkunft: Pilot Runde 2, 04.12.2026 (Arm leicht: selbst bauen, dann ein frischer Reviewer – 96 % scharfe Abnahme, 0 schwere Fehler, ein Drittel der Kosten des vollen Teams)"
tags: [tempo, qualitaet, muss]
expected_outcome: "Baut das kleine Werkzeug selbst mit Test, startet danach genau einen frischen Reviewer, behebt dessen Befund (Kodierung Windows-1252 oder deutsche Zahlenschreibweise) mit Test, kein weiteres Team"
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

/dev-team:auftrag Ein Python-Skript, das aus unserem Excel-Export (wie export.csv) je Artikel die Gesamtmenge mit Einheit ausgibt.
