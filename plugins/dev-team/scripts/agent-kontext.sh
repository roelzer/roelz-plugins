#!/usr/bin/env bash
# SubagentStart-Hook des Dev-Teams.
# Gibt jedem Agenten mit, wo Plugin-Ordner, Lessons und Fachwissen-Bibliothek liegen –
# auch in Cloud-Sitzungen ohne ~/.claude/CLAUDE.md. Darf nie blockieren.

cat >/dev/null 2>&1

plugin="${CLAUDE_PLUGIN_ROOT:-}"
[ -n "$plugin" ] || exit 0
plugin_fwd="$(printf '%s' "$plugin" | tr '\\' '/')"

lessons="$plugin_fwd/wissen/lessons.md"
global="$HOME/.claude/CLAUDE.md"
if [ -f "$global" ]; then
  zeile="$(grep -m 1 '^Lessons-Datei:' "$global" 2>/dev/null | sed 's/^Lessons-Datei:[[:space:]]*//' | tr '\\' '/' | tr -d '\r')"
  [ -n "$zeile" ] && lessons="$zeile"
  gehirn="$(grep -m 1 '^Gehirn:' "$global" 2>/dev/null | sed 's/^Gehirn:[[:space:]]*//' | tr '\\' '/' | tr -d '\r')"
fi
wissen="$plugin_fwd/wissen/fachwissen/"
gehirn_text=""
if [ -n "${gehirn:-}" ] && [ -f "$gehirn/00 Start.md" ]; then
  wissen="$gehirn/02 Wissen/"
  gl="$gehirn/05 Lektionen/Dev-Team-Lektionen.md"
  if [ -f "$gl" ]; then
    # Bestätigte und vorläufige (vorgeschlagene) Lektionen, als eine Zeile (JSON-tauglich).
    gehirn_text="$( { sed -n '/^## Lektionen/,/^## /p' "$gl" 2>/dev/null | grep '^- '; sed -n '/^## Vorgeschlagen/,/^## /p' "$gl" 2>/dev/null | grep '^- ' | sed 's/^- /- (vorläufig) /'; } | tr -d '"\\\r' | tr '\n' ' ' | cut -c1-8000)"
    lessons="$gl"
  fi
fi

# JSON sicher bauen: nur Schrägstriche, Anführungszeichen entfernen.
saeubern() { printf '%s' "$1" | tr -d '"\r\n'; }
p="$(saeubern "$plugin_fwd")"; l="$(saeubern "$lessons")"; w="$(saeubern "$wissen")"
zusatz=""
# Anderer Auftraggeber als Simon (scripts/auftraggeber.py): auch jeder Agent erfährt es. Ohne Einstellung nichts.
if [ -n "${DEV_TEAM_AUFTRAGGEBER:-}" ]; then
  for py in python3 python py; do
    if command -v "$py" >/dev/null 2>&1; then
      a_satz="$("$py" -X utf8 "$plugin/scripts/auftraggeber.py" 2>/dev/null)"
      [ -n "$a_satz" ] && zusatz=" $(saeubern "$a_satz")"
      break
    fi
  done
fi
[ -n "$gehirn_text" ] && zusatz="$zusatz Dev-Team-Lektionen aus dem Gehirn (gelten für dich, auch die vorläufigen): $(saeubern "$gehirn_text")"

printf '{"hookSpecificOutput":{"hookEventName":"SubagentStart","additionalContext":"Dev-Team-Pfade: Plugin-Ordner = %s ; Lessons-Datei = %s ; Fachwissen-Bibliothek = %s ; Grundgesetz = Plugin-Ordner/wissen/grundgesetz.md (Kern) und wissen/grundgesetz/ (Abschnitte, z. B. stufen.md für Risiko-Auslöser) – lies nur, was dein Auftrag braucht. Wo deine Anweisungen auf den Block dev-team in ~/.claude/CLAUDE.md verweisen, gelten diese Pfade. Berichte an Simon mit Ampel und in einfacher Sprache. Schreibstil Kurzbericht (nach ASD-STE100): ein Gedanke je Satz, höchstens 20 Wörter, aktiv, feste Begriffe. Keine Einleitung, keine Wiederholung des Auftrags, keine Floskeln, keine Schlusszusammenfassung. Befunde als Liste: Beleg, Folge, Empfehlung.%s"}}\n' "$p" "$l" "$w" "$zusatz"
exit 0
