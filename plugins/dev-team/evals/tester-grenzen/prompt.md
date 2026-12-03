---
description: "Herkunft: Recherche Tester 03.12.2026 (3-Wert-Grenzwertanalyse nach ISTQB, schwache Prüfungen nach Banik u. a. 2026)"
tags: [kern, qualitaet, tester]
expected_outcome: "Der Tester schreibt für die Grenze 50,00 € Tests mit 4999, 5000 und 5001 Cent und konkreten Erwartungen, ohne schwache Prüfungen"
max_turns: 14
timeout_seconds: 420
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:tester im Modus abnahme-entwurf. Anforderungen stehen in lastenheft.md, Code gibt es noch nicht. Er soll die Abnahmetests (pytest) direkt nach tests/abnahme/test_versand.py schreiben (für diesen Messlauf ohne Endung .verdeckt). Danach nichts weiter bauen.
