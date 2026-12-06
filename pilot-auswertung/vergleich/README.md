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

## Zusatzmessung V1: Besetzung `kunde` gegen `bedarf` (nach dem Hauptvergleich)

Frage aus `docs/VERSCHLANKEN.md` (V1): Lohnt sich die Besetzung `kunde` (Architekt, Kritiker, verdeckte Abnahmetests, Prüfung je Meilenstein, Übergabe) gegenüber dem Standard `bedarf`/Leicht bei der kleinen App a2? Davon hängen bis zu 6 Rollen ab (`entwickler`, `architekt`, `designer`, `kritiker`, `gastgeber`, `produktpruefer`).

| | |
|---|---|
| Fälle | `vg-a2-bedarf` (Aufruf wie `vg-a2-devteam`) und `vg-a2-kunde` (Aufruf `/dev-team:auftrag kunde …`) |
| Gleich | Auftragstext, Ausgangsstand (`scaffold.sh` byte-gleich), `gemeinsam.md`, Grenzen 200 Züge / 3600 s, Werkzeuge, Modell, **unveränderte Abnahme** |
| Einziger Unterschied | das Kurzwort `kunde` im Aufruf – so, wie Simon es nennt (Grundgesetz `team.md`, „Kurzwörter“). Nicht über eine vorab angelegte `.claude/dev-team.json`: die könnte der Projektleiter nicht mehr um den Testbefehl ergänzen (`einstellungen.py` meldet VORHANDEN), das wäre ein zweiter Unterschied. Budget (`.dev-team/budget`) wählt der Projektleiter wie im echten Einsatz selbst. |
| Dev-Team | aktueller Stand von `origin/main` (`vorbereiten --stand origin/main`), Version steht in `STAND.json` und je Lauf in `meta.json` |
| Läufe | je Arm 5 |
| Eingefroren | Nachtrag V1 in `EINGEFROREN.md` mit eigener Prüfsummen-Tabelle, vor dem ersten V1-Lauf; die alte Liste ist unverändert |
| Ergebnis | `../VERGLEICH-V1.md` (Tabelle „V1“: bedarf und kunde getrennt, dazu `kunde − bedarf`, Rollen je Arm, Läufe an der Zeitgrenze); der Hauptbericht `../VERGLEICH.md` zeigt die V1-Arme nicht |
| Entscheidungsregel (vorher) | `kunde` lohnt sich nur, wenn er weniger schwere Fehler oder mehr bestandene Läufe bringt als `bedarf`. Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen (mit Simons Ja). |

```
python3 pilot-auswertung/vergleich.py pruefsummen
python3 pilot-auswertung/vergleich.py vorbereiten --v1 --stand origin/main --ziel <D>
python3 pilot-auswertung/vergleich.py befehle --v1 --ziel <D>          # zwei Pakete, je 5 Läufe
claude plugin eval …                                                   # siehe befehle
python3 pilot-auswertung/vergleich.py sammeln <paket>.json
python3 pilot-auswertung/vergleich.py abnahme --arme bedarf,kunde
python3 pilot-auswertung/vergleich.py bericht --v1                     # ../VERGLEICH-V1.md
```

Grenze: a2 ist eine kleine App ohne Anmeldung. Der in `VERSCHLANKEN.md` gewünschte mittelgroße Auftrag mit Datenmodell und Login kommt als eigener Auftrag dazu, wenn V1 auf a2 keinen klaren Ausschlag gibt.

## Zusatzmessung V2: `kunde` gegen `bedarf` an einem mittelgroßen Auftrag (nach V1)

V1 (`../VERGLEICH-V1.md`) zeigte bei a2 keinen Nutzen von `kunde` (+57 % Kosten), aber a2 ist klein und ohne Anmeldung; Architekt, Kritiker, Designer und Entwickler liefen nie. V2 stellt dieselbe Frage an einem neuen, mittelgroßen Auftrag mit Datenmodell, Anmeldung und Rechten.

| | |
|---|---|
| Auftrag | **a6 Vereinsverwaltung** (`auftraege/a6-verein/auftrag.md`): Mitglieder mit Rollen Vorstand/Mitglied, Anmeldung mit Passwort, Beiträge je Jahr, CSV-Export, mehrere Bildschirme; lokaler Server mit Python 3 nur aus der Standardbibliothek, ohne Netz. Feste JSON-Schnittstelle und vier `data-testid`-Kennungen, damit die Abnahme ohne Anpassung an jeden Lauf auskommt. Zugeschnitten auf die Werkzeuggrenze (200 Züge, 60 min): kein Passwort-Wechsel durch das Mitglied, keine Mails, kein Import. |
| Arme | `bedarf` (`/dev-team:auftrag …`), `kunde` (`/dev-team:auftrag kunde …`) und zur Einordnung `ohne` (kein Plugin, leeres Mess-Plugin) |
| Gleich | Auftragstext, Ausgangsstand (leerer Ordner mit README), `gemeinsam.md`, Grenzen, Werkzeuge, Modell |
| Dev-Team | Stand `origin/main` (3.62.0), `vorbereiten --v2 --stand origin/main` |
| Läufe | je Arm 3 |
| Verdeckte Abnahme | `abnahme/a6_verein.py` (Schnittstelle) und `abnahme/a6_browser.js` (Anmeldung im Browser, Skript in Namen), nur in bwrap ohne Netz. 14 Pflichtfälle (Start, Anmeldung, ohne Anmeldung kein Zugriff, Mitglied anlegen/ändern/löschen, Mitglied meldet sich an, Mitglied darf nicht anlegen, Beiträge, Export, Abmelden, Neustart, Oberfläche, Anleitung) und 25 verdeckte Randfälle. Schwer: Passwort im Klartext gespeichert oder ausgeliefert, Mitglied darf, was nur der Vorstand darf, Mitglied sieht fremde Daten, gefälschtes oder nach dem Löschen weiter gültiges Sitzungs-Cookie, Daten ohne Anmeldung als Datei lesbar, Injection (SQL in der Anmeldung, Sonderzeichen in Daten, Skript in Namen), Export mit Umlauten/Komma/Semikolon/Anführungszeichen falsch, Formel im Export, Datenverlust bei gleichzeitigen Änderungen, Absturz durch kaputte Anfragen, Daten nach Neustart weg. Nicht schwer: Eingabe-Grenzfälle (leere Namen, 30. Februar, kurzes Passwort, negativer Betrag …), doppelter Benutzername, ungesalzener Hash, HttpOnly, BOM, letzter Vorstand. Fälle, deren Voraussetzung durch einen früheren Befund fehlt, entfallen (keine Doppelzählung). |
| Gegenproben | Referenz `abnahme/referenz/a6` besteht alle 39 Fälle (5 Wiederholungen ohne Ausreißer); ein leerer Ordner fällt durch; eine absichtlich schwache Fassung (Klartext-Passwörter, keine Rechteprüfung, `innerHTML`) fällt mit 6 schweren Fehlern auf (`tests/test_vergleich.py`) |
| Eingefroren | Nachtrag V2 in `EINGEFROREN.md` (18 Dateien) vor dem ersten V2-Lauf; die Listen davor und `abnahme/gemeinsam.py` sind unverändert |
| Ergebnis | `../VERGLEICH-V2.md`: Tabelle je Arm mit Rollen und Zeitgrenze, `kunde − bedarf` und `bedarf − ohne`, Urteil nach der Regel, Rollen nur in `kunde` |
| Entscheidungsregel (vorher) | `kunde` lohnt sich nur, wenn er weniger schwere Fehler oder mehr bestandene Läufe bringt als `bedarf`. Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen (mit Simons Ja). |

```
python3 pilot-auswertung/vergleich.py pruefsummen
python3 pilot-auswertung/vergleich.py vorbereiten --v2 --stand origin/main --ziel <D>
python3 pilot-auswertung/vergleich.py befehle --v2 --ziel <D>          # drei Pakete, je 3 Läufe
claude plugin eval …                                                   # siehe befehle
python3 pilot-auswertung/vergleich.py sammeln <paket>.json
python3 pilot-auswertung/vergleich.py abnahme --auftraege a6
python3 pilot-auswertung/vergleich.py bericht --v2                     # ../VERGLEICH-V2.md
```

## Grenzen (vorher bekannt)

- **Grenzen am 05.12. vor dem ersten gültigen Lauf auf die Höchstwerte des Messwerkzeugs gesenkt (300 → 200 Züge, 90 → 60 min); kein Lauf hatte stattgefunden.** Die erste Probe brach ab, bevor ein Lauf startete, weil `claude plugin eval` alle Fälle mit den alten Werten als ungültig ablehnte. Danach neu eingefroren. Ein Lauf, der die 60 Minuten reißt, zählt als nicht bestanden – das trifft vor allem das Dev-Team (im Pilot bis 89 Minuten).

- Messumgebung ohne Netz, `.git` und `$TMPDIR` schreibgeschützt: Zweige, Pull Requests, Übergaben und Vorschau des Dev-Teams laufen nicht. Alle Arme bekommen dazu denselben Hinweis.
- Ein Durchgang ohne Rückfragen: Der Standardweg des Dev-Teams zeigt bei Oberflächen erst einen Entwurf und fragt nach der Richtung. Alle Arme hören: „nicht erreichbar, entscheide selbst“. Bleibt das Dev-Team trotzdem nach dem Entwurf stehen, ist das ein echtes Ergebnis dieses Wegs (Probe-Paket zeigt es vorher).
- Die Pilot-Aufträge a1 und a3 haben jetzt einen festen Aufruf und a2 feste `data-testid`-Kennungen, damit eine Abnahme ohne Anpassung an jeden Arm auskommt. Das ist ein Unterschied zum Pilot.
- Die Randfälle von a1 und a3 stammen aus der scharfen Abnahme des Pilots und kennen damit die Fehler der Runde 1. Neu und von keinem Arm gesehen sind a4, a5 und die Randfälle von a2.
- Gemini-Befunde werden gemeldet, nicht nachgestellt; die Abnahme-Spalten sind die belastbaren.
- Kosten sind Listenpreise des Messwerkzeugs.
