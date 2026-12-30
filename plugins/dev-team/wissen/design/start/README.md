# Startvorlagen

Fertige, fotografierte Bildschirme in reinem HTML und CSS. Bild aller Vorlagen: `uebersicht.jpg`. Inhalte sind erfundene Beispiele.

| Vorlage | nehmen, wenn | Ausgangspunkt (Lizenz) |
|---|---|---|
| `modell/` | ein Problem mit Ursache, Weg und Folge: Anlage, Leitung, Bauteil, Möbel. Ein in Blender gerechnetes Bild trägt den Bildschirm (`szene.py`, `fach/video/scripts/bild_kern.py`), Rechenzeit rund zwei Minuten | eigene Arbeit (MIT wie das Plugin), 26.12.2026 |
| `material/` | Aufträge oder Dinge nach Termin, aus einem greifbaren Stoff: Schreinerei, Steinmetz, Schneiderei, Gärtnerei | eigene Arbeit (MIT wie das Plugin), aus einem Messlauf vom 25.12.2026 |
| `foto/` | Baustellen, Objekte, Tiere, Produkte: alles, wovon es eigene Fotos gibt. Links der Plan, dieselben Nummern im Foto an der richtigen Stelle, ein Klick holt ein anderes Foto groß | eigene Arbeit (MIT wie das Plugin), 30.12.2026 |
| `karte/` | Einsätze, Fahrten, Standorte, Netze: alles, was einen Ort hat | Logistik-Bildschirm aus next-shadcn-admin-dashboard, Mohammed Arham Khan (MIT) |
| `leitwarte/` | laufende Messwerte: ein gerechnetes Modell, in dem jede Station einzeln rot werden kann (`B.station`), Vorhersage aus dem Verlauf, Handlungsschritte zum Abhaken, Grenze an jeder Zahl, `zeige(daten)` für echte Werte | eigene Arbeit (MIT wie das Plugin), 30.12.2026 |

- Schriften: Instrument Sans und Sofia Sans Extra Condensed (OFL). Lizenztexte liegen je Vorlage in `LIZENZEN.md` und werden mitkopiert. Fotos in `foto/bilder/`: Ausschnitte aus Poly Haven (CC0): abandoned_tiled_room, boiler_room, interior_construction, unfinished_office, modern_bathroom. Hölzer in `material/stoff/`: ash_veneer, cherry_veneer, sapele_veneer_02, walnut_veneer_02 (abgedunkelt), white_maple_veneer (Poly Haven, CC0).
- Karte: `node karte_bild.mjs <ziel.jpg> --punkte punkte.json --groesse 1000x900` holt sie einmal beim Bauen und schreibt die Lage der Punkte daneben. OpenFreeMap, Daten OpenStreetMap; der Quellenvermerk bleibt stehen.
- Angesehen und verworfen (24 Demos, 25.12.2026): Admin-Vorlagen mit Kartenraster (Gentelella, Tremor, Art Design Pro, Studio Admin Startseite) und SaaS-Landingpages (Foxi, ScrewFast, Positivus, Tailark). Ordentlich, aber austauschbar.
- Neue Vorlage aufnehmen: Demo fotografieren, neben `uebersicht.jpg` legen, nur nehmen, wenn sie dort besteht; Lizenz MIT, Apache, CC0 oder CC BY lesen; als reines HTML nachbauen, Lizenztext in deren `LIZENZEN.md`.
