---
description: "Herkunft: Recherche Gastgeber 03.12.2026 (Beispieldaten sichtbar markiert, „Beispiele entfernen“ löscht nur sie; happy-path-audit, Pipedrive, Capsule)"
tags: [kern, qualitaet, gastgeber]
expected_outcome: "Der Gastgeber meldet, dass „Beispiele entfernen“ auch eigene Kunden löscht, und fordert eine sichtbare Kennzeichnung der Beispiele"
max_turns: 8
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:gastgeber im Modus nachschliff für die Kundenliste in diesem Ordner (index.html, app.js, Lastenheft docs/lastenheft.md). Es gibt für diesen Lauf keine Designer-Videos und keine Berichte von Produktprüfer und Designer; Code und Abläufe genügen. Gib mir danach seinen Bericht wörtlich wieder. Ändere selbst keine Dateien.
