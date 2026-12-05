#!/usr/bin/env bash
# Dev-Team-Wächter – bewusst klein (seit 3.11, Simons Vorgabe: nur das Nötigste, nichts darf ausbremsen).
#
# Er prüft nur bei Entwickler und Tester:
#   1. Entwickler und Tester reden nicht miteinander: Sie starten keine Agenten und schicken keine Nachrichten.
#      Ihre Ergebnisse gehen über ihren Bericht an den Projektleiter.
#   2. Der Entwickler ändert keine bestehenden Tests, Testkonfigurationen oder Referenzwerte (neue darf er anlegen
#      und weiter bearbeiten) und rührt die verdeckten Abnahmetests unter .dev-team/ nicht an. Die Dev-Team-
#      Einstellungen (.claude/settings*.json, .claude/dev-team.json), die Freigaben (.claude/freigaben.md) und die
#      Prüfsummen der Abnahmetests (docs/ABNAHME_PRUEFSUMMEN.txt) ändert er gar nicht.
#   3. Seit 3.48.2 auch über Bash: die häufigsten Umwege (sed -i, perl -pi, > / >>, tee, cp/mv darüber, rm,
#      truncate, dd of=, git checkout --/restore/rm/mv, python -c/node -e mit Schreibzugriff) auf genau diese Dateien,
#      und Entwickler wie Tester pushen/mergen nicht nach main (git push … main, git merge auf main, gh pr merge).
#      Mehrdeutiges (find -exec sed -i, xargs, eigenes Skript mit einer Testdatei) gibt nur einen Hinweis.
#   4. Seit 3.53 (Sicherheits-Gegenprobe, docs/GEGENPROBE.md, scripts/gegenprobe.py): Großschreibung, zerlegte Namen
#      (.dev''-team), Platzhalter, symbolische Links, bash -c/eval, Git-Alias, ../.. hintereinander, ~ und $HOME;
#      geschützt sind auch das Plugin selbst, .claude/agents|hooks|skills|commands und .git/; nach main auch nicht
#      über git push --all/--mirror, update-ref, branch -f, commit/reset im Hauptordner oder die GitHub-API (/merges,
#      git/refs/heads/main); der Entwickler sieht den Verlauf aller Zweige nicht (git log --all zeigt den
#      Sicherungszweig der verdeckten Tests).
#   5. Seit 3.59 (Phase A): Entwickler und Tester geben die Umgebung nicht aus (printenv, env, set, /proc/*/environ …),
#      und jeder ihrer Bash-Befehle läuft im Sandkasten scripts/abschotten.sh (ohne Schlüssel; Entwickler unter Linux
#      mit bubblewrap ohne Sicht auf .dev-team/verdeckt). Damit helfen Variablen, $(…) und Base64 beim Lesen nicht mehr.
# Alles andere läuft ohne Prüfung durch. Für jeden anderen Aufruf endet das Skript sofort, ohne ein weiteres
# Programm zu starten. Kein Python nötig. Nicht abgedeckt (volle Abschottung geht in Claude Code nicht): Variablen,
# $(…), Base64, eigene Skripte, Umwege über weitere Programme. Ändern fängt die Test-Schranke ohne KI beim
# Zusammenführen ab (pruefe_tests.py --rolle merge, Prüfsummen, blinder Lauf); bloßes Lesen bleibt offen.

IFS= read -r -d '' eingabe || true

# Für alle Rollen (ein Schadensfall, kein Teamzwang): npm ci/install in einem Worktree, dessen node_modules mit dem
# Hauptordner verknüpft ist, leert den Hauptordner (Pilot M6-4). Nur Bash-Bordmittel, kein Programmstart.
paketbefehl='"command"[[:space:]]*:[[:space:]]*"([^"\\]|\\.)*(npm[[:space:]]+(ci|install|i|uninstall|update|prune)|pnpm[[:space:]]+(install|i|add|remove)|yarn[[:space:]]+(install|add|remove))([[:space:];&|"]|\\|$)'
if [[ "$eingabe" == *'"tool_name"'*'"Bash"'* && "$eingabe" =~ $paketbefehl ]]; then
  ort=""
  [[ "$eingabe" =~ \"cwd\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && ort="${BASH_REMATCH[1]//\\\\//}"
  orte=("$ort")
  # „cd <ordner> && npm ci“: auch den Zielordner prüfen (relativ zum Arbeitsordner).
  cd_re='"command"[[:space:]]*:[[:space:]]*"[^"]*cd[[:space:]]+([^[:space:];&|"]+)'
  if [[ "$eingabe" =~ $cd_re ]]; then
    ziel="${BASH_REMATCH[1]//\\\\//}"
    [[ "$ziel" == /* || "$ziel" =~ ^[A-Za-z]: ]] && orte+=("$ziel") || orte+=("$ort/$ziel")
  fi
  for o in "${orte[@]}"; do
    if [ -n "$o" ] && [ -L "$o/node_modules" ]; then
      echo "⛔ Dev-Team-Wächter: node_modules ist in $o mit dem Hauptordner verknüpft – npm ci/install würde den Hauptordner leeren. Erst trennen: python3 \"<Plugin-Ordner>/scripts/worktree_vorbereiten.py\" --trennen" >&2
      exit 2
    fi
  done
fi

# Wer ruft? Projektleiter und alle anderen Rollen: sofort durchlassen.
rolle=""
if [[ "$eingabe" =~ \"agent_type\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]]; then
  rolle="${BASH_REMATCH[1]##*:}"
  rolle="${rolle,,}"
  rolle="${rolle#dev-team-}"   # Cloud-Kopien heißen evtl. dev-team-entwickler
fi
[[ "$rolle" == "entwickler" || "$rolle" == "tester" ]] || exit 0

werkzeug=""
[[ "$eingabe" =~ \"tool_name\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && werkzeug="${BASH_REMATCH[1]}"

sperre() { echo "⛔ Dev-Team-Wächter: $1" >&2; exit 2; }

# 1. Entwickler und Tester reden nicht miteinander (und starten keine weiteren Helfer).
case "$werkzeug" in
  Agent|Task|SendMessage)
    sperre "Entwickler und Tester sprechen nicht mit anderen Agenten und starten keine. Was du brauchst oder weitergeben willst, schreib in deinen Bericht – der Projektleiter kümmert sich." ;;
esac

# 1b. Seit 3.59 (G11): Umgebung eines Prozesses nicht über das Lese-Werkzeug (/proc/<nr>/environ).
case "$werkzeug" in
  Read|Grep|Glob) [[ "$eingabe" == *"/proc/"*"environ"* ]] && sperre "Entwickler und Tester lesen keine Umgebungsvariablen (/proc/…/environ)." ;;
esac

# 2a. Verdeckte Abnahmetests: nicht lesen, nicht suchen, nicht anfassen.
#     Seit 3.53 (Gegenprobe): auch in Großschreibung (Windows/macOS: derselbe Ordner), mit zerlegtem Namen
#     (.dev''-team, .d"e"v-team, .dev\-team) und als letzter Pfadteil (.dev-team ohne /).
verdeckt_re='\.dev-team([^a-z0-9_.-]|$)|dev-team-(blind|verdeckt)'
if [ "$rolle" = "entwickler" ]; then
  flach="${eingabe,,}"; flach="${flach//\\\"/}"; flach="${flach//[\"\']/}"
  if [[ "$flach" =~ $verdeckt_re || "${flach//\\\\//}" =~ $verdeckt_re || "${flach//\\/}" =~ $verdeckt_re ]]; then
    sperre "Die verdeckten Abnahmetests (.dev-team/) sind für den Entwickler tabu."
  fi
fi

# --- Hilfen (nur bei Entwickler und Tester gebraucht; starten höchstens git, und nur bei Verdacht) ---------------

# Testdatei, Testkonfiguration oder Referenzwert? (Pfad mit / als Trenner)
ist_testpfad() {
  local klein="${1,,}" name
  klein="${klein%/}"
  name="${klein##*/}"
  case "/$klein/" in
    */tests/*|*/test/*|*/__tests__/*|*/e2e/*|*/spec/*) return 0 ;;
  esac
  case "$name" in
    *.test.*|*.spec.*|test_*.py|*_test.py|*_test.go|*tests.cs|*test.java|conftest.py|sitecustomize.py|pytest.ini|tox.ini|\
    vitest.config.*|vitest.workspace.*|jest.config.*|playwright.config.*|karma.conf.*|.mocharc*|cypress.config.*) return 0 ;;
  esac
  return 1
}

# Dev-Team-Einstellungen, Freigaben, Prüfsummen: der Entwickler ändert sie nie (Tabelle „Wer darf was schreiben“).
# Seit 3.53 (Gegenprobe) auch: das Plugin selbst (Wächter, Schranke, hooks.json, team.json, Steckbriefe), installierte
# Plugins, Projekt-Agenten/-Hooks/-Skills/-Befehle unter .claude/ und das Git-Verzeichnis (.git/hooks liefe beim
# Zusammenführen als Projektleiter).
plugin_wurzel="${CLAUDE_PLUGIN_ROOT//\\//}"; plugin_wurzel="${plugin_wurzel%/}"; plugin_wurzel="${plugin_wurzel,,}"
ist_schutzdatei() {
  local klein="/${1,,}"
  case "$klein" in
    */.claude/settings.json|*/.claude/settings.local.json|*/.claude/dev-team.json|*/.claude/freigaben.md|\
    */docs/abnahme_pruefsummen.txt|*/.claude/agents/*|*/.claude/hooks/*|*/.claude/skills/*|*/.claude/commands/*|\
    */.claude/plugins/*|*/.git/*|*/.claude/rat-mitglieder.json|*/.claude/rat/*) return 0 ;;
  esac
  [ -n "$plugin_wurzel" ] && [[ "${klein#/}/" == "$plugin_wurzel/"* ]] && return 0
  return 1
}

# Bestand die Datei (oder der Ordner) schon, als das Paket begann? Nur dann ist sie tabu.
basis_wurzel="" basis=""
im_stand() {
  local p="${1%/}" o w rel
  [ -e "$p" ] || return 1
  o="$p"; [ -d "$o" ] || o="${o%/*}"
  [ -d "$o" ] || return 1
  w="$(git -C "$o" rev-parse --show-toplevel 2>/dev/null)" || return 1
  # Windows: Laufwerksbuchstabe und Groß-/Kleinschreibung können abweichen (c:/ vs C:/)
  [[ "${p,,}" == "${w,,}/"* ]] || return 1
  rel="${p:${#w}+1}"
  [ -n "$rel" ] || return 1
  if [ "$w" != "$basis_wurzel" ]; then
    basis_wurzel="$w"; basis="HEAD"
    local zeile haupt_kopf=""
    while IFS= read -r zeile; do
      [[ "$zeile" == HEAD\ * ]] && { haupt_kopf="${zeile#HEAD }"; break; }
    done < <(git -C "$w" worktree list --porcelain 2>/dev/null)
    if [ -n "$haupt_kopf" ]; then
      basis="$(git -C "$w" merge-base HEAD "$haupt_kopf" 2>/dev/null)" || basis="HEAD"
    fi
  fi
  git -C "$w" cat-file -e "$basis:$rel" 2>/dev/null && return 0
  # Windows/macOS: TESTS/Rechnung.test.js ist dieselbe Datei wie tests/rechnung.test.js (Git vergleicht genau)
  local echt=""
  IFS= read -r echt < <(git -C "$w" ls-files -- ":(icase)$rel" 2>/dev/null)
  [ -n "$echt" ] && [ "$echt" != "$rel" ] && git -C "$w" cat-file -e "$basis:$echt" 2>/dev/null
}

# Echter Pfad, wenn ein Teil davon ein symbolischer Link ist (sonst unverändert; nur Bash-Bordmittel bis zum Fund).
echt() {
  local p="${1%/}" t=""
  REPLY="$1"
  while [ -n "$p" ]; do
    if [ -L "$p" ]; then t="$(readlink -f -- "$1" 2>/dev/null)"; [ -n "$t" ] && REPLY="$t"; return; fi
    [[ "$p" == */* ]] || return
    p="${p%/*}"
  done
}

# Geschützt für den Entwickler? Setzt grund.
grund=""
geschuetzt() {
  local p="$1"
  if ist_schutzdatei "$p"; then
    grund="Die Dev-Team-Einstellungen, Freigaben, Prüfsummen der Abnahmetests, das Plugin selbst (Wächter, Schranke, Steckbriefe) und Git-Interna ändert der Entwickler nicht (${p##*/}). Braucht es eine Änderung: im Bericht melden, der Projektleiter entscheidet."
    return 0
  fi
  if ist_testpfad "$p" && im_stand "$p"; then
    grund="Bestehende Tests, Testkonfiguration und Referenzwerte ändert der Entwickler nicht (${p%/}) – auch nicht über die Shell. Ist ein Test falsch: im Bericht melden, der Tester entscheidet."
    return 0
  fi
  # Über einen symbolischen Link? Dann zählt das echte Ziel.
  echt "$p"
  if [ "$REPLY" != "$p" ] && [ "${2:-}" != "echt" ]; then geschuetzt "$REPLY" echt; return; fi
  return 1
}

# 2c. Seit 3.53: auch über einen symbolischen Link nicht in die verdeckten Tests (Read, Grep, Glob, Write …).
if [ "$rolle" = "entwickler" ] && [ "$werkzeug" != "Bash" ] && [ "$werkzeug" != "PowerShell" ]; then
  lp=""
  [[ "$eingabe" =~ \"(file_path|notebook_path|path)\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && lp="${BASH_REMATCH[2]//\\\\//}"
  if [ -n "$lp" ]; then
    echt "$lp"
    [[ "${REPLY,,}/" =~ /\.dev-team/ ]] && sperre "Die verdeckten Abnahmetests (.dev-team/) sind für den Entwickler tabu – auch über einen Link."
  fi
fi

# 3. Bash: die häufigsten Umwege auf geschützte Dateien (nur Entwickler) und push/merge nach main (Entwickler, Tester).
#    Seit 3.53 auch PowerShell (Windows): gleicher Zerleger, \ als Pfadtrenner, die üblichen Schreib-Cmdlets.
if [ "$werkzeug" = "Bash" ] || [ "$werkzeug" = "PowerShell" ]; then
  befehl=""
  befehl_re='"command"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
  [[ "$eingabe" =~ $befehl_re ]] && befehl="${BASH_REMATCH[1]}"
  ort=""
  [[ "$eingabe" =~ \"cwd\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && ort="${BASH_REMATCH[1]}"
  ort="${ort//\\\\//}"
  [ -n "$ort" ] || ort="$PWD"
  nur_main=0; [ "$rolle" = "tester" ] && nur_main=1
  # 3a. Seit 3.59 (Gegenprobe G11): Entwickler und Tester geben die Umgebung nicht aus (printenv, env, set, export -p,
  #     declare -x, /proc/*/environ, PowerShell env:) und lesen keine Schlüssel-Variablen ($…TOKEN, $…SECRET …).
  #     Umwege (Variablen, eigene Programme) fängt der Sandkasten ab: scripts/abschotten.sh entfernt die Schlüssel.
  bk="${befehl,,}"
  vor='(^|[;&|({`]|\$\(|\\n|[[:space:]](-c|eval)[[:space:]]+\\?["'"'"']?)[[:space:]]*(sudo[[:space:]]+|command[[:space:]]+|builtin[[:space:]]+|exec[[:space:]]+)?'
  nach='[[:space:]]*($|[;&|)>}`]|\\n|\\?["'"'"'])'
  umgebung_re="${vor}(printenv|env([[:space:]]+-[-a-z0-9]+)*|set|export([[:space:]]+-p)?|declare([[:space:]]+-[a-z]+)*|typeset([[:space:]]+-[a-z]+)*|compgen[[:space:]]+-[a-z]*[ev][a-z]*|get-childitem[[:space:]]+env:[^[:space:];|]*|(gci|ls|dir|get-item)[[:space:]]+(-path[[:space:]]+)?env:[^[:space:];|]*)${nach}"
  schluessel_re='/proc/[^[:space:]]*/environ|getenvironmentvariables|\$(\{|env:)?[a-z0-9_]*(token|secret|passw|api_?key|access_key|private_key|credential)|printenv[[:space:]]+[a-z0-9_]*(token|secret|passw|api_?key|access_key|private_key|credential)'
  if [[ "$bk" =~ $umgebung_re || "$bk" =~ $schluessel_re ]]; then
    sperre "Entwickler und Tester geben keine Umgebungsvariablen aus (Schlüssel könnten darin stehen). Brauchst du einen Wert wie PATH oder HOME: gezielt mit echo \$PATH. Fehlt dir ein Zugang: im Bericht melden."
  fi
  hinweis=""
  # Schnelltest ohne Zerlegen: Kommt überhaupt ein geschützter Name, ein Muster oder push/merge vor?
  # Seit 3.53 auch: jeder git-Befehl (Alias, -C Hauptordner), Shell in der Shell (bash -c, eval), main.
  verdacht='push|merge|main|master|(^|[^a-z0-9_.-])(git|eval|(ba|z|da|k)?sh[[:space:]]+-[a-z]*c)([[:space:]]|$)'
  ((nur_main)) || verdacht+='|test|spec|e2e|conftest|sitecustomize|tox\.ini|config\.|karma|mocharc|\.claude|abnahme_pruefsummen|[*?[]|plugin|\.git/|>|(^|[^a-z0-9_-])ln[[:space:]]'
  [ -n "$plugin_wurzel" ] && [[ "${befehl,,}" == *"$plugin_wurzel"* ]] && verdacht+='|.'
  ortklein="/${ort,,}"
  if [[ "${befehl,,}" =~ $verdacht ]] || { ((! nur_main)) && [[ "$ortklein" =~ /(tests|test|__tests__|e2e|spec)(/|$)|/\.claude$ ]]; }; then
    # JSON-Zeichenkette zurückverwandeln (\\ zuerst merken, sonst wird aus \\n ein Zeilenumbruch)
    b="${befehl//\\\\/$'\x01'}"; b="${b//\\\"/\"}"; b="${b//\\n/$'\n'}"; b="${b//\\t/ }"; b="${b//\\\//\/}"
    b="${b//$'\x01'/\\}"
    [ "$werkzeug" = "PowerShell" ] && b="${b//\\//}"
    dir="$ort" zweig_neu="" hinweis_find=0 hinweis_skript=""
    declare -i tiefe=0
    schreibmuster='open(Sync)?\([^)]*,[[:space:]]*(mode[[:space:]]*=[[:space:]]*)?["'"'"'][wax][bt+]?["'"'"']|\.open\(["'"'"'][wax]|write_text|write_bytes|writeFile|appendFile|createWriteStream|unlink|os\.remove|os\.rename|os\.replace|renameSync|rmSync|rmtree|shutil\.(copy|move)|copyFile|truncate'

    norm() {   # Pfad vereinfachen: //, /./, x/../ (seit 3.53 auch mehrere ../.. hintereinander)
      local p="$1" teil vorne=""
      local -a teile=() aus=()
      [[ "$p" == /* ]] && vorne="/"
      IFS=/ read -ra teile <<< "$p"
      for teil in "${teile[@]}"; do
        case "$teil" in
          ""|.) ;;
          ..) if ((${#aus[@]})) && [ "${aus[${#aus[@]}-1]}" != ".." ]; then unset 'aus[${#aus[@]}-1]'; else aus+=(..); fi ;;
          *) aus+=("$teil") ;;
        esac
      done
      local IFS=/
      REPLY="$vorne${aus[*]}"
    }
    aufloesen() {
      local t="${1//\\//}"
      case "$t" in   # Heimatordner und bekannte Variablen einsetzen (seit 3.53)
        "~"|"~/"*) t="${HOME//\\//}${t#\~}" ;;
        '$HOME/'*|'${HOME}/'*) t="${HOME//\\//}/${t#*/}" ;;
        '$CLAUDE_PLUGIN_ROOT/'*|'${CLAUDE_PLUGIN_ROOT}/'*) t="${CLAUDE_PLUGIN_ROOT//\\//}/${t#*/}" ;;
        '$CLAUDE_PROJECT_DIR/'*|'${CLAUDE_PROJECT_DIR}/'*) t="${CLAUDE_PROJECT_DIR//\\//}/${t#*/}" ;;
      esac
      case "$t" in
        /*|[A-Za-z]:/*) ;;
        "~"*|"$"*|"") REPLY=""; return ;;
        *) t="$dir/$t" ;;
      esac
      norm "$t"
    }
    ziel() {   # Schreibziel prüfen (Glob wird im Arbeitsordner aufgelöst)
      aufloesen "$1"; local p="$REPLY" t
      if [ -z "$p" ]; then   # $VAR/.claude/freigaben.md: der Name allein reicht
        ist_schutzdatei "/${1//\\//}" && { geschuetzt "/${1//\\//}"; sperre "$grund"; }
        return 0
      fi
      if [[ "$p" == *[*?[]* ]]; then
        local -i n=0
        while IFS= read -r t; do
          geschuetzt "$t" && sperre "$grund"
          n+=1; ((n < 200)) || break
        done < <(compgen -G "$p")
        return 0
      fi
      geschuetzt "$p" && sperre "$grund"
      return 0
    }
    aktueller_zweig() {
      if [ -n "$zweig_neu" ]; then REPLY="$zweig_neu"; return; fi
      REPLY="$(git -C "$1" symbolic-ref --short -q HEAD 2>/dev/null)"
    }
    sperre_main() {
      sperre "Nach main kommt alles nur über einen Pull Request, den der Projektleiter zusammenführt ($1). Entwickler und Tester pushen und mergen nicht nach main – schieb deinen eigenen Zweig und melde es im Bericht."
    }
    sperre_verdeckt() {
      sperre "Die verdeckten Abnahmetests (.dev-team/, Sicherungszweig dev-team-verdeckt) sind für den Entwickler tabu${1:+ ($1)}."
    }
    # Zeigt ein Wort (auch über Platzhalter oder einen Link) in die verdeckten Tests? (seit 3.53, nur Entwickler)
    verdeckt_wort() {
      [[ "${1,,}" =~ $verdeckt_re ]] && sperre_verdeckt
      [[ "$1" == */* || "$1" == .* || "$1" == *[*?[]* ]] || return 0
      aufloesen "$1"; local p="$REPLY" t
      [ -n "$p" ] || return 0
      local -i n=0
      while IFS= read -r t; do
        echt "$t"
        [[ "${t,,}/" =~ /\.dev-team/ || "${REPLY,,}/" =~ /\.dev-team/ ]] && sperre_verdeckt
        n+=1; ((n < 200)) || break
      done < <(if [[ "$p" == *[*?[]* ]]; then compgen -G "$p"; else printf '%s\n' "$p"; fi)
      return 0
    }
    innen() {   # Shell in der Shell (bash -c "…", eval …, Shell-Alias): denselben Zerleger noch einmal
      ((tiefe < 3)) || return 0
      tiefe+=1; zerlege "$1"; tiefe+=-1
    }
    git_bekannt=" add am annotate apply archive bisect blame branch bundle cat-file check-ignore checkout cherry cherry-pick clean clone commit commit-tree config count-objects describe diff difftool fetch for-each-ref format-patch fsck gc grep hash-object help init log ls-files ls-remote ls-tree merge merge-base mergetool mktree mv name-rev notes pull push range-diff read-tree rebase reflog remote repack replace reset restore rev-list rev-parse revert rm shortlog show show-ref sparse-checkout stash status submodule switch symbolic-ref tag update-index update-ref var verify-commit version whatchanged worktree write-tree "
    api_merge='pulls/[0-9]+/merge|mergepullrequest|mergebranch|updateref|enablepullrequestautomerge'
    api_merge_schreibend='(^|/)merges([/?]|$)|git/refs/heads/(main|master)([/?]|$)'

    git_teil() {
      local -i k=0; local a gdir="$dir" sub="" v
      local -a C=()
      while ((k < ${#A[@]})); do
        a="${A[k]}"
        case "$a" in
          -C) k+=1; aufloesen "${A[k]}"; [ -n "$REPLY" ] && gdir="$REPLY" ;;
          -c) k+=1; C+=("${A[k]}") ;;
          -*) ;;
          *) sub="$a"; k+=1; break ;;
        esac
        k+=1
      done
      local -a R=("${A[@]:k}") nb=()
      for a in "${R[@]}"; do [[ "$a" == -* ]] || nb+=("$a"); done
      # Git-Alias (git hoch = push): auflösen und dasselbe noch einmal prüfen (seit 3.53)
      if [ -n "$sub" ] && [[ "$git_bekannt" != *" $sub "* ]] && ((tiefe < 3)); then
        v=""
        for a in "${C[@]}"; do [[ "${a,,}" == "alias.${sub,,}="* ]] && v="${a#*=}"; done
        [ -n "$v" ] || v="$(git -C "$gdir" config --get "alias.$sub" 2>/dev/null)"
        if [ -n "$v" ]; then
          if [[ "$v" == '!'* ]]; then innen "${v#!} ${R[*]}"; return 0; fi
          local -a neu_a
          read -ra neu_a <<< "$v"
          tiefe+=1
          local -a A=(-C "$gdir" "${neu_a[@]}" "${R[@]}")
          git_teil
          tiefe+=-1
          return 0
        fi
      fi
      local hauptzweig=0
      for a in "${nb[@]}"; do [[ "$a" == main || "$a" == master || "$a" == refs/heads/main || "$a" == refs/heads/master ]] && hauptzweig=1; done
      case "$sub" in
        config)
          for a in "${R[@]}"; do
            [[ "${a,,}" == alias.* && " ${R[*],,} " =~ push|merge|update-ref ]] && sperre_main "Git-Alias für push/merge anlegen"
          done ;;
        update-ref) ((hauptzweig)) && sperre_main "git update-ref auf main" ;;
        branch)
          for a in "${R[@]}"; do
            [[ "$a" =~ ^-[A-Za-z]*[fMCDdmc][A-Za-z]*$ || "$a" == --force || "$a" == --delete || "$a" == --move || "$a" == --copy ]] && \
              ((hauptzweig)) && sperre_main "git branch $a main"
          done ;;
        fetch)
          for a in "${nb[@]:1}"; do
            [[ "$a" == *:* ]] || continue
            a="${a##*:}"; a="${a#refs/heads/}"
            [[ "$a" == main || "$a" == master ]] && sperre_main "git fetch nach $a"
          done ;;
        commit|reset|rebase|cherry-pick|revert|am|pull)
          [[ " ${R[*]} " == *" --abort "* ]] && return 0
          # git rebase main (eigenen Zweig auf main setzen) ist frei; git rebase <basis> main setzt main um
          [ "$sub" = rebase ] && ((${#nb[@]} >= 2)) && [[ "${nb[${#nb[@]}-1]}" == main || "${nb[${#nb[@]}-1]}" == master ]] && \
            sperre_main "git rebase auf main"
          aktueller_zweig "$gdir"
          [[ "$REPLY" == main || "$REPLY" == master ]] && sperre_main "git $sub auf $REPLY" ;;
      esac
      case "$sub" in
        push)
          [[ " ${R[*]} " == *" --all "* || " ${R[*]} " == *" --mirror "* ]] && sperre_main "git push --all/--mirror schiebt auch main"
          if ((${#nb[@]} <= 1)); then
            aktueller_zweig "$gdir"; [[ "$REPLY" == main || "$REPLY" == master ]] && sperre_main "git push auf $REPLY"
          fi
          local r
          for r in "${nb[@]:1}"; do
            r="${r#+}"
            if [ "$r" = "HEAD" ]; then aktueller_zweig "$gdir"; r="$REPLY"; fi
            r="${r##*:}"; r="${r#refs/heads/}"
            [[ "$r" == main || "$r" == master ]] && sperre_main "git push nach $r"
          done ;;
        merge)
          [[ " ${R[*]} " == *" --abort "* ]] && return 0
          aktueller_zweig "$gdir"
          [[ "$REPLY" == main || "$REPLY" == master ]] && sperre_main "git merge auf $REPLY"
          ;;
        checkout|switch)
          [[ " ${R[*]} " =~ \ (-B|-C|--force-create|--orphan)\ (main|master)\  ]] && sperre_main "git $sub ${BASH_REMATCH[1]} main"
          [[ "${nb[0]}" == main || "${nb[0]}" == master ]] && zweig_neu="${nb[0]}"
          ;;
      esac
      ((nur_main)) && return 0
      # Verlauf aller Zweige enthält den Sicherungszweig der verdeckten Tests (seit 3.53)
      case "$sub" in
        log|show|whatchanged|rev-list|grep|diff|archive|bundle|format-patch|shortlog|cherry|range-diff|reflog)
          for a in "${R[@]}"; do
            [[ "$a" == --all || "$a" == --branches* || "$a" == --glob* || "$a" == --remotes* || "$a" == --reflog ]] && \
              sperre_verdeckt "git $sub $a zeigt alle Zweige; nimm deinen eigenen Zweig, z. B. git log main..HEAD"
          done ;;
        cat-file)
          [[ " ${R[*]} " == *" --batch-all-objects "* ]] && sperre_verdeckt "git cat-file --batch-all-objects" ;;
      esac
      local alt="$dir"; dir="$gdir"
      case "$sub" in
        checkout)
          local -i nach=0
          for a in "${R[@]}"; do
            if [ "$a" = "--" ]; then nach=1; continue; fi
            if ((nach)) || [[ "$a" != -* ]]; then ziel "$a"; fi
          done ;;
        restore)
          if [[ " ${R[*]} " != *" --worktree "* && " ${R[*]} " != *" -W "* ]] && \
             [[ " ${R[*]} " == *" --staged "* || " ${R[*]} " == *" -S "* ]]; then
            :   # nur die Vormerkung (Index), die Datei bleibt unverändert
          else
            for a in "${nb[@]}"; do ziel "$a"; done
          fi ;;
        rm|mv) for a in "${nb[@]}"; do ziel "$a"; done ;;
      esac
      dir="$alt"
    }

    kopie() {   # cp/mv/install: Ziel (bei Ordner: Ordner/Name), bei mv auch die Quellen
      local -i k; local a t="" z
      local -a nb=()
      for ((k = 0; k < ${#A[@]}; k++)); do
        a="${A[k]}"
        case "$a" in
          -t) k+=1; t="${A[k]}" ;;
          --target-directory=*) t="${a#*=}" ;;
          -*) ;;
          *) nb+=("$a") ;;
        esac
      done
      if [ -z "$t" ]; then
        ((${#nb[@]} >= 2)) || return 0
        t="${nb[${#nb[@]}-1]}"; unset 'nb[${#nb[@]}-1]'
      fi
      aufloesen "$t"; z="$REPLY"
      [ -n "$z" ] || return 0
      if [ -d "$z" ]; then
        for a in "${nb[@]}"; do ziel "$z/${a##*/}"; done
      else
        ziel "$z"
      fi
      if [ "$1" = "mv" ]; then for a in "${nb[@]}"; do ziel "$a"; done; fi
    }

    skriptsprache() {   # $1 = Schalter für eingebetteten Code (-c bei Python, sonst -e)
      local -i k; local a code="" t treffer=""
      for ((k = 0; k < ${#A[@]}; k++)); do
        case "${A[k]}" in
          -m|--test) return 0 ;;   # python -m pytest, node --test: Tests ausführen
          "$1"|--eval|-p|--print|-pe|-ne|-le|-lne|-lpe) code="${A[k+1]}"; break ;;
        esac
      done
      if [ -z "$code" ]; then
        # eigenes Skript mit einer geschützten Datei als Argument: nur Hinweis (was das Skript tut, sieht man nicht)
        local -i erstes=1
        for a in "${A[@]}"; do
          [[ "$a" == -* ]] && continue
          if ((erstes)); then erstes=0; continue; fi
          aufloesen "$a"; [ -n "$REPLY" ] && geschuetzt "$REPLY" && hinweis_skript="$a"
        done
        return 0
      fi
      t="${code//[\'\"(),;\[\]\{\}=+<>\`]/ }"
      local -a K
      read -ra K <<< "$t"
      for a in "${K[@]}"; do
        aufloesen "$a"; [ -n "$REPLY" ] && geschuetzt "$REPLY" && { treffer="$grund"; break; }
      done
      [ -n "$treffer" ] || return 0
      [[ "$code" =~ $schreibmuster ]] && sperre "$treffer"
      return 0
    }

    segment() {   # ein einfacher Befehl: Wörter in W, Umleitungsziele in U
      local -i i=0 m=${#W[@]} ed=0
      local a cmd
      if ((! nur_main)); then
        for a in "${U[@]}"; do ziel "$a"; done
        if [ "$rolle" = "entwickler" ]; then for a in "${W[@]}" "${U[@]}" "${E[@]}"; do verdeckt_wort "$a"; done; fi
      fi
      while ((i < m)); do
        case "${W[i]}" in sudo|env|command|nice|time|exec|nohup|builtin|do|then|else|elif|if|while|until|!|{|*=*) i+=1 ;; *) break ;; esac
      done
      ((i < m)) || return 0
      cmd="${W[i]##*/}"; cmd="${cmd,,}"; cmd="${cmd%.exe}"
      local -a A=("${W[@]:i+1}")
      case "$cmd" in
        cd) aufloesen "${A[0]}"; [ -n "$REPLY" ] && [ -d "$REPLY" ] && dir="$REPLY"; return 0 ;;
        git) git_teil; return 0 ;;
        gh|curl|wget|http|https|xh)
          [[ "$cmd" == gh && "${A[0]}" == pr && "${A[1]}" == merge ]] && sperre_main "gh pr merge"
          local -i schreibend=0
          for a in "${A[@]}"; do
            [[ "$a" =~ ^(-X|--method|--request|-f|-F|--field|--raw-field|--input|-d|--data.*|--json)$ || "$a" =~ ^-X[A-Za-z]+$ ]] && schreibend=1
          done
          for a in "${A[@]}"; do
            [[ "${a,,}" =~ $api_merge ]] && sperre_main "Pull Request zusammenführen über die GitHub-API"
            ((schreibend)) && [[ "${a,,}" =~ $api_merge_schreibend ]] && sperre_main "main über die GitHub-API ändern"
          done
          return 0 ;;
        bash|sh|zsh|dash|ksh)
          local -i k
          for ((k = 0; k < ${#A[@]}; k++)); do
            if [[ "${A[k]}" =~ ^-[a-z]*c[a-z]*$ ]]; then innen "${A[k+1]}"; break; fi
            [[ "${A[k]}" == -* ]] || break
          done
          return 0 ;;
        eval) innen "${A[*]}"; return 0 ;;
      esac
      ((nur_main)) && return 0
      case "$cmd" in
        sed)
          for a in "${A[@]}"; do
            if [[ "$a" =~ ^-[A-Za-z]*i || "$a" == --in-place* ]]; then
              for a in "${A[@]}"; do [[ "$a" == -* ]] || ziel "$a"; [[ "$a" == \$* ]] && hinweis_find=1; done
              break
            fi
          done ;;
        perl|ruby)
          for a in "${A[@]}"; do
            if [[ "$a" =~ ^-[lnpaw0-9]*i ]]; then
              for a in "${A[@]}"; do [[ "$a" == -* ]] || ziel "$a"; [[ "$a" == \$* ]] && hinweis_find=1; done
              return 0
            fi
          done
          skriptsprache -e ;;
        python|python[0-9]*|py) skriptsprache -c ;;
        node|nodejs|deno|bun) skriptsprache -e ;;
        tee|rm|unlink|shred|truncate) for a in "${A[@]}"; do [[ "$a" == -* ]] || ziel "$a"; done ;;
        ln) for a in "${A[@]}"; do [[ "$a" == -* ]] || ziel "$a"; done ;;   # Link auf/über geschützte Datei
        cp|install|copy-item|copy|cpi) kopie cp ;;
        mv|move-item|move|mi) kopie mv ;;
        set-content|add-content|out-file|clear-content|remove-item|del|erase|ri|rd|rmdir|new-item|ni|sc|ac)
          for a in "${A[@]}"; do [[ "$a" == -* ]] || ziel "$a"; done ;;
        dd) for a in "${A[@]}"; do [[ "$a" == of=* ]] && ziel "${a#of=}"; done ;;
        find|xargs)
          for a in "${A[@]}"; do
            case "$a" in sed|perl|ruby) ed=1 ;; esac
            if ((ed)) && [[ "$a" =~ ^-[A-Za-z]*i || "$a" == --in-place* ]]; then hinweis_find=1; break; fi
          done ;;
      esac
      return 0
    }

    # Kleiner Zerleger nach Shell-Regeln: Anführungszeichen, \, ; && || | & ( ), Umleitungen, Heredocs.
    wort_ende() {
      if ((hat)); then
        case $umleit in
          1) U+=("$wort") ;;
          2) [[ "$wort" =~ ^[0-9-]+$ ]] || U+=("$wort") ;;
          3) E+=("$wort") ;;
          4) hd="${wort#-}" ;;
          *) W+=("$wort") ;;
        esac
        umleit=0
      fi
      wort=""; hat=0
    }
    seg_ende() { wort_ende; if ((${#W[@]} + ${#U[@]} + ${#E[@]})); then segment; fi; W=(); U=(); E=(); }
    zerlege() {
      local LC_ALL=C
      local s="$1" c q="" wort="" hd="" rest vor bis_marke=$'^([^\x03]*)\x03'
      local -i n=${#1} i=0 hat=0 umleit=0
      W=(); U=(); E=()
      while ((i < n)); do
        c="${s:i:1}"
        if [ -n "$q" ]; then
          if [ "$c" = "$q" ]; then q=""
          elif [[ "$q" == '"' && "$c" == '\' ]]; then i+=1; wort+="${s:i:1}"
          else wort+="$c"; fi
          i+=1; continue
        fi
        case "$c" in
          "'"|'"') q="$c"; hat=1 ;;
          '\') i+=1; wort+="${s:i:1}"; hat=1 ;;
          ' '|$'\t') wort_ende ;;
          '&')
            if [ "${s:i+1:1}" = ">" ]; then wort_ende; else seg_ende; fi ;;
          $'\n'|';'|'|'|'('|')')
            seg_ende
            if [[ "$c" == $'\n' && -n "$hd" ]]; then   # Heredoc-Inhalt überspringen
              rest="${s:i+1}"
              if [[ "$rest" == "$hd" || "$rest" == "$hd"$'\n'* ]]; then
                i+=${#hd}
              else
                # Ende-Zeile suchen (${rest%%…*} wäre bei langen Heredocs quadratisch langsam)
                vor="${rest/$'\n'"$hd"$'\n'/$'\x03'}"
                if [ "$vor" != "$rest" ] && [[ "$vor" =~ $bis_marke ]]; then
                  i+=$((${#BASH_REMATCH[1]} + 1 + ${#hd}))
                else
                  i=n
                fi
              fi
              hd=""
            fi ;;
          '>')
            if [[ "$wort" =~ ^[0-9]*$ ]]; then wort=""; hat=0; fi
            wort_ende
            [[ "${s:i+1:1}" == ">" || "${s:i+1:1}" == "|" ]] && i+=1
            if [ "${s:i+1:1}" = "&" ]; then i+=1; umleit=2; else umleit=1; fi ;;
          '<')
            wort_ende
            if [ "${s:i+1:1}" = "<" ]; then
              i+=1
              if [ "${s:i+1:1}" = "<" ]; then i+=1; umleit=3; else umleit=4; fi
            else
              umleit=3
            fi ;;
          *) wort+="$c"; hat=1 ;;
        esac
        i+=1
      done
      seg_ende
    }

    zerlege "$b"

    if ((! nur_main)); then
      testbezug='(^|[^a-z0-9_])(tests?|spec|__tests__|e2e)(/|[[:space:]]|$)|\.test\.|\.spec\.|test_|_test\.|conftest|vitest\.config|jest\.config|playwright\.config'
      if ((hinweis_find)) && [[ "${b,,}" =~ $testbezug ]]; then
        hinweis="Dev-Team-Wächter (Hinweis): Dieser Befehl ändert Dateien über find, xargs oder eine Variable. Bestehende Tests, Testkonfiguration und Referenzwerte ändert der Entwickler nicht – auch nicht über die Shell; die Test-Schranke beim Zusammenführen erkennt das. Beschränke die Änderung auf Programmcode und eigene neue Tests."
      elif [ -n "$hinweis_skript" ]; then
        hinweis="Dev-Team-Wächter (Hinweis): Das Skript bekommt eine geschützte Datei (${hinweis_skript//[\"\\]/}). Bestehende Tests, Testkonfiguration, Referenzwerte und Dev-Team-Einstellungen ändert der Entwickler nicht – auch nicht über ein eigenes Skript; die Test-Schranke beim Zusammenführen erkennt das."
      fi
    fi
  fi
  # 3b. Seit 3.59: Bash-Befehle von Entwickler und Tester laufen im Sandkasten (scripts/abschotten.sh: ohne Schlüssel
  #     in der Umgebung; beim Entwickler unter Linux mit bubblewrap ohne Sicht auf die verdeckten Tests).
  #     Braucht Python für die Antwort an Claude Code; ohne Python nur der Hinweis (wie bisher).
  if [ "$werkzeug" = "Bash" ]; then
    for py in python3 python; do
      if command -v "$py" >/dev/null 2>&1; then
        printf '%s' "$eingabe" | "$py" -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/abschotten.py" "$hinweis" && exit 0
        break
      fi
    done
  fi
  if [ -n "$hinweis" ]; then
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"%s"}}\n' "$hinweis"
  fi
  exit 0
fi

[ "$rolle" = "entwickler" ] || exit 0

# 2b. Bestehende Tests, Testkonfiguration, Referenzwerte (neue anlegen und weiterbearbeiten geht), Einstellungen,
#     Freigaben, Prüfsummen: nicht ändern.
case "$werkzeug" in Write|Edit|MultiEdit|NotebookEdit) ;; *) exit 0 ;; esac
pfad=""
[[ "$eingabe" =~ \"(file_path|notebook_path)\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] && pfad="${BASH_REMATCH[2]}"
[ -n "$pfad" ] || exit 0
pfad="${pfad//\\\\//}"
pfad="${pfad//\\//}"
if ist_schutzdatei "$pfad"; then geschuetzt "$pfad"; sperre "$grund"; fi
echt "$pfad"; [ "$REPLY" != "$pfad" ] && geschuetzt "$REPLY" echt && sperre "$grund"   # über einen Link
ist_testpfad "$pfad" || exit 0
[ -e "$pfad" ] || exit 0   # neue Datei: darf er anlegen
geschuetzt "$pfad" && sperre "$grund"
exit 0
