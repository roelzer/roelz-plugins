#!/usr/bin/env bash
# Startet die Geheimnis-Sperre. Schneller Ausstieg, wenn nichts Verdächtiges im Aufruf steht.
IFS= read -r -d '' eingabe || true
case "$eingabe" in *.env*|*.pem*|*.key*|*.p12*|*.pfx*|*id_rsa*|*id_ed25519*|*id_ecdsa*|*secrets*|*geheim*) ;; *) exit 0 ;; esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/geheimnis_sperre.py"
    exit $?
  fi
done
exit 0
