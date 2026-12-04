# Entscheidungen

Simon: „bin weg, entscheide selbst“ – daher Autopilot, alle Entscheidungen hier, bitte prüfen.

| Nr | Entscheidung | Grund | Alternativen |
|---|---|---|---|
| E1 | Reines HTML/CSS/JS ohne Build und ohne Server; Start per Doppelklick auf `app/index.html` | Handwerksbetrieb ohne IT: nichts zu installieren, läuft offline, keine laufenden Kosten | React/Vite (braucht Build), Server mit Datenbank (Betrieb, Kosten, Anmeldung) |
| E2 | Speicherung im `localStorage` des Browsers + Sicherung/Wiederherstellung als JSON-Datei (A10, ergänzt) | Auftrag verlangt „bleibt nach Neuladen“; Browserspeicher kann gelöscht werden → Sicherungsdatei verhindert Totalverlust | IndexedDB (mehr Aufwand, für < 10.000 Einträge unnötig) |
| E3 | Beschädigte Speicherdaten werden vor dem nächsten Speichern unter eigenem Schlüssel abgelegt und können heruntergeladen werden | „nichts geht verloren“ | Überschreiben (Datenverlust) |
| E4 | CSV mit Semikolon, UTF-8-BOM, Betrag mit Komma, Formel-Schutz (`'` vor `= + - @`) | deutsches Excel öffnet so direkt richtig; Schutz gegen CSV-Injection | Komma-CSV (Excel DE zeigt alles in einer Spalte) |
| E5 | Auftragsnummer `JJJJ-NNN`, fortlaufend je Jahr, nie wiederverwendet | übliche Praxis im Handwerk, eindeutig auch nach Löschen | laufende Zahl ohne Jahr |
| E6 | Kunde mit Aufträgen löschen nur nach Warnung, dann mit seinen Aufträgen | verwaiste Aufträge vermeiden; Warnung nennt die Anzahl | Löschen sperren |
| E7 | Gestaltung „Werkstatt“: ruhiges Grau, ein Kupfer-Akzent, Hell/Dunkel; Kennzahlen-Zeile mit „Fertig – X € abzurechnen“ | Simon war weg, keine Richtungswahl möglich; Akzent passt zum Handwerk, Kennzahl zeigt offenes Geld | blaue Büro-Optik |
| E8 | Kein Merge nach `main` – Ergebnis nur auf `pilot/p2-mit` | Simons Vorgabe „nie main“ | – |
| E9 | Strenge Content-Security-Policy (`script-src 'self'`), Nutzertexte nur über `textContent` | Schutz gegen eingeschleusten Code über Kundennamen o. Ä. | – |
