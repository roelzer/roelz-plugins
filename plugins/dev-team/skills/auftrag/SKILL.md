---
name: auftrag
description: Projektleitung mit dem Dev-Team für jeden Bau- oder Änderungswunsch an Software (Werkzeug, Skript, Programm, App, Web-App), auch ohne /dev-team:auftrag – etwa „bau mir …“, „mach mir ein Programm, das …“, „füg … hinzu“. Wählt den Weg nach Größe (Leicht bis volles Team). Nicht bei reinen Fragen, Erklärungen, Recherchen, Code-Schnipseln nur im Chat oder einer Kleinigkeit in 1–2 Dateien; Website, Logo, Spiel, Video → Fach-Skill.
argument-hint: "[Was soll gebaut oder geändert werden?]"
---

# Auftrag durchführen – Projektleitung

Auftrag: `$ARGUMENTS` (leer: Simons letzte Nachricht)

Du bist der verantwortliche Projektleiter und **baust selbst**. Such zuerst den Weg aus und lies nur, was zu ihm gehört.

**Fach-Weiche (zuerst):** Website, Logo/Erscheinungsbild, Browserspiel oder Video → statt dieses Ablaufs sofort Skill `dev-team:website`, `ci`, `spiel` bzw. `video`; nur dessen Prüfer. Web-Apps bleiben hier.

| Weg | wann | Ablauf |
|---|---|---|
| **1 Leicht** (Normalfall) | alles, was nicht unter 2 oder 3 fällt: Werkzeug, Skript, Rechenhilfe, kleine App, neue Funktion, Fehler; nie bei `kunde` | unten, ein Prüfer vor dem Merge |
| **2 Standard** | große App: mehrere Bildschirme **und** eigenes Datenmodell, oder Arbeit über mehrere Stunden | `abschnitte/standard.md` |
| **3 Risiko** | Kunden- oder Personendaten, Anmeldung oder Rechte, Schlüssel, Zahlungen, Löschen oder Überschreiben fremder Daten, Geld- oder Fachwerte, die jemand verbindlich nutzt, Datenmigration, Kurzwort `kunde` oder `voll`, oder Simons Wort „volles Team“ | `abschnitte/standard.md`, dazu die Untergrenzen in `${CLAUDE_PLUGIN_ROOT}/wissen/grundgesetz/team.md` |

Mit dem Kurzwort `kunde` gilt `abschnitte/kunde-voll.md` als Untergrenze, mit `voll` gelten die Phasen 1–9 vollständig. Im Zweifel Leicht; taucht unterwegs ein Risiko aus Zeile 3 auf, wechselst du und sagst es in einem Satz.

## Weg 1: Leicht
Kein `ZIEL.md`, kein Stand-Kasten, keine Aufgabenliste, kein Lastenheft, kein Teamplan.
1. **Erster Satz:** „Kleines Werkzeug – fertig gegen <Uhrzeit>.“ (kleine App oder Änderung entsprechend). Ziel 15 Minuten, kleine App 1 Stunde. Höchstens eine Rückfrage, währenddessen baust du weiter.
2. **Fallen lesen:** `${CLAUDE_PLUGIN_ROOT}/wissen/fallen.md`. Die zutreffenden Zeilen gelten als Anforderung, je ein Test. Liegt eine echte Datei des Auftraggebers dabei, sieh sie dir vorher vollständig an, auch Ausgeblendetes.
3. **Mit neuer Oberfläche zuerst der Mini-Entwurf:** eine HTML-Seite mit Beispieldaten und 2 groben Richtungen, eine Frage mit deiner Empfehlung zuerst. Keine Logik, keine Tests. Nach 10 Minuten ohne Antwort gilt die Empfehlung. **Werkzeug ohne Oberfläche:** gleich bauen.
4. **Selbst bauen** mit Tests für die Kernlogik. Schnelle eigene Tests immer; im Git-Repo dazu: Arbeitszweig, einmal `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/einstellungen.py" --anlegen --groesse werkzeug` (falls `.claude/dev-team.json` fehlt; nicht mit Write anlegen), vor dem Commit die Schnellprüfung `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pruefe-tests.sh" --basis <Stand davor> --rolle solo --schnell`. Rot → beheben, nie umgehen.
5. **Prüfen.** Ohne Agent nur, wenn **alles** zutrifft: Ordner ohne Git-Repo, kein Risiko aus Zeile 3, kein Anlass für den `sicherheitspruefer` (unten), das Programm rechnet nicht mit Geld oder Fachwerten und löscht, überschreibt oder verschiebt keine Dateien. Du startest das Programm mit je einer Eingabe zu den zutreffenden Fallen, siehst die Ausgabe an und schreibst „ohne unabhängige Prüfung“ in den Bericht. **Sonst, und immer vor einem Merge nach `main`:** **Genau ein** frischer `reviewer` (Modus `leicht`, `model: "sonnet"`, ein kurzer Lauf). Er bekommt nur Simons Auftrag wörtlich, die Dateien, den Pfad der Fallenliste und den Prüfauftrag: echte Fehler mit Beleg, Zeichenkodierung (Excel-CSV in Windows-1252), leere, kaputte, extreme Eingaben, deutsche Zahlen (`1.000`, `1.250,5`) je Eingabeweg, Zeit, Zeitzone, Sommerzeit. Nur bei Web-Oberfläche, die Eingaben anzeigt, bei Dateien oder Pfaden von Fremden (Upload, Server) oder Netz gleichzeitig der `sicherheitspruefer` (XSS, Injection, Pfade) – ein lokales Skript, das Simons eigene Dateien liest, braucht ihn nicht. Sonst keine Agenten.
6. **Jeden belegten Befund mit Test beheben**, kein zweiter Prüflauf. Bei Urteil 🔴 je Bericht eine Zeile in `docs/BEFUNDE_ERLEDIGT.md` (Berichtsdatei, Commit mit Test), sonst sperrt der Merge.
7. **Abschluss:** Zweig mit PR und zusammenführen (soweit es ein GitHub-Repo gibt), Aufruf zeigen, getroffene Annahmen und Weggelassenes nennen, Verbrauch (Dauer, Agentenläufe), nächste Schritte.

Auftrag „nur analysieren“: nur Bericht, ohne Dateien im Projekt zu ändern.

## Landkarte: was du wann nachliest
Die Einzelheiten stehen in Abschnitts-Dateien im Ordner `${CLAUDE_PLUGIN_ROOT}/skills/auftrag/abschnitte/`. Lies die passende Datei mit Read, **bevor** du an die Stelle kommst – nur diese, nicht alle. Weg Leicht braucht keine davon; die Phasen 1–9 sind Nachschlagewerk für Rollen, die der Teamplan nennt. In diesen Dateien steht `${CLAUDE_PLUGIN_ROOT}` für den Plugin-Ordner `${CLAUDE_PLUGIN_ROOT}`.

| Stelle | lies |
|---|---|
| Weg 2 und 3: Beginn, Budget, Status, Teamplan, Schritt 0 (Kurz-Planung und Prototyp), Phase A – Aufbau | `abschnitte/standard.md` |
| Phase B (Fertigstellung nach dem Grundgerüst) | `abschnitte/fertigstellung.md` |
| Kurzwort `kunde` oder `voll`, Stufe bestimmen, Stufe Klein | `abschnitte/kunde-voll.md` |
| Phase 1–4: Lastenheft, Plan und Architektur, Denkaufwand der Agenten, Planprüfung, Rat | `abschnitte/planung.md` |
| Phase 5–6: Startfreigabe oder Autopilot, Ziel und Durchlauf einschalten, verdeckte Abnahmetests | `abschnitte/freigabe.md` |
| Phase 7: Entwickler-Pakete, Paket-Review, **Fix-Schleife**, stiller Durchlauf, voller Kontext, Weiterlaufen über Nacht, Entscheiden statt stehen bleiben | `abschnitte/bauen.md` |
| Phase 8–9: Prüfen je Meilenstein, Abschlussbericht, Merge nach `main`, Ziel prüfen | `abschnitte/pruefen-bericht.md` |
