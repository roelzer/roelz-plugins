# Mitglieder des Rats

Teil des Skills `/dev-team:rat` (Besetzung). Wunsch: der Text nach „mitglieder“.

Werkzeug für alles: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rat.py"`. Es schreibt nur in Simons eigene Datei `~/.claude/rat/mitglieder.json`, nie in den Standard des Plugins. In die eigene Datei kommen nur Abweichungen vom Standard. Sprich Deutsch, kurz.

## 1. Kurzweg
Ist der Wunsch schon klar, mach es direkt und zeig danach die Liste:
- „advocatus an“, „schalte risiko aus“ → `rat.py schalten <id> an|aus`
- „nur fach, risiko und nutzer“ → `rat.py aktiv fach risiko nutzer` (genau diese an, alle anderen aus)
- „neu“ oder eine Beschreibung eines neuen Mitglieds → Schritt 4.

Namen statt Kurznamen („Advocatus Diaboli“, „Pragmatiker“) ordnest du über `rat.py zeigen` der passenden id zu.

## 2. Liste zeigen
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rat.py" zeigen
```
Gib die Ausgabe knapp wieder: wer an ist, wer aus ist, was ein Rat kostet (Zeile „Kosten je Rat“) und ob es eine eigene Datei oder eine Projekt-Datei gibt.

## 3. Auswählen mit AskUserQuestion
Frag mit dem Werkzeug `AskUserQuestion`, wer an sein soll:
- `multiSelect: true`. Eine Frage hat höchstens 4 Antworten, deshalb verteilst du die Mitglieder in Vierergruppen auf mehrere Fragen (höchstens 4 Fragen in einem Aufruf, bei mehr als 16 Mitgliedern ein zweiter Aufruf).
- Frage: „Wer soll im Rat sitzen? (Teil 1 von 3)“, `header` zum Beispiel „Rat 1/3“.
- Je Antwort: `label` = Name und jetziger Zustand, zum Beispiel „Risiko (jetzt an)“; `description` = erster Satz des Rollenauftrags.
- Sag im Text dazu: „Markiere alle, die an sein sollen. Wer nicht markiert ist, wird ausgeschaltet. Mindestens 3, ungerade ist besser.“

Danach:
- Weniger als 3 gewählt: nicht speichern, sag es und frag noch einmal.
- Sonst: `rat.py aktiv <id> <id> …` mit allen gewählten ids. Das Werkzeug prüft selbst noch einmal und weigert sich bei weniger als 3.
- Gerade Zahl: Hinweis weitergeben (Gleichstand möglich, dann gibt es Runde 2 und ihre Bewertung entscheidet).
- Schreibt Simon bei „Sonstiges“ etwas wie „neu: Jurist“, geh zu Schritt 4.

## 4. Neues Mitglied anlegen
Frag nur, was fehlt, in einer Nachricht:
1. Name (zum Beispiel „Jurist“).
2. Worauf soll es achten? Daraus schreibst du den Rollenauftrag: 2–3 Sätze, in der Du-Form, wie die vorhandenen („Du prüfst …“). Zeig ihn Simon kurz.
3. Optional: Modell (sonnet, opus, haiku, leer = wie die Sitzung) und ob es bewusst nur die Frage ohne Hintergrund bekommen soll.

Dann:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rat.py" neu <id> --name "<Name>" --blick "<Rollenauftrag>" [--modell opus] [--wenig-kontext] [--aus]
```
Die id ist der Name in Kleinbuchstaben, Umlaute ausgeschrieben, Leerzeichen als Bindestrich (zum Beispiel `jurist`, `steuer-berater`). Neue Mitglieder sind sofort an, außer mit `--aus`. Sie laufen im Rat als allgemeiner Agent mit ihrem Rollenauftrag; die fünf Standard-Berater sind Dev-Team-Agenten (Feld `agent`, nur im Standard).

## 5. Oberfläche
Wer lieber klickt: `${CLAUDE_PLUGIN_ROOT}/oberflaeche/rat-einstellungen.html` im Browser öffnen (auf dem Mac `open "<pfad>"`). Dort gibt es Schalter je Mitglied, bearbeitbare Rollentexte und neue Mitglieder.
- In Chrome oder Edge speichert sie direkt in die Datei. In anderen Browsern lädt sie `mitglieder.json` herunter; die Datei kommt dann nach `~/.claude/rat/`.
- Die Seite startet mit dem Standard. Um bestehende eigene Einstellungen zu ändern, zuerst „Datei laden“ und `~/.claude/rat/mitglieder.json` wählen.
- Danach `rat.py pruefen` laufen lassen, falls Simon die Datei von Hand abgelegt hat.

## Nur für dieses Projekt
Soll ein Mitglied nur in einem Projekt mitreden (z. B. „in diesem Projekt immer mit Advocatus Diaboli“), schreib in `<projekt>/.claude/rat-mitglieder.json` nur die Abweichung, gleiches Format wie die eigene Datei: `{"mitglieder": [{"id": "advocatus", "an": true}]}`. Sie geht der eigenen Datei vor und wird mit dem Projekt committet. Danach `rat.py pruefen`.

## Sonst noch
- `rat.py pfad` zeigt, wo Standard und eigene Datei liegen.
- `rat.py pruefen` prüft gültiges JSON und mindestens 3 aktive Mitglieder.
- Zurück zum Standard: Simon die eigene Datei umbenennen oder löschen lassen. Löschen nur mit seinem ausdrücklichen Ja.
- Ist die eigene Datei kaputt (kein gültiges JSON), überschreibt das Werkzeug sie nicht. Zeig Simon die Fehlermeldung und repariere die Datei nur mit seinem Ja.
