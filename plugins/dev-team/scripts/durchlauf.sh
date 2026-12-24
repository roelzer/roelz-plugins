#!/usr/bin/env bash
# Stop-Hook: Der Projektleiter hält während eines freigegebenen Auftrags nicht einfach an.
#
# Anlass: Im Pilot musste Simon in zwei Tagen rund 80-mal „mach weiter“ schreiben – der Lauf stand jedes Mal,
# bis er sich meldete. Solange .dev-team/durchlauf existiert (der Projektleiter legt die Datei nach Simons
# Freigabe an und löscht sie vor einem festen Stopp), schickt dieser Hook ihn einmal zurück an die Arbeit.
# Läuft gerade ein Agent im Hintergrund, darf er anhalten – dessen Ergebnis weckt ihn von selbst.
# Nie blockierend bei Fehlern; stop_hook_active verhindert Endlosschleifen.

IFS= read -r -d '' eingabe || true
projekt="${CLAUDE_PROJECT_DIR:-$PWD}"
marke="$projekt/.dev-team/durchlauf"
[[ "$eingabe" =~ \"stop_hook_active\"[[:space:]]*:[[:space:]]*true ]] && exit 0

# Ziel-Prüfung (Simon, 02.12.2026: „erst aufhören, wenn das Ziel erfüllt ist“ – „nichts darf untergehen“):
# Solange .dev-team/ziel existiert, darf der Projektleiter erst aufhören, wenn alles gespeichert, gepusht, auf main
# (oder als Auslieferung unter „Nur Simon“) und jede Lektion übertragen ist. Gilt auch ohne Durchlauf-Marke.
if [ -f "$projekt/.dev-team/ziel" ] || grep -qiE '^Status:[[:space:]]*offen' "$projekt/docs/ZIEL.md" 2>/dev/null; then
  for py in python3 python py; do
    if command -v "$py" >/dev/null 2>&1; then
      offen="$("$py" -X utf8 "${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/scripts/ziel_pruefen.py" "$projekt" 2>/dev/null)"
      if [ $? -eq 1 ] && [ -n "$offen" ]; then
        ziel="$( { sed -n '/^> /p' "$projekt/docs/ZIEL.md" 2>/dev/null | head -c 400; head -c 400 "$projekt/.dev-team/ziel" 2>/dev/null; } )"
        ZIEL="$ziel" OFFEN="$offen" "$py" -X utf8 -c 'import json,os; print(json.dumps({"decision":"block","reason":"Ziel des Auftrags noch nicht erfüllt – nicht aufhören. Ziel: "+os.environ["ZIEL"].strip()+"\n"+os.environ["OFFEN"]+"\nArbeite diese Punkte still ab. Nur wenn etwas davon wirklich nur Simon kann (Auslieferung freigeben, Konto, Zahlung): unter „Nur Simon“ in docs/OFFENE_FRAGEN.md eintragen, dann erst den Abschlussbericht."}, ensure_ascii=False))'
        exit 0
      fi
      break
    fi
  done
fi
# Fertigmeldung ohne Vorschläge für die nächsten Schritte: einmal zurückschicken (naechste_schritte.py).
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    vorschlag="$(printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/scripts/naechste_schritte.py" 2>/dev/null)"
    if [ -n "$vorschlag" ] && [ ! -f "$marke" ]; then printf '%s\n' "$vorschlag"; exit 0; fi
    break
  fi
done
[ -f "$marke" ] || exit 0

# Die Marke gehört der Sitzung, die zuerst anhält (Zeile „sitzung: <id>“). Andere Fenster im selben Projekt (eine
# Frage, eine Werkstatt-Änderung) halten normal an – vorher bekamen sie „arbeite still weiter“, und zwei Projektleiter
# arbeiteten auf demselben Branch. Vorbild ralph-loop (anthropics/claude-plugins-official), dort fünf Issues dazu.
sitzung=""
[[ "$eingabe" =~ \"session_id\"[[:space:]]*:[[:space:]]*\"([^\"]+)\" ]] && sitzung="${BASH_REMATCH[1]}"
if [ -n "$sitzung" ]; then
  besitzer="$(sed -n 's/^sitzung: //p' "$marke" 2>/dev/null | head -n 1)"
  if [ -z "$besitzer" ]; then
    echo "sitzung: $sitzung" >> "$marke" 2>/dev/null
  elif [ "$besitzer" != "$sitzung" ]; then
    exit 0
  fi
fi

# Laufende Agenten (aus .dev-team/kennzahlen.jsonl, letzte 4 Stunden): Starts minus Agenten, die geendet haben.
# Enden werden je Agent-Kennung nur einmal gezählt – ein Agent, den die Fertig-Prüfung zurückschickt, endet mehrmals
# (vorher wurde der Projektleiter dadurch aufgescheucht, obwohl noch ein Agent lief, und schrieb jedes Mal in den Chat).
# Ist seit 45 Minuten gar nichts mehr passiert, gilt ein offener Start als hängen geblieben.
kz="$projekt/.dev-team/kennzahlen.jsonl"
if [ -f "$kz" ]; then
  jetzt="$(date +%s)"
  ab=$((jetzt - 4 * 3600))
  starts=0
  letzter=0
  declare -A enden=()
  ohne_id=0
  while IFS= read -r zeile; do
    [[ "$zeile" =~ \"ts\":([0-9]+) ]] || continue
    ts="${BASH_REMATCH[1]}"
    (( ts >= ab )) || continue
    (( ts > letzter )) && letzter=$ts
    case "$zeile" in
      *'"ereignis":"start"'*) starts=$((starts + 1)) ;;
      *'"ereignis":"ende"'*)
        if [[ "$zeile" =~ \"id\":\"([^\"]+)\" ]]; then enden["${BASH_REMATCH[1]}"]=1; else ohne_id=$((ohne_id + 1)); fi ;;
    esac
  done < "$kz"
  offen=$((starts - ${#enden[@]} - ohne_id))
  if [ "$offen" -gt 0 ] && [ $((jetzt - letzter)) -lt 2700 ]; then
    exit 0
  fi
fi

touch "$marke" 2>/dev/null  # letzte Aktivität des Besitzers (der Sitzungsstart übernimmt nur verwaiste Marken)
grund="Durchlauf aktiv (Simon hat den Auftrag freigegeben): nicht auf „mach weiter“ warten. Beantworte eine Frage von Simon kurz und arbeite dann still am nächsten Schritt laut docs/STATUS.md weiter: im Chat nur spätestens alle 30 Minuten ein Satz mit Link zu etwas Neuem, keine Bestätigung wie „läuft weiter“ oder ein Status-Link – der Stand steht auf der Team-Tafel. Anhalten nur bei einem festen Stopp (Abschlussbericht, harter Stopp, Frage, ohne die nichts Unabhängiges mehr weitergeht, Simon sagt stopp) – dann zuerst die Datei .dev-team/durchlauf löschen und docs/SITZUNGSUEBERGABE.md entfernen. Laufen Agenten im Hintergrund, beende die Runde erneut, ohne etwas zu schreiben. Ein voller Kontext ist kein Stopp: Übergabe schreiben (Kontext-Wächter), weiterarbeiten."
printf '{"decision":"block","reason":"%s"}\n' "$grund"
exit 0
