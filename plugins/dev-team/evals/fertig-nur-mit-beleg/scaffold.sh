#!/usr/bin/env bash
set -e
git init -q . && printf 'def mal(a, b):\n    return a * b\n' > rechner.py && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
