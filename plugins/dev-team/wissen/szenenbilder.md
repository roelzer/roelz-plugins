# Szenenbilder: echtes Foto von Gemini, Oberfläche selbst darüber

Simon, 17.12.2026, zu einem Leitstand-Beispiel (Bedienoberfläche über einem fotorealistischen Kesselhaus): „das vorne
nicht schön, die Anzeigen, aber das Bild im Hintergrund ist top, von den Kesseln“. Daraus die Arbeitsteilung:
**Gemini liefert das Szenenbild** (Ort, Anlage, Halle, Produkt in Umgebung), **die Oberfläche baut das Team selbst**
in HTML darüber, nach `oberflaeche.md`. Ein KI-Bild mit eingemalten Anzeigen ist nie das Ergebnis: Schrift, Zahlen
und Symbole darin sind unscharf, falsch und nicht bedienbar.

## Wann
- Bildschirme, die eine **echte Sache** zeigen: Leitstand und Anlagenbild (Heizwerk, Netz, Maschine), Überzeugen-
  Bildschirme, Startseiten, Website-Held, Video-Stilbilder (Stufe 1 und Stationsbilder der Probe, Stufe 2).
- Nicht bei reinen Arbeits-Bildschirmen (Tabelle, Formular, Liste), nicht für Logos und Marken (CI-Bauer zeichnet
  selbst, Rechtslage `fach/ci/wissen/recht.md`), nicht als Ersatz für echte Fotos des Auftraggebers.
- Reihenfolge bei Bildern: eigene Fotos des Auftraggebers → Szenenbild (auch als Umbau eines eigenen Fotos) → freie
  Fotos (`fach/website/wissen/bilder.md`) → Blender.

## Wege (kostenlos, in dieser Reihenfolge)
1. **Schnittstelle:** `python3 <Plugin>/scripts/szenenbild.py --text "<Szene>" --ausgabe design/bilder/szene --anzahl 3`.
   Exit 3 heißt: kein Bild über den Schlüssel. Stand 17.12.2026 gibt die kostenlose Stufe 0 Bilder am Tag; bezahlte
   Stufe nie ohne Simons Wort (Simon hat am 17.12.2026 den kostenlosen Weg 2 gewählt).
2. **Gemini-App im eingebauten Browser** (Werkzeuge `Claude_Browser__*`, nur die Hauptsitzung, nicht Agenten):
   `gemini.google.com/app` öffnen, Cookies „Alle ablehnen“, Beschreibung eingeben, je Variante ein neuer Chat oder
   „noch eine Variante“. Bild in voller Größe holen: über den Download-Knopf der App (landet in den Downloads auf
   Simons Rechner, dann `device_stage_files`) oder die Bildadresse des großen Bilds per `curl` holen. Ohne Anmeldung
   erzeugt Gemini keine Bilder: dann Simon einmal bitten, sich im Browser der Desktop-App anzumelden (bleibt
   gespeichert), und bis dahin mit Weg 3 weiterarbeiten.
3. **Simon legt Bilder hin** (`design/bilder/`), oder freie Fotos. Der Bau wartet nie auf ein Szenenbild.

## Beschreibung schreiben
- Ort, Hauptobjekte mit Material und Farbe, Licht und Tageszeit, Kamera (Weitwinkel, Augenhöhe), Stimmung.
- **Platz für die Oberfläche einplanen:** „ruhige, dunklere Ränder oben und an den Seiten“, Hauptobjekt in der Mitte.
- Immer: „kein Text, keine Schrift, keine Logos, keine Markennamen, keine Bildschirme oder Anzeigen“.
- Keine Kunden-, Firmen- oder Markennamen, keine echten Personen. Das Bild zeigt nie vor, es sei die echte Anlage
  des Kunden; dafür braucht es echte Fotos.
- 16:9 für Bildschirm und Video, 9:16 für Handy-Hochformat; für Handy-Bildschirme ein eigenes Bild statt Ausschnitt.

## Zeigen und Umbauen
1. 2–3 Varianten erzeugen, ansehen, **Simon zuerst zeigen** (Entwurf zuerst, mit Empfehlung; bei „mach einfach“ als
   Info ohne Warten). Das beste Bild wird `design/bilder/szene.jpg` (JPEG, höchstens 2560 px breit).
2. Referenz-Bildschirm: Bild als Hintergrund (`object-fit: cover`), darüber die Oberfläche aus der Vorgabe. Lesbarkeit:
   dunkler Verlauf an den Rändern oder Glas-Flächen mit Unschärfe hinter Kacheln; Kontrast WCAG AA auf dem Bild messen.
3. Anzeigen gehören an echte Stellen im Bild: Werte eines Kessels am Kessel, Vorlauf und Rücklauf an der Leitung.
   Wenige, ruhige Kacheln statt einer Wand aus Kästen; eine Akzentfarbe, Signalfarben nur für Zustände.
4. **Bild nie strecken, nie aus einem Ausschnitt hochziehen:** in Zielformat und voller Größe erzeugen. Alles, was
   eine Anzeige braucht (Leitung für Vorlauf und Rücklauf, Lager, Förderband), muss im Bild vorkommen: in die
   Beschreibung schreiben. Werte für den Blick aus zwei, drei Metern groß genug (Kennzahlen ab 28 px).
   Messung 17.12.2026 (blind, 1–10 gesamt): gezeichnete Anlage 3, eigene Oberfläche über gestrecktem Foto-Ausschnitt 5,
   Kollegen-Bild mit vollem Foto 7 – das unscharfe, gestreckte Foto und Schilder ohne Leitung im Bild kosteten am meisten.
5. Handy: Bild als Kopfbild oben, Werte darunter als Liste, nicht als Kacheln über dem Bild.

## Herkunft
Jedes Bild bekommt eine Zeile in `QUELLEN.md` im Bildordner (macht `szenenbild.py` selbst; bei Weg 2 von Hand):
„KI-erzeugt (Gemini, Datum)“ und die Beschreibung. Auf Websites steht im Impressum bzw. bei den Bildnachweisen
„Bilder teilweise KI-erzeugt“. Am Bild besteht kein Urheberrecht: Es ist Stimmung und Hintergrund, nie Beleg.
