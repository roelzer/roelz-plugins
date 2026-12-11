# 3D-Modelle im Video: Maßstab, Herkunft, Bau, Blindvergleich

Anlass (Simon, 11.12.2026): Ein Firmen-Erklärvideo bekam selbst gebaute, „ganz ganz schlichte“ 3D-Modelle ohne Kontur und Detail, weit unter der früheren Produktvorstellung derselben Firma. „Das macht 0,0 besser, wie ohne den Skill zu arbeiten.“ Ursache: Der Skill hatte für 3D-Modelle keine Regel und keine Prüfung. Die Erfahrung lag nur im Website-Skill (`fach/website/wissen/geschmack.md`: „Kein selbstgebautes 3D-Hauptobjekt“, „Gleicher Detailgrad für alle Modelle“, „klare, gefräste Kanten“).

Gilt für jedes Video, in dem ein Gegenstand in 3D zu sehen ist (three.js, Blender, glTF), auch als Nebenrolle.

## 1. Der Maßstab kommt vor dem ersten Modell
- **Maßstab** ist das Beste, was Simon für diese Firma oder dieses Thema schon abgenommen hat: frühere Produktvorstellung, 3D-Szenen der Firmenseite, Simons eigener Entwurf. Gibt es nichts davon, sind es 3 echte Vorbilder aus der Welt des Themas (Hersteller-Animationen, Produktfilme), als Standbild gespeichert.
- Die Standbilder des Maßstabs liegen im Projekt unter `video/MASSSTAB/` (privat, nie ins öffentliche Plugin-Repo). Fehlen sie, suchst du sie: frühere `video/*/`, Website-Ordner, Gehirn, Simons andere Repos (Werkzeug `list_repos`), Projektdateien. Liegt der Maßstab in einem Repo, auf das du keinen Zugriff hast, sagst du Simon in einem Satz, welches Repo du brauchst, und arbeitest mit den Standbildern weiter, die du hast. Zugang ist keine Auswahlfrage.
- **Modelle aus dem Maßstab übernimmst du**, statt sie neu zu bauen (glTF, three.js-Szene der Website, Blender-Datei). Das ist der schnellste Weg auf dasselbe Niveau.

## 2. Woher das Modell kommt (in dieser Reihenfolge)
1. Vorhandene Modelle der Firma oder des Maßstabs (siehe oben), CAD-Daten des Herstellers (STEP, STL, glTF).
2. Freie, fotografisch erfasste Modelle mit Lizenz (Poly Haven, CC0; Sketchfab nur CC0/CC BY, nie NC), Eintrag in `LIZENZEN.md`.
3. Selbst gebaut nach Foto- oder Datenblatt-Vorlage, mit den Mindestwerten aus Abschnitt 3.
**Verboten:** ein Hauptobjekt aus nackten Grundformen (Zylinder, Box, Kugel ohne Fase, ohne Anbauteile, ohne Material). Claude modelliert aus dem Kopf nur einfache Formen; das sieht man sofort.

## 3. Mindestmaß für ein selbst gebautes Modell
Jeder Punkt wird im SPEC als Zahl festgelegt und im Blindvergleich geprüft:
- **Vorlage:** mindestens 2 echte Fotos oder eine Maßzeichnung des Gegenstands in `video/<name>/arbeit/vorlage/`. Proportionen werden daraus abgemessen, nicht geschätzt.
- **Teile:** mindestens 12 erkennbare Einzelteile beim Hauptobjekt (Gehäuse, Deckel, Stutzen, Flansche, Schrauben, Typenschild, Kabel, Bedienteil …). Das Auge erkennt ein Produkt an seinen Anbauteilen, nicht am Grundkörper.
- **Kanten:** jede Außenkante gefast oder gerundet (Bevel 1–3 % der Teilgröße), damit Licht eine Kontur zeichnet. Ohne Fase gibt es keine Glanzkante.
- **Material:** physikalische Werte (Metall 0,9–1,0 metallisch, Rauheit 0,2–0,5; Lack 0 metallisch, Rauheit 0,3–0,6; Glas mit Brechung bzw. Fresnel-Kante). Feine Struktur (gebürstet, Prägung, Schrift auf dem Typenschild) über Textur oder Normalenkarte.
- **Gleicher Detailgrad** für alle Modelle in einem Film. Neben einem guten Modell fällt ein schnelles sofort auf.
- **Licht:** Studio-Umgebung (HDRI oder `RoomEnvironment`) plus Führungs-, Füll- und Kantenlicht im Verhältnis 2:1 bis 3:1, weicher Bodenschatten, Kontaktschatten. Die Kantenlicht-Linie trennt das Objekt vom dunklen Grund.
- **Verwandlung statt Erscheinen** (wie Simons Maßstab): Drahtgitter → Glas mit sichtbarem Innenleben → fertige Oberfläche, Kamera fährt langsam hinein (etwa 3° je Sekunde, Brennweite 50–100 mm).

## 4. Wie gerendert wird
- **Bevorzugt Blender als Python-Modul** (`pip install bpy` in einer eigenen Umgebung, kostenlos, keine Oberfläche nötig): Modell oder glTF laden, Szene per Skript, Cycles mit 64–128 Samples und Entrauschen, AgX. Ohne Grafikkarte rund 20–60 s je Bild in 1080p. Darum: erst ein Standbild je Station (Stilprobe), dann nur die Heldenfahrten als Bildfolge (3–5 s je Station), Text und Schnitt darüber mit HyperFrames oder ffmpeg. Vor dem Rendern ein Testbild messen und die Gesamtzeit als Uhrzeit nennen. Start immer über `bash <Plugin>/fach/video/scripts/blender.sh <szene.py>` (gepinnte Version, richtet sich selbst ein). Kostenlose Werkzeuge sind seit 11.12.2026 dauerhaft freigegeben (Abschnitt 4a). Lehnt die Umgebung trotzdem ab, baust du mit three.js nach Abschnitt 3 weiter und sagst Simon, dass es dann weniger fotoreal wird.
- **three.js** nur, wenn das Modell aus dem Maßstab schon three.js ist oder Blender nicht läuft. Dann mit `MeshPhysicalMaterial`, PMREM-Umgebung, Schatten an, doppelte Auflösung und verkleinern (`aus-website.md`).

### 4a. Abgenommener Weg bei Qualitätsauftrag (Simon, 11.12.2026: „schon viel besser“)
Erklärvideo Wald und Forst: three.js im Browser wirkte trotz Nebel, Licht und CC0-Modellen wie ein Spiel. Blender Cycles mit denselben Modellen wirkte fotoreal.
- **Freie Werkzeuge ohne Einzelabfrage:** Simon hat am 11.12.2026 kostenlose Werkzeuge grundsätzlich freigegeben („du kannst all mögliche Tools gern nutzen“): Blender (über `blender.sh`), MakeHuman, Poly Haven, Kenney, Quaternius. Lehnt die Sicherheitsprüfung der Umgebung trotzdem ab, sag es Simon in der ersten Nachricht (Stopp 1) mit dem Grund, damit sein Ja nicht erst nachts fehlt; bis dahin Stilproben und Szenenaufbau vorbereiten. Bleibt es blockiert, gilt der three.js-Rückfall aus Abschnitt 4. Kostenpflichtiges (Grafikkarte mieten, Bezahl-Modelle) bleibt freigabepflichtig.
- **Drei Stufen:** Stufe 1 ein fotoreales Standbild der Hauptszene (Stilprobe). Stufe 2 je Station ein Standbild in derselben Qualität (Blender, echte Modelle; je Bild wenige Minuten), im Probevideo mit langsamem Zoom und Stimme. Stufe 3 erst nach der Freigabe: Kamerafahrten bzw. 4K-Ebenen, mehr Samples, Feinschliff.
- **Modelle und Licht:** Holen mit `python3 <Plugin>/fach/video/scripts/polyhaven.py suche <wort>` und `… modell <id> --ziel video/<name>/arbeit/modelle --lizenzen video/<name>/LIZENZEN.md` (bzw. `hdri <id>`), mit Prüfsumme und Lizenzzeile. Bäume, Boden, Pflanzen, Totholz, Möbel und Texturen von Poly Haven (CC0), Umgebungslicht als Poly-Haven-HDRI, Figuren aus MakeHuman-Systemdaten (CC0). Selbst gebaute Maschinen bleiben im Dunst oder in der Ferne, nie in Nahaufnahme.
- **Ohne Grafikkarte: Standbilder statt Bildfolge.** Je Szene ein 4K-Standbild (3840×2160) in Cycles, mit Vorder-, Mittel- und Hintergrund als getrennte Ebenen (transparente PNG). Gemessen: rund 11 Minuten je 4K-Szene auf 4 CPU-Kernen. Die Kamerafahrt entsteht in HyperFrames aus den Ebenen (Parallaxe, langsamer Zoom, Dunst darüber), Text und Ton wie gewohnt.
- **Zeit:** 9 Szenen ≈ 1¾ Stunden Rendern. Erst ein Standbild als Stilprobe an Simon, dann alle Szenen, dann der Film.

### 4b. Szene dicht, Menschen realistisch (Simon, 11.12.2026)
Anlass: Im Testfilm stand ein Sessel mit einer Pflanze vor einer leeren Wand. Simon: „beim Sessel bitte mehr Details, auch im Hintergrund, zeig mir auch Beispiele mit einer Person“.
- **Ort statt Objekt:** Boden und Wände bekommen echte Texturen (`polyhaven.py textur <id>`, z. B. `wood_floor`, `beige_wall_001`; Farbe, Rauheit und Normalen), dazu mindestens fünf freie Modelle im Bild, die zum Ort passen (Wohnzimmer: Sofa, Sessel, Tisch, Bücher, Pflanze; Technikraum: Rohre, Regal, Werkzeug). Zwei Wände als Ecke statt einer Fläche, Licht von Fenster und Lampe. Leere Wandflächen über einem Drittel des Bildes vermeiden.
- **Menschen:** `python3`-Modul `<Plugin>/fach/video/scripts/mensch.py` im Szenen-Skript importieren, `mensch.mensch(x, y, rz, kleidung=…, haar=…, haut=…)`. Es richtet MPFB 2.0.18 und die MakeHuman-Systemdaten (CC0) beim ersten Mal selbst ein (feste Prüfsummen, ca. 300 MB), senkt die Arme aus der A-Haltung des Rigs (Ellbogen außen unter der Schulter) und gibt Rig und Körper zurück. Kleidung ohne Aufdruck wählen (`male_casualsuit01`, `male_worksuit01` für Monteure, `female_casualsuit01`). Aufbau dauert etwa 1 Minute je Figur.
- **Menschen bewegen sich, nie starr** (Simon, 11.12.2026: „das ist doch alles so starr“): Jede Figur bekommt eine echte Bewegungsaufnahme über `<Plugin>/fach/video/scripts/bewegung.py`: `bewegung.uebertrage(rig, "erklaeren_ruhig", dauer_s=…)` und im Render-Durchlauf je Bild `scene.frame_set(f + 1)`. Klips: `erklaeren_ruhig` (steht locker, kleine Gesten), `erklaeren_zeigen` (Monteur erklärt und zeigt zur Seite), `erklaeren_lebhaft` (große Gesten, sparsam). Quelle CMU-Mocap, frei auch für Firmen, Prüfsumme fest; Zeile in `LIZENZEN.md` mit `bewegung.lizenz(...)`. Erst ein Kontaktblatt aus 4 Bildern ansehen (Arme, Kopf, Blickrichtung), dann den ganzen Clip rendern. Video-KI (Bild zu Video, z. B. Veo) kostet Geld und kann das Produkt verändern: nur nach Simons Ja mit Betrag.
- **Grenze ehrlich nennen:** MakeHuman-Figuren tragen Halbtotale und mittlere Entfernung. Gesichter in Nahaufnahme wirken nach Computerspiel; dann Figur von hinten, angeschnitten oder unscharf im Hintergrund zeigen.

## 5. Blindvergleich gegen den Maßstab (harte Prüfung)
1. Nach der Stilprobe und nach dem Entwurf: `python3 <Plugin>/fach/video/scripts/massstab.py blatt --kandidat <Bilder oder Video> --massstab video/MASSSTAB --ziel video/<name>/pruefung/massstab` baut ein Vergleichsblatt mit den Seiten A und B in zufälliger Reihenfolge. Die Zuordnung steht verschlüsselt in `schluessel.json`.
2. Der Agent `video-kritiker` sieht nur das Blatt (nicht, welche Seite deine ist) und urteilt je Punkt (Detail, Kontur, Material, Licht, Gesamteindruck), welche Seite besser ist.
3. `python3 <Plugin>/fach/video/scripts/massstab.py urteil --ziel video/<name>/pruefung/massstab --besser <A|B|gleich> --detail … --kontur … --material … --licht …` trägt sein Urteil ein und schreibt `massstab.json` mit `erreicht: true/false`.
4. **Erreicht** heißt: der Kandidat ist gleich gut oder besser im Gesamteindruck und verliert keinen Punkt bei Detail und Kontur. Sonst wird das Modell verbessert (Teile, Fasen, Material, Licht), höchstens 3 Runden. Danach geht der Film nur als „Entwurf, Maßstab nicht erreicht“ mit dem Vergleichsblatt an Simon, nie als fertig.
5. Die Abschluss-Sperre lässt kein fertiges 3D-Video durch, solange `massstab.json` fehlt, und erinnert bei `erreicht: false` an die ehrliche Meldung.
