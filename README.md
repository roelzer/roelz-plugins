# Auftragsbuch – Kunden und Aufträge für kleine Handwerksbetriebe

Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen / in Arbeit / fertig / abgerechnet), Suche, Filter, CSV-Export für Excel. Die Daten bleiben nach Neuladen erhalten.

## Starten
- **Einfach:** `app/index.html` doppelklicken. Es öffnet sich im Browser (Chrome, Edge, Firefox). Nichts installieren, kein Internet nötig.
- **Alternativ über einen kleinen Webserver (empfohlen, wenn auf dem Rechner noch andere HTML-Dateien geöffnet werden):** `npm start`, dann http://127.0.0.1:8080 öffnen. Der Server ist nur auf diesem Rechner erreichbar.

## Bedienung
- **Kunden** (Reiter „Kunden“): „Neuer Kunde“ – nur der Name ist Pflicht. Bei jedem Kunden: „Aufträge“ zeigt seine Aufträge, „+ Auftrag“ legt direkt einen an.
- **Aufträge:** „Neuer Auftrag“ – Kunde und Titel sind Pflicht, die Nummer (z. B. `2026-001`) wird automatisch vergeben. Den Status ändern Sie direkt in der Liste über das farbige Feld.
- **Überblick:** Die vier Kacheln oben zeigen Anzahl und Summe je Status – ein Klick filtert danach. „Fertig“ zeigt, was noch abzurechnen ist. Überschrittene Termine offener Aufträge sind rot.
- **Suche und Filter:** Suchfeld (Taste `/`) durchsucht Nummer, Titel, Beschreibung, Kundenname und Ort; dazu Filter nach Status und Kunde.
- **CSV:** exportiert genau die gerade angezeigte Liste (Aufträge oder Kunden), öffnet sich in Excel direkt richtig.
- **Sichern / Wiederherstellen:** Die Daten liegen im Browser dieses Geräts. Bitte regelmäßig „Sichern“ (Datei aufbewahren) – wird der Browserverlauf samt Websitedaten gelöscht, holt „Wiederherstellen“ alles zurück.

## Wichtig zu wissen (Datenschutz)
- Die Daten liegen nur auf diesem Gerät und in diesem Browser – nicht in der Cloud, kein Abgleich zwischen Geräten, nichts wird ins Internet gesendet.
- Es gibt keinen Passwortschutz: Wer an den Rechner kommt, sieht die Kundendaten. Rechner mit eigenem Benutzerkonto und Sperre nutzen.
- Beim Start per Doppelklick teilen sich alle lokal geöffneten HTML-Dateien den Browserspeicher. Keine fremden HTML-Dateien im selben Browser öffnen – oder über `npm start` bzw. ein eigenes Browserprofil starten.
- Sicherungsdateien und CSV-Exporte enthalten die Kundendaten im Klartext: sicher aufbewahren, nicht per unverschlüsselter E-Mail verschicken. Ein gelöschter Kunde bleibt in alten Sicherungen enthalten.
- Waren gespeicherte Daten einmal beschädigt, legt die App eine Kopie im Browser ab. Endgültig entfernen: in den Browser-Einstellungen die Websitedaten dieser Seite löschen (vorher sichern!).
- Im privaten/Inkognito-Fenster werden Daten beim Schließen gelöscht – das kann die App nicht erkennen. Dort vor dem Schließen „Sichern“. Nur wenn der Browser das Speichern ganz verweigert (z. B. Speicher voll), warnt die App mit „Der Browser speichert gerade nicht“.

## Entwicklung
- Tests: `npm test` – Logik-, Abnahme- und Ende-zu-Ende-Tests (Playwright ist eingetragen; einmalig `npx playwright install chromium`), Prüfung: `npm run lint`
- Aufbau: `app/logik.js` (reine Logik, getestet), `app/app.js` (Oberfläche), `app/styles.css`
- Unterlagen: `docs/lastenheft.md`, `docs/SCHNITTSTELLE.md`, `docs/ENTSCHEIDUNGEN.md`
