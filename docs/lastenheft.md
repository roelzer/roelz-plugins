# Lastenheft – Auftragsbuch für einen kleinen Handwerksbetrieb

**Auftrag (Simon, wörtlich):** „Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten. – bin weg, entscheide selbst“

**Einsatz:** intern, ein Gerät, ein Nutzer (Meister/Büro). Läuft komplett im Browser, ohne Server, ohne Anmeldung, ohne Internet. Öffnen per Doppelklick auf `app/index.html`.

| Nr | Anforderung (prüfbar) |
|---|---|
| A1 | Ein Kunde lässt sich mit Name (Pflicht), Telefon, E-Mail, Adresse und Notiz anlegen, ändern und löschen; ohne Name wird nicht gespeichert und eine verständliche Meldung erscheint. |
| A2 | Ein Auftrag lässt sich mit Kunde (Pflicht), Titel (Pflicht), Beschreibung, Termin und Betrag (Euro, optional) anlegen, ändern und löschen; er bekommt automatisch eine fortlaufende Auftragsnummer im Format `JJJJ-NNN`. |
| A3 | Jeder Auftrag hat genau einen der Status offen, in Arbeit, fertig, abgerechnet; neu angelegte Aufträge sind „offen“; der Status lässt sich mit einem Klick ändern. |
| A4 | Eine Suche findet Aufträge über Nummer, Titel, Beschreibung und Kundenname/-ort, unabhängig von Groß-/Kleinschreibung; Kunden lassen sich über Name, Ort, Telefon und E-Mail suchen. |
| A5 | Aufträge lassen sich nach Status und nach Kunde filtern; Filter und Suche wirken zusammen. |
| A6 | Die aktuell angezeigten (gefilterten) Aufträge und die Kundenliste lassen sich als CSV herunterladen, die Excel (deutsch) ohne Umwege korrekt öffnet: Semikolon, UTF-8 mit BOM, Umlaute korrekt, Betrag mit Komma, Felder mit Semikolon/Anführungszeichen/Zeilenumbruch korrekt maskiert. |
| A7 | Alle Daten bleiben nach Neuladen und nach Schließen des Browsers erhalten (lokaler Browserspeicher); beschädigte Speicherdaten führen nicht zum Absturz und werden nicht stillschweigend überschrieben. |
| A8 | Ein Kunde mit Aufträgen kann nicht gelöscht werden, ohne dass vorher gewarnt wird; Löschen eines Auftrags oder Kunden fragt nach. |
| A9 | Die Oberfläche ist auf Handy (390 px) und Desktop (1440 px) bedienbar, ohne waagrechtes Scrollen, mit Hell- und Dunkelmodus. |
| A10 | Sicherung: Alle Daten lassen sich als Datei sichern (JSON) und daraus wiederherstellen – damit nichts verloren geht, wenn der Browserspeicher gelöscht wird. |

**Nicht im Umfang:** Rechnungsstellung, mehrere Nutzer/Geräte, Synchronisation, Anmeldung.

A10 ist eine Ergänzung des Projektleiters (Datenverlust-Risiko bei reinem Browserspeicher), siehe `docs/ENTSCHEIDUNGEN.md`.
