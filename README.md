# Pilot P2

## Auftrag

Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten.

## Auftragsbuch – Start

Einfach `index.html` im Browser öffnen (Doppelklick genügt, kein Server und keine Installation nötig).

- **Kunden** und **Aufträge** anlegen, bearbeiten, löschen; Auftrag direkt mit neuem Kunden anlegen
- **Status**: Offen / In Arbeit / Fertig / Abgerechnet – direkt in der Liste umstellbar
- **Suche** (über Titel, Kunde, Ort, Beschreibung …), **Filter** nach Status und Kunde, Sortierung per Klick auf Spaltenkopf
- **CSV-Export** der aktuell gefilterten Aufträge bzw. Kunden (Semikolon, UTF-8 – öffnet direkt in Excel)
- Daten liegen im **localStorage** des Browsers und bleiben nach Neuladen erhalten
- **Sichern / Einspielen** als JSON-Datei – empfohlen, da Browserdaten beim Löschen des Verlaufs verloren gehen und nur auf diesem Gerät/Browser liegen

Dateien: `index.html`, `style.css`, `app.js` (reines HTML/JS, keine Abhängigkeiten).
