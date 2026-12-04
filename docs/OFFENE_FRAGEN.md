# Offene Fragen an Simon

| Nr | Frage | Empfehlung | Stand bis zur Antwort |
|---|---|---|---|
| F1 | Sicherheitsfund S-001: Beim Doppelklick-Start (file://) können andere lokal geöffnete HTML-Dateien den Browserspeicher des Auftragsbuchs lesen und überschreiben. Echte Abhilfe nur über einen eigenen Ursprung. | Für echten Einsatz: kleine Startdatei (`start.bat`) mit lokalem Server auf 127.0.0.1 oder als installierbare App (PWA) über eine eigene Adresse ausliefern. | Hinweis im README, `npm start` bindet nur an 127.0.0.1. |
| F2 | Telefonnummern mit „+49“ bekommen im CSV ein vorangestelltes `'` (Formelschutz laut Schnittstelle); Excel zeigt es evtl. an, führende Nullen gehen beim Öffnen in Excel verloren. | So lassen (Sicherheit vor Optik); bei Bedarf Telefon-Spalte als Text-Import erklären. | unverändert |
| F3 | Gestaltung: Designer empfiehlt mehr Eigenständigkeit (Leitbild „Auftragsblock“: eigene Schrift, Stempel-Optik für Nummern). Umgesetzt sind Status-Kante, Überfällig-Etikett, zählende Kennzahlen. | Bei Gefallen als nächster Schritt. | in `docs/pruefberichte/designer-treue.md` |
