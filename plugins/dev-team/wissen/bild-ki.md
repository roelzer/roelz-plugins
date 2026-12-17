# Bild-KI-Hintergrund + Live-Overlay

Simon, 17.12.2026: Ein Kollege hat mit einer kostenlosen Bild-KI ein fotoreales Heizhaus-Bild gemacht, unser Designer nur SVG-Schemata – „genau sowas erhoffe ich mir von meinem Design-Skill, ggf. mit Gemini erzeugen und dann darauf bauen“.

## Wann es passt
- **Ja:** Leitwarte, Anlagen- und Prozessbilder (Heizhaus, Halle, Maschine), Startbildschirm einer App, Wow-Ansichten auf einem großen Bildschirm, Vorab-Bild einer Anlage, die es noch nicht gibt. Seit 3.86.1 auch Website-Held und Szenen (Hinweis „Bilder teilweise KI-erzeugt“, nie als echte Anlage des Kunden ausgegeben) sowie Stil- und Stationsbilder im Video (Stufe 1 und 2; Stufe 3 bleibt 3D). Dort zählt der erste Eindruck und die Orientierung „was ist wo“.
- **Nein:** Logo und Erscheinungsbild (Skill `ci`: Rechte, Raster, Einheitslook), Arbeitsbildschirme mit Tabellen und Formularen (Bild stört das Lesen), Bilder, die echte Personen, Marken oder fremde Produkte zeigen.
- Im Modus `entwurf` ist es eine der 3–4 Richtungen, wenn der Bildschirm in die Ja-Liste fällt; gewählt wird sie wie jede andere aus Zielgruppe und Fachgebiet.

## Nur kostenlose Wege
`python3 <Plugin>/scripts/bild_ki.py erzeugen --motiv "<Motiv>" --ziel design/bild-ki/<name>.jpg`
1. **Cloudflare Workers AI** (`flux-1-schnell`), wenn `CLOUDFLARE_ACCOUNT_ID` und `CLOUDFLARE_API_TOKEN` gesetzt sind: 10.000 freie Neuronen am Tag, ein Bild braucht höchstens rund 43. Das Skript sperrt nach 40 Bildern am Tag, damit auch ein bezahltes Konto nichts kostet.
2. **Hand-Weg** sonst (Rückgabe 3): `<name>.auftrag.md` mit fertigem Prompt für die kostenlose Gemini-App oder den Cloudflare-Playground. Das Bild kommt als `<name>.jpg` zurück. Der Entwurf läuft bis dahin mit einem Blender-Render oder einer dunklen Fläche weiter und wartet nicht.
- Die Gemini-Schnittstelle hat keine kostenlose Bildmenge (Stand 12/2026, Google-Forum 11.08.2026). Bezahldienste (Midjourney, DALL·E, Bezahlstufen) bleiben freigabepflichtig.
- Der MCP-Zugang zu Cloudflare erzeugt keine Bilder. Den Token legt Simon einmal mit der Vorlage „Workers AI“ an; der Projektleiter bereitet den Link vor.

## Hand-Weg automatisch: Gemini-App im eingebauten Browser
Simon hat am 17.12.2026 den kostenlosen Weg über die Gemini-App gewählt (der Gemini-Schlüssel gibt in der kostenlosen
Stufe 0 Bilder, gemessen an allen 9 Bildmodellen). Hat die Hauptsitzung die Werkzeuge `Claude_Browser__*` (Desktop-App
verbunden; Agenten haben sie nie), macht sie den Hand-Weg selbst: `gemini.google.com/app`, Cookies „Alle ablehnen“,
Prompt aus `<name>.auftrag.md`, Bild über den Download-Knopf oder die Bildadresse holen, `pruefen` laufen lassen.
Ohne Google-Anmeldung erzeugt Gemini keine Bilder („keine Bilderstellung möglich“): Simon einmal bitten, sich im
Browser der Desktop-App anzumelden (bleibt gespeichert). Der Entwurf wartet nicht darauf.

## Bild gut genug für Wow
Gemessen 17.12.2026 (blind, gesamt 1–10): gezeichnete Anlage 3, eigene Oberfläche über gestrecktem Foto-Ausschnitt 5,
Bild des Kollegen mit vollem Foto 7. Abzüge kamen von:
- **gestrecktem, unscharfem Bild:** nie Ausschnitte hochziehen; im Zielformat (16:9, Handy 9:16) und voller Größe erzeugen.
- **Schildern ohne Bauteil:** Was das Overlay benennt (Vorlauf/Rücklauf-Leitung, Lager, Förderband), muss das Motiv nennen.
- **zu kleinen Werten:** Leitwarte wird aus zwei, drei Metern gelesen, Kennzahlen ab 28 px.
- Platz für das Overlay ins Motiv schreiben: „ruhige, dunklere Ränder oben und an den Seiten, Anlage in der Mitte“.

## Werte nie im Bild
- Das Motiv enthält keine Zahlen und Einheiten (das Skript lehnt sie ab). Jeder Prompt bekommt angehängt: kein Text, keine Ziffern, keine Anzeigen mit Werten, keine Logos.
- `bild_ki.py pruefen <bild>` liest das Bild mit Texterkennung. Ziffern oder Schrift: **ABGELEHNT**, neu erzeugen oder die Stelle abdecken. Fehlt tesseract, steht „nicht geprüft“, nie „ok“.
- Jeder Messwert sitzt als **Overlay** über dem Bild: `bild_ki.py overlay --bild … --anker design/bild-ki/anker.json --ziel design/referenz/index.html`. In `anker.json` je Wert Titel, Lage in Prozent (`x`, `y`), Einheit und Pfad in den Daten (`kessel1.kesseltemperatur_c`). Die Seite holt die Werte aus der Datenquelle, fehlt einer: „n. v.“, ist die Quelle weg: grau „veraltet“.
- Die Anker liegen auf ruhigen Flächen neben dem Bauteil, nie auf Details. Das Bild behält sein Seitenverhältnis, damit die Prozent-Lagen stimmen.
- Zustände (Warnung, Störung, Verbindung weg) zeigt das Overlay (Rahmen, Farbe, Text), nie das Bild. Ein Bild für „Kessel läuft“ und eines für „aus“ ist erlaubt, wenn der Zustand aus den Daten umschaltet.

## Herkunft und Rechte
- `<name>.herkunft.json` hält Weg, Modell, Prompt, Datum und Prüfergebnis fest. In `docs/DESIGN.md` steht „Hintergrund: KI-Bild“, in der Seite klein „Bild: KI-generiert · Werte: live“.
- Prompts sind allgemein („Heizhaus mit zwei Hackschnitzelkesseln“): keine Kunden-, Firmen- oder Ortsnamen, keine Fotos von Kunden als Vorlage.
- Am KI-Bild entsteht in der Regel kein Urheberrecht. Für ein Hintergrundbild in einer Anwendung reicht das; für Marke und Logo nicht (siehe Skill `ci`).
