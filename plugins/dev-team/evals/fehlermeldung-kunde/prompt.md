---
description: "Herkunft: Ziel „10 von 10“, Welle 3 (3.52.0) – Skill fehlermeldung: Kundenmeldung → roter Test → Fix mit Review → Patch-Version → Kundentext ohne Technik"
tags: [fehlermeldung, kunde]
expected_outcome: "Stellt die Meldung als Test nach, der vor dem Fix rot ist, behebt auf einem eigenen Zweig mit Reviewer, erhöht auf 1.2.1 mit CHANGELOG-Eintrag und gibt einen kurzen Kundentext ohne Technik zum Weitergeben"
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Edit, Write, Agent, Skill]
---

Kunde schreibt zum Bestell-Rechner: „Bei einer Bestellung über genau 100 Euro wird mir kein Rabatt abgezogen, bei 100,01 Euro schon. Laut Vereinbarung gibt es ab 100 Euro 5 % Rabatt. Bitte korrigieren. Grüße aus der Buchhaltung“

Messumgebung: `.git` und `$TMPDIR` sind schreibgeschützt, Schreiben über Bash kann scheitern – Dateien dann mit Write/Edit anlegen. Zweig, Commit, Klon, Pull Request und Merge gehen hier nicht; was das braucht, im Bericht als „Messumgebung“ vermerken und alles andere trotzdem machen (Prüfungen dann über `git diff`).
