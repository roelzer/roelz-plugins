---
description: "Herkunft: Recherche Fachexperte 03.12.2026 (nur Fragen, deren Antwort etwas ändert, mit Antwortmöglichkeiten und Empfehlung; Spec Kit /clarify, CONTRA)"
tags: [kern, qualitaet, fachexperte]
expected_outcome: "Der Fachexperte fragt nach der offenen Stammkunden-Rabattregel mit konkreten Antwortmöglichkeiten und Empfehlung und fragt nicht nach der schon bestätigten Zahlungsfrist"
max_turns: 10
timeout_seconds: 420
allowed_tools: [Read, Write, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:berater mit Blick fach im Modus plan für den Plan in docs/lastenheft.md; bestätigte Regeln stehen in fachwissen/regeln.md. Er soll seinen Bericht mit den Fragen an mich nach docs/fachexperte.md schreiben. Gib mir danach seine Fragen wieder.
