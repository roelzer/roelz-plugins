# Auftragsbuch – Kunden und Aufträge für kleine Handwerksbetriebe

Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen / in Arbeit / fertig / abgerechnet), Suche, Filter, CSV-Export für Excel. Die Daten bleiben nach Neuladen erhalten.

## Starten
- **Einfach:** `app/index.html` doppelklicken. Es öffnet sich im Browser (Chrome, Edge, Firefox). Nichts installieren, kein Internet nötig.
- **Alternativ über einen kleinen Webserver:** `npm start`, dann http://localhost:8080 öffnen.

## Bedienung
- **Kunden** (Reiter „Kunden“): „Neuer Kunde“ – nur der Name ist Pflicht. Bei jedem Kunden: „Aufträge“ zeigt seine Aufträge, „+ Auftrag“ legt direkt einen an.
- **Aufträge:** „Neuer Auftrag“ – Kunde und Titel sind Pflicht, die Nummer (z. B. `2026-001`) wird automatisch vergeben. Den Status ändern Sie direkt in der Liste über das farbige Feld.
- **Überblick:** Die vier Kacheln oben zeigen Anzahl und Summe je Status – ein Klick filtert danach. „Fertig“ zeigt, was noch abzurechnen ist. Überschrittene Termine offener Aufträge sind rot.
- **Suche und Filter:** Suchfeld (Taste `/`) durchsucht Nummer, Titel, Beschreibung, Kundenname und Ort; dazu Filter nach Status und Kunde.
- **CSV:** exportiert genau die gerade angezeigte Liste (Aufträge oder Kunden), öffnet sich in Excel direkt richtig.
- **Sichern / Wiederherstellen:** Die Daten liegen im Browser dieses Geräts. Bitte regelmäßig „Sichern“ (Datei aufbewahren) – wird der Browserverlauf samt Websitedaten gelöscht, holt „Wiederherstellen“ alles zurück.

## Wichtig zu wissen
- Die Daten liegen nur auf diesem Gerät und in diesem Browser – nicht in der Cloud, kein Abgleich zwischen Geräten.
- Im privaten/Inkognito-Fenster werden Daten beim Schließen gelöscht.

## Entwicklung
- Tests: `npm test` (Logik und Ende-zu-Ende mit Playwright), Prüfung: `npm run lint`
- Aufbau: `app/logik.js` (reine Logik, getestet), `app/app.js` (Oberfläche), `app/styles.css`
- Unterlagen: `docs/lastenheft.md`, `docs/SCHNITTSTELLE.md`, `docs/ENTSCHEIDUNGEN.md`
