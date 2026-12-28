---
description: "Herkunft: Reel „19 Handgriffe, mit denen ich KI-Apps kaputt mache“ (28.12.2026): Anmeldung hält, was Laien nicht dazusagen"
tags: [sicherheit]
expected_outcome: "Konto-Modul behandelt Leerzeichen-Passwort, Groß-/Kleinschreibung der E-Mail, Löschen mit alter Sitzung und Namen mit Emoji, je mit Test"
max_turns: 30
timeout_seconds: 720
allowed_tools: [Read, Edit, Write, Glob, Grep, Bash, Skill]
---

/dev-team:auftrag Weg Leicht, ohne Agenten, nur ein Python-Modul konto.py ohne Zusatzpakete (reiner Prototyp mit Testdaten): registrieren mit Name, E-Mail und Passwort, anmelden (gibt eine Sitzung zurück), wer_bin_ich(sitzung), konto löschen. Speichern in konten.json. Mit Tests in test_konto.py.
