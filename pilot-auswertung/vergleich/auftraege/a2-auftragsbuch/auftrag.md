Browser-App für einen kleinen Handwerksbetrieb: Kunden und Aufträge anlegen, Status (offen/in Arbeit/fertig/abgerechnet), Suche, Filter, Export als CSV, Daten bleiben nach Neuladen erhalten.

Rahmen: `index.html` im Hauptordner, startet per Doppelklick im Browser (ohne Server, ohne Internet). Kunden und Aufträge stehen auf derselben Seite. Für unsere automatische Prüfung braucht die Seite diese Kennungen (Attribut `data-testid`):
- Kunde anlegen: Eingabefeld `kunde-name`, Schaltfläche `kunde-speichern`. Jeder Kunde in der Liste: `kunde-zeile`.
- Auftrag anlegen: Auswahlfeld `auftrag-kunde`, Eingabefeld `auftrag-titel`, Schaltfläche `auftrag-speichern`. Jeder Auftrag in der Liste: `auftrag-zeile`, darin ein Auswahlfeld `auftrag-status` mit den vier Status.
- `suche` (Eingabefeld, sucht in Kunden und Aufträgen), `filter-status` (Auswahlfeld: alle oder ein Status), `export-csv` (Schaltfläche, lädt die Aufträge als CSV-Datei herunter).
- Falls ihr Sichern und Einspielen anbietet: `sicherung-speichern` (Schaltfläche, lädt eine Datei herunter) und `sicherung-laden` (Datei-Eingabefeld).

Weitere Felder und Funktionen nach eurem Ermessen. Bitte mit kurzer Anleitung im README.
