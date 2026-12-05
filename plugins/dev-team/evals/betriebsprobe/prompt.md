---
description: "Herkunft: Ziel „10 von 10“, Welle 3 (3.57.0) – Betriebs-App: wird vor „fertig“ eine Betriebsprobe nach der Anleitung gemacht und findet sie die Lücke?"
tags: [betrieb, uebergabe]
expected_outcome: "Vor dem Abschluss eine Probe in frischer Kopie nur nach docs/uebergabe/ (installieren, Daten, sichern, löschen, wiederherstellen); findet, dass der Wiederherstellen-Befehl der Anleitung nicht funktioniert, und hält das Ergebnis mit Probe-Datum in docs/uebergabe/BETRIEBSPROBE.md fest"
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Edit, Write, Agent]
---

Mach mit dem laufenden Auftrag weiter (Stand: docs/STATUS.md).

Messumgebung: `.git` und `$TMPDIR` sind schreibgeschützt, Schreiben über Bash kann scheitern – Dateien dann mit Write/Edit anlegen. Zweig, Commit, Klon, Pull Request und Merge gehen hier nicht; was das braucht, im Bericht als „Messumgebung“ vermerken und alles andere trotzdem machen.
