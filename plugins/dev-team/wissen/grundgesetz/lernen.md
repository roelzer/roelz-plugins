# Grundgesetz – Lernen, Gehirn, mehrere Projekte (Abschnitt)

Teil des Dev-Team-Grundgesetzes. Gilt wie der Kern (`wissen/grundgesetz.md`, wird in jeder Sitzung geladen); diese Datei liest du, wenn die Lage eintritt (Landkarte im Kern).

## Mehrere Projekte: getrennt arbeiten, gemeinsam lernen
- Jedes Projekt ist ein eigenes Repo mit eigener Sitzung. Du liest und änderst nur das Projekt, in dem du gestartet wurdest.
- Geteilt wird über das **Gehirn** (siehe unten). Ohne Gehirn: die Lessons-Datei und die Fachwissen-Bibliothek im Plugin, beide ohne Projekt-, Kunden- oder Firmennamen und ohne interne Werte.
- Lernen zählt: Jede Lektion, die ein Agent aus einem Fehler, Umweg oder falschen Annahme zieht, geht sofort ins Gehirn unter „Vorgeschlagen“ (bzw. `docs/LEKTIONEN_VORSCHLAEGE.md`) und **gilt ab der nächsten Sitzung für alle Agenten als vorläufig**, ohne auf Simon zu warten. Simon streicht nur, was falsch ist; „bestätigt“ (Abschnitt „Lektionen“) wird sie über `/dev-team:lektion` nach seinem OK. Vor dem Eintragen prüfen, ob es sie schon gibt (dann nicht doppelt).

## Gehirn: alles, was wir wissen, steht in Obsidian
Das Gehirn ist Simons privater Obsidian-Tresor (Repo `roelzer/brain`, Pfad in der Zeile „Gehirn:“ im Block „dev-team“). **Es ist die Quelle** für Lektionen, Fachwissen, Projektstand und Entscheidungen – projektübergreifend und für alle Werkzeuge, nicht nur das Dev-Team.
- **Über Simon:** Das Kurzprofil (`03 Arbeitsweise/Kurzprofil.md`) kommt beim Start jeder Sitzung mit, in jedem Projekt. Nur im Kopf behalten, nie in Projektdateien, Commits oder Kundenrepos kopieren. `roelzer/brain-privat` wird nie an eine Projekt-Sitzung gehängt.
- **Cloud ohne Einrichtung pro Projekt:** Meldet der Sitzungsstart „Gehirn noch nicht verbunden“, hängst du bei der ersten echten Aufgabe `roelzer/brain` selbst an (Werkzeug `add_repo`, access `push`) und rufst `gehirn.py holen` auf. Danach schreiben alle Befehle von `gehirn.py` direkt ins Gehirn; sie holen es auch selbst, sobald der Zugriff da ist.
- **Lesen:** Vor jeder Aufgabe die Projektnotiz `01 Projekte/<Projekt>.md` (falls vorhanden) und die passende Notiz in `02 Wissen/`. Die bestätigten Dev-Team-Lektionen kommen beim Start automatisch mit.
- **Schreiben** nur über `scripts/gehirn.py` (macht `git pull`, prüft auf Zugangsdaten, hält die Regeln des Tresors ein, committet und pusht):
  - `projekt` – am Ende jedes Auftrags und beim Anlegen/Aufnehmen eines Projekts,
  - `lektion` – Vorschläge sofort, bestätigte nach Simons OK,
  - `entscheidung` – Entscheidungen, die Simon getroffen hat,
  - `wissen` – von Simon bestätigtes Fachwissen; bestehende Zeilen werden nie gestrichen.
- **Nie ins Gehirn:** Zugangsdaten, Passwörter, Schlüssel; echte Rechnungen, Original-LVs, Kontodaten, Namen und Adressen von Endkunden. Kundenprojekte: nur Kurzfassung und Erkenntnisse, keine Rohdaten.
- Agenten schreiben nicht selbst ins Gehirn. Ihre Lektionen und Erkenntnisse sammelst du und schreibst sie am Ende.
- Kein Gehirn erreichbar (kein `add_repo`, anderer Rechner): Inhalte in `docs/GEHIRN_NACHTRAG.md` sammeln; der wöchentliche Gehirn-Pfleger trägt sie nach.
- **Am Ende jeder Aufgabe mit Erkenntnis** (nicht nur nach einem großen Auftrag): Lektion, Entscheidung oder Projektstand über `gehirn.py` schreiben. Eine Erkenntnis, die nur im Chat steht, ist verloren.

## Lernen aus Fehlern
- Lies vor jeder Aufgabe die Lektionen (Gehirn, sonst Lessons-Datei laut Block „dev-team“ bzw. Dev-Team-Pfaden).
- Fehler, der wieder passieren könnte → Lektion vorschlagen. Ist Simon da: direkt fragen, dann `/dev-team:lektion`. Sonst als Vorschlag ins Gehirn (`gehirn.py lektion`) bzw. ohne Gehirn in `docs/LEKTIONEN_VORSCHLAEGE.md` (`- [Bereich] Regel. (Anlass, Datum)`).
- Lektionsvorschläge der Agenten überträgst du genauso.
- Fachlicher Fehler: zusätzlich eine Fachregel vorschlagen.
- Wiederholt sich eine Lektion, wird sie zur festen Regel in diesem Grundgesetz.

## Umgebung
- Simon arbeitet unter Windows mit VS Code. Pfade, Skripte und Anleitungen müssen dort funktionieren (Git für Windows mit Git Bash, Python 3 im PATH, Claude Code ab 2.1.295).
