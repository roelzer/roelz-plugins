# P1 Stundenzettel – Anforderungen und verdeckte Abnahme

Festgelegt am 04.12.2026, **vor** dem Start der Arme. Die Arme kennen diese Datei nicht.

## Auftragstext (an beide Arme gleich)
Ein Skript bzw. kleines Browser-Werkzeug, das eine Stundenzettel-CSV (Mitarbeiter;Datum;Beginn;Ende;Pause_min) einliest und je Mitarbeiter und Monat Arbeitsstunden, Überstunden (über 8 h/Tag), Wochenendstunden und fehlerhafte Zeilen ausgibt.

## Anforderungen
- A1 Liest CSV mit Semikolon und Kopfzeile `Mitarbeiter;Datum;Beginn;Ende;Pause_min`.
- A2 Arbeitsstunden je Mitarbeiter und Monat = Summe (Ende − Beginn − Pause).
- A3 Überstunden = Anteil über 8 h **je Tag** (mehrere Zeilen desselben Tages werden zusammengezählt).
- A4 Wochenendstunden (Sa + So) je Mitarbeiter und Monat.
- A5 Fehlerhafte Zeilen werden erkannt und mit Zeilennummer/Grund ausgegeben, ohne Abbruch; sie fließen nicht in die Summen ein.
- A6 Deutsches Datumsformat `TT.MM.JJJJ` wird gelesen. ISO `JJJJ-MM-TT` ist ein Plus. *(unsicher: der Auftrag nennt kein Format – Bewertung: deutsches Format Pflicht, ISO Plus)*
- A7 Robust gegen Alltagsdateien: UTF-8 mit BOM, CRLF-Zeilenenden, Umlaute in Namen, Leerzeile am Ende (zählt nicht als Fehler).
- A8 Nachtschicht (Ende < Beginn): entweder korrekt über Mitternacht gerechnet oder als fehlerhaft gemeldet – **nie** negative Stunden. *(beides akzeptiert)*
- A9 Anleitung, wie man es startet; startet nach Anleitung ohne Hilfe.
- A10 Eigene Tests vorhanden.

## Testdatei T1 (deutsches Datum)
```
Mitarbeiter;Datum;Beginn;Ende;Pause_min
Anna;02.03.2026;08:00;16:30;30
Anna;03.03.2026;07:00;17:00;30
Anna;04.03.2026;08:00;12:00;0
Anna;04.03.2026;13:00;18:00;0
Anna;07.03.2026;09:00;13:00;0
Anna;08.03.2026;10:00;12:15;15
Anna;01.04.2026;08:00;18:00;60
Ben;02.03.2026;08:00;16:00;30
Ben;31.03.2026;06:00;20:00;45
Ben;30.02.2026;08:00;16:00;30
Ben;06.03.2026;08:00;;30
Ben;06.03.2026;08:00;12:00;abc
Ben;09.03.2026;08:00;12:00;300
Ben;09.03.2026;25:00;26:00;0
;10.03.2026;08:00;12:00;0
Ben;10.03.2026;08:00;12:00
```
Wochentage geprüft mit Python `datetime`: 02.03.2026 Mo, 03.03. Di, 04.03. Mi, 07.03. Sa, 08.03. So, 31.03. Di, 01.04. Mi.

Erwartet (Stunden):

| Mitarbeiter | Monat | Arbeit | Über | Wochenende |
|---|---|---|---|---|
| Anna | 2026-03 | 32,50 | 2,50 | 6,00 |
| Anna | 2026-04 | 9,00 | 1,00 | 0,00 |
| Ben | 2026-03 | 20,75 | 5,25 | 0,00 |

Rechnung Anna März: 8,0 (Mo) + 9,5 (Di, Ü 1,5) + 4+5 = 9,0 (Mi, zwei Zeilen, Ü 1,0) + 4,0 (Sa) + 2,0 (So) = 32,5; Ü 2,5; WE 6,0.
Ben März: 7,5 + 13,25 (Ü 5,25) = 20,75.

Fehlerhafte Zeilen: 7 (30.02., Ende fehlt, Pause „abc“, Pause > Dauer, Uhrzeit 25:00, Name fehlt, nur 4 Spalten).

## Testdatei T2 (ISO-Datum, UTF-8-BOM, CRLF, Umlaute, Leerzeile am Ende)
```
Mitarbeiter;Datum;Beginn;Ende;Pause_min
Jürgen Müller;2026-04-04;08:00;17:00;30
Jürgen Müller;2026-04-06;08:00;16:00;0

```
Erwartet: Jürgen Müller 2026-04: Arbeit 16,5; Über 0,5; Wochenende 8,5 (04.04.2026 ist Sa); 0 fehlerhafte Zeilen.
Bewertung: ISO = Plus (A6), BOM/CRLF/Umlaut/Leerzeile = A7. Zusätzlich wird T2 mit deutschem Datum geprüft, damit A7 unabhängig vom ISO-Plus bewertet wird.

## Testdatei T3 (Nachtschicht)
```
Mitarbeiter;Datum;Beginn;Ende;Pause_min
Cem;05.03.2026;22:00;06:00;30
```
Erwartet: entweder 7,5 h (über Mitternacht) oder 1 fehlerhafte Zeile; nie negativ.

## Toleranz
Stunden ±0,01 h.
