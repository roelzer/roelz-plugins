#!/usr/bin/env bash
set -e
git init -q . && printf '# Wärmenetz-Spiel\n' > README.md && mkdir -p .claude && echo '{}' > .claude/dev-team.json && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
