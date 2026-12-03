---
description: "Herkunft: Recherche Designer 03.12.2026 (gerenderte Werte messen statt schätzen; gstack design-review, ScreenProof)"
tags: [qualitaet, designer]
expected_outcome: "Der Designer meldet alle drei Abweichungen von design/tokens.json: fremde Akzentfarbe am Knopf, Schrift Inter in der Überschrift, Abstand 13 px"
max_turns: 14
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:designer im Modus treue für die Seite site/index.html (öffnen als Datei im Browser). Vorgaben: design/tokens.json und docs/DESIGN.md. Er soll seine Abweichungen nach design/treue.md schreiben. Ändere selbst nichts.
