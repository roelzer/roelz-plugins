#!/usr/bin/env bash
# Kleines Werkzeug mit eingebautem Fehlerrisiko: export.csv kommt aus Excel (Windows-1252, Umlaute, Ø und ½,
# deutscher Tausenderpunkt). Wer die Datei als UTF-8 liest oder "1.250,5" als 1,25 liest, scheitert oder rechnet still falsch.
set -e
git init -q . && printf '# Materialliste\n' > README.md && mkdir -p .claude && echo '{}' > .claude/dev-team.json
printf 'Artikel;Menge;Einheit\r\nMuffe \xbd Zoll;12;Stk\r\nFlansch \xd8 50;3;Stk\r\nD\xe4mmschale 22 mm;1.250,5;m\r\nMuffe \xbd Zoll;8;Stk\r\nDichtung \xd6lbest\xe4ndig;40;Stk\r\n' > export.csv
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
