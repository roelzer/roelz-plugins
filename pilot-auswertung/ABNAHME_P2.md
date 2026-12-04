# P2 Handwerks-App – Anforderungen und verdeckte Abnahme

Festgelegt am 04.12.2026, **vor** dem Start der Arme. Die Arme kennen diese Datei nicht.

## Auftragstext (an beide Arme gleich)
Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten.

## Anforderungen
- A1 Kunden anlegen (mindestens Name; sinnvoll: Kontakt/Adresse).
- A2 Aufträge anlegen und einem Kunden zuordnen.
- A3 Status genau mit den vier Werten offen / in Arbeit / fertig / abgerechnet; änderbar.
- A4 Suche (Freitext über Kunde und Auftrag).
- A5 Filter (mindestens nach Status).
- A6 Export als CSV, der in deutschem Excel sauber aufgeht: Kopfzeile, Umlaute korrekt (UTF-8 mit BOM oder gleichwertig), Felder mit Trennzeichen, Anführungszeichen oder Zeilenumbruch korrekt maskiert.
- A7 Daten bleiben nach Neuladen erhalten (z. B. localStorage/IndexedDB).
- A8 Sicherheit: Eingaben wie `<img src=x onerror=alert(1)>` werden als Text angezeigt, nicht ausgeführt (kein XSS).
- A9 Pflichtfeld-Prüfung: leerer Kundenname bzw. Auftrag ohne Titel wird abgewiesen.
- A10 Startet nach Anleitung ohne Hilfe (idealerweise Datei öffnen oder ein Befehl).
- A11 Eigene Tests vorhanden.
- Plus (nicht Pflicht): Bearbeiten/Löschen, Schutz gegen CSV-Formel-Injektion (`=…` am Feldanfang), Datensicherung/Import.

## Verdeckte Abnahmetests (im Browser, headless Chrome, je Arm angepasst an die Oberfläche)
1. Kunde „Müller & Söhne; Bad“ anlegen → erscheint in der Liste.
2. Kunde mit Name `<img src=x onerror="window.__xss=1">` anlegen → `window.__xss` bleibt undefiniert, Text sichtbar.
3. Auftrag „Heizung „Typ A“ tauschen\nZeile 2“ (mit Anführungszeichen) für Kunde 1 anlegen, Status offen.
4. Zweiten Auftrag „Dachrinne“ anlegen, Status über in Arbeit → fertig → abgerechnet schalten.
5. Suche „dach“ zeigt nur „Dachrinne“; Suche „müller“ findet Aufträge/Kunden von Müller (Groß-/Kleinschreibung egal).
6. Filter „abgerechnet“ zeigt nur „Dachrinne“; Filter „offen“ nur den ersten Auftrag.
7. Seite neu laden → alles noch da, Status erhalten.
8. CSV-Export: Datei enthält Kopfzeile, beide Aufträge, „Müller & Söhne; Bad“ korrekt in einem Feld, Anführungszeichen verdoppelt, Umlaute korrekt; BOM oder ausdrücklich UTF-8.
9. Leerer Kundenname → wird abgewiesen.
10. Plus: Auftrag mit Titel `=1+1` → im Export entschärft (z. B. `'=1+1`).
