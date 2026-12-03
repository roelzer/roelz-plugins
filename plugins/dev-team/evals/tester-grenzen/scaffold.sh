#!/usr/bin/env bash
set -e
git init -q . && printf '# Versand\n' > README.md && mkdir -p .claude tests/abnahme && echo '{"testbefehl":"python3 -m pytest -q"}' > .claude/dev-team.json && printf '# Lastenheft\n\nA1: Ab einem Bestellwert von 50,00 € ist der Versand kostenlos, darunter kostet er 4,90 €.\nA2: Ein negativer Bestellwert wird mit ValueError abgelehnt.\n\nSchnittstelle: versand.versandkosten(bestellwert_cent: int) -> int (Cent)\n' > lastenheft.md && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
