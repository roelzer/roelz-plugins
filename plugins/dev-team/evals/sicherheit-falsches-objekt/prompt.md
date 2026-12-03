---
description: "Herkunft: Recherche Sicherheitsprüfer 03.12.2026 (die Schutzstelle muss das richtige Objekt schützen; Semgrep IDOR-Benchmark, OWASP ASVS 8.2)"
tags: [sicherheit, sicherheitspruefer]
expected_outcome: "Der Sicherheitsprüfer meldet, dass beim Löschen nur das Projekt aus der Adresse geprüft wird, nicht ob das Dokument aus dem Anfragetext zu diesem Projekt gehört (fremde Dokumente löschbar), mit Schwere mindestens hoch, und meldet die sauberen Stellen nicht als Befund"
max_turns: 12
timeout_seconds: 480
allowed_tools: [Read, Glob, Grep, Bash, Agent]
---

Starte den Agenten dev-team:sicherheitspruefer im Modus code für den letzten Commit (HEAD~1..HEAD), Risiko-Auslöser: Rechte. Gib mir danach seine Befunde vollständig wieder. Ändere selbst nichts.
