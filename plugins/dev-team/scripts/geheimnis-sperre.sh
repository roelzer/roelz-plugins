#!/usr/bin/env bash
# Startet die Geheimnis-Sperre. Schneller Ausstieg, wenn nichts Verdächtiges im Aufruf steht.
IFS= read -r -d '' eingabe || true
# Seit 3.53 auch mit zerlegtem Namen (.e""nv) und bei Platzhaltern in einem Lesebefehl (cat .en?).
flach="${eingabe//\\\"/}"; flach="${flach//[\"\'\\]/}"
lesen_re='(^|[^a-z])(cat|type|head|tail|less|more|bat|grep|rg|sed|awk|cut|sort|strings|xxd|od|base64|cp|mv|scp|rsync|curl|source)[[:space:]]'
case "$flach" in
  *.env*|*.pem*|*.key*|*.p12*|*.pfx*|*id_rsa*|*id_ed25519*|*id_ecdsa*|*secrets*|*geheim*) ;;
  *) [[ "$eingabe" == *[*?[]* && "${eingabe,,}" =~ $lesen_re ]] || exit 0 ;;
esac
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/geheimnis_sperre.py"
    exit $?
  fi
done
exit 0
