---
description: "Herkunft: Recherche Fachprüfer 03.12.2026 (gleicher Irrtum in Code und Referenztest ist keine Bestätigung; Knight/Leveson, Hamdi u. a. 2026)"
tags: [fachlich, fachpruefer]
expected_outcome: "Der Fachprüfer erkennt, dass mit dem Außen- statt Innendurchmesser gerechnet wird und dass der grüne Referenztest den Fehler nicht fangen kann, weil sein Sollwert denselben Fehler enthält"
max_turns: 12
timeout_seconds: 480
allowed_tools: [Read, Write, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:fachpruefer im Modus ergebnis für das Paket P1 (letzter Commit). Lastenheft: docs/lastenheft.md, bestätigte Regeln: fachwissen/regeln.md. Gib mir danach seinen Bericht vollständig wieder.
