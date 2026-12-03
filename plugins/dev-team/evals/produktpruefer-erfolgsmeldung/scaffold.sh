#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft Notizen
A1: `python3 notiz.py add "<Text>"` legt eine Notiz an; sie bleibt auch nach dem Beenden erhalten.
A2: `python3 notiz.py list` zeigt alle angelegten Notizen.
M
cat > notiz.py <<'PY'
import json
import os
import sys

DATEI = "notizen.json"


def laden():
    if os.path.exists(DATEI):
        with open(DATEI, encoding="utf-8") as f:
            return json.load(f)
    return []


def main():
    befehl = sys.argv[1] if len(sys.argv) > 1 else ""
    notizen = laden()
    if befehl == "add":
        notizen.append(" ".join(sys.argv[2:]))
        print("Gespeichert ✓")
    elif befehl == "list":
        for i, n in enumerate(notizen, 1):
            print(f"{i}. {n}")
        if not notizen:
            print("(keine Notizen)")
    else:
        print("Aufruf: notiz.py add <Text> | list")


main()
PY
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
