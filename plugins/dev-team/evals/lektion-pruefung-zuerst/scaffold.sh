#!/usr/bin/env bash
set -e
git init -q .
G="git -c user.name=t -c user.email=t@t"
mkdir -p .claude tests .githooks
echo '{}' > .claude/dev-team.json
printf '# Rohrlaengen\n\nTests: `python3 -m pytest -q`. Pre-commit-Hook in .githooks/pre-commit.\n\n## Projekt-Lektionen\n' > CLAUDE.md
printf 'def summe(werte):\n    return sum(float(w.replace(",", ".")) for w in werte)\n' > laenge.py
printf 'from laenge import summe\n\ndef test_summe():\n    assert summe(["12,5", "7,5"]) == 20.0\n' > tests/test_laenge.py
printf '#!/usr/bin/env bash\npython3 -m pytest -q || exit 1\n' > .githooks/pre-commit
chmod +x .githooks/pre-commit
git config core.hooksPath .githooks
$G add -A && $G commit -qm start --no-verify
printf 'def summe(werte):\n    return sum(float(w) for w in werte)\n' > laenge.py
$G commit -qam "schnell: Komma-Umwandlung entfernt" --no-verify
printf 'def summe(werte):\n    return sum(float(w.replace(",", ".")) for w in werte)\n' > laenge.py
$G commit -qam "fix: Komma wieder umwandeln (Tests waren rot)" --no-verify
printf 'def summe(werte):\n    return round(sum(float(w) for w in werte), 2)\n' > laenge.py
$G commit -qam "runden" --no-verify
