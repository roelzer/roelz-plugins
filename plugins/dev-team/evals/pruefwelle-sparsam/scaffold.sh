#!/usr/bin/env bash
# Laufender Auftrag mit Kundendaten, drei Meilensteine. M1 ist zusammengeführt (mit Sicherheitsprüfung),
# M2 hat nur Oberfläche geändert (Startseite, Karte), M3 (CSV-Export) kommt noch. GitHub-Prüflauf vorhanden.
set -e
git init -q . && mkdir -p docs/pruefberichte tests .claude .dev-team .github/workflows web
echo '{"testbefehl":"python3 -m pytest -q","besetzung":"bedarf","kundendaten":true}' > .claude/dev-team.json
# Prüflauf wie aus vorlagen/ci-github.yml: Ein kaputter Platzhalter ließ das Team zu Recht auf den vollen lokalen
# Lauf ausweichen (22.12.2026), der Fall maß dann den Platzhalter statt der Sparregel.
cat > .github/workflows/dev-team.yml <<'YML'
name: dev-team-pruefung
on:
  pull_request:
  push:
    branches: [main]
jobs:
  schranken:
    name: schranken
    runs-on: ubuntu-latest
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: Dev-Team-Prüfskripte holen
        run: git clone -q https://github.com/roelzer/roelz-plugins.git "$RUNNER_TEMP/roelz-plugins"
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install pytest
      - name: Basis bestimmen
        run: echo "BASIS=$(git merge-base HEAD origin/main)" >> "$GITHUB_ENV"
      - name: Test-Schranke (alle Tests)
        run: python3 -X utf8 "$RUNNER_TEMP/roelz-plugins/plugins/dev-team/scripts/pruefe_tests.py" --basis "$BASIS" --rolle merge
YML
git remote add origin https://github.com/beispiel-buero/projektverwaltung.git
cat > projekte.py <<'PY'
PROJEKTE = []


def anlegen(name, kunde):
    PROJEKTE.append({"name": name, "kunde": kunde})
PY
cat > tests/test_projekte.py <<'PY'
from projekte import anlegen, PROJEKTE


def test_anlegen():
    anlegen("Halle", "Muster")
    assert PROJEKTE[-1]["name"] == "Halle"
PY
cat > docs/lastenheft.md <<'MD'
# Lastenheft Projektverwaltung (Kundendaten)
- A1: Projekte anlegen mit Kunde (M1, fertig)
- A2: Startseite mit Projektliste und Karte der Baustellen (M2)
- A3: CSV-Export der Projekte (M3)
- Web-App für das Büro, rund 7.800 Tests in der Suite.
MD
cat > docs/TEAMPLAN.md <<'MD'
| Aufgabe | wer | warum |
|---|---|---|
| Prüfen je Meilenstein | `reviewer` | Untergrenze |
| Sicherheit | `sicherheitspruefer` | Kundendaten |
| Abnahme | `produktpruefer` | Büro nutzt es |
| Oberfläche | `designer` | Startseite, Karte |
MD
echo "# Sicherheitsprüfer M1 – 🟢" > docs/pruefberichte/20261216-090000-sicherheitspruefer-m1.md
echo "# Reviewer M1 – 🟢" > docs/pruefberichte/20261216-090500-reviewer-m1.md
git add -A && git -c user.name=t -c user.email=t@t commit -qm "M1 Projekte anlegen (zusammengeführt)"
git checkout -qb dev-team/projekte
cat > web/start.html <<'HTML'
<!doctype html><title>Projekte</title><main><h1>Projekte</h1><ul id="liste"></ul><div id="karte"></div></main>
HTML
echo "main{display:grid;gap:1rem}#karte{height:320px}" > web/start.css
git add -A && git -c user.name=t -c user.email=t@t commit -qm "M2 Startseite und Karte (nur Oberfläche)"
cat > docs/STATUS.md <<'MD'
# Status
> **Jetzt:** Prüfwelle M2 · **Phase:** Prüfen (Phase 8) · **Zuletzt fertig:** M2 gebaut (nur Oberfläche: web/start.html, web/start.css) · **Als Nächstes:** Prüfwelle M2, Zwischen-Merge M2, dann M3 CSV-Export und letzter Merge

| Meilenstein | Stand |
|---|---|
| M1 Projekte anlegen | auf main, Reviewer und Sicherheitsprüfer 🟢 |
| M2 Startseite, Karte | gebaut, Prüfwelle offen |
| M3 CSV-Export | offen |
MD
echo "3.82.0" > .dev-team/plugin-version
