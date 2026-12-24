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
- **Grenze:** Die Aufträge nennen viele Regeln ausdrücklich. Wie schwer sie wirklich sind, zeigen erst die Läufe.

Befehle: Kopf von `../schwer.py` und `../wege.py`.
