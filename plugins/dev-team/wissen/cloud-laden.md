# Dev-Team in Cloud-Sitzungen zuverlässig laden

Stand 04.12.2026, belegt mit der offiziellen Doku (code.claude.com) und einem Ladetest (Zweig `pilot/ladetest`).

## Was in der Cloud nicht geht
- Ein Marktplatz in `.claude/settings.json` des Projekts (`extraKnownMarketplaces` + `enabledPlugins`) wird in Cloud-Sitzungen **nicht** hinzugefügt, das Plugin also nicht installiert (Doku „Configure cloud environments → What carries over from your setup“). Lokal auf Simons Rechnern wirkt der Eintrag weiter (nach „Ordner vertrauen“).
- Hooks aus `.claude/settings.json` laufen nur in Sitzungen mit **einem** Repo und **nicht** in Projekt-Threads (claude.ai Projects). Dort greift auch der Rückfall `.claude/dev-team-start.sh` nicht.

## Die drei Wege – in dieser Reihenfolge
1. **Plugin im claude.ai-Konto (einmal, Simon):** claude.ai/customize/plugins → Marktplatz `roelzer/roelz-plugins` hinzufügen → `dev-team` (dazu `recherche` und `dev-team-tafel`) einschalten → neue Sitzung. Laut Doku der offizielle Weg für Plugins in Cloud-Sitzungen, gilt für alle Cloud-Sitzungen und Projekt-Threads. Befehle heißen dann `/dev-team:auftrag`, Agenten `dev-team:<rolle>`.
2. **Setup-Skript der Cloud-Umgebung (je Umgebung):** Inhalt von `${CLAUDE_PLUGIN_ROOT}/vorlagen/cloud-setup.sh` als Setup-Skript der Umgebung eintragen (claude.ai/code → Umgebung bearbeiten → Setup-Skript). Es führt `claude plugin install dev-team --marketplace roelzer/roelz-plugins` aus, bevor Claude Code startet; die Umgebung speichert das Ergebnis im Cache. Hat der Projektleiter das Werkzeug `update_environment`, schlägt er es selbst vor (Simon bestätigt im Freigabe-Fenster), sonst bittet er Simon in einem Satz darum. Getestet: In einer Cloud-VM installiert der Befehl das Plugin, ein danach gestartetes `claude` kennt alle Skills `dev-team:*` und Agenten `dev-team:*`. Achtung: Der Cache wird erst nach rund sieben Tagen oder bei Änderung des Skripts neu gebaut; neuere Dev-Team-Stände kommen dann erst mit.
3. **Rückfall im Repo (immer mit anlegen):** `.claude/settings.json` aus der Vorlage (SessionStart-Hook) plus `.claude/dev-team-start.sh`. Ist kein Plugin installiert, holt das Skript das Dev-Team von GitHub und kopiert Skills und Agenten ins Projekt (Befehle mit Bindestrich: `/dev-team-auftrag`, Agenten ohne Präfix: `kritiker`). Ist das Plugin über Weg 1 oder 2 da, tut es nichts. Getestet im Ladetest: Skills `dev-team-*` und alle Agenten verfügbar.

## Prüfen, ob es geladen ist
- Plugin-Weg: `claude plugin list` zeigt `dev-team@roelz-plugins` (Weg 2) bzw. `dev-team@synced` (Weg 1); in der Sitzung gibt es `dev-team:kritiker` als Agententyp.
- Rückfall: Sitzungsstart-Text „Dev-Team aktiv (ohne lokale Einrichtung …)“, Ordner `.claude/skills/dev-team-*`.
- **Auftrag starten:** Mit Plugin (Weg 1 oder 2) beginnt die Nachricht mit `/dev-team:auftrag <Auftrag>` – nur so, denn `auftrag` ist für das Modell gesperrt (`disable-model-invocation`); „nutze den Skill dev-team:auftrag“ ohne Schrägstrich lehnt das Skill-Werkzeug ab (getestet). Im Rückfall heißt er `dev-team-auftrag` und darf auch beim Namen genannt werden (das Startskript entfernt die Sperre in den Kopien).
