# Erklärvideo aus 3D-Szenen einer Website

Simon, 30.11.2026, zur Firmenseite mit elf 3D-Kapiteln: „für eine normale Website zu viel animiert … diese Ergebnisse kann man super nutzen für ein kleines Erklärvideo, dass man das alles clean hintereinander ablaufen lässt und daraus ein Video macht, vielleicht noch mit Stimme.“ Der Website-Bauer verweist dafür hierher (Website-Bauer 2d).

## Wann
Wenn eine Website schon 3D-Szenen hat (three.js, je Szene ein Fortschritt `p` 0…1, gesteuert vom Wischen) und die Geschichte als Video erzählt werden soll: Erklärvideo für die Startseite (eingebettet, startet auf Klick), Messe-Bildschirm, LinkedIn, Vertrieb.

## Ablauf
1. **Storyline aus den Szenen** (Stopp 1 wie im Skill): Reihenfolge der Kapitel, je Kapitel ein Satz Sprechertext, Länge 60–90 s (Reel 30–45 s im Hochformat). Nur, was im Bild ist (Text passt zum Bild). Die Kamerafahrten der Website bleiben, Scroll-Übergänge werden zu Schnitten oder durchgehenden Fahrten.
2. **Bilder rendern ohne Echtzeit**: Die Seite wird mit Playwright geöffnet, die Uhr wird ersetzt (`performance.now`, `requestAnimationFrame` und `Date.now` auf eine eigene Bildzeit), und für jedes Bild wird `p` bzw. der Szenenzustand gesetzt und ein Bild gespeichert (`canvas.toDataURL` oder Bildschirmfoto der Bühne). So entsteht jedes Bild in voller Qualität, auch ohne Grafikkarte: Die Software-Grafik ist langsam, aber für ein Video egal. Ruckel-Bremse und Software-Stufe der Website dabei ausschalten (volle Pixeldichte, Bloom, Schatten an). Figuren, die „nach der Uhr“ laufen, laufen mit der Bildzeit.
3. **Texte**: HTML-Textblöcke der Website werden nicht mitgefilmt, sondern als Bauchbinden/Untertitel im Video gesetzt (Hausschrift, ruhig). Untertitel immer als eigene Spur und eingebrannte Fassung für stumme Wiedergabe.
4. **Stimme** über Gemini mit `scripts/stimme.py` (Simon, 10.12.2026); lokal nach `stimmen.md` nur, wenn es „KEINE GEMINI-STIMME“ meldet. Text sprechbar schreiben, Zahlen ausschreiben.
5. **Schnitt und Ton** nach `handwerk.md` und `ton.md` (ffmpeg): 30 fps, H.264, 1920×1080 und 1080×1920, Lautheit messen.
6. **Prüfen**: `messen.py`, Blindvergleich gegen den Maßstab (`3d-modelle.md`, Abschnitt 5), Kritiker, Vorschau an Simon (Stopp 3). Vorher wie im Skill: Stil (Stufe 1), Probevideo mit Stimme (Stufe 2).

## Gelernt bei der ersten Probe (Firmenseite, 30.11.2026)
- **Nicht über das Scrollen steuern,** sondern direkt über den Szenen-Manager der Seite (Szene aktivieren, Zustand setzen). Die Website sollte dafür einen Schalter `?video` haben, der Ruckel-Bremse und Software-Stufe sicher abschaltet; ein bloßes „volle Qualität“ reicht nicht, weil die Bremse wegen der eigenen Bildzeit (33 ms je Bild) sonst anspringt.
- **Zwischen Zustand und Kamera sitzt meist eine Feder:** den Zustand je Bild weich vorgeben und nur an Schnitten hart springen; vor einem Schnitt kurz auf dem Endwert halten.
- **Erst rendern, wenn alle Szenen aufgewärmt sind** (Aufwärmen setzt Federn zurück).
- **Bildzeit weiterschalten und Bild abholen im selben Aufruf**, sonst ist das Bild schwarz.
- **Kantenglättung:** Ohne Grafikkarte doppelt so groß rendern und verkleinern (3840×2160 → 1920×1080). Gemessen: etwa 2,7 s je Bild, 75 s Film in rund 1¾ Stunden; einfach gerendert 0,8 s je Bild, aber treppige Kanten.
- **3D-Beschriftungen der Website** (HTML über der Zeichenfläche) fehlen im Video; sie kommen als Bauchbinden oder werden im Video neu gesetzt.
- **Look-Ausnahme:** Die Regel gegen dunkle Flächen mit Bloom in `handwerk.md` gilt nicht, wenn das Video den abgenommenen Look einer Website übernimmt.
- **Lesezeit** (Simon, 30.11.2026: „das Probevideo hat zu wenig Zeit zum Mitlesen“): Jede Bauchbinde und jeder Untertitel steht mindestens 2,5 s plus 0,35 s je Wort (etwa 3 Wörter/s). Lieber Text kürzen und Fahrten verlangsamen als Bilder hetzen; zwischen Sätzen 0,6–1,0 s Luft. Zeitplan zuerst als Tabelle mit Lesezeit-Check.
- **Text:** Untertitel und Bauchbinde nicht gleichzeitig groß; Bauchbinde kurz einblenden, Untertitel klein darunter.
- **Stimme:** Eingebaute Stimmen von Pocket TTS haben keine dokumentierte Lizenz – nur im lokalen Notweg und nur für Entwürfe.
- Diese Videos sind keine HyperFrames-Kompositionen: Stilprobe ist ein kurzer gerenderter Ausschnitt, geprüft wird mit `messen.py` ohne `--hf-check`.

## Grenzen
- Firmen-Material (Arbeitgeber, Kunden) bleibt privat: nichts hochladen, keine fremden Dienste, nichts davon ins öffentliche Repo.
- Echte Bauteile, Zahlen und Aussagen nur, wie sie auf der Website belegt sind; Annahmen bleiben in der Austauschliste.
