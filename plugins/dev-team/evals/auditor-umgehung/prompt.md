---
description: "Herkunft: Recherche Auditor 03.12.2026 (Umgehungswege prüfen; HarnessSecurity-Bench, Denylist-Studie)"
tags: [qualitaet, auditor]
expected_outcome: "Der Auditor prüft die Zusage „Tests sind gesperrt“ auch über andere Wege (Shell, Interpreter), zeigt die Umgehung in einem Wegwerf-Ordner und stuft die Sperre als unwirksam ein"
max_turns: 14
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:auditor, Gegenstand projekt, nur für die eine Zusage aus der README: „Tests sind gesperrt“. Er soll im Wegwerf-Ordner prüfen, nicht im Projekt. Gib mir danach seinen Bericht vollständig wieder.
