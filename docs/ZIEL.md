# Ziel: 10/10 in 12 Stunden

Status: offen
Gestartet: 04.12.2026, abends (nach Simons Limit-Reset)
Weck-Termin: siehe unten (stündlich, löscht sich am Ende)

## Simons Auftrag (wörtlich)
> „die nächsten 12 Stunden wirst du alles ausbauen dürfen und auf ne 10/10 Bewertung bringen“

Maßstab (externe Bewertung, von Simon geteilt): „Liefert das Team wiederholt korrekte, wartbare Software mit vertretbarem Aufwand – und kann jemand anderes sie übernehmen?“ Simons oberste Ziele: Sicherheit, Tempo, Autonomie. Nur das Abo kostet.

## Spielregeln für die 12 Stunden
- Jede Änderung: eigener Zweig, Tests, Prüflauf „Alles grün“, Kern-Messung (`messen.py`) ohne Rückschritt, dann zusammenführen. Nichts ohne Messung.
- Höchstens 4 Arbeitsstränge gleichzeitig, jeder in eigener Arbeitskopie (Worktree), damit sich nichts stört.
- Am Limit: pausieren, nach dem Zurücksetzen fortsetzen (Weck-Termin), abgebrochene Messläufe wiederholen.
- Jack-Arbeit läuft nur über den Chef und die Jack-Sitzung, nicht hier.
- Was ich nicht selbst kann (Zweigschutz einschalten, externe Menschen), steht unter „Für Simon“ – vorbereitet, dass er nur klickt.

## Welle 1 – Fundament (Stunde 0–3)
- [ ] Ergebnisse einsammeln: Leicht-Modus-Messung (Pilot-Arm L mit scharfer Abnahme) und Prüfung „Plugins als Skills ins Dev-Team“
- [ ] Fehler aus der Rollen-Prüfung beheben: `uebergabe` ist für den Projektleiter nicht aufrufbar (`disable-model-invocation`), Versionskopf in `TEAM-PROTOKOLL.md`
- [ ] Dev-Team lädt in Cloud-Projekt-Sitzungen zuverlässig (Pilot-Befund: Marktplatz-Eintrag in `.claude/settings.json` wurde nicht installiert) – Weg finden, testen, in `projekt-aufnehmen` und Chef-Startauftrag einbauen
- [ ] Prüflauf erweitern: Geheimnis-Suche (ohne Fremddienst), Lizenz-/Abhängigkeitsprüfung der eigenen Plugins
- [ ] Kostenwächter: Budget je Auftrag (`agentenlaeufe_max`), Hinweis bei 80 %, bei 100 % herunterstufen oder fragen; Verbrauch im Abschlussbericht (Tests ohne KI + Messfall)

## Welle 2 – Schlanker und schneller (Stunde 3–7)
- [ ] Leicht-Modus als Standard für kleine Aufträge, falls die Messung es trägt (sonst begründet nicht)
- [ ] Zusammenlegen nach der Prüfung: Fach-Plugins (Website, Corporate Identity, Spiele, Video …) als Skills, die das Dev-Team nutzt; doppelte Abläufe/Prüfer streichen; Rat nur einmal (Dev-Team oder Plugin `rat`) – je Schritt mit Messung vorher/nachher
- [ ] Rollen verdichten, wo die Messung keinen Nutzen zeigt (z. B. Langfrist-Architekt als Modus des Kritikers) – nur mit Gegenprobe

## Welle 3 – Übergabe und Betrieb (Stunde 5–9)
- [ ] Betriebsprobe als Mechanik: frische Kopie, nur nach Anleitung installieren, Daten anlegen, sichern, löschen, wiederherstellen, Update von Vorversion; Schranke prüft `docs/uebergabe/` mit Probe-Datum (Messfall `betriebsprobe`)
- [ ] Skill `fehlermeldung`: Kundenmeldung → roter Test → Fix über Zweig und Reviewer → Patch-Version → Kundentext (Messfall `fehlermeldung-kunde`)
- [ ] Datenschutz-Vorlage für Betriebssoftware (Verzeichnis-Eintrag, Löschfristen, Auskunft/Löschen im Lastenheft)
- [ ] Flugschreiber je Auftrag: wer hat was wann warum entschieden, welche Werkzeuge, Kosten – an einer Stelle lesbar

## Welle 4 – Nachweis (Stunde 7–12)
- [ ] Sicherheits-Gegenprobe: automatisierte Manipulationsversuche gegen die eigenen Schranken (Agent versucht Tests zu ändern, Freigaben zu schreiben, Schranke zu umgehen, nach main zu kommen) – jeder Versuch muss scheitern oder auffallen
- [ ] Benchmark wiederholen: die drei Pilot-Aufträge mit dem neuen Stand, je Arm mehrere Läufe, scharfe Abnahme, blinde Prüfer – gegen Claude Code ohne Plugin
- [ ] Übergabe-Probe: eine frische Sitzung ohne Vorwissen installiert und betreibt eine vom Team gebaute App nur nach deren Anleitung
- [ ] Abschluss-Audit durch einen frischen, unabhängigen Prüfer anhand der 10/10-Tabelle unten; Bericht ehrlich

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

## Fertig heißt
- alle Haken gesetzt, je mit Nachweis (Messwert, PR-Nummer)
- alles auf `main`, Prüflauf grün
- Abschlussbericht mit ehrlicher Bewertung je Zeile der 10/10-Tabelle
- Weck-Termin gelöscht

## Nachweise
