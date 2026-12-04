# Pilot P2 – Auftragsbuch

## Auftrag

Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten.

## Starten

Keine Installation nötig: **`app/index.html` im Browser öffnen** (Doppelklick genügt; getestet mit Chromium, also Chrome/Edge).

Falls ein Browser die Seite per Doppelklick nicht lädt (z. B. strengere `file://`-Regeln), über einen lokalen Webserver starten: `npm start` → http://localhost:8080

## Bedienung

1. **Kunden** → „+ Neuer Kunde“: Name (Pflicht), Telefon, E-Mail, Adresse, Notiz.
2. **Aufträge** → „+ Neuer Auftrag“ (oder in der Kundenliste „+ Auftrag“): Kunde, Titel (Pflicht), Beschreibung, Status, Datum, Betrag (z. B. `1.234,50`).
3. **Status** direkt in der Tabelle per Auswahlfeld ändern: Offen → In Arbeit → Fertig → Abgerechnet.
4. **Suche** findet in Titel, Beschreibung, Kundenname, Adresse, Telefon, E-Mail – ohne Rücksicht auf Groß-/Kleinschreibung und Akzente (`muller` findet „Müller“, `strasse` findet „Straße“). Mehrere Wörter müssen alle vorkommen.
5. **Filter** nach Status (Auswahlfeld oder Klick auf die Zähler-Chips) und Kunde.
6. **CSV exportieren** exportiert genau die aktuell gefilterte Liste. Format für deutsches Excel: Semikolon, UTF-8 mit BOM, Beträge mit Dezimalkomma, Datum TT.MM.JJJJ.

## Daten

- Gespeichert wird im `localStorage` des Browsers (Schlüssel `handwerk-auftraege-v1`). Die Daten bleiben nach Neuladen erhalten, aber **nur in diesem Browser auf diesem Gerät**. Browserdaten löschen = Daten weg → regelmäßig CSV exportieren.
- Kunden mit Aufträgen können nicht gelöscht werden (erst Aufträge löschen).
- Sind gespeicherte Daten beschädigt oder nur teilweise lesbar, sichert die App den Originalinhalt unter `handwerk-auftraege-v1-defekt-<Zeit>` und bietet „Rohdaten herunterladen“ an. Ist keine Sicherung möglich (Speicher voll), läuft sie im **Nur-Lese-Modus** und überschreibt nichts.
- Änderungen in einem zweiten Tab werden automatisch übernommen. Wurde ein Datensatz dort geändert, während er hier im Dialog offen ist, verweigert „Speichern“ mit Hinweis, statt die fremde Änderung zu überschreiben.
- Es werden höchstens 500 Zeilen angezeigt (Suche/Filter verfeinern); der CSV-Export enthält immer alle Treffer.

## Sicherheit

- Eingaben werden nur als Text ins DOM geschrieben (kein `innerHTML`); Content-Security-Policy ohne Inline-Skripte.
- CSV-Export: jedes Feld steht in Anführungszeichen; jede Zeile eines Felds, die mit `=`, `+`, `-`, `@` oder Tab beginnt, bekommt ein `'` vorangestellt. So entsteht auch dann keine Formel, wenn die Datei mit Komma oder Tab als Trenner geöffnet wird (geprüft mit LibreOffice).
- Kein Netzwerkzugriff, keine externen Bibliotheken.

## Bekannte Grenzen des CSV-Exports

- Der Formelschutz ist sichtbar: Telefonnummern wie `+49 171 …` und Aufzählungszeilen wie `- Fliesen` erscheinen in der Tabellenkalkulation mit vorangestelltem `'`. Das ist Absicht (Schutz vor Formel-Injection hat Vorrang).
- Beim Öffnen per Doppelklick wandelt die Tabellenkalkulation reine Ziffernfolgen in Zahlen um: führende Nullen bei Telefonnummern (`0171…`) gehen verloren, sehr lange Ziffernfolgen werden gerundet. Abhilfe: in Excel „Daten → Aus Text/CSV“ bzw. im LibreOffice-Importdialog die betroffenen Spalten als **Text** importieren.

## Tests

```
npm test          # Unit-Tests (Node ≥ 18) + Browser-Test (Playwright/Chromium, falls installiert)
npm run test:unit # nur Unit-Tests
```

## Aufbau

- `app/core.js` – Logik ohne DOM: Validierung, Speichern/Laden, Suche, Filter, CSV
- `app/ui.js` – Oberfläche
- `app/index.html`, `app/styles.css`
- `tests/` – Unit- und Ende-zu-Ende-Tests
