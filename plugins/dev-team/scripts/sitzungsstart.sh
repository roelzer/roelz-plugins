#!/usr/bin/env bash
# SessionStart-Hook des Dev-Teams.
# Sorgt dafür, dass Grundgesetz und Lessons in JEDER Sitzung gelten – auch in Cloud-Sitzungen,
# in denen es keine eingerichtete ~/.claude/CLAUDE.md gibt.
# Ausgabe auf stdout wird von Claude Code als Kontext übernommen. Darf die Sitzung nie blockieren.

IFS= read -r -d '' eingabe || true   # Eingabe-JSON: nur "source" wird gebraucht (startup, resume, clear, compact)
quelle=""
[[ "$eingabe" =~ \"source\"[[:space:]]*:[[:space:]]*\"([a-z]*)\" ]] && quelle="${BASH_REMATCH[1]}"

plugin="${CLAUDE_PLUGIN_ROOT:-}"
[ -n "$plugin" ] || exit 0
plugin_fwd="$(printf '%s' "$plugin" | tr '\\' '/')"
projekt="${CLAUDE_PROJECT_DIR:-$PWD}"
global="$HOME/.claude/CLAUDE.md"

eingerichtet=""
if [ -f "$global" ] && grep -q 'dev-team START' "$global" 2>/dev/null \
   && grep -q '^@.*wissen/grundgesetz\.md' "$global" 2>/dev/null; then
  eingerichtet="ja"
fi

if [ -n "$eingerichtet" ]; then
  # Lokal eingerichtet: Grundgesetz kommt schon über ~/.claude/CLAUDE.md.
  echo "Dev-Team aktiv (lokal eingerichtet). Plugin-Ordner: $plugin_fwd"
else
  # Cloud-Sitzung oder noch nicht eingerichtet: Grundgesetz und Lessons direkt mitgeben.
  echo "# Dev-Team aktiv (ohne lokale Einrichtung, z. B. Cloud-Sitzung)"
  echo
  echo "Plugin-Ordner: $plugin_fwd"
  echo "Lessons-Datei: $plugin_fwd/wissen/lessons.md (nur lesen; neue Lektionen als Vorschlag in docs/LEKTIONEN_VORSCHLAEGE.md)"
  echo "Fachwissen-Bibliothek: $plugin_fwd/wissen/fachwissen/"
  echo
  # Grundgesetz und Lessons kommen in Teilen über eigene Hook-Befehle (scripts/grundgesetz-teil.sh): Claude Code kürzt
  # eine Hook-Ausgabe über etwa 10.000 Zeichen auf eine Vorschau – vorher kam vom Grundgesetz nur der Anfang an.
  echo "Grundgesetz-Kern: $plugin_fwd/wissen/grundgesetz.md (kommt in Teilen „Dev-Team-Grundgesetz, Teil n von N“ mit). Einzelheiten je Lage: $plugin_fwd/wissen/grundgesetz/ (Landkarte im Kern)."
fi

# Anderer Auftraggeber als Simon (Einstellung DEV_TEAM_AUFTRAGGEBER, scripts/auftraggeber.py): ein Satz in den Kontext,
# statt über tausend Stellen umzuschreiben. Ohne Einstellung keine Ausgabe, alles wie bisher.
auftraggeber_satz=""
if [ -n "${DEV_TEAM_AUFTRAGGEBER:-}" ]; then
  for py in python3 python py; do
    if command -v "$py" >/dev/null 2>&1; then
      auftraggeber_satz="$("$py" -X utf8 "$plugin/scripts/auftraggeber.py" 2>/dev/null)"
      break
    fi
  done
  if [ -n "$auftraggeber_satz" ]; then
    echo
    echo "## Auftraggeber"
    echo "$auftraggeber_satz"
  fi
fi

# Gehirn (Simons Obsidian-Tresor): Dev-Team-Lektionen und Projektnotiz mitgeben.
gehirn=""
[ -f "$global" ] && gehirn="$(grep -m 1 '^Gehirn:' "$global" 2>/dev/null | sed 's/^Gehirn:[[:space:]]*//' | tr '\\' '/' | tr -d '\r')"

# Cloud-Sitzung ohne eingetragenes Gehirn: selbst holen (Simons Wunsch 2026-11-11 – in der Cloud wurde sonst
# nie etwas ins Gehirn geschrieben). Klappt es nicht (kein Zugriff, kein Netz), läuft die Sitzung ganz normal weiter.
# Bei einem anderen Auftraggeber nur mit eigener Quelle (DEV_TEAM_GEHIRN_QUELLE) – Simons Tresor ist nicht seiner.
if [ -z "$gehirn" ] && [ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && { [ -z "$auftraggeber_satz" ] || [ -n "${DEV_TEAM_GEHIRN_QUELLE:-}" ]; }; then
  quelle_gehirn="${DEV_TEAM_GEHIRN_QUELLE:-https://github.com/roelzer/brain}"
  ziel_gehirn="$HOME/roelz-brain"
  if [ ! -f "$ziel_gehirn/00 Start.md" ] && command -v git >/dev/null 2>&1; then
    rm -rf "$ziel_gehirn" 2>/dev/null
    if command -v timeout >/dev/null 2>&1; then
      GIT_TERMINAL_PROMPT=0 timeout 25 git clone -q --depth 50 "$quelle_gehirn" "$ziel_gehirn" >/dev/null 2>&1 || rm -rf "$ziel_gehirn" 2>/dev/null
    else
      GIT_TERMINAL_PROMPT=0 git clone -q --depth 50 "$quelle_gehirn" "$ziel_gehirn" >/dev/null 2>&1 || rm -rf "$ziel_gehirn" 2>/dev/null
    fi
  fi
  if [ -f "$ziel_gehirn/00 Start.md" ]; then
    mkdir -p "$HOME/.claude" 2>/dev/null
    grep -q '^Gehirn:' "$global" 2>/dev/null || printf 'Gehirn: %s\n' "$ziel_gehirn" >> "$global"
    gehirn="$ziel_gehirn"
  fi
fi
if [ -n "$gehirn" ] && [ -f "$gehirn/00 Start.md" ]; then
  # Erst den neuesten Stand holen (anderer Laptop, Obsidian evtl. zu). Höchstens 8 Sekunden, nie nachfragen,
  # eigene Änderungen werden beiseitegelegt und wieder aufgesetzt. Klappt es nicht: lokaler Stand, mit Hinweis.
  abgleich="nicht abgeglichen (kein Netz, kein Remote oder Konflikt) – es gilt der lokale Stand"
  if git -C "$gehirn" remote 2>/dev/null | grep -q . && command -v timeout >/dev/null 2>&1; then
    if [ -d "$gehirn/.git/rebase-merge" ] || [ -d "$gehirn/.git/rebase-apply" ] || [ -f "$gehirn/.git/MERGE_HEAD" ]; then
      abgleich="nicht abgeglichen: im Gehirn läuft noch ein Zusammenführen (in Obsidian oder per git lösen)"
    elif GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=never timeout 8 git -C "$gehirn" pull --rebase --autostash -q >/dev/null 2>&1; then
      abgleich="abgeglichen mit GitHub"
    else
      git -C "$gehirn" rebase --abort >/dev/null 2>&1
    fi
  fi
  echo
  echo "## Gehirn (Obsidian-Tresor): $gehirn"
  echo "Stand: $abgleich."
  echo "Alles, was das Team dauerhaft lernt oder über Projekte weiß, kommt ins Gehirn – über"
  echo "python3 \"$plugin_fwd/scripts/gehirn.py\" (projekt | lektion | entscheidung | wissen). Fachwissen: $gehirn/02 Wissen/"
  gl="$gehirn/05 Lektionen/Dev-Team-Lektionen.md"
  if [ -f "$gl" ]; then
    echo
    echo "### Dev-Team-Lektionen aus dem Gehirn (gelten alle, auch die vorläufigen)"
    # Claude Code kürzt eine Hook-Ausgabe über etwa 10.000 Zeichen auf eine Vorschau: Lektionen deshalb höchstens
    # 4.000 Zeichen, der Rest steht in der Datei.
    lektionen="$( { sed -n '/^## Lektionen/,/^## /p' "$gl" 2>/dev/null | grep '^- '
      sed -n '/^## Vorgeschlagen/,/^## /p' "$gl" 2>/dev/null | grep '^- ' | sed 's/^- /- (vorläufig) /'; } )"
    if [ "${#lektionen}" -gt 4000 ]; then
      printf '%s\n' "${lektionen:0:4000}" | sed '$d'
      echo "- … weitere Lektionen in $gl (bei Bedarf lesen)"
    else
      printf '%s\n' "$lektionen"
    fi
  fi
  kp="$gehirn/03 Arbeitsweise/Kurzprofil.md"
  if [ -f "$kp" ]; then
    # Simons Wunsch 10.12.2026: jede Sitzung soll ohne Einrichtung pro Projekt wissen, für wen sie arbeitet.
    # Nur das Kurzprofil (ohne Privates, das steht in brain-privat und kommt nie hierher).
    echo
    echo "### Über Simon (Kurzprofil aus dem Gehirn – nur im Kopf behalten, nie in Projektdateien kopieren)"
    grep '^- ' "$kp" 2>/dev/null | head -n 15
  fi
  if [ -f "$gehirn/01 Projekte/Projektübersicht.md" ]; then
    echo "Projektübersicht im Gehirn: $gehirn/01 Projekte/Projektübersicht.md – bei einem neuen Projekt oder Auftrag zuerst lesen: Ist es eine Erweiterung eines bestehenden Projekts? Dann Simon fragen, ob darauf aufgebaut werden soll."
  fi
  pname="$(basename "$projekt")"
  if [ -f "$gehirn/01 Projekte/$pname.md" ]; then
    echo
    echo "Projektnotiz im Gehirn: $gehirn/01 Projekte/$pname.md (bei Bedarf lesen)"
  fi
elif [ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && { [ -z "$auftraggeber_satz" ] || [ -n "${DEV_TEAM_GEHIRN_QUELLE:-}" ]; }; then
  # Cloud ohne Zugriff aufs Gehirn (Repo nicht an der Sitzung): bis 3.70 stand hier nichts, und das Team hat
  # wochenlang nichts mehr ins Gehirn geschrieben. Jetzt holt sich die Sitzung den Zugriff selbst.
  echo
  echo "## Gehirn noch nicht verbunden (Cloud)"
  echo "Bei der ersten Aufgabe, die mehr ist als eine Kurzfrage: Werkzeug add_repo mit owner „roelzer“, repo „brain“,"
  echo "access „push“ aufrufen (verzögert geladen: erst über die Werkzeugsuche), dann python3 \"$plugin_fwd/scripts/gehirn.py\" holen –"
  echo "das klont das Gehirn, zeigt das Kurzprofil über Simon und die Lektionen. Ohne add_repo: Erkenntnisse in"
  echo "docs/GEHIRN_NACHTRAG.md, der Gehirn-Pfleger trägt sie nach. Nie roelzer/brain-privat anhängen."
elif [ -n "$eingerichtet" ]; then
  echo "Hinweis: Kein Gehirn eingerichtet (Zeile „Gehirn:“ fehlt). Wissen landet dann in docs/GEHIRN_NACHTRAG.md. Einrichten mit /dev-team:einrichten."
fi

# Festes Team immer nennen (Teamzwang).
team=""
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    team="$("$py" -X utf8 -c 'import json,sys; print(" ".join(json.load(open(sys.argv[1], encoding="utf-8"))["agenten"]))' "$plugin/team.json" 2>/dev/null)"
    [ -n "$team" ] && break
  fi
done
if [ -n "$team" ]; then
  echo
  echo "Festes Dev-Team: $team"
  echo "Will Simon Software gebaut oder geändert haben (auch ohne /dev-team:auftrag): Skill dev-team:auftrag laden (Skill-Werkzeug; im Rückfall dev-team-auftrag), Durchlauf-Marke anlegen und bis zum Ende durcharbeiten – nie nach einem Teilstand fragen, womit du weitermachen sollst."
  besetzung="$(sed -n 's/^[[:space:]]*"besetzung":[[:space:]]*"\([a-z]*\)".*/\1/p' "$projekt/.claude/dev-team.json" 2>/dev/null | head -n 1)"
  case "$besetzung" in
    kunde|voll) mindest="$besetzung – alle Rollen aus skills/auftrag/abschnitte/kunde-voll.md sind Untergrenze" ;;
    *) mindest="${besetzung:-bedarf}; nennt der Auftrag das Kurzwort kunde oder voll, gilt das und dessen Rollen sind Untergrenze" ;;
  esac
  echo "Besetzung nach Bedarf (Mindestmaß: $mindest): Du baust selbst (Aufbau mit Schnellprüfung, dann Fertigstellung) und holst je Aufgabe nur die Rollen, die das Risiko spürbar senken – Teamplan Aufgabe → wer → warum in der Startfreigabe, Untergrenzen aus dem Grundgesetz."
fi

# Hinweis, wenn das Projekt noch nicht im Dev-Team aufgenommen ist.
if [ -d "$projekt/.git" ] || [ -n "$(ls -A "$projekt" 2>/dev/null)" ]; then
  if [ ! -f "$projekt/.claude/dev-team.json" ] && [ -f "$projekt/docs/STATUS.md" ]; then
    echo
    echo "Hinweis an den Projektleiter: Projekt aus Dev-Team 2 erkannt (keine .claude/dev-team.json). Teamzwang gilt schon. Biete Simon an, mit /dev-team:projekt-aufnehmen auf Version 3 umzustellen (Profil, Testbefehl, Einstellungen)."
  fi
  if [ ! -f "$projekt/docs/STATUS.md" ] && [ ! -f "$projekt/docs/lastenheft.md" ] && [ ! -f "$projekt/.claude/dev-team.json" ]; then
    echo
    echo "Hinweis an den Projektleiter: Dieses Projekt ist noch nicht im Dev-Team aufgenommen (keine docs/STATUS.md, kein docs/lastenheft.md). Biete Simon bei der ersten größeren Aufgabe an: bestehendes Projekt → /dev-team:projekt-aufnehmen, leerer Ordner → /dev-team:neues-projekt. Kleine Fragen ohne Nachfrage beantworten."
  fi
  if [ ! -f "$projekt/.claude/settings.json" ] || ! grep -q 'roelz-plugins' "$projekt/.claude/settings.json" 2>/dev/null; then
    echo
    echo "Hinweis an den Projektleiter: Im Projekt fehlt .claude/settings.json mit dem Dev-Team. Ohne sie gilt das Dev-Team in Cloud-Sitzungen dieses Projekts nicht. Wird bei /dev-team:projekt-aufnehmen bzw. /dev-team:neues-projekt angelegt."
  elif [ -f "$projekt/.claude/dev-team.json" ]; then
    # Plugin-Update in jedes Projekt (Simon, 02.12.2026): Dev-Team-Dateien im Projekt automatisch auf den Stand bringen.
    for py in python3 python py; do
      if command -v "$py" >/dev/null 2>&1; then
        if command -v timeout >/dev/null 2>&1; then
          aktual="$(timeout 20 "$py" -X utf8 "$plugin/scripts/projekt_aktualisieren.py" "$projekt" --still 2>/dev/null)"
        else
          aktual="$("$py" -X utf8 "$plugin/scripts/projekt_aktualisieren.py" "$projekt" --still 2>/dev/null)"
        fi
        [ -n "$aktual" ] && { echo; echo "Hinweis an den Projektleiter: Dev-Team-Dateien dieses Projekts sind älter als das Plugin. Nichts von Hand ändern oder zurücksetzen – die tägliche Aktualisierung bringt sie per Pull Request auf main (oder jetzt: /dev-team:projekte-aktualisieren für dieses Repo)."; }
        break
      fi
    done
  fi
fi

# Cloud-Sitzung: Container ist flüchtig, .dev-team/ (verdeckte Tests) liegt nicht im Repo.
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && [ -f "$projekt/docs/ABNAHME_PRUEFSUMMEN.txt" ] && [ ! -d "$projekt/.dev-team/verdeckt" ]; then
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
      echo
      echo "Verdeckte Abnahmetests: $(cd "$projekt" && timeout 10 "$py" "$plugin/scripts/verdeckt_sichern.py" --holen 2>&1 | tail -n 1)"
      break
    fi
  done
fi

# Neue Sitzung = neuer Container: Die Durchlauf-Marke (.dev-team/, nicht im Repo) fehlt. Sagt die Übergabe, dass der
# Durchlauf läuft, schaltet der Sitzungsstart ihn selbst wieder ein – sonst fiel der Projektleiter in den
# Gesprächsmodus und schrieb wieder viel in den Chat (ichkannalles, 04.11.).
# Eine Marke, deren Besitzer seit 30 Minuten nicht mehr angehalten hat, gilt als verwaist (abgestürzte Sitzung):
# Eine neue Sitzung mit „Durchlauf: an“ in der Übergabe übernimmt sie. Ein paralleles Fenster neben einem aktiven
# Projektleiter übernimmt sie nicht.
if [ -f "$projekt/.dev-team/durchlauf" ] && [ "$quelle" != "compact" ] && grep -q '^sitzung: ' "$projekt/.dev-team/durchlauf" 2>/dev/null \
   && [ -n "$(find "$projekt/.dev-team/durchlauf" -mmin +30 2>/dev/null)" ]; then
  rm -f "$projekt/.dev-team/durchlauf" 2>/dev/null
fi
if [ -f "$projekt/docs/SITZUNGSUEBERGABE.md" ] && [ ! -f "$projekt/.dev-team/durchlauf" ] \
   && grep -iE 'Durchlauf[^|]{0,40}(\*\*)?[[:space:]]*:?[[:space:]]*(\*\*)?[[:space:]]*an\b|Durchlauf (neu|wieder) (starten|einschalten)' "$projekt/docs/SITZUNGSUEBERGABE.md" 2>/dev/null | grep -viq 'an / aus'; then
  mkdir -p "$projekt/.dev-team" 2>/dev/null && date > "$projekt/.dev-team/durchlauf" 2>/dev/null \
    && { echo; echo "Durchlauf wieder eingeschaltet (laut docs/SITZUNGSUEBERGABE.md). Stiller Durchlauf gilt: im Chat nur spätestens alle 30 Minuten ein Satz mit Link zu etwas Neuem, dazu feste Stopps, Antworten auf Simon und was nur Simon kann."; }
fi

# Zeilen aus alten Vorlagen in der Projekt-CLAUDE.md, die neueren Dev-Team-Regeln widersprechen (Projektregeln gehen
# sonst vor): der Projektleiter ersetzt sie selbst.
if [ -f "$projekt/CLAUDE.md" ] && grep -qE 'Freigaben, nur von Simon von Hand|nach Kritiker-Prüfung ein' "$projekt/CLAUDE.md" 2>/dev/null; then
  echo
  echo "Hinweis an den Projektleiter: In CLAUDE.md steht noch eine Freigabe-Zeile aus einer alten Vorlage. Seit 3.31 gilt (Simon, 02.12.2026): technische Freigaben trägt der Projektleiter mit Grund ein, der Reviewer prüft sie im nächsten Review mit; fachliche nach Simons Ja im Chat. Ersetze die Zeile durch „- \`.claude/freigaben.md\` – Freigaben: technische trägt der Projektleiter mit Grund ein (der Reviewer prüft sie mit), fachliche nach Simons Ja im Chat (Simon tippt keine Zeilen)“, committe mit ausdrücklichem Pfad, ohne Simon zu fragen."
fi

# Fortsetzung nach dem automatischen Zusammenfassen oder in einer neuen Sitzung (Kontext-Wächter).
if [ -f "$projekt/docs/SITZUNGSUEBERGABE.md" ]; then
  echo
  echo "## Sitzungsübergabe"
  if [ "$quelle" = "compact" ]; then
    echo "Das Gespräch wurde eben automatisch zusammengefasst. Projektleiter: Lies docs/STATUS.md und die Übergabe unten, prüf den Stand kurz mit git (Branch, letzter Commit, Worktrees) und arbeite am nächsten Schritt weiter – ohne Simon zu fragen. Ein laufender Durchlauf (.dev-team/durchlauf) bleibt an. Wichtig: Nach dem Zusammenfassen fehlen Einzelheiten des Skills auftrag. Lies vor dem nächsten Agenten die Abschnitts-Datei deiner aktuellen Phase aus ${plugin}/skills/auftrag/abschnitte/ mit Read neu (Landkarte am Ende von ${plugin}/skills/auftrag/SKILL.md), vor jeder Fix-Runde bauen.md („Fix-Schleife“)."
  else
    echo "Projektleiter: Lies die Übergabe unten und docs/STATUS.md, prüf den Stand mit git (Branch, letzter Commit, Worktrees). Läuft ein Auftrag und steht dort „Durchlauf: an“, gilt Simons Freigabe weiter: Durchlauf wieder einschalten (mkdir -p .dev-team && date > .dev-team/durchlauf) und am nächsten Schritt weiterarbeiten. Ist der Auftrag abgeschlossen, die Datei löschen."
  fi
  # Seit 3.48 steht der Ablauf in Abschnitts-Dateien; ohne diesen Hinweis wurde vor Phase B nicht immer nachgelesen
  # (Messfall abschnitt-fertigstellung 2/3, 04.12.2026).
  echo "Vor dem nächsten Schritt mit Read die passende Abschnitts-Datei aus $plugin_fwd/skills/auftrag/abschnitte/ lesen: Weg Standard oder Risiko (Beginn, Teamplan, Phase A) → standard.md, Fix-Runde oder Entwickler-Paket → bauen.md, Phase B (Fertigstellung) → fertigstellung.md, Prüfen je Meilenstein oder Abschlussbericht → pruefen-bericht.md, Planung → planung.md, Freigabe → freigabe.md."
  echo
  head -n 80 "$projekt/docs/SITZUNGSUEBERGABE.md" 2>/dev/null
fi

# Versionswechsel mitten im Auftrag (Plugin aktualisiert sich automatisch von GitHub)
version="$(sed -n 's/^[[:space:]]*"version":[[:space:]]*"\([^"]*\)".*/\1/p' "$plugin/team.json" 2>/dev/null | head -n 1)"
if [ -n "$version" ] && [ -f "$projekt/.dev-team/plugin-version" ]; then
  auftrag_version="$(head -n 1 "$projekt/.dev-team/plugin-version" 2>/dev/null)"
  if [ -n "$auftrag_version" ] && [ "$auftrag_version" != "$version" ]; then
    echo
    echo "⚠ Versionswechsel: Der laufende Auftrag begann mit Dev-Team $auftrag_version, jetzt ist $version installiert (automatisches Update). Projektleiter: Sag Simon das zu Beginn in einem Satz mit dem wichtigsten Unterschied aus $plugin_fwd/CHANGELOG.md, arbeite dann am dokumentierten Schritt weiter und trage die neue Version in .dev-team/plugin-version ein."
  fi
fi
# Offenes Ziel (docs/ZIEL.md, im Repo – übersteht Neustarts): sofort weiterarbeiten, ohne auf Simon zu warten.
if grep -qiE '^Status:[[:space:]]*offen' "$projekt/docs/ZIEL.md" 2>/dev/null; then
  echo
  echo "## ⚠ Offenes Ziel – sofort weiterarbeiten"
  echo "In docs/ZIEL.md steht ein Auftrag von Simon, der noch nicht erfüllt ist. Lies die Datei, prüf den Stand mit git und arbeite die offenen Haken der Reihe nach ab – ohne Simon zu fragen, womit du weitermachen sollst. Der Stop-Hook lässt dich erst aufhören, wenn alles erfüllt ist. Ist kein Weck-Termin eingetragen und hast du das Werkzeug dafür (Cloud), lege einen stündlichen an (Skill auftrag, „Weiterlaufen über Nacht“)."
  grep -E '^\s*-\s*\[\s\]' "$projekt/docs/ZIEL.md" 2>/dev/null | grep -v '<' | head -n 15
fi
# Weitermachen nach Nutzungslimit oder Sitzungsende (3.67): ein Kasten mit nächstem Schritt, offenen Paketen,
# abgebrochenen Agenten; stellt das Budget eines langen Auftrags aus docs/ZIEL.md wieder her. Kein Netz, keine Kosten.
if [ "$quelle" != "compact" ] && { [ -f "$projekt/docs/SITZUNGSUEBERGABE.md" ] || grep -qiE '^Status:[[:space:]]*offen' "$projekt/docs/ZIEL.md" 2>/dev/null; }; then
  for py in python3 python py; do
    if command -v "$py" >/dev/null 2>&1; then
      echo
      if command -v timeout >/dev/null 2>&1; then
        timeout 10 "$py" -X utf8 "$plugin/scripts/weitermachen.py" "$projekt" 2>/dev/null
      else
        "$py" -X utf8 "$plugin/scripts/weitermachen.py" "$projekt" 2>/dev/null
      fi
      break
    fi
  done
fi
# Zweig-Alarm: Arbeit, die nie auf main angekommen ist (02.12.2026, verlorene Oberfläche)
if [ -d "$projekt/.git" ] || git -C "$projekt" rev-parse --git-dir >/dev/null 2>&1; then
  for py in python3 python py; do
    if command -v "$py" >/dev/null 2>&1; then
      if command -v timeout >/dev/null 2>&1; then
        timeout 20 "$py" -X utf8 "$plugin/scripts/zweige_pruefen.py" "$projekt" 2>/dev/null
      else
        "$py" -X utf8 "$plugin/scripts/zweige_pruefen.py" "$projekt" 2>/dev/null
      fi
      break
    fi
  done
fi
# Versionsprüfung (Claude Code und Dev-Team; höchstens einmal am Tag online, sonst aus dem Zwischenspeicher)
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1; then
    if command -v timeout >/dev/null 2>&1; then
      timeout 9 "$py" -X utf8 "$plugin/scripts/versionspruefung.py" "$plugin" 2>/dev/null
    else
      "$py" -X utf8 "$plugin/scripts/versionspruefung.py" "$plugin" 2>/dev/null
    fi
    # Autonom-Einstellungen auf diesem Rechner (Simon, 02.12.2026: keine Freigabe-Zeilen mehr im Terminal)
    "$py" -X utf8 "$plugin/scripts/autonom_pruefen.py" 2>/dev/null
    break
  fi
done
exit 0
