# Pilot P2 – Auftragsbuch

## Auftrag

Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten.

## Starten

Keine Installation nötig: **`app/index.html` im Browser öffnen** (Doppelklick genügt; Chrome, Edge, Firefox, Safari).

Alternativ als lokaler Webserver: `npm start` → http://localhost:8080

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
- Sind gespeicherte Daten beschädigt, startet die App leer und sichert den alten Inhalt unter `handwerk-auftraege-v1-defekt-<Zeit>`.
- Änderungen in einem zweiten Tab werden automatisch übernommen.

## Sicherheit

- Eingaben werden nur als Text ins DOM geschrieben (kein `innerHTML`); Content-Security-Policy ohne Inline-Skripte.
- CSV-Export entschärft Formeln (`=`, `+`, `-`, `@`, Tab, CR am Anfang bekommen ein `'` vorangestellt).
- Kein Netzwerkzugriff, keine externen Bibliotheken.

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
