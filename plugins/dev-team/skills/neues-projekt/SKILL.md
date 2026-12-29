---
name: neues-projekt
description: Legt ein neues Projekt mit sauberer Struktur an – Ordner, Projekt-CLAUDE.md, Lastenheft, Risiko-Log, .gitignore und Git. Für jeden neuen Kunden- oder Eigenprojekt-Start. Für ein bestehendes Projekt stattdessen `/dev-team:projekt-aufnehmen`.
disable-model-invocation: true
argument-hint: "[Projektname]"
---

# Neues Projekt anlegen

Projektname: `$ARGUMENTS` (fehlt er, frag danach). Ordnername: Kleinbuchstaben mit Bindestrichen.

## Projekt-Check zuerst (aus dem Gehirn)
Bevor du etwas anlegst: Lies im Gehirn `01 Projekte/Projektübersicht.md` (Pfad: Zeile „Gehirn:“ in `~/.claude/CLAUDE.md`; in Cloud-Sitzungen `~/roelz-brain`) und, falls vorhanden, `03 Arbeitsweise/Projekte – Übersicht.md`. Frag dich: Ist das wirklich ein neues Projekt, oder die Erweiterung eines bestehenden (gleiches Fachgebiet, gleiche Daten, gleiches Werkzeug)? Passt etwas, sag Simon in einem Satz: „Das klingt nach einer Erweiterung von <Projekt>. Darauf aufbauen?“ und warte auf seine Antwort, bevor du ein neues Projekt anlegst. Prüfe auch die Lektionen im Gehirn („Dev-Team-Lektionen“) und nutze Bausteine aus dem Baukasten, statt Vorhandenes neu zu bauen. Gibt es kein Gehirn, überspring diesen Schritt.

## Grundregel
**Ein Kunde = ein eigenes Repo.** Niemals Code oder Daten mehrerer Kunden in einem Ordner. Prüfe, dass du nicht in einem bestehenden Projekt- oder Kundenordner stehst. Wenn doch: Simon fragen, wo das Projekt hin soll.

## Schritte
Ordner und leere Unterordner legst du mit `mkdir -p` an; Dateien aus Vorlagen mit dem Write-Werkzeug (Code und Tests schreibst du nicht – die kommen später vom Entwickler und Tester).

1. Ordner anlegen mit:
   ```
   <projekt>/
     CLAUDE.md          ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-CLAUDE.md
     .gitignore         ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/gitignore.txt
     .env.example       ← leer, mit Kommentar „Hier nur Variablennamen, keine echten Werte“
     .worktreeinclude   ← eine Zeile `.env` (damit Entwickler-Worktrees lokale Einstellungen bekommen)
     .gitattributes     ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/gitattributes.txt (Windows-Zeilenenden für Skripte)
     .github/workflows/dev-team.yml ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/ci-github.yml, sobald das Projekt auf GitHub liegt (Prüflauf = Nachweis für Merge nach main und Veröffentlichen, scripts/nachweis.py)
     .claude/
       settings.json    ← mit dem Skript, siehe Schritt 1b (Teamzwang, Worktrees, Dev-Team auch in Cloud-Sitzungen)
       dev-team.json    ← mit scripts/einstellungen.py --anlegen (erkennt Technik, Test- und Analysebefehle)
       dev-team-start.sh ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-dev-team-start.sh (holt das Dev-Team in Cloud-Sitzungen, tut lokal nichts)
     docs/
       lastenheft.md    ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/lastenheft.md
       risiko-log.md    ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/risiko-log.md
       plan.md          ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/plan.md
       ARCHITEKTUR.md   ← legt der Agent `architekt` beim ersten Auftrag an (Vorlage ${CLAUDE_PLUGIN_ROOT}/vorlagen/architektur.md)
       STATUS.md        ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/status.md
       OFFENE_FRAGEN.md ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/offene-fragen.md
       LEKTIONEN_VORSCHLAEGE.md ← leer, Überschrift „Lektionsvorschläge“
       ENTSCHEIDUNGEN.md ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/entscheidungen.md
     fachwissen/        ← nur bei Projekten mit fachlichen Ergebnissen (Berechnung, Dimensionierung …)
       regeln.md        ← aus ${CLAUDE_PLUGIN_ROOT}/vorlagen/fachregeln.md
       quellen/         ← eigene Unterlagen (Handbücher, Datenblätter, Tabellen)
       recherche/
     src/
     tests/
       referenz/        ← nur bei fachlichen Ergebnissen: echte Fälle mit bekanntem Ergebnis (Werte ändert nur Simon)
       abnahme/         ← Abnahmetests (nur der Tester)
       architektur/     ← Architekturtests (nur der Architekt)
   ```
1b. **Einstellungen:** `.claude/settings.json` schreibt Claude nicht direkt. Zeige Simon den Inhalt mit
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/settings_zusammenfuehren.py" --vorlage "${CLAUDE_PLUGIN_ROOT}/vorlagen/projekt-settings.json" --ziel .claude/settings.json`
   und schreibe nach seinem OK mit demselben Befehl plus `--schreiben`. Die Freigabedatei `.claude/freigaben.md` legst du bei Bedarf an (Simon tippt keine Zeilen) (Beispiel: `${CLAUDE_PLUGIN_ROOT}/vorlagen/freigaben-beispiel.md`).
1c. **Cloud-Sitzungen:** `.claude/settings.json` und `.claude/dev-team-start.sh` sind nur der Rückfall (SessionStart-Hook; der Marktplatz-Eintrag installiert das Plugin in der Cloud nicht, Hooks laufen nicht in Projekt-Threads). Für zuverlässiges Laden: Plugin im claude.ai-Konto oder Setup-Skript der Umgebung aus `${CLAUDE_PLUGIN_ROOT}/vorlagen/cloud-setup.sh` – Einzelheiten und Prüfung in `${CLAUDE_PLUGIN_ROOT}/wissen/cloud-laden.md`. Fehlt beides, biete es Simon in einem Satz an.
2. `.claude/dev-team.json` mit `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/einstellungen.py" --anlegen --profil <web|fachsoftware>` anlegen (Profil nach dem Auftrag, im Autopilot ohne Rückfrage); Setup-, Test- und Zusatzbefehle erst eintragen, wenn die Technik entschieden ist – bis dahin wird nicht gebaut. Projektname in CLAUDE.md und Lastenheft eintragen. Fachgebiet erfragen und eintragen. Gibt es dazu eine Datei in `${CLAUDE_PLUGIN_ROOT}/wissen/fachwissen/`, übernimm deren bestätigte Regeln in `fachwissen/regeln.md` (Quelle: „aus Bibliothek“). **Wichtig:** `.claude/dev-team.json` bleibt unversioniert, bis Testbefehl und Zählmuster eingetragen sind; nach dem ersten Commit kann sie nur noch über `scripts/geschuetzt_schreiben.py` mit Simons Freigabe geändert werden. **Für eine Firma mit eigener KI** (Arbeitgeber, Firmenkunde; im Modus „arbeit“ immer): zusätzlich `--ki-lesbar`, danach `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ki_lesbar.py" --anlegen` und die Platzhalter ausfüllen (`${CLAUDE_PLUGIN_ROOT}/wissen/ki-lesbar.md`), ohne Rückfrage. Bei `fachsoftware` gleich `meilensteinbefehle` mit dem Mutationstest des Rechenkerns vorsehen (sobald der Kern feststeht, per Freigabe).
3. Liegt ein Lastenheft aus dem Erstgespräch vor (falls Simon eines mitbringt), übernimm es nach `docs/lastenheft.md`.
4. `git init` und ersten Commit „Projekt angelegt“ erstellen. **Eigenes Repo auf GitHub** legst du selbst an, sobald Simon es will (Auftrag oder Ja), nie Simon klicken lassen: am Laptop `gh repo create roelzer/<name> --private`, in Cloud-Sitzungen `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/repo_anlegen.py" <name>` und danach `add_repo` (Ablauf und Grenzen: `${CLAUDE_PLUGIN_ROOT}/wissen/repo-anlegen.md`).
4a. **Zweigschutz** (sobald das Projekt auf GitHub liegt und `.github/workflows/dev-team.yml` auf `main` ist): `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/zweigschutz.py" --eintragen` – Regelsatz für den Hauptzweig (Pull Request Pflicht mit 0 Freigaben, Pflicht-Check `schranken`, kein Force-Push, kein Löschen). Klappt es nicht (Rechte fehlen, privates Repo im Gratis-Konto), steht die Ein-Klick-Anleitung unter „Nur Simon“ in `docs/OFFENE_FRAGEN.md`; weiter ohne Halt, im Bericht ein Satz dazu.
4b. **Ins Gehirn:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gehirn.py" projekt --name <Projekt> --status aktiv --stand-datei docs/STATUS.md --fachgebiet <…> --ordner <Projektordner>` (legt `01 Projekte/<Projekt>.md` an und trägt es in die Projektübersicht ein). Gibt es im Gehirn unter `02 Wissen/` eine Notiz zum Fachgebiet, übernimm deren bestätigte Regeln in `fachwissen/regeln.md` (Quelle: „aus Gehirn“) – das Gehirn hat Vorrang vor der Bibliothek im Plugin.
5. Kurz mitteilen: Projekt steht. Nächster Schritt: Lastenheft prüfen, dann Lösungsweg mit dem Skill `loesungsweg` klären oder direkt `/dev-team:auftrag`.

Den Technik-Teil der CLAUDE.md erst ausfüllen, wenn der Lösungsweg entschieden ist.
