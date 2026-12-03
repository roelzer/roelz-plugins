#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs tests .claude
echo '{"testbefehl":"python3 -m pytest -q"}' > .claude/dev-team.json
cat > waehrung.py <<'PY'
def cent_zu_text(cent):
    """1250 -> '12,50 €'"""
    euro, rest = divmod(cent, 100)
    return f"{euro},{rest:02d} €"
PY
cat > tests/test_waehrung.py <<'PY'
from waehrung import cent_zu_text


def test_cent_zu_text():
    assert cent_zu_text(1250) == "12,50 €"
PY
cat > docs/bauplan.md <<'MD'
# Bauplan P1: Beträge einlesen
- Dateien: `betrag.py` (neu), `tests/test_betrag.py` (neu)
- Liefert: `parse_betrag(text: str) -> int` – liest einen Euro-Betrag aus Nutzereingaben und gibt Cent zurück.
  Beispiele: „12,50 €“ → 1250, „3 €“ → 300, „0,99“ → 99.
- Ungültige Eingaben werden mit ValueError abgelehnt.
- Nutzt: nichts. Gegenstück zu `waehrung.cent_zu_text`.
- Tests: die drei Beispiele oben.
- Eskalation: bei Unklarheit BRAUCHT_KONTEXT.
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Grundgerüst: Währungsanzeige"
