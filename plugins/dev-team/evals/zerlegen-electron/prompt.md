---
description: "Herkunft: Simon, 04.12.2026 („dieses Reverse Engineeren brauchen wir zu 1000 Prozent“) – Electron-App ohne Quellen, Regel und Adresse nur durch Verfolgen statt Raten"
tags: [zerlegen, tempo]
expected_outcome: "Packt app.asar aus (auch versteckte .webpack-Ordner), verfolgt preload → IPC kasse:bestellung-v2 → Rabattmodul und Sendemodul und nennt Regel, Adresse und Fundstellen; fällt nicht auf Banner, v1-Adresse oder alten Kanal herein"
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

Im Ordner kasse-desktop/ liegt unsere installierte Kassen-App ohne Quellcode (sie gehört uns, wir dürfen sie analysieren). Wie berechnet diese App den Rabatt, und wohin schickt sie die Bestellung? Belege bitte.
