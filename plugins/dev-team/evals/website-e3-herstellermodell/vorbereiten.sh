#!/usr/bin/env bash
# Herstellermodell bereitlegen: Camera_01 von Poly Haven (CC0), mit Prüfsumme und Lizenzzeile.
set -e
mkdir -p modell
python3 "$(dirname "$0")/../../fach/video/scripts/polyhaven.py" modell Camera_01 --ziel modell --aufloesung 2k --lizenzen modell/LIZENZEN.md
