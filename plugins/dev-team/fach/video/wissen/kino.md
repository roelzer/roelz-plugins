# Kinobild aus Blender: so kommt der Look aus den Reels zustande

Anlass (Simon, 24.12.2026): „wo die mit Blender ultra krasse Sachen gebaut haben, das is noch sooooo weit von uns weg.“ Nachgesehen: In den Reels mit „Claude + Blender“ (Schiff aus Steinen, Kamerafahrt durchs Auto) liefert Blender nur **graue Klötzchen und die Kamera**; das fotoechte Bild malt eine bezahlte Video-KI darüber. Dasselbe Motiv, nur mit Blender gerechnet, kam in einer Stunde nahe heran. Bisher fehlte nicht das Werkzeug, sondern das Vorgehen.

**Gilt für:** Stimmungs-, Produkt- und Werbefilme, „wie Kino“, „so krass wie das Reel“. Nicht für Erklärfilme mit Schnittmodell (`SKILL.md`, „Erklären“).
**Fertig gebaut:** `scripts/kino_kern.py`. **Beispiel zum Umbauen:** `vorlagen/start/kino_schiff.py` nach `video/<name>/arbeit/szene.py` kopieren, `<P>` eintragen.

## Was den Unterschied macht (in dieser Reihenfolge)
1. **Das Motiv so wählen, dass Code es perfekt kann.** Stark: viele gleiche harte Teile (Steine, Münzen, Schrauben, Container, Ziegel, Papier), Technik, Architektur, Nacht, Wasser aus Teilen, Miniaturwelten. Schwach: Gesichter, Tiere, Stoff, Menschenmengen. Will Simon ein schwaches Motiv, wird es zur Miniatur oder zum Schattenriss.
2. **Tausende echte Teile statt einer Fläche mit Textur.** Jedes Teil ist ein eigener Körper mit Fase, eigener Farbabweichung (±8 %) und winziger Schieflage (0,2°). `K.Schwarm` setzt 60.000 davon ohne Mühe. Fließt oder spritzt etwas, besteht es aus denselben Teilen.
3. **Tiefe Kamera, nah dran.** Kamera knapp über dem Boden oder Wasser, 24 bis 35 mm beim Großen, 85 mm beim Winzigen, das Hauptding ragt über den Horizont. Vordergrund im Bild. Schärfentiefe nach Größe: Was klein wirken soll, bekommt viel Unschärfe.
4. **Wenig Licht, klar verteilt.** Nacht oder Dämmerung verzeiht am meisten. Kaltes Licht von hinten und von der Seite zeichnet Kanten, warmes Licht kommt aus dem Motiv selbst (Fenster, Lampen, Glut). Nie eine helle Lampe neben der Kamera: Das sieht aus wie Blitzlicht (gemessen, erste Fassung). Glänzendes blitzt zu stark: Rauheit auf .3 oder `spiegel=.5`.
5. **Luft dazwischen.** `dunst=` in jedem Material, am Horizont dieselbe Farbe wie der Himmel. Kostet keine Rechenzeit und rauscht nicht.
6. **Bewegungsunschärfe und eine Kamera, die atmet** (`zittern`). Alles bewegt sich nach Zeit in Sekunden, ohne Zufall je Bild.
7. **Entwickeln.** `K.rechnen` legt Lichthof, Randabdunklung, Farbstich und Korn darüber. Ohne das sieht jedes Bild nach Rechner aus.

## Ablauf
1. **Einen Satz und drei Einstellungen:** nah (ein Teil, ein Geräusch), Fahrt (etwas entsteht), weit (das ganze Bild). Je 3 bis 4 Sekunden. Vorbild daneben legen, wenn Simon eins geschickt hat.
2. **Probebild:** 640 Pixel, je Einstellung zwei bis drei Zeitpunkte, etwa 10 s je Bild. Alles auf ein Blatt neben das Vorbild, eine Liste der Unterschiede, alles auf einmal ändern. Drei bis vier Runden. Achten auf: Lücken in steilen Wellen, abgeschnittene Spitzen, schwebende Teile, ausgebrannte Fenster.
3. **Das beste Bild sofort an Simon,** mit der Uhrzeit für den Film.
4. **Zeit messen und nennen:** Sekunden je Bild × Bilder. Richtwert 4 Kerne ohne Grafikkarte, 1280×720, 16 Proben: 20 bis 35 s, zehn Sekunden Film also rund anderthalb Stunden. Schnelle Fahrten reichen in 960 Pixeln. Das ist mehr als das schnelle Zeitbudget. Verlangt Simon Kino, stehen in `arbeit/umfang.md` die zwei Zeilen `umfang: gründlich` und `quelle: <sein Satz>` und der Lauf bekommt `RENDER_MINUTEN=600`. Sonst bleibt es bei Bildern und Schnitt (`schnitt.py`).
5. **Rechnen setzt fort:** Fertige Bilder werden übersprungen, solange Größe, Proben und Szenen-Skript gleich sind. Ab dem ersten Filmbild das Skript also nicht mehr ändern. Das Wichtigste zuerst. Nach den ersten Bildern eines ganz ansehen.
6. **Ton trägt die Hälfte:** Klick genau auf das Bild, Raumklang, ein tiefer Ton. `scripts/kino_ton.py` erzeugt Klicks, Geprassel, Meer und Horn. Die Regel „keine selbst erzeugten Pieptöne“ aus `wissen/ton.md` gilt weiter für Musik und Bedienklänge; für diese Geräusche ist Code erlaubt. Gibt es eine passende freie Aufnahme (CC0), ist sie besser. Simon sagen, dass den Ton niemand gehört hat.
7. **Film:** `python3 <P>/fach/video/scripts/kino_ton.py film video/<name>/arbeit/bilder/film A,B,C ton.wav video/<name>/ausgabe/film.mp4`, dann prüfen wie jeder Film (`SKILL.md`, Schritt 5). `messen.py` meldet große, schnell ins Bild fallende Teile als „Bildsprünge“ (P0): Bilder an den genannten Stellen nebeneinander ansehen; bewegt sich das Teil dort Bild für Bild gleichmäßig, mit Bild als Beleg begründen, sonst beheben. Unter 1080 px kurzer Seite ist der Film nur eine Probe, keine Veröffentlichung.

**24 Bilder je Sekunde** sind hier die gewollte Ausnahme von 30 (Kinobild, ein Fünftel weniger Rechenzeit). Verlangt die Plattform 30: `K.FPS = 30` vor `K.neu()`. **Reel, 9:16:** `K.rechnen(…, breite=720, hoehe=1280)`, das Motiv dafür neu einrichten, nicht beschneiden; im Film Größe `720x1280` angeben.

## Fahrzeug oder Gerät im Regen (Probebild 24.12.2026, neben Simons Maßstab gelegt)
- **Fertiges freies Modell, nie selbst gebaut:** Auto „BMW27“ (CC0, Blender-Beispieldatei, download.blender.org/demo/test), sonst Poly Haven. Firmenzeichen und Kennzeichen löschen. Lack: dunkel, `Coat Weight` 1, Rauheit .24.
- **Nasser Boden ist die halbe Wirkung:** Rauschen teilt die Straße in Pfütze (Rauheit .03, glatt) und feuchten Asphalt (.26, mit Struktur). Spiegelndes Licht braucht etwas Helles darüber: lange, schmale Flächenlampe.
- Dazu `K.tropfen` auf Lack und Glas (30.000), Regen als dünne lange Stäbe, die nach Zeit fallen, kleine Spritzer, Tannen und Farn von Poly Haven über `K.Schwarm`, `K.dunst_auf` auf alle Materialien, Kamera auf 40 cm Höhe mit 50 bis 85 mm.
- **Kosten:** 1280×720 mit 32 Proben 3 bis 4 Minuten je Bild ohne Grafikkarte. Als Standbild gut, als Film nur mit Grafikkarte. Das sagen, bevor man anfängt.

## Mensch in Nahaufnahme (Probebild 24.12.2026)
MakeHuman-Figuren (`mensch.py`) wirkten nur wegen Material und Haar wie ein Computerspiel. Mit `K.haut_material`, `K.straehnen` für Haar und Bart (Haar-Netz ausblenden), glänzenden Augen (Rauheit .04, `Coat` 1), Stoffstruktur und Seitenlicht mit kaltem Kantenlicht trägt auch das Porträt. Kopf gerade richten, 85 mm, Hintergrund unscharf. Kurze Haare gelingen, lange und Pferdeschwanz noch nicht. Nur erfundene Figuren; ein echter Mensch nur mit seiner Zustimmung und auf Simons Wort.

## Wenn Simon den Look der bezahlten Reels will
Ehrlich sagen, was woher kommt: Fotoechte Menschen, Tiere und echte Straßen malt dort die Video-KI. Die kostet Geld und kann Einzelheiten verändern, also nur nach seinem Ja mit Betrag. Der kostenlose Teil ist derselbe wie hier: Kamera und Klötzchen in Blender. Fremde Marken und Firmenzeichen aus Reels übernehmen wir nicht.
Sculta (GPL, für KI gebaut) ist stark bei genauen Bauteilen und CAD-Dateien, seine Bilder sind einfache Vorschauen: Bauteil dort, Bild in Blender.

Gelernt aus: Prithvi-Web/cinematic-city-blender (MIT: messen statt raten, echte Einzelteile, erst Licht auf grauen Kästen), maskaads/promptosaur-3d (MIT: Lichtrollen, Kantenlicht, nie Frontlicht).
