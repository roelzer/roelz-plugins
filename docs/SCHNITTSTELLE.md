# Schnittstelle (fest vor dem Bauen)

## Dateien
- `app/index.html` – öffnet per Doppelklick (file://), keine Module, kein Build, keine fremden Server.
- `app/logik.js` – reine Logik, ohne DOM. Browser: `window.HWLogik`; Node: `module.exports` (`require('../app/logik.js')`).
- `app/app.js` – Oberfläche.
- Speicher: `localStorage`, Schlüssel `handwerk-auftraege:v1`, Wert = JSON des Zustands.

## Datenmodell
```
Zustand = { version: 1, naechsteNummer: { "<JJJJ>": <int> }, kunden: Kunde[], auftraege: Auftrag[] }
Kunde   = { id: string, name: string, telefon: string, email: string, adresse: string, notiz: string, angelegt: ISO-String }
Auftrag = { id: string, nummer: "JJJJ-NNN", kundeId: string, titel: string, beschreibung: string,
            status: "offen"|"in_arbeit"|"fertig"|"abgerechnet", termin: "" | "JJJJ-MM-TT",
            betragCent: null | int, angelegt: ISO-String, geaendert: ISO-String }
```

## HWLogik (alle Funktionen rein: geben einen NEUEN Zustand zurück, verändern die Eingabe nicht)
- `STATUS` = `["offen","in_arbeit","fertig","abgerechnet"]`, `STATUS_TEXT` = `{offen:"Offen", in_arbeit:"In Arbeit", fertig:"Fertig", abgerechnet:"Abgerechnet"}`
- `leererZustand()` → Zustand
- `kundeAnlegen(zustand, daten, jetzt?)` → `{ zustand, kunde }`; wirft `Error` mit deutscher Meldung, wenn `name` nach trim leer ist. Strings werden getrimmt.
- `kundeAendern(zustand, id, daten)` → zustand (wirft bei leerem Namen oder unbekannter id)
- `kundeLoeschen(zustand, id, { mitAuftraegen?: boolean })` → zustand; hat der Kunde Aufträge und `mitAuftraegen` ist nicht true → wirft Error; mit true werden seine Aufträge mitgelöscht.
- `auftraegeVonKunde(zustand, kundeId)` → Auftrag[]
- `auftragAnlegen(zustand, daten, jetzt?)` → `{ zustand, auftrag }`; Pflicht: `kundeId` (muss existieren), `titel`. `betrag` darf als Zahl (Euro) oder Text ("1.234,50", "99,9", "120") kommen und wird zu `betragCent`; leer → null; ungültig/negativ → Error. Nummer: `JJJJ-NNN` aus dem Jahr von `jetzt` (Date, Standard: jetzt), fortlaufend je Jahr, nie wiederverwendet (auch nach Löschen).
- `auftragAendern(zustand, id, daten, jetzt?)` → zustand
- `statusSetzen(zustand, id, status, jetzt?)` → zustand; unbekannter Status → Error
- `auftragLoeschen(zustand, id)` → zustand
- `auftraegeFiltern(zustand, { suche?, status?, kundeId? })` → Auftrag[] (neueste zuerst nach `angelegt`); `status` leer/"alle" = alle. Suche: Teilstring, ohne Groß/Klein, über nummer, titel, beschreibung, Kundenname, Kundenadresse; mehrere Wörter müssen alle vorkommen.
- `kundenFiltern(zustand, suche)` → Kunde[] (alphabetisch nach Name, deutsch); Suche über name, adresse, telefon, email.
- `betragText(betragCent)` → "1.234,50 €" bzw. "" bei null
- `csvAuftraege(zustand, auftraege)` → String: beginnt mit BOM `﻿`, Trenner `;`, Zeilenende `\r\n`, Kopfzeile `Nummer;Kunde;Titel;Beschreibung;Status;Termin;Betrag (EUR);Angelegt`; Status als STATUS_TEXT; Termin als TT.MM.JJJJ; Betrag als `1234,50` (ohne Tausenderpunkt, ohne €); Felder mit `;`, `"`, Zeilenumbruch in `"` mit verdoppelten `"`; Felder, die mit `=`, `+`, `-`, `@`, Tab oder CR beginnen, bekommen ein vorangestelltes `'` (Schutz gegen Formel-Einschleusung).
- `csvKunden(zustand, kunden)` → wie oben, Kopfzeile `Name;Telefon;E-Mail;Adresse;Notiz;Aufträge`
- `zustandLaden(text)` → `{ zustand, fehler }`: `null`/leer → leerer Zustand, fehler null; kaputtes JSON oder falsche Struktur → leerer Zustand und `fehler` = deutsche Meldung (nie werfen).
- `sicherungPruefen(text)` → `{ zustand }` oder wirft Error mit deutscher Meldung (für Wiederherstellen aus Datei).

## Oberfläche – feste Prüfmerkmale (data-testid)
- Reiter: `tab-auftraege`, `tab-kunden`
- Knöpfe: `neuer-auftrag`, `neuer-kunde`, `export-csv` (exportiert die aktuelle Ansicht), `sicherung-speichern`, `sicherung-laden` (input type=file)
- Suche: `suche` (gilt für den aktiven Reiter); Filter: `filter-status` (select, Werte `alle` + STATUS), `filter-kunde` (select, Werte `alle` + Kunden-id)
- Formular (Dialog): `formular`; Felder mit `name`-Attribut wie im Datenmodell (`name`, `telefon`, `email`, `adresse`, `notiz` bzw. `kundeId`, `titel`, `beschreibung`, `termin`, `betrag`); `speichern`, `abbrechen`; Fehlermeldung `formular-fehler`
- Liste: jede Auftragszeile `auftrag-zeile` mit `data-id`, darin `auftrag-nummer`, `auftrag-status` (select mit STATUS-Werten), `bearbeiten`, `loeschen`; jede Kundenzeile `kunde-zeile` mit `data-id`, darin `bearbeiten`, `loeschen`
- Bestätigungsdialog: `bestaetigen-ja`, `bestaetigen-nein`
- Meldung bei ungültiger Sicherungsdatei: `sicherung-fehler` (ergänzt 04.12.)
- Leerzustand: `leer-hinweis`; Speicherfehler-Hinweis: `speicher-fehler`
- Zähler der angezeigten Aufträge: `anzahl`
