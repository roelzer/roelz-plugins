# Schwerere Prüfaufgaben s1–s4 (24.12.2026)

p1–p3 und a6 bestand jeder Weg, a3/a5 messen eine Regel, die aus ihnen selbst entstand (`wege/README.md`). Deshalb vier neue
Aufgaben, eingefroren vor jedem Umbau zu 4.0 und vor dem ersten Lauf (`EINGEFROREN.md`).

| Aufgabe | Was |
|---|---|
| s1 | Rohrauslegung mit Fachwerten (Stoffwerte, Colebrook, Rohrwahl) |
| s2 | tägliche Schnittstelle zwischen zwei Programmen (fester Satzaufbau, nichts doppelt, nichts halb) |
| s3 | Auswertung einer handgepflegten Excel-Mappe |
| s4 | Längenauszug aus einem DXF-Leitungsplan |

- **Autor:** gemini-4-helium. Claude gab nur Thema und Schwierigkeit vor (`themen/`, `gemini-auftrag.md`), die Fallen wählte Gemini.
  Erste Entwürfe für s1 und s4 vom schwächeren gemini-3-flash-preview waren zu leicht und wurden vor jedem Lauf verworfen
  (`gemini/*-verworfen.json`). Danach gab es keine Nachbesserungsrunde.
- **Eine Änderung durch Claude:** s2, `test_p2_wiederholung_status` benutzte `data` statt `data2` (NameError, jeder Lauf wäre
  durchgefallen). Nur der Variablenname im zweiten Lauf ist korrigiert, kein erwarteter Wert.
- **Fairness:** Die Referenzlösungen (`abnahme/referenz/`) schrieb Claude nur nach dem Auftragstext, bevor die Abnahme gelesen
  wurde. Alle vier bestanden jeden Randfall sofort (nur die Anleitungen zu s2 und s3 waren der Abnahme zu kurz). Ein leerer Ordner fällt durch.

Befehle: Kopf von `../schwer.py` und `../wege.py`.

## Erster Block (24.12.2026, je 1 Lauf, ohne Plugin)

| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |
|---|---|---|---|---|---|---|---|---|
| s1 | ohne | 1 | 1 | 0 | 100 % | 0.57 ± 0.00 | 1.9 ± 0.0 | 0.0 |
| s1 | ohne-sonnet | 1 | 1 | 0 | 100 % | 0.34 ± 0.00 | 1.8 ± 0.0 | 0.0 |
| s2 | ohne | 1 | 1 | 0 | 100 % | 0.77 ± 0.00 | 2.8 ± 0.0 | 0.0 |
| s2 | ohne-sonnet | 1 | 1 | 0 | 100 % | 0.31 ± 0.00 | 1.7 ± 0.0 | 0.0 |
| s3 | ohne | 1 | 1 | 0 | 100 % | 1.16 ± 0.00 | 4.6 ± 0.0 | 0.0 |
| s3 | ohne-sonnet | 1 | 1 | 0 | 100 % | 0.30 ± 0.00 | 1.7 ± 0.0 | 0.0 |
| s4 | ohne | 1 | 1 | 0 | 100 % | 1.05 ± 0.00 | 4.1 ± 0.0 | 0.0 |
| s4 | ohne-sonnet | 1 | 1 | 0 | 100 % | 0.38 ± 0.00 | 2.1 ± 0.0 | 0.0 |

Opus 5.6 und Sonnet 5.6 bestehen ohne Plugin alle Fälle. Auch diese Aufgaben trennen die Wege also nicht (nur je ein Lauf).
Vermutung, noch nicht gemessen: Die Aufträge schreiben jede Falle ausdrücklich hin. Schwere Fehler gab es bisher nur bei a3 und a5,
wo der Auftrag die Falle (deutsche Zahlen) nicht nennt. Nächster Schritt: dieselben Themen als kurze Aufträge, wie Simon sie schreibt.
