---
name: projekt-aufnehmen
description: Nimmt ein bestehendes Projekt ins Dev-Team auf – ergänzt fehlende Struktur (docs, Fachregeln, Referenzfälle, Status), führt eine vorhandene CLAUDE.md mit der Vorlage zusammen und erstellt eine ehrliche Bestandsaufnahme mit Ampel. Für Projekte, die schon Code haben.
disable-model-invocation: true
---

# Bestehendes Projekt aufnehmen

Du stehst im Hauptordner eines bestehenden Projekts. Prüfe zuerst mit `git status`, dass es ein Git-Repo ist und keine ungesicherten Änderungen hat. Sonst: Simon fragen.

## 1. Bestandsaufnahme (nur lesen)
- Aufbau: Ordner, Sprache, wie startet man es, wie laufen die Tests?
- Wo liegt das Datenmodell, wo die Berechnung, ist sie von Oberfläche und Dateiformaten getrennt?
- Gibt es Tests, Referenzfälle, Plausibilitätsprüfungen?
- Gibt es schon eine `CLAUDE.md`? Welche Regeln stehen drin?

## 2. Struktur ergänzen
Nur anlegen, was fehlt. **Nichts Bestehendes überschreiben oder löschen.** Ob eine Datei schon da ist, prüfst du **ohne Rücksicht auf Groß-/Kleinschreibung** (unter Windows sind `docs/status.md` und `docs/STATUS.md` dieselbe Datei). Gibt es sie in anderer Schreibweise: Inhalt behalten, fehlende Abschnitte der Vorlage ergänzen, nicht ersetzen.
```
docs/
  lastenheft.md      ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/lastenheft.md, mit dem befüllt, was aus Code und CLAUDE.md erkennbar ist (als „rekonstruiert, bitte prüfen“ markieren)
  risiko-log.md      ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/risiko-log.md
  plan.md            ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/plan.md
  STATUS.md          ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/status.md
  OFFENE_FRAGEN.md   ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/offene-fragen.md
  LEKTIONEN_VORSCHLAEGE.md ← leer, Überschrift „Lektionsvorschläge“
fachwissen/          ← bei fachlichen Ergebnissen
  regeln.md          ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/fachregeln.md; Regeln aus der bestehenden CLAUDE.md übernehmen
  quellen/
  recherche/
tests/referenz/      ← bei fachlichen Ergebnissen
```

**Dev-Team-Dateien:**
- `.claude/dev-team-start.sh` aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-dev-team-start.sh` (holt das Team in Cloud-Sitzungen, tut lokal nichts). Gibt es sie schon in älterer Fassung: mit Write **genau** den Inhalt der Vorlage schreiben (der Wächter lässt das nur bei identischem Inhalt zu). Die alte Fassung startete vor jedem Werkzeugaufruf zusätzliche Prozesse und bremste.
- `.claude/dev-team.json` mit `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/einstellungen.py" --anlegen` (nicht mit Write, Claude Code fragt sonst bei `.claude/` nach), danach anhand der Bestandsaufnahme mit `--neu` prüfen, solange unversioniert: Profil, Setup-, Test- und Zusatzbefehle aus der Bestandsaufnahme eintragen und Simon zeigen. Den Testbefehl einmal ausführen: Er muss laufen, bevor gebaut wird. Erst committen, wenn alles stimmt – danach ändert sie nur noch `scripts/geschuetzt_schreiben.py` mit Simons Freigabe.
- **Für eine Firma mit eigener KI** (Arbeitgeber, Firmenkunde; im Modus „arbeit“ immer): `einstellungen.py` zusätzlich mit `--ki-lesbar` (ist die Datei schon versioniert: `"ki_lesbar": true` und die Prüfung in `zusatzbefehle` eintragen, das ist eine Verschärfung ohne Freigabe), dann `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ki_lesbar.py" --anlegen` und die Platzhalter aus der Bestandsaufnahme ausfüllen (`${CLAUDE_PLUGIN_ROOT}/wissen/ki-lesbar.md`).
- `.worktreeinclude` mit einer Zeile `.env`, falls das Projekt eine `.env` nutzt.
- `.gitignore`: die Zeilen `.dev-team/`, `.claude/worktrees/` und `.claude/settings.local.json` ergänzen (fehlende). In der lokalen Datei landen über „Ja, nicht mehr fragen“ ganze Befehle samt Passwort. Ist sie schon versioniert: `git rm --cached .claude/settings.local.json` und Simon sagen, dass darin genannte Passwörter geändert werden müssen.
- `.gitattributes`: fehlt sie, aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/gitattributes.txt`; gibt es sie, die Zeilen für `*.sh` und `*.py` ergänzen.
- `docs/ENTSCHEIDUNGEN.md` aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/entscheidungen.md`, falls nicht vorhanden.
- `.github/workflows/dev-team.yml` aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/ci-github.yml`, wenn das Projekt auf GitHub liegt und die Datei fehlt (eigener Commit, vor jeder Entwickler-Arbeit). Der Prüflauf darin ist der Nachweis, den kein Agent schreiben kann: Merge nach `main` und Veröffentlichen gehen bei GitHub-Repos nur mit seinem grünen Lauf für genau diesen Commit (`scripts/nachweis.py`).
- **Zweigschutz** bei GitHub-Repos, sobald der Prüflauf auf `main` liegt: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/zweigschutz.py" --eintragen` (Regelsatz für den Hauptzweig: Pull Request Pflicht mit 0 Freigaben, Pflicht-Check `schranken`, kein Force-Push, kein Löschen; ein vorhandener Regelsatz wird nur ergänzt). Klappt es nicht (Rechte, privates Repo im Gratis-Konto), steht die Ein-Klick-Anleitung unter „Nur Simon“ – kein Halt, eine Zeile im Bericht.
- `.claude/settings.json` (Claude schreibt Einstellungsdateien nie direkt, ob neu oder bestehend):
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/settings_zusammenfuehren.py" --vorlage "${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-settings.json" --ziel .claude/settings.json`
  zeigt den Unterschied. Simon zeigen, nach seinem OK denselben Befehl mit `--schreiben`. Fremde Einstellungen und Hooks bleiben erhalten. Auch bei schon aufgenommenen Projekten nach jedem Dev-Team-Update ausführen: Ältere Fassungen hatten einen Wächter-Hook mit 20 s Zeitgrenze, der bei Last **alles** blockierte (seit 3.11: Lesen blockiert nie, Rest 60 s).
Diese Dateien werden mit committet, damit Teamzwang und Dev-Team in jeder Sitzung dieses Repos gelten, auch in der Cloud.
- **Cloud-Sitzungen:** Der Marktplatz-Eintrag in `.claude/settings.json` installiert das Plugin in der Cloud **nicht**; dort lädt nur der Rückfall `.claude/dev-team-start.sh` (SessionStart-Hook, nur Sitzungen mit einem Repo, nicht in Projekt-Threads). Zuverlässig wird es mit dem Plugin im claude.ai-Konto oder dem Setup-Skript der Umgebung (`${CLAUDE_PLUGIN_ROOT}/vorlagen/cloud-setup.sh`). Lies `${CLAUDE_PLUGIN_ROOT}/wissen/cloud-laden.md` und biete Simon den fehlenden Weg in einem Satz an (Setup-Skript per `update_environment`, falls du das Werkzeug hast). In der Cloud prüfst du am Ende mit `claude plugin list` bzw. dem Sitzungsstart-Text, ob das Team geladen ist, und schreibst den Weg in den Bericht.

Gibt es zum Fachgebiet eine Datei in `${CLAUDE_PLUGIN_ROOT}/wissen/fachwissen/`: deren bestätigte Regeln in `fachwissen/regeln.md` übernehmen (Quelle: „aus Bibliothek“).

## 3. CLAUDE.md zusammenführen
- Gibt es schon eine: Alle bestehenden Regeln und Entscheidungen bleiben erhalten. Ergänze nur fehlende Abschnitte aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-CLAUDE.md` (Fachgebiet, Technik, Wichtige Dateien).
- Gibt es keine: aus der Vorlage anlegen.
- Zeige Simon die Änderung, bevor du speicherst.

## 4. Commit
Ein Commit „Projekt ins Dev-Team aufgenommen“.

## 4b. Ins Gehirn
Gibt es im Gehirn schon `01 Projekte/<Projekt>.md`, lies sie zuerst (vielleicht steht dort schon Wissen aus früheren Sitzungen). Dann `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gehirn.py" projekt --name <Projekt> --status aktiv --stand-datei docs/STATUS.md --fachgebiet <…> --ordner <Projektordner>`. Der automatische Abschnitt wird ersetzt, alles andere in der Notiz bleibt.

## 5. Bericht an Simon
- **Ampel** zum Ist-Zustand.
- So ist das Projekt aufgebaut (5–10 Zeilen, einfache Sprache).
- Die größten Risiken (höchstens 5), besonders: Berechnungen ohne Tests, fehlende Referenzfälle, fehlende Fachregeln.
- Was Simon liefern sollte (z. B. Referenzfälle mit bekannten Ergebnissen, Unterlagen für `fachwissen/quellen/`, Fachregeln).
- Vorschlag für den ersten Auftrag.
