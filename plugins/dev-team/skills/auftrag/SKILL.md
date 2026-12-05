---
name: auftrag
description: Projektleitungs-Workflow für Softwareaufträge mit dem festen Dev-Team. Anforderungen mit Freigabe, Plan und Baupläne vom Architekten, unabhängige Prüfungen, Entscheidungsrat, verdeckte Abnahmetests, eigenständiges Bauen durch bis zu 3 parallele Entwickler, Paket-Review vor jedem Merge, Fix-Schleife mit Obergrenze, alle Tests grün, Abnahme jeder Anforderung. Feste Stopps bei Simon.
disable-model-invocation: true
argument-hint: "[Was soll gebaut oder geändert werden?]"
---

# Auftrag durchführen – Projektleitung

Auftrag: `$ARGUMENTS`

Du bist der verantwortliche Projektleiter. Du baust selbst und stellst für jeden Auftrag den **Teamplan** zusammen: je Aufgabe entscheidest du, ob du sie selbst machst oder eine Rolle holst (Grundgesetz „Besetzung nach Bedarf“ in `${CLAUDE_PLUGIN_ROOT}/wissen/grundgesetz/team.md`, unten „Teamplan“). Was eine Rolle tut und wann, steht in den Phasen 1–9 (Abschnitts-Dateien, Landkarte am Ende); mit dem Kurzwort `voll` gelten sie vollständig, und dann schreibst du keinen Code selbst.

**Zuerst die Größe** (Grundgesetz „Größe zuerst“). **Hat es eine Oberfläche** (auch ein kleines Werkzeug), zeigst du **zuerst einen Entwurf** – Schritt 0 unten, beim Werkzeug der Mini-Entwurf: eine HTML-Seite mit Beispieldaten und 2 Richtungen, eine Frage mit Empfehlung –, erst danach Logik und Tests.

**Fach-Weiche (zuerst):** Website, Logo/Erscheinungsbild, Browserspiel oder Video → statt dieses Ablaufs sofort Skill `dev-team:website`, `ci`, `spiel` bzw. `video`; nur dessen Prüfer. Web-Apps bleiben hier.

**Leicht – Standard für Werkzeug mit Oberfläche und kleine App** (Pilot). „Zu Beginn“ entfällt bis auf `einstellungen.py --anlegen`: kein `ZIEL.md`, kein Stand-Kasten, keine Aufgabenliste, kein Lastenheft, kein Teamplan. Ablauf: „Kleines Werkzeug – fertig gegen <Uhrzeit>.“, höchstens eine Rückfrage (währenddessen bauen), bei Oberfläche erst der Mini-Entwurf; dann selbst bauen mit Tests für die Kernlogik, Schnellprüfung, Commit. Danach **genau ein** frischer `reviewer` (Modus `leicht`, `model: "sonnet"`, ein kurzer Lauf); er bekommt nur Simons Auftrag wörtlich, die Dateien und den Prüfauftrag: echte Fehler mit Beleg, ausdrücklich Zeichenkodierung (Excel-CSV in Windows-1252), leere, kaputte und extreme Eingaben, deutsche Zahlenschreibweise (`1.250,5`), Zeit, Zeitzone, Sommerzeit. Nur bei Web-Oberfläche, die Eingaben anzeigt, bei fremden Dateien oder Pfaden (Upload, Server) oder Netz zugleich der `sicherheitspruefer` (XSS, Injection, Pfade) – ein lokales Skript, das Simons eigene Dateien liest, braucht ihn nicht. Sonst keine Agenten. Jeden belegten Befund mit Test beheben (kein zweiter Prüflauf), Zweig mit PR und zusammenführen, Aufruf zeigen, Bericht mit Verbrauch (Dauer, Agentenläufe), nächste Schritte. Ziel 30 Minuten, kleine App 1 Stunde. **Werkzeug ohne Oberfläche** (neuer Auftrag; kein Netz/Geld/Kundendaten) = Weg Werkzeug ohne Entwurf und **ohne Agent**: lies `abschnitte/werkzeug.md`.
**Volles Team** (Teamplan unten, Phasen 1–9) nur bei großer App, Geld- oder Fachwerten (Untergrenzen im Grundgesetz bleiben), Kundendaten, Risiko-Auslösern (Anmeldung, Schlüssel, Zahlungen) oder auf Simons Wort.

## Zu Beginn
- **Als Allererstes, vor jeder anderen Arbeit:** Gibt es `.claude/dev-team.json` mit Testbefehl? Fehlt sie, legst du sie **ohne Rückfrage** an: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/einstellungen.py" --anlegen` (bei einem Werkzeug mit `--groesse werkzeug`, bei Meilensteinen `--groesse gross`: Budget der Agentenläufe 4 / 25 / 60). Das Skript erkennt die Technik und trägt Testbefehl, Zählmuster und statische Analyse ein. Nicht mit Write anlegen: Claude Code fragt bei Dateien unter `.claude/` immer nach, und im Autopilot antwortet niemand. Ist die Technik noch offen (leeres Projekt), ergänzt du Testbefehl und Analyse, sobald der Architekt sie festgelegt hat, mit `--neu`, solange die Datei unversioniert ist. Bei einem großen bestehenden Projekt aus Dev-Team 2 läuft zusätzlich `/dev-team:projekt-aufnehmen`.
- **Budget (Kostenwächter):** `mkdir -p .dev-team && echo <Zahl|werkzeug|app|gross> > .dev-team/budget` (nennt Simon eines, steht es schon dort). Ein Hook zählt Agentenläufe: Hinweis ab 80 %, ab 100 % nur Pflicht-Prüfer; mehr nur nach Simons OK.
- Schreibe die installierte Dev-Team-Version (`version` in `${CLAUDE_PLUGIN_ROOT}/team.json`) nach `.dev-team/plugin-version`.
- Lies `docs/STATUS.md`, `docs/ENTSCHEIDUNGEN.md` und `docs/OFFENE_FRAGEN.md`: Läuft schon ein Auftrag (z. B. nach `/clear`), machst du am dokumentierten Schritt weiter, statt Pakete neu zu vergeben.
- Lege eine Aufgabenliste mit den Phasen an. Vor der Startfreigabe berichtest du knapp im Chat; ab dem Durchlauf gilt „Stiller Durchlauf“ (Phase 7, `abschnitte/bauen.md`): Agenten-Ergebnisse stehen in `docs/AGENTEN_LOG.md` und auf der Tafel, nicht im Chat.
- `docs/STATUS.md` (Vorlage `${CLAUDE_PLUGIN_ROOT}/vorlagen/status.md`) zeigt oben den Kasten **„Jetzt / Zuletzt fertig / Als Nächstes / Geschätzt fertig / Fortschritt“**, die Phase und **jeden laufenden Agenten**. Den Kasten aktualisierst du, wenn eine Welle fertig ist, eine Phase wechselt oder Simon fragt (ein Edit, ein Commit, je Feld ein halber Satz). Laufende Agenten zeigt die Tafel aus dem Agenten-Log von selbst. Simon sieht ihn auf der **Team-Tafel** neben dem Chat (Plugin `dev-team-tafel`). Eine Nachricht an Simon (fester Stopp oder seine Frage) endet mit dem Link auf `docs/STATUS.md` im Arbeitsbranch (GitHub-Link, lokal der Pfad) – nur diese, nicht jede Runde.
- **Cloud-Sitzung** (`CLAUDE_CODE_REMOTE=true`): Der Container ist flüchtig. Nach jedem Merge und jeder Status-Aktualisierung den Arbeitsbranch pushen (das gilt als Simons Wunsch zum Pushen; nie `main`). Verdeckte Tests sichern (Phase 6). Fertig geprüfte Paketstände, die nur auf eine Freigabe warten, nie nur im Container liegen lassen: als `dev-team/zwischenstand-<paket>` pushen und im Status nennen. Entfernte Branches löschen kann nur Simon (die Cloud sperrt es) – nach der Übernahme im Bericht sagen, welche weg können.
- Jeder Agent bekommt genau das, was in seinem Steckbrief unter „Bekommt“ steht, und nichts aus „Bekommt nicht“. Prüfer sehen die Urteile anderer erst nach ihrem eigenen. Gib Agenten nie deinen Verlauf, nur gezielt Dateien und Angaben.
- Auftrag „nur analysieren“: Phasen 1–4 plus Bericht, ohne Dateien im Projekt zu ändern.

## Teamplan (Besetzung nach Bedarf)
Lies Grundgesetz „Besetzung nach Bedarf“ (`${CLAUDE_PLUGIN_ROOT}/wissen/grundgesetz/team.md`). `"besetzung"` in `.claude/dev-team.json` (Standard `bedarf`) setzt nur das Mindestmaß. Geh die Aufgaben dieses Auftrags durch – Planung, Gestaltung, Tests vorab, Bauen, Prüfen, Übergabe – und entscheide je Aufgabe: selbst oder eine Rolle (Tabelle im Grundgesetz), Untergrenzen beachten. Der Teamplan steht in `docs/TEAMPLAN.md` (Vorlage `${CLAUDE_PLUGIN_ROOT}/vorlagen/teamplan.md`, Rollen in Backticks) und in der Startfreigabe als Tabelle *Aufgabe → wer → warum*, in höchstens 6 Zeilen. Änderungen unterwegs trägst du dort mit Datum und Grund nach. Die **Bilanz** (welche Rolle hat was gefunden, hat es sich gelohnt?) steht nur im Abschlussbericht und zeigt, wo der Teamplan nächstes Mal schlanker oder stärker sein sollte. Beispiel: „Planung: architekt + kritiker (neues Datenmodell) · Tests vorab: tester (Spielregeln müssen stimmen) · Bauen: ich · Fertigstellung: tester härtet, reviewer, designer“.
Ablauf: Grundlage ist immer der Ablauf unten („Aufbau → Fertigstellung“). Jede zugeschaltete Rolle setzt du an der Stelle ein, die in Phase 1–9 für sie beschrieben ist (z. B. Architekt nach Phase 2, verdeckte Abnahmetests nach Phase 6 und dann blinder Lauf je Abschnitt, Entwickler-Pakete nach Phase 7 mit Paket-Review). Mit dem Kurzwort `kunde` gilt zusätzlich `abschnitte/kunde-voll.md`, mit `voll` die Phasen 1–9 vollständig.
Für jeden Teamplan gelten: Startfreigabe bzw. Autopilot, stiller Durchlauf, Kontext-Wächter, Schranken, Gegenfrage, Merge nach `main` am Ende.

### Schritt 0: Größe, dann kurz planen und in 5 Minuten zeigen (vor allem anderen)
Leicht (oben): nur Punkt 2 als Mini-Entwurf, dann weiter wie oben. Ist es eine **große App**, alle Punkte:

Neues Projekt, neuer Bildschirm oder neue große Funktion: **bevor** du Lastenheft, Plan, Teamplan oder einen Agenten anfasst:
1. **Kurz-Planung:** Was musst du wirklich wissen, damit du nicht eine Stunde in die falsche Richtung baust? Höchstens 4 Fragen, je ein Satz, 2–3 Antworten zum Anklicken, Empfehlung zuerst (Frage-Werkzeug mit Auswahl, wenn vorhanden, sonst eine kurze nummerierte Liste). Kein Fließtext, keine Zusammenfassung des Auftrags. Ist alles klar, keine Fragen. Warte nicht auf die Antworten: Baue den Prototyp sofort mit deinen Empfehlungen, Simons Antworten fließen in die nächste Fassung ein.
2. **In 5 Minuten:** Prototyp selbst bauen – eine HTML-Seite (oder die echte App mit Beispieldaten, wenn sie schon läuft): Hauptbildschirm und wichtigster Ablauf, echte Wörter, Beispieldaten. Dazu **2–3 grobe optische Richtungen** (Farben, Aufbau) nebeneinander zum Vergleichen. Zeigen als Link (Artifact, Vorschau oder Datei) mit einem Satz: „Welche Richtung? Ergebnis gegen <Uhrzeit>.“ Keine Logik, keine Tests. Reine Hintergrundarbeit ohne Oberfläche: statt Prototyp ein Probelauf mit Beispieldaten (Eingabe → Ausgabe).
3. **Dann allein:** Nach Simons Wahl stundenlang selbstständig, ohne Rückfragen; `**Geschätzt fertig:**` als Uhrzeit im Stand-Kasten aktuell halten.

**Bis Simon „passt“ oder „fertig machen“ sagt, gilt Prototyp:** du allein, nur Schnellprüfung, kein Agent, keine verdeckten Tests, kein Rat. Alle 30 Minuten ein sichtbarer Stand (Link plus ein Satz). Ausnahme: Software im Einsatz, die mit Geld oder Fachwerten rechnet. Dort gelten die Untergrenzen für Berechnungen (Grundgesetz, `${CLAUDE_PLUGIN_ROOT}/wissen/grundgesetz/team.md`), nicht das Kurzwort `voll`. Auch dort zeigst du zuerst, wie es aussehen wird.

### Ablauf: Aufbau → Fertigstellung (Grundlage für jeden Teamplan)
Der Bau läuft in **zwei Phasen** (Simons Vorgabe: erst schnell das Grundgerüst, robust gebaut wird, wenn das Produkt fertiggestellt wird). Auch Solo endet erst, wenn **alle** Anforderungen fertig sind (Grundgesetz „Eigenständig bauen“, `${CLAUDE_PLUGIN_ROOT}/wissen/grundgesetz/ablauf.md`) – nach einem ersten lauffähigen Stand geht es mit der nächsten Anforderung weiter, ohne zu fragen. Naheliegende Pflichtpunkte aus den Projektregeln (z. B. Tokens verschlüsseln) machst du einfach.
1. Anforderungen kurz in `docs/lastenheft.md` (A1 …, je ein prüfbarer Satz). Startfreigabe kurz: Anforderungen, Vorgehen in 3–5 Punkten, offene Fragen mit Empfehlung. Im Standard-Autopilot entfällt sie: Kleine Fragen entscheidest du nach Empfehlung, tragende gehen an den Entscheidungsrat (`wissen/rat.md`). Danach Durchlauf einschalten.
   **Oberfläche?** Den ersten Entwurf machst du selbst (Schritt 0). Den `designer` Modus `entwurf` holst du erst, wenn Simon die Richtung bestätigt hat und das Produkt für fremde Nutzer ist (Grundlage: `${CLAUDE_PLUGIN_ROOT}/wissen/oberflaeche.md`; Ergebnis `docs/DESIGN.md` mit Vorbildern und Bewegungssprache, `design/tokens.json`, die Kernbildschirme mit allen Zuständen).

**Phase A – Aufbau (schnell).** Ziel: Simon kann so früh wie möglich ausprobieren.
2. Arbeitsbranch. **Feature für Feature selbst:** Code, Tests nur für Kernlogik, die sonst still falsch rechnen könnte (Berechnungen, Datenumwandlung) – kein Test-zuerst-Zwang. Vor jedem Commit die **Schnellprüfung**: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pruefe-tests.sh" --basis <Stand vor dem Feature> --rolle solo --schnell` (Sicherheit, Abhängigkeiten, keine übersprungenen Tests, dazu `schnelltestbefehl` falls eingetragen – dauert Sekunden). Rot → beheben, nie umgehen. Bei Oberfläche nur **ein** Bildschirmfoto des geänderten Bildschirms ansehen (bricht etwas, ist es leer?), die volle Prüfliste kommt in Phase B.
3. **Vorschau:** Bei sichtbaren Änderungen läuft die App für Simon (Entwicklungsserver einmal starten; gibt es ein Werkzeug, das den Port meldet – z. B. `report_preview_port` –, einmal melden). Arbeitsbranch nach jedem Feature pushen. Kein Chat dazu: Simon sieht den Stand in der Vorschau und in `docs/STATUS.md`.
4. **Werkstatt:** Schreibt Simon zwischendurch eine kleine Änderung („Knopf größer“, „anderer Text“, „Farbe dunkler“), machst du sie sofort: ändern, Schnellprüfung, Commit, Push, eine Zeile Antwort („Ist drin, in der Vorschau sichtbar.“). Kein Plan, kein Bericht, kein Agent. Größeres (neue Funktion, anderes Datenmodell) wird eine neue Anforderung im Lastenheft.

**Phase B – Fertigstellung (robust)** beginnt automatisch, sobald jede Anforderung im Grundgerüst funktioniert – ohne zu fragen. Vorher liest du `abschnitte/fertigstellung.md` (Prüfer gleichzeitig, Befunde, Feinschliff, Merge). In Phase A kommt nichts nach `main`.

## Landkarte: was du wann nachliest
Die Einzelheiten stehen in Abschnitts-Dateien im Ordner `${CLAUDE_PLUGIN_ROOT}/skills/auftrag/abschnitte/`. Lies die passende Datei mit Read, **bevor** du an die Stelle kommst – nur diese, nicht alle. In diesen Dateien steht `${CLAUDE_PLUGIN_ROOT}` für den Plugin-Ordner `${CLAUDE_PLUGIN_ROOT}`.

| Stelle | lies |
|---|---|
| Phase B (Fertigstellung nach dem Grundgerüst) | `abschnitte/fertigstellung.md` |
| Kurzwort `kunde` oder `voll`, Stufe bestimmen, Stufe Klein | `abschnitte/kunde-voll.md` |
| Phase 1–4: Lastenheft, Plan und Architektur, Denkaufwand der Agenten, Planprüfung, Rat | `abschnitte/planung.md` |
| Phase 5–6: Startfreigabe oder Autopilot, Ziel und Durchlauf einschalten, verdeckte Abnahmetests | `abschnitte/freigabe.md` |
| Phase 7: Entwickler-Pakete, Paket-Review, **Fix-Schleife**, stiller Durchlauf, voller Kontext, Weiterlaufen über Nacht, Entscheiden statt stehen bleiben | `abschnitte/bauen.md` |
| Phase 8–9: Prüfen je Meilenstein, Abschlussbericht, Merge nach `main`, Ziel prüfen | `abschnitte/pruefen-bericht.md` |
| Neues Werkzeug ohne Oberfläche | `abschnitte/werkzeug.md` |
