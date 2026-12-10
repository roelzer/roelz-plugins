# <<Projektname>>

Anleitung für KI-Assistenten und Programmier-Agenten, die dieses Projekt lesen oder daran arbeiten.
Die Projektkarte mit allen Eckdaten steht maschinenlesbar in `docs/ki/projekt.json`, die Übersicht aller Dokumente in `llms.txt`.

## Worum geht es
<<Ein bis zwei Sätze: Was macht die Software, für wen, welches Problem löst sie.>>

## Wo was steht
- `docs/ki/projekt.json` – Projektkarte: Zweck, Status, Fachbegriffe, Daten, Schnittstellen
- `llms.txt` – Inhaltsverzeichnis aller Dokumente für KI-Leser
- `docs/lastenheft.md` – Anforderungen
- `docs/ENTSCHEIDUNGEN.md` – warum etwas so gebaut ist

## Fragen beantworten
- Antworte aus den Dokumenten und der Projektkarte; nenne die Datei, aus der die Antwort stammt.
- Steht etwas nicht in den Dokumenten, sag das, statt zu raten.
- Zahlen, Grenzwerte und Fachregeln stehen nur in den genannten Dateien, nie aus dem Gedächtnis.

## Daten und Schnittstellen
- Daten nur über die Schnittstellen in der Projektkarte lesen (`schnittstellen`), standardmäßig nur lesend.
- Vertrauliche Daten (`daten[].vertraulich`) nur Berechtigten zeigen.

## Starten und testen
<<Befehle zum Starten und Testen, oder: „siehe .claude/dev-team.json“.>>
