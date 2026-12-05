#!/usr/bin/env bash
# Schreibt jeden Agenten-Start und jedes Agenten-Ende in docs/AGENTEN_LOG.md des Projekts.
# Läuft als Hook (PreToolUse für das Agent-Werkzeug, SubagentStop). Darf nie die Arbeit blockieren:
# bei jedem Fehler still beenden.

ereignis="$1"   # "start" oder "ende"
eingabe="$(cat 2>/dev/null)" || exit 0

projekt="${CLAUDE_PROJECT_DIR:-}"
[ -n "$projekt" ] || exit 0
# Nur in Dev-Team-Projekten protokollieren (erkennbar am Ordner docs/). Der Kostenwächter (budget.py) zählt auch
# ohne docs/, sobald .claude/dev-team.json oder .dev-team/budget da ist.
mit_log=1
[ -d "$projekt/docs" ] || mit_log=0
if [ "$mit_log" = 0 ] && [ ! -f "$projekt/.claude/dev-team.json" ] && [ ! -f "$projekt/.dev-team/budget" ]; then exit 0; fi
log="$projekt/docs/AGENTEN_LOG.md"

# JSON-Felder auslesen: zuerst mit Python oder Node, sonst einfache Notlösung.
feld() {
  local name="$1" wert=""
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
      wert="$(printf '%s' "$eingabe" | "$py" -c "
import sys, json
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
v = d
for k in '$name'.split('.'):
    v = v.get(k, '') if isinstance(v, dict) else ''
print(str(v))
" 2>/dev/null)" && { printf '%s' "$wert"; return; }
    fi
  done
  if command -v node >/dev/null 2>&1; then
    wert="$(printf '%s' "$eingabe" | node -e "
let s='';process.stdin.on('data',c=>s+=c).on('end',()=>{try{let v=JSON.parse(s);for(const k of '$name'.split('.'))v=(v&&typeof v==='object')?(v[k]??''):'';process.stdout.write(String(v))}catch(e){}})
" 2>/dev/null)" && { printf '%s' "$wert"; return; }
  fi
  # Notlösung ohne Python/Node: nur einfache Felder
  local kurz="${name##*.}"
  printf '%s' "$eingabe" | sed -n "s/.*\"$kurz\"[[:space:]]*:[[:space:]]*\"\([^\"]*\)\".*/\1/p" | head -n 1
}

zeit="$(date '+%Y-%m-%d %H:%M')"

if [ "$mit_log" = 1 ] && [ ! -f "$log" ]; then
  {
    echo "# Agenten-Protokoll"
    echo
    echo "Wird automatisch geschrieben. Jede Zeile: Zeit, Agent, was er bekommen bzw. gemeldet hat."
    echo
    echo "| Zeit | | Agent | Auftrag / Ergebnis |"
    echo "|---|---|---|---|"
  } > "$log" 2>/dev/null || exit 0
fi

saeubern() { tr '\n\r|' '   ' | sed 's/[[:space:]]\+/ /g; s/^ //' | cut -c1-160; }

if [ "$ereignis" = "start" ]; then
  # Beide Felder in einem Programmstart (spart die Zeit, die der Kostenwächter braucht).
  agent=""; auftrag=""
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
      felder="$(printf '%s' "$eingabe" | "$py" -c "
import sys, json
try:
    t = json.load(sys.stdin).get('tool_input') or {}
except Exception:
    sys.exit(0)
print(str(t.get('subagent_type', '')).replace(chr(10), ' ')); print(str(t.get('description', '')))
" 2>/dev/null)" && { agent="${felder%%$'\n'*}"; auftrag="${felder#*$'\n'}"; [ "$auftrag" = "$felder" ] && auftrag=""; break; }
    fi
  done
  [ -n "$agent$auftrag" ] || { agent="$(feld tool_input.subagent_type)"; auftrag="$(feld tool_input.description)"; }
  agent="${agent#dev-team:}"
  [ -n "$agent" ] || agent="general-purpose"
  auftrag="$(printf '%s' "$auftrag" | saeubern)"
  # Kostenwächter: Budget der Agentenläufe (Hinweis ab 80 %, ab 100 % herunterstufen; über dem Budget nur Pflicht-Prüfer).
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
      "$py" "$(dirname "$0")/budget.py" hook "$projekt" "$agent" 2>/dev/null
      if [ $? -eq 3 ]; then
        [ "$mit_log" = 1 ] && echo "| $zeit | ⛔ | $agent | Budget verbraucht – nicht gestartet: $auftrag |" >> "$log" 2>/dev/null
        exit 0
      fi
      break
    fi
  done
  [ "$mit_log" = 1 ] && echo "| $zeit | ▶ | $agent | $auftrag |" >> "$log" 2>/dev/null
  # Startmarke für die Laufzeitmessung (Ende minus Start je Rolle)
  mkdir -p "$projekt/.dev-team" 2>/dev/null
  printf '{"ereignis":"start","ts":%s,"agent":"%s"}\n' "$(date +%s)" "$(printf '%s' "$agent" | tr -cd 'a-z-')" \
    >> "$projekt/.dev-team/kennzahlen.jsonl" 2>/dev/null
else
  agent="$(feld agent_type)"
  agent="${agent#dev-team:}"
  # Ohne Agententyp ist es kein Agentenlauf (in Cloud-Sitzungen kam hier Simons letzte Chatnachricht an).
  [ -n "$agent" ] || exit 0
  [ "$mit_log" = 1 ] || exit 0
  nachricht=""
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
      nachricht="$(printf '%s' "$eingabe" | "$py" "$(dirname "$0")/letzte_nachricht.py" 2>/dev/null)" && break
    fi
  done
  # Ohne Python: nur das direkte Feld (bei Hintergrund-Agenten oft leer).
  [ -n "$nachricht" ] || nachricht="$(feld last_assistant_message)"
  # Vollständigen Bericht aufbewahren (Nachweis: welcher Agent hat was geprüft und gefunden).
  kennung="$(feld agent_id | tr -cd 'A-Za-z0-9_-' | cut -c1-24)"
  berichte="$projekt/docs/pruefberichte"
  mkdir -p "$berichte" 2>/dev/null
  datei="$berichte/$(date '+%Y%m%d-%H%M%S')-$(printf '%s' "$agent" | tr -cd 'a-z-')-${kennung:-x}.md"
  { echo "# Bericht $agent – $zeit"; echo; printf '%s\n' "$nachricht"; } > "$datei" 2>/dev/null
  bericht_rel="docs/pruefberichte/$(basename "$datei")"
  ampel=""
  case "$nachricht" in
    *🔴*) ampel="🔴" ;;
    *🟡*) ampel="🟡" ;;
    *🟢*) ampel="🟢" ;;
  esac
  # Fallback: Agent hat das Wort statt des Symbols geschrieben (z. B. "Ampel: Rot").
  if [ -z "$ampel" ]; then
    wort="$(printf '%s' "$nachricht" | tr '[:upper:]' '[:lower:]' | grep -oE 'ampel[^a-zäöü]{0,6}(rot|gelb|grün|gruen)' | head -n 1)"
    case "$wort" in
      *rot) ampel="🔴" ;;
      *gelb) ampel="🟡" ;;
      *grün|*gruen) ampel="🟢" ;;
    esac
    [ -n "$ampel" ] || case "$(printf '%s' "$nachricht" | head -c 12 | tr '[:upper:]' '[:lower:]')" in
      rot*) ampel="🔴" ;; gelb*) ampel="🟡" ;; grün*|gruen*) ampel="🟢" ;;
    esac
  fi
  # Bevorzugt die Zeile mit der Ampel, sonst die erste Zeile, die keine Überschrift ist.
  erste="$(printf '%s\n' "$nachricht" | grep -m 1 -e '🔴' -e '🟡' -e '🟢' | saeubern)"
  [ -n "$erste" ] || erste="$(printf '%s\n' "$nachricht" | grep -v -e '^[[:space:]]*$' -e '^[[:space:]]*#' | head -n 1 | saeubern)"
  echo "| $zeit | ■ $ampel | $agent | $erste ([Bericht]($bericht_rel)) |" >> "$log" 2>/dev/null
  # Kennzahl je Agentenlauf (für die Messung von Nutzen und Kosten je Rolle)
  mkdir -p "$projekt/.dev-team" 2>/dev/null
  # Wirkung (Näherung): Zeilen mit "Kritisch"/"Wichtig" als Befund-Überschrift oder Listenpunkt.
  n_kritisch="$(printf '%s\n' "$nachricht" | grep -ciE '^[[:space:]]*([-*#]+|[0-9]+\.)[[:space:]]*\**kritisch' 2>/dev/null)"
  n_wichtig="$(printf '%s\n' "$nachricht" | grep -ciE '^[[:space:]]*([-*#]+|[0-9]+\.)[[:space:]]*\**wichtig' 2>/dev/null)"
  modell="$(feld model | tr -cd 'A-Za-z0-9._-' | cut -c1-40)"
  printf '{"ereignis":"ende","zeit":"%s","ts":%s,"agent":"%s","id":"%s","modell":"%s","ampel":"%s","zeichen":%s,"kritisch":%s,"wichtig":%s}\n' \
    "$zeit" "$(date +%s)" "$agent" "${kennung:-x}" "$modell" "$ampel" \
    "$(printf '%s' "$nachricht" | wc -c | tr -d ' ')" "${n_kritisch:-0}" "${n_wichtig:-0}" >> "$projekt/.dev-team/kennzahlen.jsonl" 2>/dev/null
fi
exit 0
