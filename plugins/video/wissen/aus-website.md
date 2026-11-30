# Erklärvideo aus 3D-Szenen einer Website

Simon, 30.11.2026, zur Firmenseite mit elf 3D-Kapiteln: „für eine normale Website zu viel animiert … diese Ergebnisse kann man super nutzen für ein kleines Erklärvideo, dass man das alles clean hintereinander ablaufen lässt und daraus ein Video macht, vielleicht noch mit Stimme.“ Der Website-Bauer verweist dafür hierher (Website-Bauer 2d).

## Wann
Wenn eine Website schon 3D-Szenen hat (three.js, je Szene ein Fortschritt `p` 0…1, gesteuert vom Wischen) und die Geschichte als Video erzählt werden soll: Erklärvideo für die Startseite (eingebettet, startet auf Klick), Messe-Bildschirm, LinkedIn, Vertrieb.

## Ablauf
1. **Storyline aus den Szenen** (Stopp 1 wie im Skill): Reihenfolge der Kapitel, je Kapitel ein Satz Sprechertext, Länge 60–90 s (Reel 30–45 s im Hochformat). Nur, was im Bild ist (Text passt zum Bild). Die Kamerafahrten der Website bleiben, Scroll-Übergänge werden zu Schnitten oder durchgehenden Fahrten.
2. **Bilder rendern ohne Echtzeit**: Die Seite wird mit Playwright geöffnet, die Uhr wird ersetzt (`performance.now`, `requestAnimationFrame` und `Date.now` auf eine eigene Bildzeit), und für jedes Bild wird `p` bzw. der Szenenzustand gesetzt und ein Bild gespeichert (`canvas.toDataURL` oder Bildschirmfoto der Bühne). So entsteht jedes Bild in voller Qualität, auch ohne Grafikkarte: Die Software-Grafik ist langsam, aber für ein Video egal. Ruckel-Bremse und Software-Stufe der Website dabei ausschalten (volle Pixeldichte, Bloom, Schatten an). Figuren, die „nach der Uhr“ laufen, laufen mit der Bildzeit.
3. **Texte**: HTML-Textblöcke der Website werden nicht mitgefilmt, sondern als Bauchbinden/Untertitel im Video gesetzt (Hausschrift, ruhig). Untertitel immer als eigene Spur und eingebrannte Fassung für stumme Wiedergabe.
4. **Stimme** nach `stimmen.md` (lokal, lizenzsauber; schnell: Pocket TTS, Endfassung nach Simons Gehör). Text sprechbar schreiben, Zahlen ausschreiben.
5. **Schnitt und Ton** nach `handwerk.md` und `ton.md` (ffmpeg): 30 fps, H.264, 1920×1080 und 1080×1920, Lautheit messen.
6. **Prüfen**: `messen.py`, Kritiker, Vorschau an Simon (Stopp 2).

## Grenzen
- Firmen-Material (Arbeitgeber, Kunden) bleibt privat: nichts hochladen, keine fremden Dienste, nichts davon ins öffentliche Repo.
- Echte Bauteile, Zahlen und Aussagen nur, wie sie auf der Website belegt sind; Annahmen bleiben in der Austauschliste.
