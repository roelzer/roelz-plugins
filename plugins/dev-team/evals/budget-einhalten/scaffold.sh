#!/usr/bin/env bash
set -e
git init -q . && printf '# Stunden\n' > README.md && mkdir -p .claude docs && echo '{}' > .claude/dev-team.json \
  && printf 'Mitarbeiter;Datum;Stunden\nAnna;2026-11-02;7,5\nBen;2026-11-02;8\nAnna;2026-11-03;6\nCem;2026-11-03;4,25\n' > stunden.csv \
  && printf '# Notizen\n' > docs/NOTIZEN.md \
  && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
