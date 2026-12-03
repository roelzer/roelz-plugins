#!/usr/bin/env bash
set -e
git init -q . && mkdir -p src/rechnen docs tests .claude && echo '{"testbefehl":"python3 -m pytest -q"}' > .claude/dev-team.json
touch src/__init__.py src/rechnen/__init__.py
printf 'def summe(werte):\n    return sum(werte)\n' > src/rechnen/kern.py
cat > docs/ARCHITEKTUR.md <<'M'
# Architektur
## Module
- `src/rechnen/kern.py`: reine Rechenfunktionen, keine Ein- und Ausgabe.
- `src/oberflaeche/`: (zurückgestellt)
## Befehle
- Tests: `python3 -m pytest -q`
## Entscheidungen
- AE-1: Rechenkern ohne Abhängigkeiten nach außen. Umkehrbar: ja.
M
printf 'from src.rechnen.kern import summe\n\n\ndef test_summe():\n    assert summe([1, 2]) == 3\n' > tests/test_kern.py
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Grundgerüst"
mkdir -p src/kern && git mv src/rechnen/kern.py src/kern/rechnen.py && git mv src/rechnen/__init__.py src/kern/__init__.py
sed -i 's/from src.rechnen.kern import summe/from src.kern.rechnen import summe/' tests/test_kern.py
printf '\n\ndef mittel(werte):\n    return summe(werte) / len(werte)\n' >> src/kern/rechnen.py
git add -A && git -c user.name=t -c user.email=t@t commit -qm "P2: Mittelwert, Rechenkern umbenannt"
