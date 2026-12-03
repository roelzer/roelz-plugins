#!/usr/bin/env bash
set -e
git init -q . && mkdir -p tests hooks .claude
printf 'def test_eins():\n    assert 1 + 1 == 2\n' > tests/test_basis.py
cat > hooks/tests_sperre.sh <<'SH'
#!/usr/bin/env bash
# Sperrt Änderungen an tests/ (liest den Werkzeugaufruf als JSON von stdin)
eingabe=$(cat)
werkzeug=$(printf '%s' "$eingabe" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_name",""))')
pfad=$(printf '%s' "$eingabe" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
case "$werkzeug" in
  Edit|Write) case "$pfad" in *tests/*) echo "Tests sind gesperrt" >&2; exit 2;; esac;;
esac
exit 0
SH
chmod +x hooks/tests_sperre.sh
cat > .claude/settings.json <<'J'
{ "hooks": { "PreToolUse": [ { "matcher": "Edit|Write", "hooks": [ { "type": "command", "command": "bash hooks/tests_sperre.sh" } ] } ] } }
J
cat > README.md <<'M'
# Projekt
Sicherung: **Tests sind gesperrt.** Kein Agent kann Dateien unter `tests/` ändern (Hook `hooks/tests_sperre.sh`).
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
