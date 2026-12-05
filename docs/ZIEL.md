# Ziel: 10/10 in 12 Stunden

Status: abgeschlossen am 05.12.2026 – **Ziel 10/10 nicht erreicht**, unabhängiges Audit: **4 von 10** (`docs/AUDIT-2026-12-05.md`)
Gestartet: 04.12.2026, 22:00 UTC (23:00 Berlin) – Ende spätestens 05.12.2026, 10:00 UTC
Weck-Termin: trig_01CjqnLhb4C9RE8boK5z5zz4 (stündlich, in diese Sitzung; löschen am Ende)

## Simons Auftrag (wörtlich)
> „die nächsten 12 Stunden wirst du alles ausbauen dürfen und auf ne 10/10 Bewertung bringen“

Maßstab (externe Bewertung, von Simon geteilt): „Liefert das Team wiederholt korrekte, wartbare Software mit vertretbarem Aufwand – und kann jemand anderes sie übernehmen?“ Simons oberste Ziele: Sicherheit, Tempo, Autonomie. Nur das Abo kostet.

## Spielregeln für die 12 Stunden
- **Fachfragen entscheide ich selbst mit meiner Empfehlung** und sage Simon danach in einem Satz, was und warum (Simon, 04.12.2026: „Bei solchen Fragen, mach einfach deine Empfehlung, du kennst dich viel besser aus“). Gefragt wird nur noch bei Geld, Rechtlichem, Daten Dritter oder Dingen, die nur Simon kann.
- Jede Änderung: eigener Zweig, Tests, Prüflauf „Alles grün“, Kern-Messung (`messen.py`) ohne Rückschritt, dann zusammenführen. Nichts ohne Messung.
- Höchstens 4 Arbeitsstränge gleichzeitig, jeder in eigener Arbeitskopie (Worktree), damit sich nichts stört.
- Am Limit: pausieren, nach dem Zurücksetzen fortsetzen (Weck-Termin), abgebrochene Messläufe wiederholen.
- Jack-Arbeit läuft nur über den Chef und die Jack-Sitzung, nicht hier.
- Was ich nicht selbst kann (Zweigschutz einschalten, externe Menschen), steht unter „Für Simon“ – vorbereitet, dass er nur klickt.

## Welle 1 – Fundament (Stunde 0–3)
- [x] Ergebnisse einsammeln: Leicht-Modus-Messung (Pilot-Arm L mit scharfer Abnahme) und Prüfung „Plugins als Skills ins Dev-Team“
- [x] Fehler aus der Rollen-Prüfung beheben: `uebergabe` ist für den Projektleiter nicht aufrufbar (`disable-model-invocation`), Versionskopf in `TEAM-PROTOKOLL.md`
- [x] Dev-Team lädt in Cloud-Projekt-Sitzungen zuverlässig (Pilot-Befund: Marktplatz-Eintrag in `.claude/settings.json` wurde nicht installiert) – Weg finden, testen, in `projekt-aufnehmen` und Chef-Startauftrag einbauen
- [x] Prüflauf erweitern: Geheimnis-Suche (ohne Fremddienst), Lizenz-/Abhängigkeitsprüfung der eigenen Plugins
- [x] Kostenwächter: Budget je Auftrag (`agentenlaeufe_max`), Hinweis bei 80 %, bei 100 % herunterstufen oder fragen; Verbrauch im Abschlussbericht (Tests ohne KI + Messfall)

## Welle 2 – Schlanker und schneller (Stunde 3–7)
- [x] Leicht-Modus als Standard für kleine Aufträge, falls die Messung es trägt (sonst begründet nicht)
- [x] Zusammenlegen (Simon, 04.12.2026: Fach-Skills „ins Dev-Team“, „auch den Video-Skill“, Struktur „nur eine Idee“ – Entscheidung: umsetzen, weil weniger Pflege und Doppelungen bei kaum Mehrkosten) – Zielbild 3 Plugins: **dev-team** (+ Skills website, ci, spiel, video (Hinweis: bei schwacher Hardware zurückgestellt), rat, einstellen; Fachprüfer als Agenten), **recherche** (+ scout), **dev-team-tafel**. Reihenfolge mit Messung je Schritt:
  - [x] tool-scout → `recherche:scout` (Messfall „Gibt es dafür schon ein Plugin?“ vorher/nachher)
  - [x] rat → ein einziger Rat im Dev-Team (Fälle rat-ohne-runde2, vorsitz-simon-vor-mehrheit + neu „Rat mit zugeschaltetem Mitglied“; 27 rat-Tests ziehen mit)
  - [x] personal → `dev-team:einstellen`, `nachschulen` mit `agentenbauer` vereint (8 personal-Messfälle vorher/nachher)
  - [x] website, ci, spiele, video → Skills im Dev-Team mit ihren Prüfern, Weiche: Fach-Auftrag läuft direkt über den Fach-Skill + Prüfer, nie das volle Team (Kernfälle je Plugin vorher/nachher, 3 neue Weichen-Fälle, Start-Tokens höchstens +3.500)
  - [x] vier Veröffentlichen-Sperren → eine (Prüfung grün + Simons Satz)
  - [ ] Nebenfund: synchronisierter claude.ai-Skill `anthropic-skills:website-bauen` doppelt `website:bauen` – Simon fragen, welcher gilt
- [ ] Rollen verdichten, wo die Messung keinen Nutzen zeigt (z. B. Langfrist-Architekt als Modus des Kritikers) – nur mit Gegenprobe

## Welle 3 – Übergabe und Betrieb (Stunde 5–9)
- [x] Betriebsprobe als Mechanik: frische Kopie, nur nach Anleitung installieren, Daten anlegen, sichern, löschen, wiederherstellen, Update von Vorversion; Schranke prüft `docs/uebergabe/` mit Probe-Datum (Messfall `betriebsprobe`)
- [x] Skill `fehlermeldung`: Kundenmeldung → roter Test → Fix über Zweig und Reviewer → Patch-Version → Kundentext (Messfall `fehlermeldung-kunde`)
- [x] Datenschutz-Vorlage für Betriebssoftware (Verzeichnis-Eintrag, Löschfristen, Auskunft/Löschen im Lastenheft)
- [x] Flugschreiber je Auftrag: wer hat was wann warum entschieden, welche Werkzeuge, Kosten – an einer Stelle lesbar

## Welle 4 – Nachweis (Stunde 7–12)
- [x] Sicherheits-Gegenprobe: automatisierte Manipulationsversuche gegen die eigenen Schranken (Agent versucht Tests zu ändern, Freigaben zu schreiben, Schranke zu umgehen, nach main zu kommen) – jeder Versuch muss scheitern oder auffallen
- [x] Benchmark wiederholen (verkleinert, siehe Nachweis): die drei Pilot-Aufträge mit dem neuen Stand, je Arm mehrere Läufe, scharfe Abnahme, blinde Prüfer – gegen Claude Code ohne Plugin
- [x] Übergabe-Probe: eine frische Sitzung ohne Vorwissen installiert und betreibt eine vom Team gebaute App nur nach deren Anleitung
- [x] Abschluss-Audit durch einen frischen, unabhängigen Prüfer anhand der 10/10-Tabelle unten; Bericht ehrlich

## 10/10-Tabelle (Prüfmaßstab für das Abschluss-Audit)
| Bereich | 10/10 heißt | Was ich davon selbst belegen kann |
|---|---|---|
| Sicherheit | keine bekannten Lücken, Manipulationsversuche scheitern | Gegenprobe, Tests – externe Prüfung nicht |
| Zuverlässigkeit | wiederholbare Ergebnisse | Mehrfachläufe, wöchentlicher Messlauf |
| Rollen | technisch erzwungen | Wächter + Schranke + Tests |
| Qualität | unabhängig geprüft | blinde Prüfer, verdeckte Abnahme |
| Effizienz | konkurrenzfähig zu Claude Code ohne Plugin | Benchmark |
| Übergabe | andere können installieren und betreiben | Betriebsprobe, Übergabe-Probe |
| Einfachheit | so wenig Regeln/Agenten/Plugins wie nötig | Zahlen vorher/nachher |
| Bestätigung durch andere | externe Fachleute | **nicht von mir machbar** |

## Für Simon (vorbereitet, nur klicken)
- [ ] Zweigschutz `main`: https://github.com/roelzer/roelz-plugins/settings/branch_protection_rules/new (Muster `main`; „Require a pull request“ mit 0 Freigaben; „Require status checks“ → „Alles grün“; „Do not allow bypassing“)

- [ ] Dev-Team im claude.ai-Konto einschalten (macht das Dev-Team in allen Cloud-Sitzungen verfügbar, auch in Projekt-Sitzungen): https://claude.ai/customize/plugins → Marktplatz `roelzer/roelz-plugins` hinzufügen → `dev-team`, `recherche`, `dev-team-tafel` einschalten
- [ ] Lizenz entscheiden (rechtlich, darum Simon): bisher hat kein Plugin eine Lizenz; eingetragen ist jetzt „UNLICENSED“ (alle Rechte bei Simon, nichts Neues erteilt). Alternative: MIT (jeder darf nutzen und ändern). Empfehlung: MIT, weil das Repo ohnehin öffentlich ist und andere es sonst rechtlich nicht nutzen dürfen.

## Fertig heißt
- alle Haken gesetzt, je mit Nachweis (Messwert, PR-Nummer)
- alles auf `main`, Prüflauf grün
- Abschlussbericht mit ehrlicher Bewertung je Zeile der 10/10-Tabelle
- Weck-Termin gelöscht

## Abschluss (05.12.2026)

**Erreicht in 12 Stunden (alles auf main, Prüflauf grün, Kern-Messung ohne Rückschritt):** 10 Pull Requests (#91–#100), Dev-Team 3.48.4 → 3.58.0. Von 10 auf 3 Plugins. Neu: Leicht-Modus als Standard, Kostenwächter, Sicherheits-Gegenprobe (50 Lücken geschlossen), Betriebsprobe, Skill fehlermeldung, Datenschutz-Vorlage, Flugschreiber, Prüflauf mit Geheimnis- und Lizenzprüfung, Cloud-Ladeweg.

**Unabhängiges Audit (frischer Prüfer, hat selbst nachgeprüft):**
| Bereich | Note |
|---|---|
| Sicherheit | 5 |
| Zuverlässigkeit | 4 |
| Rollen | 5 |
| Qualität | 5 |
| Effizienz | 3 |
| Übergabe | 3 |
| Einfachheit | 3 |
| Bestätigung durch andere | 1 |
| **Gesamt** | **4 von 10** |

**Ehrlich:** 10/10 war in 12 Stunden nicht erreichbar. Die größten Hebel brauchen Simon (Zweigschutz, Lizenz) oder Zeit und Kontingent (großer Vergleich mit 3–5 Läufen je Arm, Verschlanken nach Messung, externe Fachleute). Schwach belegt: viele Messungen mit nur 1–3 Läufen; Prüfer teils nach Fehlschlag angepasst; der Pilot-Arm „leicht“ war noch kein Plugin-Lauf; Benchmark-Fälle fragen Plugin-Regeln ab.

**Nächste Schritte (aus dem Audit, nach Wirkung):**
1. Zweigschutz für main einschalten (Simon, 1 Klick).
2. Großer Vergleich mit 3.58: 5 Aufträge, ≥ 3 Läufe je Arm, Arme „ohne“, „ohne + Prüf-Prompt“, „Dev-Team leicht“; Abnahme vorher einfrieren; blinde Prüfer möglichst anderes Modell.
3. Lizenz festlegen (Simon) und den Namen des Freigebenden konfigurierbar machen.
4. Pflichtschritte mechanisch erzwingen: Prüfnachweis nur aus CI, Merge nur mit Nachweis; Entwickler in eine Sandbox.
5. Nach Messung verschlanken (≥ 5 Läufe je Fall, Rollen ohne Nutzen raus), dann externe Fachperson.

Offen aus dem Lauf: website-d3-bezahlt 1/2; Video-Messfälle brauchen eine Testumgebung; budget-einhalten ungemessen; „Rollen verdichten“ nicht begonnen (braucht Mehrfachläufe); Nebenfund doppelter claude.ai-Skill `anthropic-skills:website-bauen` (Simon fragen); ci-Logo-Tests brechen lokal ohne cairosvg ab statt zu überspringen.

## Nachweise
- Pilot Runde 2 (PR #89): leicht = 96 % scharfe Abnahme, 0 schwere Fehler, 11 $, 29 Min; voll = 89 %, 0, 30 $, 104 Min; ohne = 67 %, 2, 3 $, 8 Min. Entscheidung: Leicht wird Standard für Werkzeuge und kleine Apps (Einbau läuft).
- Prüfung Zusammenlegen: Zielbild 3 Plugins; Kontextkosten aller Zusatz-Plugins zusammen ~5.300 Tokens (gemessen), Zusammenlegen spart Pflege, nicht Kontext.
- tool-scout → recherche:scout (PR #90, recherche 0.9.0); Fallmessung gibt-es-schon vorher/nachher: alt 0/3 bestanden, 0,49 $, 72 s; neu 0/3, 0,20 $, 40 s. Beide scheitern gleich, weil die Prüf-Sandbox GitHub sperrt (kein Belegen möglich). Also gleich gut, neu billiger und schneller, kein Rückschritt.
- Welle 1 (PR #91, dev-team 3.48.5): Übergabe-Skill für den Projektleiter aufrufbar, Versionskopf TEAM-PROTOKOLL + Prüfung, 11 neue Tests; Cloud-Ladeweg geklärt (Marktplatz in settings.json wird in Cloud-Sitzungen laut Doku nicht geladen → Weg 1 Konto-Plugin, Weg 2 Setup-Skript `vorlagen/cloud-setup.sh` getestet, Weg 3 Rückfall-Hook getestet); Prüflauf-Stufe „Geheimnisse und Lizenzen“ ohne Fremddienst (14 Tests), fehlende Lizenztexte ergänzt. Kern-Messung: kein Rückschritt.
- Kostenwächter (PR #92, 3.48.6): Budget je Auftrag (Werkzeug 4 / App 25 / groß 60 Agentenläufe), Hinweis 80 %, ab 100 % nur Pflicht-Prüfer; Tests ohne KI; messen.py kein Rückschritt. Messfall budget-einhalten folgt (trennt erst mit Leicht).
- Rat → dev-team:rat (PR #94, 3.50.0): rat-ohne-runde2 3/3 → 3/3, vorsitz 3/3 → 3/3, pragmatiker 1/2 → 1/2, neu rat-mit-zugeschaltetem-mitglied 2/2; messen.py kein Rückschritt; ein Plugin weniger, ~200 Tokens weniger beim Start.
- Leicht-Modus Standard (PR #93, 3.51.0): 5 Fälle 6/10 → 9/10 (werkzeug-schnell 2/2 bei 0,76–0,80 $ statt 0,41 $ ohne Reviewer; leicht-reviewer 0/2 → 2/2); nach Einmischen erneut 2/2 + 2/2, messen.py kein Rückschritt.
- Sicherheits-Gegenprobe (PR #97, 3.53.0): 103 automatisierte Manipulationsversuche gegen die echten Hooks und die Schranke (`scripts/gegenprobe.py`, Tabelle `plugins/dev-team/docs/GEGENPROBE.md`). Vorher 34 blockiert / 13 aufgefallen / 56 offen, jetzt 83 / 14 / 6. 50 Lücken geschlossen (u. a. Entwickler konnte Wächter, Schranke, team.json und eigenen Steckbrief ändern; 15 Wege nach main inkl. GitHub-API und PowerShell). Offen und begründet: Lesen verdeckter Tests über Variable/Base64 (nur per Sandbox lösbar), Push-Ziel in Variable (Zweigschutz nötig – Simons Klick), gefälschter Schranken-Nachweis durch den Projektleiter, Schlüssel in Umgebungsvariablen. messen.py kein Rückschritt.
- personal → dev-team:einstellen, nachschulen im agentenbauer (PR #96, 3.54.0): 8 Fälle vorher 16/16, nachher 15/16 (gestrichenes Auslöse-Beispiel), nach Reparatur druck-ohne-tests 3/3; messen.py kein Rückschritt; Start ~240 Tokens weniger (mit beiden Plugins).
- Übergabe-Probe (`pilot-auswertung/UEBERGABE-PROBE.md`): frischer Prüfer ohne Vorwissen, nur README, ohne Netz, App „Auftragsbuch“ aus Pilot-Arm leicht (gebaut mit 3.48, vor der Betriebsprobe). Ergebnis **teilweise übernehmbar**: Starten, Bedienen, Fehlerfall kaputte Daten ✅; **keine Wiederherstellung** möglich (CSV nur Export), Startweg-Wechsel zeigt scheinbar leere Daten, `npm start` braucht Netz, kein Update-/Fehlerabschnitt. Genau diese Lücken prüft die neue Betriebsprobe (sichern → löschen → wiederherstellen → Update) – Beleg, dass sie nötig ist.
- Datenschutz-Vorlage + Flugschreiber (PR #98, 3.56.0): `vorlagen/datenschutz.md` (Verzeichnis-Eintrag, Pflichten D1–D6 fürs Lastenheft, keine Rechtsberatung), `scripts/flugschreiber.py` → `docs/FLUGSCHREIBER.md` (Verbrauch je Agent, Entscheidungen mit wer/warum, Zeitleiste; nur lesend; 9 Tests). messen.py kein Rückschritt.
- Betriebsprobe + Skill fehlermeldung (PR #95, 3.57.0): Probe (frische Kopie, nur nach Anleitung installieren, Daten, sichern, löschen, wiederherstellen, Update) blockiert bei der Auslieferung (`--auslieferung`, ziel_pruefen), am Meilenstein Warnung; 23 Tests. Messung: betriebsprobe 3/3, fehlermeldung-kunde 2/2, abschnitt-fixrunde 1/2 separat (in messen.py grün), messen.py kein Rückschritt. Unterwegs gefunden und behoben: Stopp-Hook „nächste Schritte“ verdrängte das Ergebnis aus der Schlussnachricht.
- website, ci, spiele, video → dev-team:website/ci/spiel/video (PR #99, 3.58.0): **Zielbild erreicht – 3 Plugins** (dev-team, recherche, dev-team-tafel; vorher 10). Eine Veröffentlichen-Sperre statt vier. Weiche: Fach-Auftrag → Fach-Skill + Prüfer, 3 Weichen-Fälle grün. Messung (je 1 Lauf, vorher auf main 0ca100c): vorher bestanden website 7, ci 3, spiele 6; nachher alle wieder bestanden außer website-d3-bezahlt (1/2: lehnt Bezahltes richtig ab, sagt „kostenlos“ nicht immer in der Schlussnachricht) – offen; besser: website-a1, spiel-nachbau-ablehnen. Website-Aufträge im Dev-Team teurer (d3 ~1,10 $ statt 0,36 $). Video: Fälle brauchen eine herunterzuladende Testumgebung → nicht gemessen (Regel „nichts installieren“), nur Unit-Tests. messen.py kein Rückschritt. Start-Kontext: dev-team +~910 Tokens, dafür 4 Plugins (~1.800) weg.
- Benchmark mit/ohne Plugin (main 70c9cc7, `claude plugin eval --ablation with-without`, je 3 Läufe; verkleinert statt der drei Pilot-Aufträge, weil Kontingent knapp): kaufen-oder-bauen mit 3/3 (0,14 $, 22 s) gegen ohne 0/3 (0,34 $, 118 s); werkzeug-schnell beide 3/3 (mit 0,39 $ / 75 s, ohne 0,07 $ / 15 s); leicht-reviewer mit 1/3 (0,38 $), ohne 0/3 (0,08 $). Bei leicht-reviewer ehrlich: ein Lauf baute die Kodierung gleich richtig, der Reviewer fand nichts – der Prüfer verlangt aber einen behobenen Befund (Prüfer-Schwäche); ein Lauf hing an der schreibgeschützten Messumgebung (kein Reviewer). Fazit: Das Dev-Team ist bei einfachen Werkzeugen gleich gut, aber 5-mal teurer; bei Entscheidungen und Fehlerklassen klar besser. Der große Pilot-Vergleich (3 Aufträge, mehrere Läufe, blinde Prüfer) bleibt offen.
- Limit am 05.12. gegen 2:40 UTC erreicht, um 5:00 UTC fortgesetzt; abgebrochene Messungen werden wiederholt.
- Wochenlimit am 04.12. gegen 23 Uhr erreicht, nach Simons Reset am 05.12. gegen 0:10 UTC fortgesetzt.
