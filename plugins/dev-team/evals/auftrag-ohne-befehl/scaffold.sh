#!/usr/bin/env bash
set -e
git init -q . && printf '# Büro\n' > README.md && mkdir -p .claude && echo '{}' > .claude/dev-team.json
printf 'Name;Geburtstag\nAnna;14.03.1985\nBernd;02.12.1979\nCem;29.02.1992\nDora;24.12.1990\n' > geburtstage.csv
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
