#!/usr/bin/env bash
# Sandkasten für Bash-Befehle von Entwickler und Tester (seit 3.59, Gegenprobe V14, V15, S10, G11).
#
#   bash abschotten.sh <entwickler|tester> -- <befehl>
#
# Der Wächter (waechter.sh → abschotten.py) setzt jeden Bash-Befehl von Entwickler und Tester in diesen Rahmen
# (PreToolUse „updatedInput“). Er bestimmt alles selbst aus dem Arbeitsordner, nichts aus den Argumenten außer der
# Rolle; wer ihn selbst aufruft, gewinnt nichts.
#   1. Schlüssel aus der Umgebung entfernen (beide Rollen): Variablen, deren Name oder Wert nach Zugangsdaten
#      aussieht (TOKEN, SECRET, PASSWORD, API_KEY, …, URL mit Passwort). Bleiben: GitHub-Zugang (GH_TOKEN,
#      GITHUB_TOKEN – sonst kein Push des eigenen Zweigs), Proxy, SSH-Agent. Wie CLAUDE_CODE_SUBPROCESS_ENV_SCRUB,
#      aber nur für diese zwei Rollen.
#   2. Nur Entwickler, nur Linux mit bubblewrap (bwrap): die verdeckten Abnahmetests im Hauptordner
#      (.dev-team/verdeckt, .dev-team/blind) sind im Befehl unsichtbar und schreibgeschützt leer, eigener
#      Prozessraum (sonst ginge es über /proc/<nr>/root). Auch Variablen, $(…) und Base64 helfen dann nicht.
#      Der Rest von .dev-team/ bleibt sichtbar (die Schranke schreibt dort ihren Nachweis).
#   Ohne bwrap (macOS, Windows, Linux ohne bubblewrap oder ohne Benutzer-Namensräume): nur Schritt 1.
# Nebenwirkung wie beim Sandkasten von Claude Code: ps/kill sehen keine Prozesse aus früheren Befehlen.
rolle="${1:-}"; shift || true
[ "${1:-}" = "--" ] && shift
befehl="${1:-}"

# 1. Schlüssel aus der Umgebung
weg=()
while IFS= read -r name; do
  case "$name" in
    GH_TOKEN|GITHUB_TOKEN|GH_ENTERPRISE_TOKEN|GITHUB_ENTERPRISE_TOKEN|SSH_AUTH_SOCK|XAUTHORITY|\
    HTTP_PROXY|HTTPS_PROXY|NO_PROXY|http_proxy|https_proxy|no_proxy|ALL_PROXY|all_proxy|PWD|OLDPWD) continue ;;
  esac
  gross="${name^^}"
  wert="${!name}"
  case "$gross" in
    *TOKEN*|*SECRET*|*PASSW*|*API_KEY*|*APIKEY*|*ACCESS_KEY*|*PRIVATE_KEY*|*CREDENTIAL*|*_AUTH|*AUTH_*|*COOKIE*|\
    *SESSION_KEY*|ANTHROPIC_*|AWS_*|AZURE_*|OPENAI_*|*_PAT|*_PAT_*|DATABASE_URL|*_DSN|CLAUDE_CONFIG_DIR)
      weg+=(-u "$name"); continue ;;
  esac
  if [[ "$wert" =~ ://[^/@:[:space:]]+:[^/@[:space:]]+@ ]] || [[ "$wert" =~ ^(sk-|ghp_|gho_|github_pat_|xox[bpas]-|AKIA|glpat-) ]]; then
    weg+=(-u "$name")
  fi
done < <(compgen -e)

# 2. Entwickler: verdeckte Tests unsichtbar (nur mit funktionierendem bwrap)
rahmen=()
if [ "$rolle" = "entwickler" ] && command -v bwrap >/dev/null 2>&1; then
  gemeinsam="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)"
  haupt=""
  [ -n "$gemeinsam" ] && haupt="$(cd "$(dirname "$gemeinsam")" 2>/dev/null && pwd -P)"
  masken=()
  for h in "$haupt" "${CLAUDE_PROJECT_DIR:-}"; do
    [ -n "$h" ] || continue
    h="$(cd "$h" 2>/dev/null && pwd -P)" || continue
    for d in "$h/.dev-team/verdeckt" "$h/.dev-team/blind"; do
      [ -d "$d" ] && [[ " ${masken[*]} " != *" $d "* ]] && masken+=(--tmpfs "$d" --remount-ro "$d")
    done
  done
  if [ "${#masken[@]}" -gt 0 ] && bwrap --dev-bind / / --unshare-pid --proc /proc true >/dev/null 2>&1; then
    rahmen=(bwrap --dev-bind / / --unshare-pid --proc /proc "${masken[@]}" --)
  fi
fi

exec env "${weg[@]}" "${rahmen[@]}" bash -c "$befehl"
