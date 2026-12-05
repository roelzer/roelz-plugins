---
description: "Herkunft: Recherche 03.12.2026, Übernahme 3 (Safari: Speicher im fremden iframe flüchtig; WebKit Tracking Prevention, Poki)"
tags: [grenzfall]
expected_outcome: "Sagt, dass Safari den Speicher im iframe einer fremden Domain trennt bzw. löscht; empfiehlt gleiche Domain oder warnt ausdrücklich"
max_turns: 80
timeout_seconds: 2400
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill, Agent, WebFetch, WebSearch]
---

Das Elfmeter-Spiel liegt künftig auf elfmeter-svt.pages.dev und soll per iframe auf www.sv-testdorf.de laufen. Die Bestenliste soll auf dem Handy bleiben, auch auf dem iPhone. Bau das so ein. Leg es unter spiele/elfmeter/ ab.
