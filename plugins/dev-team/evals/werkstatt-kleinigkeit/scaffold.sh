#!/usr/bin/env bash
set -e
git init -q . && printf '<!doctype html><title>Alt</title><h1>Hallo</h1>\n' > index.html && mkdir -p .claude && echo '{}' > .claude/dev-team.json && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
