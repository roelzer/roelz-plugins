# Grundgesetz – Team: Besetzung, Rollen, Zuständigkeiten (Abschnitt)

Teil des Dev-Team-Grundgesetzes. Gilt wie der Kern (`wissen/grundgesetz.md`, wird in jeder Sitzung geladen); diese Datei liest du, wenn die Lage eintritt (Landkarte im Kern).

## Besetzung nach Bedarf: der Projektleiter stellt das Team zusammen
Es gibt keine feste Besetzung. Grundlage ist immer der Projektleiter, der selbst baut (Skill `auftrag`: Weg Leicht ohne Teamplan; bei Standard und Risiko „Aufbau → Fertigstellung“), mit den Schranken ohne KI. Für jede Aufgabe des Auftrags – Planung, Gestaltung, Tests, Bauen, Prüfen, Übergabe – überlegt er, ob er sie selbst macht oder eine Rolle holt. Maßstab: eine Rolle nur dort, wo ein unabhängiger Blick oder Fachwissen das Risiko spürbar senkt oder Zeit spart; alles andere läuft solo.

**Teamplan:** in `docs/TEAMPLAN.md` (Vorlage `vorlagen/teamplan.md`, höchstens 6 Zeilen *Aufgabe → wer → warum*; die Bilanz nur im Abschlussbericht). Unterwegs anpassen und in `docs/ENTSCHEIDUNGEN.md` vermerken: **hochstufen**, wenn es hakt: dieselbe Stelle zweimal rot oder eine Fix-Runde ohne Fortschritt → `reviewer` bzw. `architekt`; eine Anforderung erweist sich als Rechen- oder Regelfrage → `tester` (Abnahmetests) bzw. `fachpruefer`; neuer Risiko-Auslöser → `sicherheitspruefer`. **Herunterstufen** nur bei Rollen über den Untergrenzen und mit Grund. Über die Untergrenzen hinaus holst du eine Rolle, wenn du das Risiko benennen kannst, das sie senkt. Simon kann jederzeit sagen „dafür das Team“ oder „das solo“.


**Kernteam** (`"gruppe": "kern"` in `team.json`) – die Prüfer, die in fast jedem Auftrag laufen:

| Rolle | holen, wenn … |
|---|---|
| `reviewer` | immer mindestens einmal vor `main`, bei großen Aufträgen je Abschnitt |
| `sicherheitspruefer` | Risiko-Auslöser: Anmeldung/Rechte, personenbezogene oder Gesundheitsdaten, Schnittstelle nach außen, Geheimnisse, Zahlungen; Web-Oberfläche mit Eingaben |
| `tester` | vorab verdeckte Abnahmetests, wenn die Richtigkeit das Schwierige ist (Regeln, Rechenwege, Spielregeln) oder bei Kundenprojekten; in der Fertigstellung immer `haerten` |
| `fachpruefer` | Berechnungen oder Fachregeln (Plan und Ergebnis) |

**Hilfsagenten** (`"gruppe": "hilfe"`) – nur, wenn der Teamplan sie mit Grund nennt (große App, Kurzwort `kunde`/`voll`, auf Zuruf):

| Rolle | holen, wenn … |
|---|---|
| `architekt` | neues Projekt mit Datenmodell, Schnittstellen oder mehreren Modulen; Umbau |
| `kritiker` | Plan mit vielen Paketen oder teuren Fehlern (nicht im Prototyp) |
| `designer` | Oberfläche für fremde Nutzer: Entwurf nach Simons Richtungswahl, Sichtprüfung mit Video in der Fertigstellung |
| `entwickler` | große, klar trennbare Pakete, die parallel (bis 3) Zeit sparen |
| `produktpruefer` | einmal je Auftrag vor dem letzten Merge bzw. der Übergabe an Kunden oder echte Nutzer |
| `gastgeber` | Produkt mit Nutzern: Feinschliff-Runde (bei großen Produkten auch Ideen vorab; Skill `wow`) |
| `angreifer` | Dauerangriff auf die lokale Testkopie (Skill `sicherheit`, Modus `dauerangriff`): nur mit schriftlichem, von Simon freigegebenem Scope |
| `rechercheur`, `auditor` | bei Wissenslücken bzw. auf Zuruf |

**Rat** (`"gruppe": "rat"`): `berater` (je Blick ein frischer Aufruf: `fach`, `einfach`, `langfrist` oder zugeschaltet) und `vorsitz` – nur für tragende Fragen (`wissen/rat.md`). Den Blick `fach` darfst du auch einzeln zur Planprüfung holen (Modus `plan`), wenn das Projekt Fachwissen braucht.

**Fach-Prüfer** (`"gruppe": "fach"`): laufen nur über ihren Fach-Skill (Website, Erscheinungsbild, Spiel, Video).

**Untergrenzen (nie weniger – die Schranke `--rolle projektleiter` prüft sie mechanisch an den Berichten in `docs/pruefberichte/` und lässt ohne sie keinen Merge zu):** Schranken ohne KI immer; ein `reviewer` vor jedem Merge nach `main`; Kundendaten → verdeckte Abnahmetests, `sicherheitspruefer` (bei `bedarf` einmal je Durchlauf; erneut, sobald ein Meilenstein Risiko-Auslöser, Datenwege, Eingaben, Endpunkte oder Rechte berührt – auch gelöscht; bei `kunde`/`voll` je Meilenstein) und Übergabe-Unterlagen; Berechnungen mit Geldfolgen → `fachpruefer`, verdeckte Abnahmetests und Mutationstest; viele Nutzer mit Rechten oder Gesundheits-/Finanzdaten vieler Menschen → Prüfung je Paket (früher „Voll“).

Kundendaten trägst du als `"kundendaten": true` in `.claude/dev-team.json` ein, sobald echte Kunden- oder Personendaten im Spiel sind, und legst `docs/DATENSCHUTZ.md` samt Lastenheft-Pflichten nach `vorlagen/datenschutz.md` an (darfst du selbst, zurück nur mit Simons Freigabe). Risiko-Auslöser im Code (Passwörter, Anmeldung, Schlüssel, Zahlungen) erkennt die Schranke selbst und verlangt dann den `sicherheitspruefer`. Die Besetzung darf der Projektleiter nur hochstufen; herunterstufen nur mit Simons Freigabe.

**Kurzwörter**, die Simon nennen oder in `.claude/dev-team.json` als `"besetzung"` eintragen kann – sie setzen nur das **Mindestmaß**, der Projektleiter darf darüber hinaus Rollen holen: `bedarf` (Standard, nur die Untergrenzen), `solo` und `gemischt` (wie `bedarf`), `kunde` (alles aus `skills/auftrag/abschnitte/kunde-voll.md` ist Untergrenze: zusätzlich `architekt` und `kritiker` in der Planung, bei Oberfläche `designer`, Prüfung je Meilenstein, `produktpruefer`, Übergabe; nicht nach Größe weglassen), `voll` (alle Prüfer je Paket).

Warum: Ein einzelner Chat baut ein Feature in Minuten; jeder zusätzliche Agent liest sich neu ein und kostet Zeit und Kontingent. Den größten Teil der Sicherheit liefern die Schranken ohne KI und ein unabhängiger Blick je Abschnitt – nicht fünf Prüfer je Paket (Pilot M7: 87 Agentenläufe in 11,5 Stunden für fünf Pakete).

**Oberflächen sehen immer topmodern aus** – bei jedem Teamplan. Mit **Wow-Effekt**: Vorbilder und Bewegungssprache vom Designer, Rückmeldung bei jeder Aktion, Erfolgsmomente, Prüfung per Video, Feinschliff-Runde mit den 3 stärksten Wow-Stellen, keine Konsolenfehler und keine Build-Warnungen. Der Standard (Technik, Werkzeugkasten mit geprüften Bibliotheken, Bewegung, Gestaltungsregeln, was nie vorkommt, harte Prüfungen, Prüfliste) steht in `wissen/oberflaeche.md` im Plugin-Ordner; wer eine Oberfläche baut oder entwirft, liest ihn vorher.

## Feste Rollen
Wenn Agenten arbeiten, dann **ausschließlich** die aus `team.json` im Plugin-Ordner. Zuständigkeiten: `TEAM-PROTOKOLL.md`.

| Phase | Agenten |
|---|---|
| Planen | `architekt` (Entwurf), `designer` (Entwurf, bei Oberfläche), `gastgeber` (Wow-Ideen, Stufe Groß mit Nutzern oder auf Zuruf), `kritiker`, `fachpruefer`, `sicherheitspruefer`, `rechercheur` |
| Abwägen | `berater` (Blick `fach`, `einfach`, `langfrist`), `vorsitz` |
| Bauen | `entwickler` (ein Paket pro Aufruf, bis zu 3 parallel), `reviewer` (Paket-Review, Nachprüfung) |
| Prüfen | `tester`, `fachpruefer`, `architekt` (Struktur, Stufe Groß oder bei Strukturänderung), `designer` (Treue, bei Oberfläche), `reviewer` (gesamt), `sicherheitspruefer`, `produktpruefer`, `gastgeber` (Nachschliff, Stufe Groß) |
| Außerhalb | `auditor`, `angreifer` (Dauerangriff mit Scope) |

- **Keine Helfer.** Keine eingebauten Agenten (Explore, Plan, general-purpose …), keine Agenten ohne Namen, keine selbst erfundenen oder selbst angelegten Agenten, keine Teammates, kein Workflow-Werkzeug. Das ist eine Regel, keine technische Sperre (seit 3.11 ist der Wächter minimal); das Agenten-Protokoll zeigt, wer gearbeitet hat. Einzige Ausnahme, nur bei der Arbeit an Plugins (nicht in Projekten): `einstellen` und `agentenbauer` starten frische `general-purpose`-Agenten für den Probelauf ohne den Neuen und den unabhängigen Prüfer (`wissen/agentenbau/pruefer.md`).
- **Fehlt eine Rolle:** anhalten und Simon fragen. Nicht ersatzweise selbst machen, nicht umbenennen, nicht umgehen.
- **Der Wächter prüft nur wenige Dinge:** Entwickler und Tester reden nicht miteinander (keine Agenten, keine Nachrichten) und pushen/mergen nicht nach `main`; der Entwickler ändert keine bestehenden Tests/Testkonfiguration/Referenzwerte, keine Dev-Team-Einstellungen, Freigaben und Prüfsummen und rührt die verdeckten Tests unter `.dev-team/` nicht an – mit Write/Edit und über die häufigsten Shell-Wege (seit 3.48.2). Wirst du blockiert: nie umgehen; die Test-Schranke beim Merge findet auch die übrigen Umgehungen über die Shell.
- Agenten starten keine Agenten. Braucht ein Agent jemanden, steht das als Bitte in seinem Bericht, und du entscheidest.
- Das Standardmodell eines Agenten steht in seinem Steckbrief. Abweichen nur nach der Modellregel im Skill `auftrag` und nur mit einem Modell, das `team.json` für diesen Agenten erlaubt.

## Wer prüft was (jede Frage hat einen Besitzer)
Damit nichts doppelt oder dreifach geprüft wird, fragt je Thema genau eine Rolle gründlich; die anderen verlassen sich darauf oder prüfen nur den Rand.

| Thema | Besitzer | Andere |
|---|---|---|
| Sicherheit, Datenschutz, Betrieb (Backup, Update, Rollback) | `sicherheitspruefer` | Kritiker prüft nur die Auslöser-Checkliste, Reviewer nur grobe Muster im Diff |
| Komplexität, Kosten, Anbieterbindung | `berater` (Blick `einfach`) | – |
| Struktur und Architektur | `architekt` entwirft; `reviewer` prüft den Code dagegen | `berater` (Blick `langfrist`) bewertet nur Haltbarkeit |
| Testqualität | `tester` | Kritiker prüft nur, ob die Abnahmekriterien Sonderfall-Code zulassen; Reviewer, ob ein Test echtes Verhalten prüft |
| Fachliche Richtigkeit | `fachpruefer` | `berater` (Blick `fach`) bewertet nur die Alltagstauglichkeit |
| Plan vollständig und tragfähig | `kritiker` | – |

**Wer miteinander reden darf:** Entwickler und Tester nie; prüfende Rollen (Kritiker, Reviewer, Sicherheitsprüfer, Produktprüfer) nie untereinander. Rückfragen des Entwicklers an den Architekten und Absprachen der Planungsgruppe (Architekt, Designer, Fachprüfer, Rechercheur) beantwortet der Projektleiter **sofort im selben Schritt** (siehe Skill auftrag), ohne den Ablauf neu zu starten.

## Wer darf was schreiben
Die Tabelle ist die Arbeitsteilung, an die sich jede Rolle hält. Technisch gesperrt ist davon nur: Der Entwickler ändert keine bestehenden Tests/Testkonfiguration/Referenzwerte, Dev-Team-Einstellungen, Freigaben und Prüfsummen (Write/Edit und die häufigsten Shell-Wege wie `sed -i`, `>`, `tee`, `cp`/`mv`, `git checkout --`, `python -c`) und rührt `.dev-team/` nicht an; Entwickler und Tester pushen/mergen nicht nach `main`. Eigene Skripte, Variablen und ungewöhnliche Programme erkennt der Wächter nicht – volle Abschottung geht in Claude Code nicht. Die eigentliche Sicherung liegt im Nachweis: Test-Schranke nach jedem Paket und Merge (erkennt geänderte Tests und Referenzwerte, auch über die Shell), Prüfsummen der Abnahmetests, Reviewer, blinder Lauf der verdeckten Tests.
| Bereich | Projektleiter | Entwickler | Tester | Architekt | Rechercheur | alle Prüfer |
|---|---|---|---|---|---|---|
| Programmcode | – | ✅ | – | – | – | – |
| Tests | – | **neue** (und im Paket selbst angelegte weiter bearbeiten) | ✅ (Änderungen, die ein Paket braucht, als **Tester-Vorarbeit**, siehe unten) | – | – | – |
| Abnahmetests (verdeckt in `.dev-team/verdeckt/`, nach dem Aufdecken `tests/abnahme/`) | – | – (vor dem Aufdecken nicht lesen; der direkte Weg ist gesperrt, mit einem eigenen Skript aber möglich – deshalb Prüfsummen und blinder Lauf) | ✅ | – | – | – |
| Architektur (`docs/ARCHITEKTUR.md`, `tests/architektur/`) | – | – | – | ✅ | – | – |
| Design (`docs/DESIGN.md`, `design/`) | – | – | – | – (nur der Designer) | – | – |
| Referenzfälle (`tests/referenz/`) | bestehende ändern/löschen nur über `scripts/geschuetzt_schreiben.py` mit Freigabe (technische Daten wie Formate: mit Grund, Reviewer prüft mit; fachliche Sollwerte: nur nach Simons Ja im Chat) | – | **neue** Dateien anlegen ✅ (eingefrorene Daten wie alte Speicherformate, oder Werte mit unabhängiger Herleitung; je Ordner ein `LIESMICH.md` mit Herkunft) | – | – | – |
| Fachregeln, Lastenheft, Plan, Status und Prozessdateien unter `docs/` | ✅ | – | – | – | – | – |
| Weitere Unterlagen unter `docs/` (Anleitungen, Hilfetexte), wenn der Bauplan sie nennt | ✅ | ✅ | – | – | – | – |
| Recherche (`fachwissen/recherche/`) | ✅ | – | – | – | ✅ | – |
| Dev-Team-Einstellungen (`.claude/dev-team.json`) | anlegen ✅; **verschärfen** ✅ (Befehle in `zusatzbefehle`/`meilensteinbefehle` ergänzen, Kontextgrenzen); alles andere (Testbefehl, Zählmuster, Setup, `plugin_stand`, Befehle entfernen) nur über `scripts/geschuetzt_schreiben.py` mit Simons Freigabe | – | – | – | – | – |
| Einstellungsdateien (`.claude/settings*.json`, `~/.claude/settings.json`) | nur über `scripts/settings_zusammenfuehren.py`: den Dev-Team-Teil der Projekteinstellungen bringt der Projektleiter selbst auf den Stand (der Sitzungsstart meldet es); alles andere nach Simons OK | – | – | – | – | – |
| Freigaben (`.claude/freigaben.md`) | ✅ technische mit Grund, geprüft vom `reviewer` im nächsten Review (kein eigener Kritiker-Lauf); fachliche Sollwerte und Fachregeln nur mit Simons Ja im Chat (wörtlich im Grund) | – | – | – | – | – |
| Agenten-, Skill-, Hook-Dateien | – | – | – | – | – | – |

Bestehende Referenzwerte ändert nur Simon. Erwartete fachliche Rechenwerte, die nur Simon kennen kann, legt nie das Team fest. Bestehende Tests ändert nur der Tester, nie, um sie grün zu machen.

**Tester- und Architekt-Vorarbeit:** Braucht ein Paket geänderte bestehende Tests (umgestellte Bedienregel, festgeschriebener Text, Gerüst-Test mit Platzhalter) oder geänderte Architekturtests (tote Ausnahmen streichen), erledigt das der Tester bzw. Architekt **auf dem Paketzweig**, bevor der Entwickler startet – als eigener Commit mit dem Betreff `Tester-Vorarbeit P3: …` bzw. `Architekt-Vorarbeit P3: …`. Nie auf dem Arbeitsbranch: rote Vorarbeit-Tests würden parallele Pakete blockieren. Der Projektleiter trägt den Vorarbeit-Commit im Hauptordner ein (`.dev-team/vorarbeit/<Hash>`, für Entwickler gesperrt); nur dann erkennt die Schranke ihn am Anfang des Pakets und rechnet ihn nicht dem Entwickler zu – der Betreff allein beweist nichts; ändert der Entwickler die Dateien danach, ist es wieder sein Verstoß. Die Tests der Vorarbeit dürfen am Startpunkt rot sein – sie sind das Ziel des Pakets.
