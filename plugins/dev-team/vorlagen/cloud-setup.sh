#!/usr/bin/env bash
# Setup-Skript für eine Cloud-Umgebung (claude.ai/code → Umgebung → Setup-Skript), NICHT ins Projekt committen.
# Installiert das Dev-Team als echtes Plugin, bevor Claude Code startet. Danach gibt es in jeder Sitzung
# dieser Umgebung /dev-team:auftrag und die Agenten dev-team:<rolle> – auch in Sitzungen mit mehreren Repos
# und in Projekt-Threads, wo Hooks aus .claude/settings.json nicht laufen.
# Hintergrund: Ein Marktplatz in .claude/settings.json des Repos wird in Cloud-Sitzungen nicht hinzugefügt
# (code.claude.com/docs/en/cloud-environments, „What carries over from your setup“).
# Darf die Sitzung nie verhindern: endet immer mit 0. Braucht Claude Code ab 2.1.292 und Zugriff auf github.com.
# Festnageln auf einen geprüften Stand: unten "roelzer/roelz-plugins#<tag oder zweig>" eintragen.

marktplatz="${DEV_TEAM_MARKTPLATZ:-roelzer/roelz-plugins}"  # Umgebungsvariable nur für Tests; Setup-Skripte sehen die Variablen der Umgebung nicht
command -v claude >/dev/null 2>&1 || { echo "Dev-Team: claude nicht gefunden, übersprungen."; exit 0; }
for plugin in dev-team recherche dev-team-tafel; do  # wie enabledPlugins in vorlagen/projekt-settings.json
  if timeout 180 claude plugin install "$plugin" --marketplace "$marktplatz" >/dev/null 2>&1; then
    echo "Dev-Team: $plugin installiert."
  else
    echo "⚠ Dev-Team: $plugin nicht installiert (Netz oder Version). Der Rückfall .claude/dev-team-start.sh im Projekt greift."
  fi
done
exit 0
