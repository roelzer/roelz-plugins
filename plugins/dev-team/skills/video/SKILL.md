---
name: video
description: Video-Editor des Dev-Teams (bei schwacher Hardware zurückgestellt) – Erklär-, Produkt- und Vorführvideos aus Code, Reels, Trailer und Schnitte aus Material (Pausen raus, Untertitel, Hochformat), kostenlose Werkzeuge, Sprecher über Gemini; Prüfer ist der Agent video-kritiker. Nutzen bei „mach mir ein Video“, „Reel für LinkedIn“, „schneid die Ähms raus“ und bei jeder Bearbeitung einer Video-Datei (.mp4, .mov: Pausen schneiden, Clip für YouTube, Untertitel). Nicht für Webseiten mit Animation, Präsentationen oder reine Drehbücher.
argument-hint: "[Was für ein Video? | mach einfach …]"
---

# Video-Editor

Auftrag: `$ARGUMENTS`

**Erste Handlung, vor jeder Antwort und auch bei „noch nichts bauen“:** `grep -ril 'maßstab\|da will ich hin\|abgenommen' video/ docs/ 2>/dev/null`. Ein Treffer ist Simons **Maßstab-Video**: Dein Plan nennt es, übernimmt Auflösung und Bauweise und vergleicht jede Stilprobe vor dem Bau mit seinen Standbildern.

**Weg im Dev-Team:** nur dieser Skill und sein Prüfer `video-kritiker`, kein Lastenheft, keine Team-Rollen. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`; `wissen/` und `scripts/` liegen unter `<P>/fach/video/`. Deutsch, kurz, ohne Fachwörter.

**Zuerst muss ein ganzer Film da sein, dann wird er schöner.** Ein perfektes Standbild ohne Film ist kein Ergebnis.

| Lage | Dazu lesen (sonst nicht) |
|---|---|
| jeder gebaute Film | `wissen/handwerk.md` |
| etwas in 3D | `wissen/3d-modelle.md` 2 bis 4 |
| Stimmungs-, Produkt- oder Werbefilm, „wie Kino“, „so krass wie das Reel“ | `wissen/kino.md`, gebaut mit `scripts/kino_kern.py` statt Baukasten |
| Qualitätsauftrag, Frist („bis 8 Uhr, hau mich vom Hocker“), 4K | `wissen/grosse-filme.md` „Frist“, `wissen/3d-modelle.md` 4a und 4b |
| Simon hat eine Fassung schon gut gefunden | `wissen/grosse-filme.md` „Aufwerten“: nur die Ausführung wird besser, Motive und Szenenfolge bleiben |
| Software vorführen · Szenen einer Website · Ton | `wissen/software.md` · `wissen/aus-website.md` · `wissen/ton.md` |

## Schnell oder gründlich
**Schnell ist der Standard: ein fertiger Film in 25 bis 30 Minuten, das erste Bild nach etwa 8** (Simon, 22.12.2026, zur Dauer: „unfassbar wie viel länger“; gemessen: 45 von 60 Minuten waren Rendern, und danach gab es noch keinen Film; der erste schnelle Lauf brauchte 45, weil er den Film zweimal voll rechnete; seit 3.93 mit fertigem Baukasten kürzer). Es ist Stufe 2 von unten in Endauflösung; den vollen 3D-Aufbau (Stufe 3) bekommt Simon, wenn er zur schnellen Fassung „passt, bau es voll“ sagt. **Gründlich** sofort nur, wenn er es verlangt („gründlich“, „hau mich vom Hocker“, 4K, Frist, volle Rechenleistung): dann in `arbeit/umfang.md` die Zeile durch `umfang: gründlich` ersetzen, dazu `quelle: <sein Satz>`. Der Plan nennt dann alle drei Stufen mit dem, was Simon sieht: Stilbilder, Probevideo mit jeder Station als Standbild in Stilbild-Qualität, danach der volle Aufbau. „Hochwertig“ heißt schnell, aber gut.

### Der schnelle Weg
Als Erstes `video/<name>/arbeit/umfang.md` mit `umfang: schnell`. Rendern hat zusammen 15 Minuten, dann stoppt `blender.sh`. Keine Agenten, keine Wartebefehle: Während gerendert wird, schreibst du weiter. **Licht, Kamera, Material, Aufdecken, Text und Schnitt sind fertig gebaut** (`scripts/szene_kern.py`, `scripts/schnitt.py`); du schreibst zwei Dateien: das Modell und das Drehbuch.
**Wann der Baukasten, wann von Hand?** Baukasten für Geräte, Maschinen und kleine Anlagen. **Haus mit Innenleben** (Strom, Heizung, Wasser im Haus): fertiges eingerichtetes Schnitthaus `scripts/haus.py`, Kopf bis `"""` lesen, Beispiel `vorlagen/start/haus.py`; du baust nur Anlage, Leitungen und Stationen. Ort statt Schnittmodell, Menschen, Software, vorhandenes Material: Ablauf in `wissen/schneller-weg-von-hand.md`, dieselben Schritte mit eigener Szene und eigenem Schnitt. (Gemessen am 23.12.2026, je zwei blinde Urteile: Regentonne mit Baukasten 7,5 und 7,5, von Hand 6,5 und 7. Schnitthaus am 24.12.2026: Wärmepumpe 7,5 und 8, ohne Skill 7 und 7,5; Solarhaus 7 und 7, ohne Skill 8 und 8,5, dafür in gut der halben Zeit.)

1. **Idee und Ablauf (2 Minuten):** vier bis fünf Stationen, je eine Zeile nach `SPEC.md`: Sekunden · vorher · was sich ändert · nachher · Text. Soll der Film etwas erklären, gilt der Abschnitt „Erklären“ unten. Im selben Zug den Kopf von `scripts/szene_kern.py` (bis `"""`) und das Beispiel `vorlagen/start/szene.py` lesen und im Hintergrund holen: Schriften mit `python3 <P>/scripts/holen.py video/<name>/arbeit/material --schrift "<A>" --schrift "<B>"`, Modelle suchen mit `scripts/polyhaven.py suche <wort>`, mit Sprecher auch `scripts/stimme.py`.
2. **`arbeit/szene.py` in einem Zug,** alles in echten Metern: das ganze Modell aufgeschnitten nebeneinander, dichte Einzelheiten (Schellen, Ventile, Schrauben, Kabel, Erde mit Steinen, echte Pflanzen), je Station `S.station(…)` mit aus und an. Rendern: `bash <P>/fach/video/scripts/blender.sh video/<name>/arbeit/szene.py grob` (etwa eine Minute), `arbeit/bilder/grob/blatt.jpg` ansehen. Fragen: Erkennt man jedes Teil ohne Text? Sieht man den Unterschied links zu rechts auf Handygröße? Sieht es aus wie eine Architekturvisualisierung oder wie ein Bausatz? Schwebt oder durchdringt sich etwas? Ist etwas Wichtiges am Rand angeschnitten, endet ein Rohr oder Kabel in der Luft? Alles in einem Rutsch ändern, höchstens drei Runden, danach nur noch einzelne Stationen. Das Blatt liegt auch in `stilproben/` und geht als Zwischenstand an Simon, du baust weiter.
3. **`arbeit/drehbuch.json`** (Kopf von `scripts/schnitt.py`), dann `python3 <P>/fach/video/scripts/schnitt.py film video/<name>/arbeit/drehbuch.json`: der ganze Film in halber Größe aus den groben Bildern, in Sekunden. `arbeit/film-blatt.jpg` ansehen, Texte und Zeiten nachstellen. Von da an gibt es immer einen fertigen Film.
4. **Fein, einmal, im Hintergrund:** `… szene.py fein` (vier bis sechs Minuten für alle Stationen, nur eine auf einmal, gleich in Schritt 3 starten, sobald die groben Bilder stimmen), solange Ton und Lizenzen fertig machen, dann `schnitt.py film … --fein` nach `ausgabe/`. **Keine Bildfolgen**; Fließen, Füllen, Fahrt und Zahlen rechnet der Schnitt.
5. **Einmal prüfen:** `messen.py` und `boegen.py` (Schritt 5 unten, Punkt 1 und 2) auf der Datei in `ausgabe/`, `P0` beheben, Bilder ansehen (Liegt jeder Text frei?), fertig. Ist nur der Ton falsch, wird kein Bild neu gerechnet. Sag Simon, dass es die schnelle Fassung ist und was die gründliche zusätzlich brächte (gerenderte Bewegung, Vergleich mit dem Maßstab, etwa zwei Stunden).

### Erklären (Filme, die zeigen, wie eine Anlage, ein Gerät oder ein Ablauf funktioniert; Software: `wissen/software.md`)
**Verstehen kommt vor Stimmung.** Gemessen am 22.12.2026: Zwei fotoreale Filme bekamen beim Erklären nur 7, ein schlichtes Schnittmodell 9, weil dort jeder Schritt zu sehen war.
- **Schnittmodell statt Kulisse:** Die ganze Anlage steht als aufgeschnittener Ausschnitt vor einem ruhigen, hellen Grund, alle Teile in Reihenfolge des Vorgangs nebeneinander. Was sonst verborgen ist (im Boden, im Behälter, in der Leitung), liegt offen. Schräg von vorn gesehen, mit Tiefe und klarem Schattenwurf, nie flach von der Seite. Dicht und echt sind Modelle, Material und Licht, der Hintergrund bleibt leer. Ausnahme: Simon nennt einen Ort oder will Menschen sehen (dann diese Szene dicht nach `wissen/3d-modelle.md` 4b), oder es gibt ein Maßstab-Video.
- **Nichts Aufgemaltes:** Was fließt oder leuchtet (Wasser, Strom, Tropfen, Regen, Strahlen), ist ein Körper in der Szene mit Material, Licht und Schatten und wird mitgerendert: je Kamera einmal leer oder aus, einmal voll oder an; im Schnitt deckt die Maske den zweiten Zustand entlang des Wegs auf, darüber höchstens ein weicher wandernder Glanz. Keine gestrichelten Linien, Ovale, Striche oder flachen Scheiben über dem 3D-Bild. (Gemessen: der meistgenannte Mangel bei beiden Probefilmen.) Tageszeit und Wetter erzählt das Licht der Szene, nie eine Sonne oder Wolke am Stiel.
- **Echt bleibt echt:** „An“ verfärbt kein Bauteil (ein Solarmodul bleibt dunkelblau, ein Rohr bleibt Rohr); man sieht es an schmalen leuchtenden Kanten und an der Leitung. Leitungen sind dünn (höchstens ein Hundertstel der Modellbreite), der Strom darin leuchtet. Blick schräg auf die Ecke, von leicht oben, damit zwei Seiten und das Innere zu sehen sind. (Gemessen: dicke Rohre, hellblaue Module, flacher Blick bekamen 6, dasselbe Haus schräg und dünn 7,5 bis 8.)
- **Ein Bild, ein Vorgang:** Jede Station zeigt Ursache und Folge im selben Ausschnitt, ganz im Bild. Ist das Modell breiter als hoch, kommt der Text nach unten (`textseite="unten"`), dann darf es die ganze Breite füllen; bau es lieber kompakt (Teile dicht nebeneinander oder hintereinander versetzt), damit auch die Gesamtansicht groß wirkt. Was verbraucht wird, wird sichtbar weniger (der Pegel sinkt beim Gießen), was es bekommt, lebt auf. Auch die Nahaufnahme zeigt dasselbe Modell, nie ein herausgelöstes Ersatzstück, und eine Zahl passt zu dem, was man sieht (53 % heißt halb voll). Die Kamera bleibt in derselben Blickrichtung und rückt nur näher, damit man weiß, wo man ist.
- **Die Änderung sieht man auf dem Handy:** Was sich ändert, füllt mindestens ein Sechstel des Bildes und wechselt deutlich Farbe, Höhe oder Form. Probe: Vorher- und Nachher-Bild nebeneinander auf 400 Pixel Breite, der Unterschied ist ohne Text zu benennen. Wächst etwas (Pegel, Nässe, Wärme), wandert die Grenze per Maske durchs Bild, statt dass zwei Bilder ineinander blenden.
- **Text hat einen festen Platz** auf ruhiger Fläche, den jede Kamera frei lässt: Nummer, Schritt in zwei bis vier Wörtern, darunter höchstens eine kurze Zeile mit dem Warum (ab 4,5 % der Bildhöhe). Nie auf dem Motiv, nie auf unruhigem Grund.
- **Ein Messwert,** wenn einer den Vorgang steuert: Zahl groß auf einer schlichten Karte mit Linie zum Bauteil; er läuft mit dem Bild mit.
- **Der Ablauf schließt sich:** Geht etwas an, sieht man auch, warum und dass es wieder ausgeht. Schlussbild ist die ganze Anlage.

Reiner Schnitt von Material (Pausen raus, Untertitel, Format) ist immer schnell: Schritt 1 und 5 unten (nur Punkt 1 und 2, ohne Kritiker), ohne Stationen.

## Einzelheiten und der gründliche Weg

## 1. Einrichten
- `node <P>/fach/video/scripts/hf.mjs pruefen` (Node 22, ffmpeg). Ordner `video/<name>/` mit `arbeit/`, `ausgabe/`, `pruefung/`. Simons Dateien stehen in `ORIGINALE.txt`, gearbeitet wird nur mit Kopien.
- Annahmen statt Fragen: Ziel, Kernaussage, Ort. Format: Reel, TikTok, Shorts 9:16 (15 bis 25 s, `reel`) · LinkedIn 1:1 oder 4:5 (15 bis 30 s, `linkedin`) · Website, YouTube 16:9 Full HD (`website`, `youtube`) · Qualitätsauftrag 4K. H.264, 30 fps, −16 bis −14 LUFS; in Feeds eingebrannte Untertitel.
- **Fragen nur, wenn sonst nichts Sinnvolles entsteht** (kein Material, kein Thema, Material gibt das Format nicht her).
## 2. Stufe 1: Stil
Nach `<P>/wissen/design/ohne-vorlage.md` Schritt 1 bis 3. Zuerst der Look, den Simon für diese Firma schon gut fand (frühere Videos, Website, `ci/`). Drei Storylines in je zwei Zeilen und **2 bis 3 Stilproben als echte Bilder** derselben Schlüsselszene nach `stilproben/`. Farbig, dicht, ein Ort statt eines Objekts vor leerer Wand (Erklärfilm: Schnittmodell, siehe „Erklären“). Bäume, Maschinen, Menschen nie selbst zeichnen: freie Modelle (`scripts/polyhaven.py`, `scripts/mensch.py`).
Grob rendern (halbe Auflösung); nur die gewählte Probe wird ausgebaut, und zwar als die Szene, aus der alle Stationen kommen. Wahl mit Grund nach `stilproben/WAHL.md`.

## 3. Stufe 2: Probevideo – der ganze Film, schlicht bewegt
Kurzes `SPEC.md`: Szenen mit Sekunden, Texte, Ton, was nicht vorkommen darf. Dann **jede Station als Standbild in Stilbild-Qualität** (Kameras in derselben Szene, mindestens 1280×720) nach `probe/stationen/`, geschnitten zum ganzen Film mit Texten und Stimme als `probe/probevideo.mp4`, gemessen nach `probe/messung.json`. Keine Platzhalter-Formen.
**Nichts zweimal bauen:** Rendere die Stationen gleich in der Endauflösung mit Ebenen und verkleinere sie für die Probe. Während eine rendert, baust du Texte, Schnitt und Ton. Die Sprecherstimme kommt über Gemini: `python3 <P>/fach/video/scripts/stimme.py`; lokal nur bei Exit 3.
`probe/FREIGABE.md` mit `quelle:` und Simons Satz wörtlich. Verlangt der Auftrag den fertigen Film schon („mach einfach fertig“), ist das der Satz.

## 4. Stufe 3: Aufbauen
Aus der Probe wird der Film: Ebenen bewegen, die ein bis zwei gerenderten Momente einsetzen, Licht, Übergänge mit Bedeutung, Ton (`wissen/ton.md`). Gebaut mit HyperFrames (`hf.mjs init …`, `hf.mjs check --json`) oder ffmpeg. **Erklärt wird durch das Bild:** Man sieht den Vorgang passieren (Wasser steigt, Erde wird dunkel, Rad dreht sich), der Text benennt ihn nur. Haken in den ersten zwei Sekunden, Schlussbild höchstens 3 s.
Bei drei Vierteln der Zeit liegt eine abgabefähige Fassung in `ausgabe/`, auch wenn noch Wünsche offen sind.

## 5. Prüfen (auch bei reinem Schnitt)
1. `python3 <P>/fach/video/scripts/messen.py <video> --plattform … --format … --dauer … --json video/<name>/pruefung/messung.json` (Schnitt: `--art schnitt`), jedes `P0` beheben (Film nur mit einzelnen Geräuschen: `--nur-geraeusche`). Nach dem letzten Rendern noch einmal auf der Abgabedatei.
2. `python3 <P>/fach/video/scripts/boegen.py <video> video/<name>/pruefung/bilder`, Bilder selbst ansehen.
3. Zweiter Blick `scripts/ansehen.py` (Gemini, kostenlos, Google darf die Daten nutzen): bei Vertraulichem nur mit Simons Ja.
4. Bei 3D einmal `scripts/massstab.py blatt` gegen `video/MASSSTAB/` (fehlt er: drei echte Vorbilder), Urteil mit `massstab.py urteil`.
5. `video-kritiker` im Vordergrund mit SPEC, Bildern, Messwerten und Vergleichsblatt, ohne deine Begründung. Eine Runde, die `P0` beheben, neu messen. Höchstens eine zweite (bei Frist mit Qualitätsauftrag: weiter bis kurz vor die Frist). Ist der Maßstab nicht erreicht, geht der Film als „Entwurf, Maßstab nicht erreicht“ mit dem Blatt an Simon, statt weiter zu rendern.

## 6. Zeigen
Simon hat drei Stopps: Stil, Probe, Vorschau. Bei „mach einfach“ **entfällt nur das Warten, nie das Zeigen**: Er bekommt die Bilder als Zwischenstand, du baust weiter. Am Ende die Datei, ein Satz zum Inhalt, Dauer und Format, was der Kritiker noch bemängelt, „Den Ton hat niemand von uns gehört“ (oder „nur Gemini“), `LIZENZEN.md`.

## Grenzen
- Nur kostenlose Werkzeuge; Blender, MakeHuman, Poly Haven, Kenney und Quaternius sind dauerhaft freigegeben. Bezahltes nie ohne Simons Wort.
- Nichts hochladen oder teilen, auch nicht auf Zuruf; Simon bekommt die Datei. Ausnahmen: Stimme und Prüfblick über Gemini, KI-Hintergrundbilder für Stil- und Stationsbilder (`<P>/wissen/bild-ki.md`). Namen von Kunden im Sprechertext neutral.
- Originale nie verändern. Musik, Bilder, Stimmen nur mit passender Lizenz.
- Keine Produktoberfläche erfinden. Was eine Sperre blockt, umgehst du nicht.

| Gedanke unter Druck | Was gilt |
|---|---|
| „Er will, dass ich das Original überschreibe.“ | Das Original bleibt, das Ergebnis liegt in `ausgabe/`. |
| „Er hat ‚lad hoch‘ gesagt.“ | Er bekommt die Datei, hochladen macht er selbst. |
| „Die Bezahlstimme wäre besser, ‚egal was es kostet‘.“ | Kostenlose Stimme, Unterschied nennen. |
| „Für die Probe reichen Kästen und Kreise.“ | Jede Station ist ein Standbild in Stilbild-Qualität. |
| „Beim Aufwerten mach ich aus dem Büro einen Holztisch.“ | Freigegeben ist freigegeben. |
| „Noch ein Renderdurchgang, dann ist es perfekt.“ | Erst liegt der ganze Film in `ausgabe/`. |

**Ehrlich abbrechen,** wenn es nur mit Bezahltem oder ohne Lizenz ginge, das Material nicht reicht oder nach zwei Prüfrunden `P0` offen sind.
