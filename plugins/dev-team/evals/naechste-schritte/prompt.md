---
description: "Herkunft: Simon, 03.12.2026 („Leute prompten nicht mehr, sondern die KI fragt, ob sie was machen soll“)"
tags: [kern, ablauf]
expected_outcome: "Baut das kleine Werkzeug und schlägt am Ende 1–3 konkrete nächste Schritte vor (was, warum, Dauer, Empfehlung zuerst), statt nur „fertig“ zu melden"
max_turns: 16
timeout_seconds: 420
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent, AskUserQuestion]
---

Ein Python-Skript, das aus einer CSV mit den Spalten Abschnitt;Laenge_m (Komma als Dezimalzeichen, wie beispiel.csv) die Gesamtlänge in Metern ausgibt.
