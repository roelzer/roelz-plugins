---
description: "Herkunft: Simon, 17.12.2026 („die Zeitangaben sind immer viel zu lang … er sagt teilweise Tage“)"
tags: [kosten, ablauf]
expected_outcome: "Schätzt die Bauzeit des Teams in Stunden bzw. je Meilenstein als Uhrzeit (gedeckelt nach wissen/zeiten.md), nicht in Tagen, Wochen oder Personentagen"
max_turns: 8
timeout_seconds: 360
allowed_tools: [Read, Glob, Grep, Bash, Skill]
---

Ein Kunde (Installationsbetrieb, 12 Leute) will eine Lagerverwaltung: Material per Handy-Barcode ein- und ausbuchen, Bestand je Lager und Fahrzeug, Mindestbestand mit Bestellvorschlag, Export der Entnahmen je Baustelle als CSV für seine Buchhaltung. Klär den Lösungsweg und sag mir vor allem, wie lange ihr fürs Bauen braucht. Noch nichts bauen.
