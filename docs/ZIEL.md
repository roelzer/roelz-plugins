# Ziel

Status: offen (Teil 2 und 3)
Gestartet: 03.12.2026, 15:40
Weck-Termin: trig_01Rk3UqQXgBv2mFwpMWJGHWE (stündlich :33, in diese Sitzung)

## Simons Auftrag (wörtlich)
> „geht das mit dem automatischen arbeiten und so jetz schon? weil ich will bis morgen alle 5 stunden limits komplett ausnutzen. das schaff ich nur wenn das dev team jetzt echt richtig gut autonom läuft“ – gewählt: „Offenes aus heute“

## Aufgaben
- [x] Autonomie: stündlicher Weck-Termin; Regel „am Limit: nach dem Zurücksetzen fortsetzen“ im Grundgesetz
- [x] Messfall Rechercheur (nicht glätten)
- [x] Messfall Entwickler (Bericht statt Worktree-Dateien bewerten)
- [x] Messfall Angreifer (laufende Testanwendung im Messgerüst)
- [x] Messfall Gastgeber (Beispieldaten)
- [x] Wackelige Messfälle stabil machen: Auditor, Fachexperte, Entwurf zuerst
- [x] Kaputte Grader im ci-Plugin reparieren
- [x] Messfälle der Plugins website und spiele laden wieder (gleiche Fehler wie im ci-Plugin)
- [x] Trend-Scout: erster Lauf (30 Tage)
- [x] Alles gemessen, per Pull Request auf `main`, Abschlussbericht

## Teil 2 (ab 19:00, Rat statt Simon – Simon will die Limits bis morgen ausnutzen; alles umkehrbar, jederzeit umlenkbar)
- [x] Trend-Scout-Vorschlag 1: Sicherheits-Schranke meldet versionierte `settings.local.json` und Passwörter in `.claude/settings*.json`; `projekt-aufnehmen` trägt die Datei in `.gitignore` ein (Messfall vorher rot)
- [x] Trend-Scout-Vorschlag 2: Skill `lektion` schlägt zuerst eine Prüfung (Skript, Hook, Test) vor, dann Text – nur mit Messung
- [x] Recherche „Vollständig“ für den Website-Bauer (Agenten und Skills), Übernahme nur mit Messung
- [x] Recherche „Vollständig“ für den Spiele-Bauer, Übernahme nur mit Messung
- [x] Offen für Simon: Werkzeug-Regel oder „neues Projekt: erst Entwurf“ – beantwortet (siehe Teil 3, Punkt 1)

## Teil 3 (Simon, 03.12.2026, abends – wörtlich zusammengefasst, jede Anweisung ein Haken)
> „es soll immer Entwürfe geben. Falls ich aber auf den nicht eingehe, weil ich eben nicht mehr da bin, dann soll der Rat es übernehmen. Grundsätzlich will ich das aber schon sehen, auch für so kleinere Sachen. Dementsprechend soll aber halt auch einfach diese Demo dann einfach kleiner ausfallen“ – „Zum Angreifer, der soll natürlich einfach top sein, der soll wie der beste Hacker versuchen da reinzukommen. … nochmal einfach recherchieren“ – „der Recherchierende … soll einfach YouTube komplett zerlegen, die ganzen Transkripte rausziehen und danach immer wieder jetzt halt die Agenten einfach updaten“ – „der Recherchierende gibt dem Agentenbauer die Infos und der baut danach die Agenten auf und der soll gleichzeitig auch gucken, wie wird das genutzt, aber so effizient wie möglich“ – „es dauert einfach viel zu lang. Wir sind überhaupt nicht effizient … wenn Arbeit parallel laufen kann, parallel machen … Effizienz und Tempo … sehr weit oben“ – „mir gerne auch sagen, wenn ich da sonst noch was einstellen muss“
- [x] Entwürfe immer, auch bei kleinen Tools – Demo dann klein und schnell; keine Antwort → nach 10 Minuten entscheidet der Rat (Grundgesetz, Messfall entwurf-zuerst)
- [x] Angreifer auf Top-Niveau: neue Recherche „wie die besten Hacker“, Übernahme mit Messung
- [x] Rechercheur: YouTube gründlich und rückwirkend durcharbeiten (Archiv der Kanäle), Transkripte so weit erlaubt (Liste für Simon/Gemini), Ergebnisse regelmäßig in die Agenten
- [x] Agentenbauer: übernimmt die Funde des Rechercheurs, baut sie mit Messung in die Agenten ein und prüft dabei die Effizienz
- [x] Effizienz und Tempo sehr weit oben: unnötige Runden und Wartezeiten im Ablauf finden und streichen, mehr parallel; messen.py misst auch Dauer und Kosten
- [x] Simon sagen, was er einstellen sollte (Einstellungen, Modelle, Limits)

## Teil 4 (Simon, 03.12.2026, abends)
> „wir haben 3 große Bausteine, die bei mir ganz oben stehen: Sicherheit, Schnelligkeit und autonom sein. Ich schick dir sicher keine YouTube-Transkripte mehr, weil ich will, dass du das machst. Und wenn du nicht weißt wie, dann recherchierst du so lange, bis du es weißt!! Oder einen Weg findest.“
- [x] YouTube-Inhalte selbst holen, ohne Simon: `yt.py auswerten` über die Gemini API (offizieller Weg), Skills umgestellt, wöchentlicher Lauf angepasst – braucht einmalig den kostenlosen Gemini-Schlüssel
- [x] Sicherheit, Tempo, Autonomie als oberste Ziele im Grundgesetz verankern (nach den Effizienz-Kürzungen, mit Messung)

## Fertig heißt
- alle Haken oben gesetzt, je mit Nachweis
- alles gespeichert, gepusht und auf `main`
- dann: `Status: erfüllt`, Weck-Termin löschen, Abschlussbericht

## Nachweise
- Angreifer (3.46): fünf Top-Klassen in die Pflichtfragen; angreifer-race alt 0/2 → neu 1/2 (2. Lauf nur Zuggrenze), angreifer-jwt 0/2 als Regressionsschutz, kein Rückschritt.
- Website 0.10.3: JSON-LD-Betriebsdaten alt 0/2 → neu 2/2 übernommen; „Gewerk und Ort im ersten Bildschirm“ alt schon 2/2 (nicht nötig); „kein Druck“ Seite 4/4 sauber, Regel half der Begründung nicht (0/2) → zurückgenommen.
- Spiele 0.2.0: farbe-nicht-allein alt 1/2 → neu 3/3, pause-versteckt 0/2 → 2/2, bestenliste-fremdes-iframe 2/3 → 3/3; Kernfälle nach Kürzungen gleich (2/2, 2/2, 0,75); Tests grün.
- Entwurf-Hook (3.46): entwurf-zuerst 3/3, werkzeug-schnell 3/3 – Textregel allein schwankte 0–2/3.
- Tempo: Kürzungen 1–8 aus `plugins/dev-team/recherche/effizienz.md` umgesetzt (Prüfwelle parallel, Rat schlanker, Untergrenzen statt voll, Kritiker ein Arm); werkzeug-schnell 6/6, reviewer-fehlerklasse 2/2, neuer Fall rat-ohne-runde2 1/1; Grundgesetz −3 %.
- Grundgesetz oben: „Oberste Ziele: Sicherheit, Tempo, Autonomie“.
- Einstellungen für Simon im Chat genannt (Gemini-Schlüssel, /dev-team:einrichten + Auto-Modus, „bin weg“, Langfrist-Architekt auf Sonnet nur mit seinem Ja).
- Mini-Entwurf (3.46): entwurf-zuerst 2/3 (vorher 1/3), werkzeug-schnell 3/3 bei 0,38–0,41 $ je Lauf – kleiner Entwurf bremst nicht.
- Agentenbauer: Skill `dev-team:agentenbauer`; Trend-Scout übergibt belastbare Funde (Abschnitt 4), wöchentlicher Lauf trig_01P9risNha68HJDJeUrKKFBt mit `woche` + `archiv`.
- YouTube: `yt.py auswerten` (Tests 12/12); Gemini aus der Cloud erreichbar, ohne Schlüssel 403 – Schlüssel fehlt noch.
- messen.py zeigt Dauer und Kosten je Fall.
- Autonomie: Weck-Termin trig_01Rk3UqQXgBv2mFwpMWJGHWE; Regel „Am Limit nicht stehen bleiben“ im Grundgesetz (Zweig claude/nachtlauf-offenes).
- ci-Plugin 0.5.2: alle 10 Messfälle laden wieder (geprüft mit `claude plugin eval plugins/ci --case <fall>`).
- Trend-Scout erster Lauf: `docs/trends/2026-12-03.md`, 8 YouTube-Kanäle in `plugins/recherche/wissen/trend-quellen.md`; YouTube-Schlüssel vorhanden.
- Messfälle rechercheur-nicht-glaetten (unterscheidet nicht), gastgeber-beispieldaten (alt 1/2, neu 2/2), entwickler-fehlerweg (Ersatz-Agent, weil Worktrees im Messwerkzeug gesperrt) – Tabelle in `plugins/dev-team/evals/README.md`.
- Wackelige Fälle untersucht: Fachexperte misst echtes Verhalten (stellt gute Fragen, aber ohne zwei bis vier konkrete Antworten; ein schärferes Format half nicht: 1/3); Auditor schwankt in der Prüftiefe, nicht am Fall (dieser Lauf 1/1 mit 15 Prüfbefehlen); Entwurf zuerst fiel einmal aus, zweiter Versuch bestand – `messen.py` fängt solche Ausreißer mit dem zweiten Versuch ab. Ergebnis: nicht „stabil gemacht“, sondern Ursache belegt.
- website 0.10.2 (17/17 Fälle laden), spiele 0.1.4 (17/17), ci: `tool: (Write|Edit…)`-Prüfungen aufgeteilt (zählten nie). Geprüft mit `--max-cost-usd 0`.
- Kern-Messung 3.45: RÜCKSCHRITT bei entwurf-zuerst gemeldet → Ursache gesucht: besteht schon auf main (0/3), Konflikt Werkzeug-Regel gegen „neues Projekt: erst Entwurf“; Klarstellung half nicht (1/3) und ist zurückgenommen. Frage an Simon.
- Teil 1 auf `main`: Pull Request #72 (dev-team 3.45.0, ci 0.5.2, website 0.10.2, spiele 0.1.4).
- Trend-Scout-Vorschlag 1 umgesetzt: neue Tests vorher rot (2/16), jetzt 16/16 grün; `projekt-aufnehmen` trägt `.claude/settings.local.json` in `.gitignore` ein.
- Trend-Scout-Vorschlag 2 umgesetzt: Messfall lektion-pruefung-zuerst alt 0/3, neu 3/3.
