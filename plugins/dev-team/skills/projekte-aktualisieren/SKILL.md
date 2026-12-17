---
name: projekte-aktualisieren
description: Bringt alle Projekte, die das Dev-Team nutzen, auf den Stand des installierten Plugins (Einstellungen, Cloud-Start, Plugin-Stand) – je Projekt ein Zweig, Pull Request und Zusammenführen nach main. Nutzen nach jedem neuen Dev-Team-Stand, wenn der Sitzungsstart „Neue Dev-Team-Version“ meldet, oder bei „zieh alle Projekte nach“, „Plugin in alle Projekte“.
argument-hint: "[repo …] (leer = alle)"
---

# Alle Projekte nachziehen

Simon, 02.12.2026: „Wenn sich das Plugin updatet, muss das in jedem Projekt geschehen, wo es schon drin ist.“
Das Plugin selbst aktualisiert sich automatisch; im Projekt liegen Kopien (`.claude/settings.json`, `.claude/dev-team-start.sh`, `plugin_version` in `.claude/dev-team.json`). Jedes Projekt zieht beim Öffnen selbst nach (Sitzungsstart). Dieser Skill macht es für **alle** Projekte auf einmal, auch die, die gerade niemand öffnet.

## Ablauf (ohne Rückfrage, Ergebnis in einer Tabelle)
1. **Liste:** am Laptop `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/alle_projekte.py"` (gh angemeldet). In Cloud-Sitzungen sieht `gh` nur die angehängten Repos: dort die Repo-Liste der Sitzung nehmen (Werkzeug `list_repos`), jedes Repo mit `add_repo` anhängen und nach dem Klonen auf `.claude/dev-team.json` prüfen. Nur die Repos aus `$ARGUMENTS`, wenn angegeben. Projekte auf dem aktuellen Stand überspringen.
2. **Je Projekt** (der Reihe nach, nie zwei gleichzeitig auf demselben Repo):
   - Cloud-Sitzung: Repo mit dem Werkzeug `add_repo` (Zugriff „push“) an die Sitzung hängen und flach klonen; am Laptop: vorhandenen Klon nehmen oder flach klonen.
   - Zweig `dev-team/plugin-<version>` vom Standardzweig.
   - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/projekt_aktualisieren.py" <ordner> --schreiben`
   - Prüfen: `.claude/settings.json` ist gültiges JSON, `bash -n .claude/dev-team-start.sh` ohne Fehler. Es ändern sich nur diese drei Dateien – sonst abbrechen und unter „Nur Simon“ melden.
   - Commit mit ausdrücklichen Pfaden („Dev-Team-Dateien auf <version> aktualisiert“), pushen, Pull Request, **zusammenführen** (reine Einstellungsänderung; liefert `main` das Projekt automatisch aus, ist es trotzdem nur Konfiguration ohne Code – zusammenführen und im Bericht nennen).
   - **Checks abwarten, dann zusammenführen – gebündelt:** erst alle PRs anlegen, dann **einmal** alle Checks in einem Befehl abfragen (Schleife über alle PRs), bei Bedarf einmal im Hintergrund warten und erneut abfragen. **PRs nicht einzeln beobachten** (kein `subscribe_pr_activity` je Projekt-PR): jede Meldung weckt die Sitzung, und jeder Weckruf liest den ganzen Verlauf neu (gemessen 17.12.2026: ein Viertel der Tokens eines Threads). Rot, weil ein Projekttest die Dev-Team-Dateien zu eng festnagelt (z. B. eine feste Liste der Hook-Ereignisse): den Test auf „Pflicht-Teile vorhanden“ umstellen, im selben PR, und im Bericht nennen. Rot, das schon auf jedem PR-Zweig rot war und auf dem Standardzweig grün ist (z. B. Vorschau-Builds beim Hoster): kein Hindernis, im Bericht nennen. Jedes andere Rot: PR offen lassen, unter „Nur Simon“.
   - Standardzweig heißt nicht immer `main` (`gh api repos/<besitzer>/<repo> --jq .default_branch`); PR gegen den Standardzweig und im Bericht erwähnen.
   - Hat das Projekt einen offenen Arbeitszweig mit eigener Arbeit, nichts darauf ändern: Der Zweig zieht beim nächsten Öffnen selbst nach.
3. **Bericht:** Tabelle Projekt → alter Stand → neuer Stand → PR → zusammengeführt / Grund. Was nicht ging (kein Zugriff, Konflikt), kommt unter „Nur Simon“.

## Grenzen
- Nur die drei Dev-Team-Dateien, nie Code oder Inhalte des Projekts.
- Nie Force-Push, nie auf fremde Zweige.
- Arbeitgeber- oder Kundenprojekte, die nicht Simon gehören, nur mit seinem ausdrücklichen Wort.
