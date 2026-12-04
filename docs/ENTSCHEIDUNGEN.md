# Entscheidungen

Simon war nicht erreichbar („entscheide selbst“). Der Projektleiter hat am 04.12.2026 nach Empfehlung entschieden:

| # | Frage | Entscheidung | Grund |
|---|---|---|---|
| E1 | Skript oder Browser-Werkzeug? | Beides mit derselben Kernlogik: `stundenzettel.html` (Doppelklick, offline) und `node stundenzettel.mjs` | Fachanwender wollen eine Datei zum Öffnen; Kommandozeile für Automatisierung. Eine Kernlogik, also keine abweichenden Ergebnisse. |
| E2 | HTML ohne Server? | Kernlogik wird beim Bauen in die HTML eingebettet (`node werkzeug/bauen.mjs`); ein Test prüft, dass die HTML aktuell ist | ES-Module laden bei `file://` im Browser nicht. |
| E3 | Überstunden-Grundlage | Je Kalendertag über 8:00 h, Tage einzeln, kein Ausgleich mit kürzeren Tagen | So steht es im Auftrag („über 8 h/Tag“). |
| E4 | Ende vor Beginn | Nachtschicht über Mitternacht, zählt komplett zum Datum der Zeile (auch Wochenende und Monat) | Die übliche Praxis in Stundenzetteln. Eine Aufteilung nach Kalendertag wäre eine eigene Fachregel. |
| E5 | Leere Pause | fehlerhaft (nicht 0) | Lieber sichtbar machen, als still eine fehlende Angabe zu ergänzen. |
| E6 | Überschneidende Zeiten desselben Mitarbeiters | spätere Zeile ist fehlerhaft, frühere zählt | Doppelte Erfassung würde sonst Überstunden aufblähen. Angrenzend (16:00/16:00) ist erlaubt. |
| E7 | Feiertage, gesetzliche Pausen (ArbZG) | nicht Teil dieses Auftrags | Nicht verlangt; als nächster Schritt vorgeschlagen. |
| E8 | Kodierung | UTF-8; das Browser-Werkzeug liest bei kaputten Umlauten neu als Windows-1252 (Excel-Export) | Excel speichert CSV oft so. |
