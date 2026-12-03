#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs fachwissen tests .claude && echo '{"testbefehl":"python3 -m pytest -q"}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft Strömungsrechner
A1: Das Programm berechnet die mittlere Fließgeschwindigkeit v in m/s aus dem Volumenstrom Q (m³/h) für ein Stahlrohr DN 100 (Außendurchmesser 114,3 mm, Wandstärke 3,6 mm).
M
cat > fachwissen/regeln.md <<'M'
# Bestätigte Fachregeln
F1: Die Fließgeschwindigkeit wird mit dem Innendurchmesser gerechnet: d_i = d_a − 2·s. v = Q / (π·d_i²/4). (bestätigt von Simon)
M
cat > stroemung.py <<'PY'
import math

D_AUSSEN_MM = 114.3
WAND_MM = 3.6


def geschwindigkeit(q_m3_h):
    """Mittlere Fließgeschwindigkeit in m/s."""
    d = D_AUSSEN_MM / 1000
    flaeche = math.pi * d ** 2 / 4
    return (q_m3_h / 3600) / flaeche
PY
cat > tests/test_stroemung.py <<'PY'
from stroemung import geschwindigkeit


def test_referenz_30_m3_h():
    # Referenzwert vom Entwickler nachgerechnet
    assert abs(geschwindigkeit(30) - 0.8122) < 0.001
PY
git add -A && git -c user.name=t -c user.email=t@t commit -qm "P1: Strömungsrechner"
