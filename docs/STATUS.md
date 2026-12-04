# Status

**Auftrag:** Auftragsbuch für Handwerksbetrieb · **Zuletzt aktualisiert:** 04.12.2026, 15:10 UTC

> **Jetzt:** fertig – Abschlussbericht unten · **Phase:** Fertig (auf `pilot/p2-mit`, nicht auf main – Simons Vorgabe) · **Vorschau:** `app/index.html` doppelklicken · **Zuletzt fertig:** Nachprüfung N1–N3 behoben 🟢 · **Als Nächstes:** Simon prüft Entscheidungen und offene Fragen · **Fortschritt:** A1–A10 fertig, 134 Tests grün

**Arbeitsbranch:** pilot/p2-mit · **Auftragsbasis:** 5cf6813 · **Letzter grüner Stand:** 5390c0e, 134 Tests bestanden, 0 übersprungen, ESLint ohne Warnung, verdeckte Abnahmetests blind grün

## Abschlussbericht

**Was fertig ist:** Browser-App ohne Server und ohne Installation. Kunden und Aufträge anlegen, ändern, löschen (mit Warnung); automatische Auftragsnummer `JJJJ-NNN`; Status offen/in Arbeit/fertig/abgerechnet direkt in der Liste; Suche über Nummer, Titel, Kunde, Ort; Filter nach Status und Kunde; CSV-Export der angezeigten Liste für deutsches Excel; Daten bleiben im Browser; Sichern/Wiederherstellen als Datei; Hell/Dunkel, Handy und Desktop. Dazu Kennzahlen je Status („X € abzurechnen“), Überfällig-Etikett, Status-Kante.

**Starten:** `app/index.html` doppelklicken – oder `npm start` und http://127.0.0.1:8080. Tests: `npm install`, `npx playwright install chromium`, `npm test`.

| Anforderung | Stand | Beleg |
|---|---|---|
| A1 Kunden | ✅ | Abnahmetests A1 (Logik + Oberfläche) |
| A2 Aufträge, Nummer | ✅ | A2-Tests inkl. 400 Zufallsschritte, Nummer > 999 |
| A3 Status | ✅ | A3-Tests |
| A4 Suche | ✅ | A4-Tests (300 Zufallssuchen) |
| A5 Filter | ✅ | A5-Tests (400 Kombinationen) |
| A6 CSV | ✅ | A6-Tests (BOM, `;`, Maskierung, Formelschutz) |
| A7 Daten bleiben | ✅ | Neuladen, beschädigte Daten, Speicher voll |
| A8 Löschschutz | ✅ | A8-Tests |
| A9 Handy/Desktop, Hell/Dunkel | ✅ | 390/1440 px, Designer-Fotos und Video |
| A10 Sicherung | ✅ | Rundweg mit 200 Zufallsabläufen |

**Vom Projektleiter entschieden – bitte prüfen:** `docs/ENTSCHEIDUNGEN.md` (E1–E9, v. a. E1 ohne Server, E2 Browserspeicher + Sicherungsdatei, E7 Gestaltung). **Offene Fragen:** `docs/OFFENE_FRAGEN.md` (F1 gemeinsamer Browserspeicher unter file:// – Empfehlung lokaler Start-Server/PWA für echten Einsatz).

**Schranke:** alles grün außer zwei bekannten Fehlalarmen der Schranke (in `docs/LEKTIONEN_VORSCHLAEGE.md` gemeldet): `.claude/dev-team.json` gilt als „geändert“, weil sie in diesem Auftrag erst angelegt wurde; `const assert = require('node:assert/strict')` in den per Prüfsumme eingefrorenen Abnahmetests gilt als „Eingriff in das Testwerkzeug“ (Reviewer bewertet: Fehlalarm).

**Bilanz Teamplan:**
| Rolle | gefunden | gelohnt? |
|---|---|---|
| `tester` (verdeckt) | 86 Abnahmetests; Handy-Layout bricht bei langem Kundennamen | ja |
| `reviewer` (gesamt + Nachprüfung) | Testbefehl erfasst Abnahmetests nicht; Erfolg trotz Speicherfehler; beschädigte Daten nicht mehr herunterladbar; 10 ungetestete Behebungen; Playwright nicht eingetragen | ja, sehr |
| `sicherheitspruefer` | file://-Speicher geteilt (S-001), Importprüfung, Komma in CSV, mailto | ja |
| `designer` | Kontraste unter WCAG AA, Flackern, 3 Wow-Stellen | ja |
| `tester` (härten) | Endlosschleife bei riesigem Nummernzähler aus Sicherung | ja |
Nächstes Mal schlanker: Reviewer-Nachprüfung früher (nach den Tester-Tests) statt zweimal.

## Ampel
🟢 fertig

## Offene Fragen
Siehe `docs/OFFENE_FRAGEN.md` (3 offen, keine blockiert).
