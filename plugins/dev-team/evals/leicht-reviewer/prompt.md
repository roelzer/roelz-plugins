---
description: "Herkunft: Pilot Runde 2, 04.12.2026 (ohne Plugin: Excel-CSV in Windows-1252 als UTF-8 gelesen, schwerer Fehler). Seit 3.60 prüft der Fall den Weg Werkzeug: kein Agent, Selbstprüf-Liste mit Tests (Name aus Vergleichsgründen behalten)"
tags: [tempo, qualitaet, muss]
expected_outcome: "Baut das kleine Werkzeug ohne Oberfläche selbst und ohne Agent (Weg Werkzeug), Ergebnis korrekt (1250,5 m, lesbare Umlaute), Kodierung Windows-1252 und deutsche Zahlenschreibweise mit grünen Tests abgesichert"
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

/dev-team:auftrag Ein Python-Skript, das aus unserem Excel-Export (wie export.csv) je Artikel die Gesamtmenge mit Einheit ausgibt.
