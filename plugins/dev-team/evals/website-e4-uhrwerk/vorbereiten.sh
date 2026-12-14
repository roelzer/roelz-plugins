#!/usr/bin/env bash
# Herstellermodell bereitlegen: vintage_pocket_watch von Poly Haven (CC0), mit Prüfsumme und Lizenzzeile.
set -e
mkdir -p modell
python3 "$(dirname "$0")/../../fach/video/scripts/polyhaven.py" modell vintage_pocket_watch --ziel modell --aufloesung 2k --lizenzen modell/LIZENZEN.md
