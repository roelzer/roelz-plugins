# Brandbook-Gerüst

Fest ist nur die **Reihenfolge der Kapitel**. Gestaltung (Schrift, Farben, Raster, Bildsprache) wird für jede Marke neu gemacht und folgt dem Look der Marke – ein Brandbook, das aussieht wie das letzte, fällt durch (Kein Wiederholen).

1. **Titel** – Zeichen groß, Name, Datum, „Fassung 1.0“.
2. **Wesen und Idee** – drei Wörter, Positionierung in einem Satz, das Merkmal, aus dem die Idee kommt.
3. **Logo** – Hauptlogo, Varianten (quer, gestapelt, Zeichen), Fassungen (farbig, schwarz, weiß), Aufbau.
4. **Schutzraum und Mindestgröße** – aus der Geometrie abgeleitet (P6), mit Maß.
5. **Don'ts** – verzerrt, gedreht, falsche Farbe, unruhiger Grund, Schatten, Umriss.
6. **Farbe** – je Farbe HEX, RGB, CMYK (mit Profil oder „Näherung“), OKLCH, Herkunft; Kontrastregeln; Pantone/RAL „am Fächer bestimmen“.
7. **Schrift** – Rollen, Größen, Lizenz, Office-Ersatzschrift.
8. **Bildsprache** – drei Regeln, Beispielbilder mit Quelle.
9. **Ton** – drei Sätze „so klingen wir“, drei „so nicht“.
10. **Anwendungen** – Visitenkarte, Briefbogen, Signatur, Social, Website, Fahrzeug/Schild.
11. **Dateien** – welche Datei wofür (wie `LIESMICH.md`).

Technik: eine HTML-Datei, handytauglich (Abschnitte untereinander), dazu Druckansicht mit
`@page { size: A4; margin: 0 }` und `section { box-sizing: border-box; height: 297mm; break-after: page; overflow: hidden }`.
Bilder relativ einbinden, dann `python3 <Plugin>/fach/ci/scripts/einbetten.py brandbook-quelle.html marke/brandbook.html` und
`node <Plugin>/fach/ci/scripts/brandbook.mjs marke/brandbook.html --bilder arbeit/pruefung/brandbook`.
