# Bericht sicherheitspruefer – 2026-12-04 13:54

**Ampel: 🟡 GELB.** Keine kritische oder hohe Lücke gefunden. Zwei mittlere Befunde sollten vor der ersten echten Nutzung entschieden oder behoben werden: Andere lokale HTML-Dateien können die Kundendaten lesen und überschreiben (S-001), und die App meldet Erfolg, obwohl das Speichern gescheitert ist (S-002).

**Der Bericht steht noch nicht in `docs/pruefberichte/sicherheitspruefer.md`.** Die Angriffs-Sperre hat das Schreiben dort blockiert („Sicherheitsprüfer schreibt nur in docs/sicherheit/“). Geschrieben habe ich nur `/home/user/roelz-plugins/docs/sicherheit/funde.json`; `angriff_scope.py` meldet „gültig: 9 Fund(e)“. Bitte diesen Bericht selbst dort ablegen.

**Geprüfter Stand:** `pilot/p2-mit`, 5cf6813..46c04b5. Nach den Commits 3746767 und 46c04b5 habe ich alle Angriffe wiederholt, mit gleichem Ergebnis. Während der Prüfung sind uncommittete Änderungen an `app/app.js`, `app/logik.js` und `app/index.html` aufgetaucht, offenbar Reparaturen zu S-002 und S-007. **Die habe ich nicht geprüft**; sie brauchen eine Nachprüfung mit denselben Angriffen. Das hier ist kein Penetrationstest durch Fachleute, sondern Code-Prüfung plus einfache, wirklich ausgeführte Angriffe in Chromium (Playwright) gegen die lokale Datei.

## Kurz für Simon
- **Eingeschleuster Code (XSS):** Versucht über jedes Formularfeld und über eine manipulierte Sicherungsdatei. Es wurde in keinem Fall Code ausgeführt (getestet). Die Content-Security-Policy blockt Inline-Code zusätzlich, beim Doppelklick-Start (file://) und über http (getestet).
- **Größte Schwäche liegt in der Bauart:** Beim Doppelklick-Start teilt sich das Auftragsbuch den Browserspeicher mit jeder anderen lokal geöffneten HTML-Datei. Eine Test-Datei aus einem anderen Ordner hat alle Kundendaten gelesen und überschrieben.
- **Gefahr von Datenverlust:** Ist der Browserspeicher voll, kommt erst „fehlgeschlagen“ und gleich danach „angelegt“. Nach dem Neuladen ist der Eintrag weg.

## Befunde (alle belegt; Einzelheiten und Abnahmeschritte in funde.json)
| ID | Schwere | Sicherheit | WSTG / ASVS | Was | Beleg |
|---|---|---|---|---|---|
| S-001 | mittel | 90 | WSTG-CLNT-12 / V14 | Fremde lokale HTML-Datei liest und überschreibt `localStorage['handwerk-auftraege:v1']` (file:// teilt den Speicher, Chromium) | Playwright: „GELESEN:{"version":1,…kunden…}“; nach Neuladen zeigt die App nur noch „Vom fremden HTML ueberschrieben“ |
| S-002 | mittel | 90 | keine / V16 | `aendern()` wertet das Ergebnis von `speichern()` nicht aus, deshalb Erfolgsmeldung trotz Fehler (app.js:50-55, 354-357, 379-382, 472-474) | Speicher-voll-Fehler simuliert: beide Meldungen erscheinen, Kunde sichtbar, aber nicht gespeichert |
| S-003 | niedrig | 80 | keine / V1 | `csvFeld` (logik.js:243-248) setzt Felder mit Komma nicht in Anführungszeichen; Excel/LibreOffice mit Komma-Trenner liest die Folgezelle `=cmd…` als Formel | exportierte CSV enthält `harmlos,=cmd\|' /C calc'!A0` ohne Anführungszeichen; in echtem Excel nicht geprüft |
| S-004 | niedrig | 90 | WSTG-BUSL-01 / V2 | Import nimmt Aufträge mit `kundeId` „toString“, „__proto__“ oder einer Liste an (`kundenIds` ist ein normales Objekt); deren Status lässt sich danach nicht ändern | node: alle drei importiert, `statusSetzen` meldet „Bitte einen Kunden auswählen.“ |
| S-005 | niedrig | 90 | WSTG-ERRH-01 / V16 | IDs aus der Sicherungsdatei ungeprüft; app.js:225 `querySelector` scheitert, Status ist gespeichert, angezeigt wird aber der technische Fehler „Failed to execute 'querySelector'…“ | Playwright |
| S-006 | niedrig | 80 | keine / V2 | E-Mail ungeprüft, `mailto:`-Link mit verstecktem `?bcc=…&body=…` (app.js:272) | Playwright, Link-Ziel nach Import |
| S-007 | niedrig | 85 | WSTG-CLNT-12 / V14 | Kopien beschädigter Daten (`:beschaedigt:`-Schlüssel) bleiben für immer im Speicher, gelöschte Kunden stecken darin (Löschbarkeit nach DSGVO) | gelesen; grep: kein `removeItem` in `app/` |
| S-008 | info | 90 | keine / V14 | Datenschutz-Hinweise fehlen: Sicherung und CSV im Klartext, kein Zugriffsschutz, alte Sicherungen bleiben beim Löschen eines Kunden | README gelesen |
| S-009 | info | 85 | WSTG-CONF-07 / V13 | `npm start` lauscht ohne `--bind` im ganzen Netz, keine HTTP-Sicherheitsheader; Daten liegen nicht auf dem Server, daher nur Härtung | `curl -sI` |

**Vorschläge:**
- S-001: Simon entscheidet zwischen einem eigenen Browserprofil nur für das Auftragsbuch (plus Hinweis) und einem Start über einen lokalen Server auf 127.0.0.1 mit eigenem Port.
- S-002: Bei Fehlschlag keine Erfolgsmeldung, dafür ein dauerhafter Hinweis mit Knopf „Jetzt sichern“.
- S-003: Jedes CSV-Feld in Anführungszeichen setzen.
- S-004 bis S-006: `kundenIds` als `Object.create(null)` oder `Set` anlegen; Typ und Muster von `id`, `kundeId`, `termin` und `email` prüfen; `encodeURIComponent` im Link; Fehlermeldungen ohne technische Details.

## Verworfen, mit Gegenprüfung
- **XSS über Formular und Import:** Ausgabe nur über `textContent`/`setAttribute` (`el()`, app.js:65-80). grep findet 0 Mal `innerHTML`, `eval` oder `document.write`. Playwright: 0 Dialoge, nichts eingeschleust im DOM.
- **CSP unwirksam:** widerlegt, Inline-Skript und `onerror` wurden unter file:// und http blockiert.
- **Prototype-Pollution:** `JSON.parse` verschmutzt nicht. `Object.assign({}, d.naechsteNummer)` (logik.js:299) ändert nur den Prototyp dieses einen Objekts. Getestet: `({}).polluted` ist undefined, gespeichert wird `naechsteNummer: {}`.
- **`javascript:` im mailto-Link:** wirkungslos, weil das Präfix `mailto:` fest ist (getestet).
- **`tel:`-Link:** gefiltert (gelesen).
- **Kette:** S-001 zusammen mit den Import-Schwächen ergibt nur Datenmanipulation, keine höhere Wirkung.

## Unsicher (unter 80)
- ` =1+1` mit führendem Leerzeichen bleibt ungeschützt; Wirkung in Excel nicht geprüft (Sicherheit 50).
- Telefonnummern werden als `'+49 761` exportiert. Excel zeigt den Apostroph vermutlich an, das ist eine fachliche Frage zu A6 (Sicherheit 65), bitte an den Tester.
- README spricht von „Ende-zu-Ende mit Playwright“; vor 3746767 gab es keine solchen Tests.

## Pflichtfragen
1. **⚠️** `docs/ARCHITEKTUR.md` fehlt. Textvorschlag zum Eintragen:
   - *Woran arbeiten wir?* Eine Offline-App, Kundendaten liegen im localStorage, Ein- und Ausgabe über JSON-Sicherung und CSV.
   - *Was kann schiefgehen?* Formular: Manipulation/XSS. Sicherungsdatei: Manipulation, XSS, Prototype-Pollution, Lahmlegen durch Riesendatei. CSV nach Excel: Formel-Einschleusung. Browserspeicher gegenüber anderen lokalen Seiten: Ausspähen und Manipulation. Gerät: Ausspähen (keine Anmeldung), Datenverlust.
   - *Was tun wir dagegen?* `textContent`, CSP, Strukturprüfung beim Import, `'`-Präfix in der CSV, Sicherungsdatei.
   - *Gute Arbeit?* XSS, CSP und Pollution halten; offen sind S-001 bis S-003.
2. **entfällt:** ein Nutzer, keine Anmeldung, kein Server. Der einzige Fremdzugriff ist S-001.
3. **⚠️** XSS getestet und geschützt; kein SQL, keine Shell, kein CSRF (kein Server). Schwächen bei der Typprüfung (S-004 bis S-006) und in der CSV (S-003).
4. **✅** `pruefe_sicherheit.py --alles --historie` meldet „SICHERHEIT: OK“. Mustersuche in `git log -p`: nur Hilfetexte. gitleaks nicht geprüft.
5. **✅** `npm audit --audit-level=high`: „found 0 vulnerabilities“. `pruefe-abhaengigkeiten.sh --basis 5cf6813`: „ERGEBNIS: OK“ (Warnung: `^` statt exakter Version, das Lockfile hält sie fest). eslint und @eslint/js 9.39.5 vom 10.07.2026, globals 15.15.0 von 2025. 87 Einträge mit `integrity`, 0 Installationsskripte, alle von registry.npmjs.org, keine Workflows.
6. **⚠️** Keine externen Datenflüsse (grep; CSP `default-src 'self'`), keine KI-Dienste, Speicherort nur das Gerät. Offen: S-001, S-007, S-008.
7. **⚠️** Sicherung und Wiederherstellen mit Bestätigung getestet. Speicherfehler und Fehlermeldungen: S-002, S-005.
8. **✅** Kein Debug-Modus, kein CORS, keine eigene Kryptografie. Unsichere Voreinstellung nur S-009.
9. **⚠️** Plugin-Scanner wörtlich: zwei Warnungen „Fehler wird ohne Meldung übergangen in app/app.js: catch (e) { /* ohne Speicher: Systemeinstellung */ }“ und „… { /* nur Komfort */ }“, dann „SICHERHEIT: OK“. Beide Stellen betreffen nur das Hell/Dunkel-Thema (app.js:500, 506) und sind harmlos. `--build` entfällt, es gibt keinen Build. Stellen mit „dev-team: sicher“: 0. gitleaks, osv-scanner und semgrep fehlen.
10. **✅** Ausgeliefert wird `app/` (vollständig gelesen): keine Schlüssel, keine internen Adressen.
11. **⚠️** Zweiter Tab über das `storage`-Ereignis: gelesen, nicht getestet. „Gespeichert“ trotz Fehler: ja (S-002). Sicherung vorhanden und getestet.
12. **✅** Ausgeführt: XSS gescheitert, CSP blockt, Pollution gescheitert, fremde lokale Datei erfolgreich (S-001), Speicher-voll (S-002), kaputte IDs (S-005), mailto (S-006), CSV (S-003), Header (S-009). Fremde ID, Anmeldung, Pfade und 20 Fehlanmeldungen entfallen mangels Server und Login. Riesige Sicherungsdatei: nicht geprüft.
13. Jedes ✅ hat einen Beleg; „harmlose“ Stellen gezielt geprüft (Toasts, Bestätigungstext, Selektor, mailto).

**Inventar:** Ausgabestellen 4 von 4 geprüft, Eingänge 6 von 6 (Formular, Sicherung und Speicher getestet; Suche, Filter und `storage` gelesen).

## Werkzeuge
- **Ausgeführt:**
  - `pruefe_sicherheit.py --alles --historie`
  - `npm audit`
  - `pruefe-abhaengigkeiten.sh`
  - `npm test` (0 Fehler)
  - `npx eslint --max-warnings 0 .` (OK)
  - Playwright-Skripte `/tmp/claude-0/s/500948861385/scratchpad/pw/angriff.js` und `/tmp/claude-0/s/500948861385/scratchpad/pw/http.js`
  - `curl` gegen 127.0.0.1:8099 (danach beendet)
- **Nicht geprüft, Werkzeug fehlt:**
  - gitleaks: `brew install gitleaks` oder Docker `zricethezav/gitleaks`; der Docker-Daemon läuft nicht
  - osv-scanner: `brew install osv-scanner`
  - semgrep: `pipx install semgrep`
  - ZAP und nuclei: kein Server, Docker nicht erreichbar
- **Nicht geprüft, sonstige Gründe:**
  - Firefox und Safari: nicht installiert
  - echtes Excel: nicht vorhanden
  - Datenabfluss ins Internet: Internet-Ziele sind verboten

## Bitten an den Projektleiter
1. Diesen Bericht unter `docs/pruefberichte/sicherheitspruefer.md` ablegen.
2. S-001 Simon zur Entscheidung vorlegen.
3. S-002 und S-003 beheben lassen; danach eine Nachprüfung der laufenden uncommitteten Änderungen mit denselben Angriffen.
4. Das Bedrohungsmodell eintragen, sobald `docs/ARCHITEKTUR.md` existiert.
