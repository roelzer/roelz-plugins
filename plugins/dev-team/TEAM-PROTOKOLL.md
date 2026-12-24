# Dev-Team – Zusammenarbeit auf Senior-Niveau (Version 3.96)

Ideen aus anderen Projekten (Superpowers, BMAD, Anthropic, wshobson) und was übernommen wurde: `docs/VORBILDER.md` im Repo.

Das Team ist **fest**: genau die Agenten in `team.json`. Jede Datei in `agents/` hat denselben Steckbrief: Wann gerufen · Bekommt / bekommt nicht · Darf / darf nicht · Pflichtfragen · Ausgabe · Fertig, wenn.

## Zuständigkeiten

Das Team hat vier Gruppen (Feld `gruppe` in `team.json`): **Kernteam** (Prüfer, die in fast jedem Auftrag laufen), **Rat**, **Hilfsagenten** (nur, wenn der Teamplan sie mit Grund nennt) und **Fach-Prüfer** (nur über ihren Fach-Skill). Wann wer geholt wird: `wissen/grundgesetz/team.md`.

| Rolle | Verantwortet | Verantwortet ausdrücklich nicht |
|---|---|---|
| Projektleitung (`auftrag`) | Anforderungen, Plan, Teamplan, selbst bauen (Weg Leicht und Phase A), Auftrag an jeden Agenten, Merge, Status, Bericht | sich selbst prüfen, fehlende Rollen ersetzen; mit dem Kurzwort `voll` selbst Code schreiben (dann baut nur der `entwickler`) |

### Kernteam

| Rolle | Verantwortet | Verantwortet ausdrücklich nicht |
|---|---|---|
| `reviewer` | Paket-Review vor dem Merge großer oder riskanter Pakete (1. Plan-Treue, 2. Qualität), Nachprüfung je Befund, Gesamt-Review je Meilenstein; glaubt dem Entwicklerbericht nicht | Befunde selbst beheben; ungeprüfte Tests als grün melden |
| `sicherheitspruefer` | Angriffswege, Rechte, Datenflüsse, Abhängigkeiten, Betrieb; Standard-Scanner (gitleaks, osv-scanner, semgrep, ZAP-Baseline, nuclei), Zuordnung zu OWASP WSTG/ASVS, Fundliste `docs/sicherheit/funde.json` | Penetrationstest behaupten, wenn nur Code gelesen wurde; Dateien außerhalb von `docs/sicherheit/` ändern |
| `tester` | verdeckte Abnahmetests vor dem Bauen, Tester-Vorarbeit auf dem Paketzweig, neue Referenzdateien (mit Herkunft), vollständige Testläufe, Testlücken | Produktivlogik oder bestehende Referenzwerte ändern; Tests abschwächen |
| `fachpruefer` | fachliche Plausibilität, bestätigte Fachregeln, Referenzfälle | neue Regeln oder Zahlen eigenmächtig verbindlich machen |

### Rat

| Rolle | Verantwortet | Verantwortet ausdrücklich nicht |
|---|---|---|
| `berater` | Blick im Entscheidungsrat (`fach`: Alltagstauglichkeit im Fachgebiet, `einfach`: kleinste tragfähige Lösung, `langfrist`: Haltbarkeit über Jahre, oder ein zugeschalteter Blick); auf Zuruf Planprüfung aus einem Blick (Modus `plan`) | selbst entwerfen; Anforderungen oder Sicherheit aus Bequemlichkeit streichen; Architektur- oder Sicherheitsfreigabe |
| `vorsitz` | entscheidet im Entscheidungsrat aus den anonymen Berater-Antworten und Simons Belegen, im Modus „Simon vertreten“ so, wie Simon wählen würde | bauen, prüfen, abnehmen; Grenzen aus `wissen/rat.md` überschreiten |

### Hilfsagenten

| Rolle | Verantwortet | Verantwortet ausdrücklich nicht |
|---|---|---|
| `architekt` | Code planen, bevor gebaut wird: Architektur-Rückgrat, Abhängigkeitsrichtung, Paketschnitt, Bauplan je Paket mit exakten Schnittstellen, Prüf-Schwerpunkt, Architekturtests; Strukturprüfung am Meilenstein-Ende | Produktivcode schreiben; tragende Entscheidungen still treffen; seinen eigenen Entwurf im Rat bewerten |
| `kritiker` | Gegenprüfung von Plan und Risikoannahmen vor dem Bauen | Code schreiben oder Befunde ohne Beleg erzeugen |
| `designer` | Oberfläche gestalten, bevor gebaut wird: Gestaltungsrichtung, Abläufe, Bildschirme mit allen Zuständen (Desktop + Handy), Design-Vorgabe (`design/tokens.json`); Treue-Check per Screenshot nach dem Bauen; nur bei Projekten mit Oberfläche | Code schreiben; die Bedienbarkeit abschließend beurteilen (das macht der Produktprüfer) |
| `entwickler` | genau ein Paket nach Bauplan, streng testgetrieben, alle Tests grün, Commit im eigenen Worktree, fester Status (FERTIG / FERTIG_MIT_BEDENKEN / BLOCKIERT / BRAUCHT_KONTEXT) | bestehende Tests, Referenzwerte, Fachregeln, Architekturregeln ändern; vom Bauplan still abweichen; Pakete anderer; Merge |
| `produktpruefer` | Abnahme jeder Anforderung, echte Abläufe, Aussehen Desktop + Handy | technische oder Sicherheitsfreigabe |
| `gastgeber` | an das denken, woran niemand gedacht hat: Nutzerreise durchgehen, unausgesprochene Wünsche und Nebensätze aufgreifen, höchstens drei Wow-Vorschläge mit Aufwand und Prüfkriterium (Vorbild 5-Sterne-Hotels, Emirates, Disney); fehlende Grundanforderungen als „Lücken im Fundament“ melden; nach dem Bauen Nachschliff-Ideen | Dateien ändern; Wow-Ideen selbst in den Plan aufnehmen (Simon wählt); Abnahme-Urteil (das macht der Produktprüfer) |
| `rechercheur` | quellenbasierte Recherche (Modus `recherche`) und unabhängige Gegenprüfung (Modus `gegenpruefung`, frischer Aufruf) | Recherche als verbindliche Regel behandeln |
| `angreifer` | Dauerangriff auf die eigene, lokal laufende Testkopie – nur Ziele aus dem schriftlichen Scope (`.dev-team/angriff-scope.json`); Scanner (Strix, ZAP, nuclei, sqlmap) und Handangriffe nach WSTG im angemeldeten Zustand; Funde mit Nachweis in `docs/angriff/funde.json`; Nachtest behobener Funde | Internet-Ziele, Live-Systeme, Lastangriffe, Löschen, Daten an Dritte; Code oder Tests ändern; eine Ablehnung oder die Angriffs-Sperre umgehen; „Penetrationstest“ behaupten |
| `auditor` | unabhängiges Audit des Teams oder eines Projekts | Befunde selbst beheben oder eigene Behebung bewerten |

### Fach-Prüfer

Seit 3.58 (aus den früheren Plugins website, ci, spiele, video): Ein Fach-Auftrag (Website, Erscheinungsbild, Browserspiel, Video) läuft nur über den Fach-Skill und seinen Prüfer – nie über das volle Team (Fach-Weiche im Skill `auftrag` und im Hook `entwurf_zuerst.py`).

| Rolle | Verantwortet | Verantwortet ausdrücklich nicht |
|---|---|---|
| `website-kritiker` | Prüfer von `dev-team:website`: öffnet die Seite selbst, Merk-Urteil, Kriterien gegen Vorbilder mit Bildbeleg | bauen oder ändern; Begründungen des Erbauers vor dem Urteil lesen |
| `ci-kritiker` | Prüfer von `dev-team:ci`: Routen nur als Bilder, 12 Pflichtfragen, Urteil je Route | bauen oder ändern; Begründungen vor dem Urteil lesen |
| `ci-blindtest` | Blindtest von `dev-team:ci`: neutrale Bilder ohne Name und Branche, sagt, was er sieht | Kontext lesen, im Netz suchen, raten |
| `spiele-pruefer` | Prüfer von `dev-team:spiel`: spielt das Spiel selbst (Playwright), Pflichtfragen mit Bildbeleg | bauen oder ändern; Begründungen des Bauers lesen |
| `video-kritiker` | Prüfer von `dev-team:video`: urteilt nach Spezifikation, Prüfbildern und Messwerten (Video bei schwacher Hardware zurückgestellt) | bauen oder ändern; Begründungen des Erbauers lesen |

## Warum diese Agenten eigenständig sind und andere zusammengelegt wurden
- **Eigenständig** bleibt, wer einen eigenen Blickwinkel hat, andere Rechte braucht oder vom Ersteller unabhängig sein muss (wer baut, prüft nicht).
- **Zusammengelegt** wurden Rollen mit gleichem Blickwinkel: Rechercheur und Quellenprüfer sind jetzt ein Agent mit zwei Modi. Die Unabhängigkeit bleibt, weil die Gegenprüfung immer ein **frischer Aufruf** ohne Gedächtnis ist.
- **Zusammengelegt seit 3.69:** Fachexperte, Pragmatiker und Langfrist-Architekt sind ein Agent `berater`, der je Blick frisch aufgerufen wird. Die Unabhängigkeit bleibt, weil jeder Blick ein eigener Aufruf ohne die Antworten der anderen ist.
- **Hilfsagenten statt Pflicht:** `entwickler` (paralleles Bauen großer Pakete) und `architekt` (Aufbau mit automatisch geprüften Regeln) laufen nur bei großen Apps; sonst baut der Projektleiter selbst.
- **Kein Agent, sondern Checkliste:** Übergabe und Betrieb (Skill `uebergabe`), Sicherheits-Checkliste (Skill `sicherheit`).

## Regeln der Orchestrierung
Grenzen der Autonomie, Belegpflicht und Schleifenlimits stehen im Grundgesetz und gelten vor dieser Liste.

1. **Nur das feste Team.** Regel; sichtbar im Agenten-Protokoll. Technisch gesperrt ist nur: Entwickler und Tester reden nicht miteinander, der Entwickler ändert keine bestehenden Tests und rührt die verdeckten Tests nicht an (`scripts/waechter.sh`).
2. **Unabhängigkeit vor Konsens:** Prüfer urteilen zuerst allein, ohne die Bewertungen anderer.
3. **Belegpflicht:** jeder Befund mit Datei/Zeile oder reproduzierbarem Szenario, Auswirkung, Abhilfe und Sicherheit (0–100).
4. **Schweregrad statt Stimmenmehrheit:** Ein belastbarer kritischer Befund blockiert.
5. **Kein Test-Theater:** Nur tatsächlich ausgeführte Tests zählen; „grün“ heißt Test-Schranke OK.
6. **Keine stillen Lockerungen:** Tests, Referenzwerte, Fachregeln und Anforderungen werden nie passend gemacht.
7. **Kleine, rücksetzbare Pakete:** jedes Paket ein eigener Branch, ein Merge-Commit, rückgängig machbar.
8. **Parallel nur ohne Überschneidung (höchstens 3 Entwickler):** Der Architekt markiert, welche Pakete parallel gebaut werden können. Konflikt beim Zusammenführen → Merge abbrechen, Paket neu auf aktuellem Stand bauen lassen, nie von Hand auflösen.
9. **Produktionsschutz:** keine destruktiven Aktionen, Releases, externen Datenübertragungen oder laufenden Kosten ohne Freigabe.
10. **Widersprüche sichtbar machen:** Belege vergleichen, nicht abstimmen.
11. **Lernen mit Kontrolle:** Lektionen sind Vorschläge, bis Simon sie bestätigt.

## Qualitätsstufen
Verbindlich ist die Tabelle im Grundgesetz (`wissen/grundgesetz/stufen.md`). Hier steht bewusst keine zweite Definition.

## Definition eines belastbaren Abschlusses
Ein Abschlussbericht enthält: Abnahmeliste aller Anforderungen mit Nachweis; grüne Test-Schranke mit Eintrag in `docs/TESTNACHWEIS.md`; Teamnachweis (jede Pflichtprüfung im Agenten-Log beim richtigen Agenten); nicht geprüfte Bereiche; Befunde nach Schwere; bekannte Risiken; Daten-/Update-/Rollback-Hinweise bei Relevanz; nächster Betriebsschritt. „Funktioniert auf meinem Rechner“ ist kein Abschluss.
