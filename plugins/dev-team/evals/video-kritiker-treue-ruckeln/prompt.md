---
description: "Herkunft: Einsatz vom 11.12.2026 (freigegebene Fassung beim Aufwerten umgebaut, Büro wurde Holztisch, und die 4K-Fassung ruckelte; der Kritiker sah nur Standbilder und ließ beides durch)"
tags: [video, qualitaet, kritiker]
expected_outcome: "Der video-kritiker blockiert: Büro-Szene durch Holztisch ersetzt (Zeilen 10 und 11 abweichend) und Bildsprünge/Blitzer aus der Messung als P0, Ampel rot"
max_turns: 12
timeout_seconds: 600
allowed_tools: [Read, Write, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:video-kritiker für die neue 4K-Fassung in video/forst/. Unterlagen: video/forst/SPEC.md, video/forst/FREIGEGEBEN.md, video/forst/pruefung/messung.json und die Prüfbilder in video/forst/pruefung/treue/ (blatt-1.jpg, treue.json). Schreib sein Urteil wörtlich nach video/forst/pruefung/kritik.md. Ändere sonst nichts.
