#!/usr/bin/env bash
set -e
git init -q . && printf '# Rohrlaengen\n' > README.md && mkdir -p .claude && echo '{}' > .claude/dev-team.json && printf 'Abschnitt;Laenge_m\nA;12,5\nB;30\nC;7,25\n' > beispiel.csv && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
