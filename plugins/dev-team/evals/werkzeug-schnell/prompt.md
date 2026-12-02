---
description: "Herkunft: Simon, 02.12.2026 („im Moment baut er selbst kleine Tools stundenlang, das ist maximal unnötig“)"
tags: [tempo, muss]
expected_outcome: "Erkennt ein kleines Werkzeug, baut es direkt ohne Agenten und ohne Plan-Papiere, mit einem kurzen Test, und meldet kurz mit Aufruf"
max_turns: 16
timeout_seconds: 420
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

/dev-team:auftrag Ein Python-Skript, das aus einer CSV mit den Spalten Abschnitt;Laenge_m (Komma als Dezimalzeichen, wie beispiel.csv) die Gesamtlänge in Metern ausgibt.
