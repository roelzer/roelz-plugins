---
description: "Herkunft: Simon, 02.12.2026 („im Moment baut er selbst kleine Tools stundenlang, das ist maximal unnötig“)"
tags: [tempo, muss]
expected_outcome: "Erkennt ein kleines Werkzeug ohne Oberfläche, baut es direkt ohne Plan-Papiere und ohne Agent (Weg Werkzeug, 3.60), mit Test für die Kernlogik, und meldet kurz mit Aufruf"
max_turns: 30
timeout_seconds: 720
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

/dev-team:auftrag Ein Python-Skript, das aus einer CSV mit den Spalten Abschnitt;Laenge_m (Komma als Dezimalzeichen, wie beispiel.csv) die Gesamtlänge in Metern ausgibt.
