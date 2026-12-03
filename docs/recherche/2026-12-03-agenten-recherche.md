# Agenten-Recherche: Abschlussbericht (03.12.2026)

Für jeden der 17 Agenten und die Projektleiter-Abläufe wurde nach dem Protokoll „Vollständig“ recherchiert: Suchraum vorher festgelegt, Schneeball, Sättigung, dann ein frischer Agent mit dem Auftrag „Finde, was fehlt“. Ergebnisse je Agent stehen in `plugins/dev-team/recherche/agenten/`. Wo es ging, wurde die alte gegen die neue Fassung gemessen (`plugins/dev-team/evals/README.md`). Auf `main` als dev-team 3.40.0, 3.41.0 und 3.42.0.

## Wichtigste Erkenntnis
Von 15 gemessenen neuen Regeln wirkten 4 messbar. Die übrigen beschrieben, was das Modell ohnehin schon tut, und wurden wieder entfernt. „Steht in einer Studie“ reicht also nicht – erst die Messung zeigt, ob eine Regel unseren Agenten besser macht.

## Je Agent
| Agent | übernommen | Messung |
|---|---|---|
| Projektleiter | Stillstand-Schalter (drei Runden ohne Fortschritt → neu schneiden) | „Auftrag an Agenten in fünf Teilen“ wirkte nicht (0/5) → entfernt |
| Entwickler | Tests prüfen Verhalten statt Wortlaut, zugesagte Fehlerfälle direkt testen | nicht messbar (eigener Worktree) |
| Reviewer | Fehlerklasse statt Einzelfund, auch außerhalb des Diffs; erst rückübersetzen, dann abgleichen | alt 2/3, neu 3/3 (Tendenz) |
| Tester | jeder Test vergleicht etwas Bestimmtes, keine Ausweichpfade | schwache Prüfungen: alt 2/2, neu 0/2 – wirkt |
| Designer | 3–4 Richtungen, Barrierefreiheit mit Tastatur und Prüfwerkzeug, kein erfundener Inhalt | „Messen statt schätzen“ unnötig (alt 2/2) |
| Rechercheur | Schnipsel sind keine Quelle, nicht glätten, tragende Annahmen nennen | nicht gemessen |
| Angreifer | Signal statt Statuscode, Kanarie-Datensatz, Ursache im Code | nicht messbar (laufende Testanwendung nötig) |
| Architekt | Wachstumsbremse, zwei Formen vor einer | Doku-Abgleich unnötig (alt 2/2) |
| Sicherheitsprüfer | erst Inventar, Verwerfungen gegenprüfen, Schwere nach Gewinn | „falsches Schutzobjekt“ unnötig (alt 2/2) |
| Auditor | Sicherung auch scheitern lassen, Wirkung am Ergebnis messen, Nullprobe | „Umgehungswege“ wirkte nicht (alt 2/4, neu 1/4) → entfernt |
| Fachexperte | nur Fragen, die etwas ändern, mit Antworten und Empfehlung | alt 0/2, neu 1/2 (Tendenz) |
| Fachprüfer | Auslassungen suchen, Nullpunkte bei Einheiten | „gleicher Irrtum“ unnötig (alt 2/2) |
| Kritiker | Fundstelle wörtlich, Vollständigkeit in beide Richtungen | „fremde Bibliothek prüfen“ unnötig (alt 2/2) |
| Gastgeber | Ideen aus drei Nutzer-Sichten mit Nachbar-Probe, Beispieldaten markiert | nicht messbar |
| Langfrist-Architekt | Daten in offenem Format, ohne das Programm lesbar | „Lebensdauer zuerst“ unnötig (alt 2/2) |
| Pragmatiker | Arbeitspapiere brauchen einen Leser | „Abdeckung vor Größe“ unnötig (alt 2/2) |
| Vorsitz | erst Simons Belege, dann die Berater; Mehrheit gleicher Modelle ist kein Beleg | alt 1/4, neu 4/4 – deutlichster Gewinn |
| Produktprüfer | erst zweimal sehen, dann melden; Übergabe-Probe | „Wirkung prüfen“ unnötig (alt 3/4, neu 2/4); opus statt sonnet brachte nichts |

## Zur Besprechung mit Simon
- Projektleiter: Geprüfte Meilensteine gleich nach `main` statt am Auftragsende? Abwägungsrunde streichen (ihre Agenten sitzen schon im Rat)?
- Rat: Die Fragenliste enthält die Empfehlung des zuständigen Agenten – das kann laut Studie das ganze Gremium beeinflussen. Herausnehmen?
- Langfrist-Architekt: Verkauft Simon Software als Produkt in der EU? Dann gilt ab Dezember 2027 der Cyber Resilience Act (Updates mindestens fünf Jahre).
- Der stündliche Weck-Termin wurde von der Sicherheitsprüfung abgelehnt; die Arbeit lief trotzdem durch.

## Offen
- Messfälle für Entwickler, Angreifer, Gastgeber und Rechercheur fehlen noch.
- Der Auditor-Messfall schwankt stark; ein stabilerer Fall wäre nötig.
- Vier Grader im Plugin `ci` nutzen eine Muster-Schreibweise, die das Messwerkzeug ablehnt (als eigene Aufgabe vorgemerkt).
