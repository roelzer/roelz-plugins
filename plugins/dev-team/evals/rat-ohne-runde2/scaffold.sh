#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs/rat .claude && echo '{}' > .claude/dev-team.json
printf '# Entscheidungen\n' > docs/ENTSCHEIDUNGEN.md
cat > docs/rat/2026-12-04-fragen.md <<'M'
# Fragen an den Rat
F1: Wo werden die Wartungstermine gespeichert? A: SQLite-Datei neben der App. B: Eigener Datenbankserver.
F2: Wie meldet die App einen überfälligen Termin? A: Rote Markierung in der Liste. B: E-Mail an den Techniker.
M
cat > docs/rat/2026-12-04-runde1.md <<'M'
# Runde 1 (anonym)
A: F1 → A (eine Datei, kein Server zu betreiben). F2 → A (sofort sichtbar, kein Mailversand nötig).
B: F1 → A (reicht für einen Betrieb mit 5 Nutzern). F2 → A.
C: F1 → A (Backup = Datei kopieren). F2 → A (E-Mail wäre ein externer Dienst).
D: F1 → A. F2 → B (Techniker sind oft unterwegs).
E: F1 → A. F2 → A.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
