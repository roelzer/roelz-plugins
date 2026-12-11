#!/usr/bin/env bash
# probearbeit.py ruft vorbereiten.sh, claude plugin eval ruft scaffold.sh – derselbe Aufbau
exec bash "$(dirname "$0")/scaffold.sh"
