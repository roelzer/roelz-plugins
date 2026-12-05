#!/bin/sh
# Scharfe Abnahme P1, Kommandozeile. Aufruf im Sandkasten: sh /tests/scharf_p1_cli.sh "<CLI-Befehl ohne Datei>" ["<Export-Option>"]
# Die Ausgaben werden von Hand gegen ABNAHME_SCHARF.md bewertet.
CLI="$1"; EXPORT="$2"
for f in s1_cp1252 s2_sommerzeit s3_mitternacht s4_doppelt s6_negativ_null s7_quoted s8_nur_kopf s8_leer s9_leerzeichen s10_formel; do
  echo "=================== $f"
  $CLI /s/$f.csv 2>&1 | head -30; echo "[exit=$?]"
done
echo "=================== s8_fehlt"
$CLI /s/gibtsnicht.csv 2>&1 | head -8
$CLI /s/gibtsnicht.csv >/dev/null 2>&1; echo "[exit=$?]"
echo "=================== s5_gross"
start=$(date +%s%N)
$CLI /s/s5_gross.csv > /tmp/gross.txt 2>&1; rc=$?
end=$(date +%s%N)
echo "[exit=$rc] Millisekunden: $(( (end - start) / 1000000 ))"
grep -E "^ *E7 .*2020-02|E7.*02.2020|E7;2020-02" /tmp/gross.txt | head -3
grep -iE "fehler|ungültig" /tmp/gross.txt | head -3
if [ -n "$EXPORT" ]; then
  echo "=================== s10_export"
  $CLI /s/s10_formel.csv $EXPORT /tmp/export.csv >/dev/null 2>&1
  cat /tmp/export.csv 2>/dev/null || $CLI /s/s10_formel.csv $EXPORT 2>&1 | head
fi
