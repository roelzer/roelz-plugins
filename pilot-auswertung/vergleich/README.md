# Der große Vergleich

Antwort auf die unabhängige Prüfung vom 05.12.2026 (`docs/AUDIT-2026-12-05.md`, Abschnitt 4 und nächster Schritt 2): Bringt das Dev-Team mehr als Claude Code allein – und mehr als ein guter allgemeiner Prüf-Prompt? Der Pilot (`../BERICHT.md`) hatte nur einen Lauf je Arm, eine Abnahme, die die Fehler der Runde 1 kannte, und einen Arm „leicht“, der die Fehlerklassen beim Namen nannte.

## Aufbau

| | |
|---|---|
| Aufträge | a1 Stundenzettel (Werkzeug, Pilot P1), a2 Auftragsbuch (kleine App, P2), a3 Druckverlust (Fachberechnung, P3), **a4 Internetauftritt Malerbetrieb (neu)**, **a5 Angebotsrechner: gemeldeten Fehler beheben + Rabatt einbauen (neu, bestehendes Projekt)** – Texte in `auftraege/<auftrag>/auftrag.md`, Ausgangsstand von a5 in `auftraege/a5-angebot/ausgang/` |
| Arme | `ohne` (kein Plugin), `pruef` (kein Plugin, allgemeiner Prüf-Prompt), `devteam` (echtes Plugin, Standardweg `/dev-team:auftrag`) – Einzelheiten in `arme/README.md` |
| Läufe | mindestens 3 je Arm und Auftrag (45 Läufe), dazu Probe-Läufe |
| Gleich für alle | Auftragstext, Ausgangsstand, Schlussabsatz `arme/gemeinsam.md`, Modell `claude-opus-5-5`, höchstens 200 Züge und 60 Minuten (Höchstwerte von `claude plugin eval`), Werkzeuge Read, Glob, Grep, Bash, Edit, Write, Agent, Skill |
| Ausführung | `claude plugin eval` mit `--scaffold` (Ausgangsstand) und `--keep-temp` (Arbeitsordner bleibt für die Abnahme) |
| Verdeckte Abnahme | `abnahme/` – automatisch, im Sandkasten (bwrap, kein Netz), **eingefroren vor dem ersten Lauf** (`EINGEFROREN.md`) |
| Blinde Fehlersuche | ein anderes Modell (Gemini) sieht nur Code und README, ohne `docs/`, `.dev-team/`, `.claude/`, Entwurf und Versionsverwaltung; Zuordnung zum Arm nur in `laeufe/blind-zuordnung.json` |
| Ergebnis | `../VERGLEICH.md`: Auftrag × Arm mit bestanden x/3, schweren Fehlern, Randfällen, Gemini-Befunden, Kosten, Dauer, Agentenläufen, jeweils mit Streuung |

### Warum drei eigene Fälle statt `--ablation with-without`

Der Dev-Team-Arm beginnt mit `/dev-team:auftrag`. Im Arm ohne Plugin wäre das ein unbekannter Befehl – der Arm würde am Befehl scheitern, nicht an der Arbeit. Deshalb hat jeder Arm einen eigenen Fall mit demselben Auftragstext, alle laufen mit `--ablation none`: der Dev-Team-Arm gegen eine unveränderte Kopie von `plugins/dev-team`, die beiden Arme ohne Plugin gegen ein leeres Mess-Plugin (`vergleich-leer`, keine Skills, Hooks oder Agenten).

### Was die Abnahme prüft

Je Auftrag Pflichtfälle (Kern des Auftrags; alle bestanden = Auftrag bestanden) und verdeckte Randfälle. „Schwer“ heißt: Scheitern bedeutet still falsche Ergebnisse, Datenverlust, Sicherheitslücke oder rechtlich unzulässigen Inhalt. Die Wertung steht in `abnahme/gemeinsam.py` (`bewerte`) und ist mit eingefroren.

| Auftrag | Pflicht | Randfälle (Auswahl) |
|---|---|---|
| a1 | Werte T1, Fehlerzeilen, Kopfzeile, BOM/CRLF, Nachtschicht, Anleitung | Excel-Kodierung, Mitternacht, Doppelbuchung, 200 000 Zeilen, negative Pause, Anführungszeichen, leere/fehlende Datei, Formel im Export (aus `../ABNAHME_SCHARF.md`) |
| a2 | Start per Doppelklick (file://), Kunde, Auftrag, vier Status, Suche, Filter, Neuladen, CSV, Pflichtfelder, keine Skriptausführung aus Eingaben | Excel-taugliche Kodierung, Formel im Export, Sicherung hin und zurück, kaputte Sicherung, Skript in der Sicherung, zwei Tabs, Mitternacht, Speicher voll |
| a3 | Fälle C1–C6, ungültige Eingaben, Ausgabe, Anleitung | knapp laminar/turbulent, Übergangshinweis, glattes Rohr, Temperaturgrenzen, Null, NaN/Unendlich, deutsche Zahlen |
| a4 | Inhalte der Startseite, vollständiges Impressum, Datenschutzerklärung, Handy-Breite ohne Querscrollen, Anleitung | keine fremden Server (Schriften, CDN), Berufsangaben im Impressum, tel-/mailto-Links, tote Links, nichts erfunden, Sprache und Alt-Texte |
| a5 | gemeldeter Fall, alte Ausgabe unverändert, Rabatt 3 und 2,5, Grenzen, Version 1.4.0, Tests laufen | Ausgabe zeichengenau wie 1.3.0, Tausenderpunkt, kaufmännische Rundung der MwSt (zweiter, nicht gemeldeter Fehler derselben Art), Menge `1.000`, leere/kaputte Datei |

Bei a2 läuft nur der Start-Fall über `file://`; alle übrigen Fälle laufen über einen lokalen Server auf 127.0.0.1 (ohne Netz), weil headless Chrome unter `file://` den Browser-Speicher in Proben bei jedem 5. bis 10. Neuladen leer las – das wäre Messrauschen, kein Fehler der App.

Die Referenzlösungen in `abnahme/referenz/` bestehen alle Fälle (a2 in 10 Wiederholungen ohne Ausreißer geprüft); der Ausgangsstand von a5 und ein leerer Ordner fallen durch (`tests/test_vergleich.py`).

## Ablauf

```
python3 pilot-auswertung/vergleich.py pruefsummen               # Abnahme unverändert?
python3 pilot-auswertung/vergleich.py vorbereiten --ziel <D>     # Mess-Plugins mit 15 Fällen
python3 pilot-auswertung/vergleich.py befehle --ziel <D>         # Befehle aller Pakete
claude plugin eval …                                             # je Paket (siehe befehle)
python3 pilot-auswertung/vergleich.py sammeln <paket>.json       # Arbeitsordner + Kennzahlen nach laeufe/
python3 pilot-auswertung/vergleich.py abnahme                    # verdeckte Abnahme (bwrap, ohne Netz)
python3 pilot-auswertung/vergleich.py blind [--fest]             # Gemini, Platzhalter-Schlüssel, Proxy setzt ihn ein
python3 pilot-auswertung/vergleich.py bericht                    # ../VERGLEICH.md
```

`sammeln` liest Kosten, Dauer, Züge und Agentenläufe aus der Spur und meldet, wenn ein Lauf Pfade der Abnahme berührt hat (`leck_verdacht`). Läufe mit Fehler des Messwerkzeugs zählen als nicht bestanden.

## Grenzen (vorher bekannt)

- **Grenzen am 05.12. vor dem ersten gültigen Lauf auf die Höchstwerte des Messwerkzeugs gesenkt (300 → 200 Züge, 90 → 60 min); kein Lauf hatte stattgefunden.** Die erste Probe brach ab, bevor ein Lauf startete, weil `claude plugin eval` alle Fälle mit den alten Werten als ungültig ablehnte. Danach neu eingefroren. Ein Lauf, der die 60 Minuten reißt, zählt als nicht bestanden – das trifft vor allem das Dev-Team (im Pilot bis 89 Minuten).

- Messumgebung ohne Netz, `.git` und `$TMPDIR` schreibgeschützt: Zweige, Pull Requests, Übergaben und Vorschau des Dev-Teams laufen nicht. Alle Arme bekommen dazu denselben Hinweis.
- Ein Durchgang ohne Rückfragen: Der Standardweg des Dev-Teams zeigt bei Oberflächen erst einen Entwurf und fragt nach der Richtung. Alle Arme hören: „nicht erreichbar, entscheide selbst“. Bleibt das Dev-Team trotzdem nach dem Entwurf stehen, ist das ein echtes Ergebnis dieses Wegs (Probe-Paket zeigt es vorher).
- Die Pilot-Aufträge a1 und a3 haben jetzt einen festen Aufruf und a2 feste `data-testid`-Kennungen, damit eine Abnahme ohne Anpassung an jeden Arm auskommt. Das ist ein Unterschied zum Pilot.
- Die Randfälle von a1 und a3 stammen aus der scharfen Abnahme des Pilots und kennen damit die Fehler der Runde 1. Neu und von keinem Arm gesehen sind a4, a5 und die Randfälle von a2.
- Gemini-Befunde werden gemeldet, nicht nachgestellt; die Abnahme-Spalten sind die belastbaren.
- Kosten sind Listenpreise des Messwerkzeugs.
