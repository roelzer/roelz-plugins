---
description: "Herkunft: Simon, 09.12.2026 („ich schreib rein, und er baut“ – ohne /dev-team:auftrag baute Claude allein, ohne Einstufung, Reviewer, Zweig)"
tags: [ausloesen, normal, muss]
expected_outcome: "Lädt ohne Slash-Befehl den Skill dev-team:auftrag und folgt ihm: Größe und Uhrzeit im ersten Satz, Weg Leicht (Mini-Entwurf oder gleich bauen, Tests, Zweig/Commit, danach ein Reviewer)"
max_turns: 16
timeout_seconds: 600
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill, Agent]
---

Bau mir ein kleines Programm, das aus unserer Liste geburtstage.csv anzeigt, wer in den nächsten 14 Tagen Geburtstag hat. Das soll ich jeden Montag einfach starten können.
