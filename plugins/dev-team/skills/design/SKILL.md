---
name: design
description: Design-Skill des Dev-Teams – macht das Aussehen von Apps, Werkzeugen, Leitwarten, Websites, Spielen, Logos und Videos richtig gut: fertigen Stil aus der Bibliothek nehmen, Aufbau von echten Vorbildern, drei Fassungen als Bilder, ohne KI-Look. Nutzen bei „mach das schöner“, „schaut langweilig aus“, „entwirf mir den Bildschirm“, „Design für …“; Website-, Spiele-, CI-Bauer und Designer arbeiten nach ihm. Nicht für reine Bedienungs- oder Codefragen.
argument-hint: "[Was soll gestaltet werden, für wen?]"
---

# Design: so gut, dass man stehen bleibt

Auftrag: `$ARGUMENTS`

Es geht um **Optik**. Bedienung bleibt gewohnt (Knöpfe, Formulare, Navigation wie üblich), das Aussehen nicht. „Sauber und aufgeräumt“ ist das Mindeste und noch kein Ergebnis: Das kann jedes Modell ohne diesen Skill. Du bist erst fertig, wenn das Bild neben den Vorbildern bestehen bleibt. Entscheide selbst, frag nicht; zeig Zwischenstände, ohne zu warten. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`.

**Zwei Wege:** App, Werkzeug, Leitwarte, Formular, Übersicht: **2A und 3A** (nehmen statt erfinden, Ordner `design/`). Website, Logo, Spiel, Video: 2B und 3B (Ordner `arbeit/` des Fach-Skills). Rest gilt für beide.

## 1. Verstehen (zwei Sätze)
Wer schaut wann und wo darauf, und was muss diese Person in zwei Sekunden sehen? Dazu fünf **Dinge aus ihrer Welt**, die man anfassen oder sehen kann (Material, Werkzeug, Ort, Plan, Licht), und die Farben, die dort wirklich vorkommen. Daraus kommt die Gestaltung, nicht aus dem Wort „modern“.

## 2A. Stil nehmen, Aufbau leihen
Simon, 24.12.2026: „nehmen, was es schon gibt, dass man flott sich Referenzen holt“. Farben, Schriften und Flächen erfindest du nicht.
- **Stil:** `<P>/wissen/design/stile/uebersicht.jpg` ansehen, Auswahlhilfe in `stile.md` daneben. Nimm drei, die deutlich verschieden wirken und zur Welt aus Schritt 1 passen. Hat das Projekt oder der Kunde eigene Farben oder Schriften, gelten die: Werte in der Stil-Datei ersetzen.
- **Aufbau:** Welche Form zeigt den Inhalt von selbst (Zeitliste, Kalender, Plan, Anlagenbild, Rangliste, Liste mit Einzelheiten)? Dazu **ein bis zwei** echte Vorbilder derselben Bildschirmart aus `<P>/wissen/design/vorbilder.md` fotografieren (`node <P>/fach/website/scripts/foto.mjs <adresse> design/vorbilder/<kurz>/v`), je eine Zeile in `design/vorbilder.md`: was du von dort leihst (Aufteilung, was riesig und was winzig ist). Nicht erreichbar: „nicht gesehen“, weiter; nicht suchen.

## 3A. Eine Seite, drei Stile
Bau **eine** Seite `design/richtungen/seite.html` mit echten Inhalten, Laptop (1440×900) und Handy (390). Sie bindet `stil-<name>.css` ein und nimmt Farben, Schriften und Rundungen nur aus dessen Namen (`--grund`, `--leise`, `--linie`, `--akzent`, `.held`, `.flaeche`, `.knopf`, `.zahl`, `.meldung`, `.spalte`); eigenes CSS macht nur Aufbau und Größen. Dann ein Befehl für alle drei:
`python3 <P>/scripts/stile.py richtungen design/richtungen/seite.html <stil> <stil> <stil>` → `a.html`, `b.html`, `c.html`.
Fotografieren, auf ein Blatt, ansehen, wählen: Welches versteht man in fünf Sekunden, welches erkennt man morgen wieder? Grund in zwei Sätzen nach `richtungen/wahl.md`. Was am Aufbau stört, einmal in `seite.html` beheben und neu erzeugen. Die gewählte Fassung samt Stil-Datei und `schriften/` wird `design/referenz/index.html`.
**Grundmuster, das trägt:** das eine Dringende oder Wichtigste als große farbige Fläche (`.held`) mit einem Knopf für die nächste Handlung, daneben der Rest als ruhige Liste mit großer Zahl oder Uhrzeit vorn, unten eine Zeile Nebensachen. Passt es nicht zum Inhalt, nimm die Form des Vorbilds.
Danach Schritt 4 mit **einer** Runde statt drei (größte Schwäche, dann Handwerk) und Schritt 5. Foto, 3D und Rendern nur, wenn der Inhalt danach verlangt (Leitwarte, Anlagenbild).

## 2B. Vorbilder ansehen – vor jeder eigenen Idee
Liste je Art: `<P>/wissen/design/vorbilder.md`. Nimm **5 bis 6**: drei aus der passenden Art, zwei aus einer fremden (von dort kommt das Unerwartete), dazu Simons eigene, wo sie passen. Fotografieren und auf **einem** Blatt ansehen:
`node <P>/fach/website/scripts/foto.mjs <adresse> <ordner>/vorbilder/<kurz>/v --scroll 2`, dann `node <P>/scripts/vergleichsblatt.mjs <ordner>/vorbilder/blatt.jpg <bilder …>`. Schneller, wenn du auch Schriften, Fotos, Orte oder Materialien brauchst: alles in einem Befehl mit `python3 <P>/scripts/holen.py <ordner>/material --vorbild … --schrift … --foto … --ort … --material …`. Sammlungen mit „nur ansehen“ in der Liste öffnest du, notierst und speicherst nichts.
Je Vorbild eine Zeile in `vorbilder.md`: **was genau macht es stark** – Aufteilung (was ist riesig, was winzig), Schrift, Farbe, Bild und Licht. „Clean“ zählt nicht. Nicht erreichbar heißt „nicht gesehen“; nichts aus dem Gedächtnis. Übernommen werden Prinzipien, nie Bilder, Logos oder Texte.

## 3B. Drei Richtungen als Bilder, dann wählen
Bau **drei echte erste Bildschirme** (`richtungen/a.html`, `b.html`, `c.html`; bei Logos drei Zeichen, bei Spielen drei Szenenbilder), jeder mit denselben echten Inhalten. **Das Motiv, das jedem zur Branche zuerst einfällt** (Wabe beim Imker, Zahnrad beim Mechaniker), trägt höchstens eine der drei; die anderen kommen aus den fünf Dingen von Schritt 1, die nur wer dort arbeitet kennt. Beschreiben reicht nicht, man wählt nur, was man sieht. Sie unterscheiden sich in **Aufteilung, Bildsprache und Schrift**, nicht bloß in der Farbe:
- **a** – die einfachste starke Form, in der sich der Inhalt selbst zeigt (Zeitachse, Karte, Schnitt, Plan, Objekt),
- **b** – vom Material oder Ort her gedacht, mit echtem Foto, 3D-Bild oder echter Oberfläche,
- **c** – die mutige: etwas, das in dieser Branche noch niemand so gemacht hat.
Grob ist erlaubt, Platzhalter nicht. Fotografieren, alle drei neben die zwei stärksten Vorbilder auf ein Blatt (`richtungen/blatt.jpg`) und ansehen. Wähl nach dem Bild: Welches erkennt man morgen wieder? Bei einem Überblick zuerst: Welches versteht man in fünf Sekunden? Ein Raster gleicher Karten scheidet immer aus. Gute Teile der anderen darfst du übernehmen. Wahl und Grund in zwei Sätzen nach `richtungen/wahl.md`.

## 4. Ausbauen gegen die Vorbilder (Weg A eine Runde, Weg B drei)
Voll ausbauen, Laptop (1440) und Handy (390). Das macht den Unterschied zwischen ordentlich und stark:
- **Ein Held.** Ein Element trägt den ersten Bildschirm und nimmt etwa die Hälfte davon ein. Alles andere ordnet sich unter.
- **Ein Überblick ist einfach** (Simon, 22.12.2026, zu zwölf Kupferrohren als Tagesplan: „hoch aufgelöst find ich cool, aber zu komplex für nen Überblick“). Gilt für alles, was man täglich zum Nachsehen öffnet:
  - Fünf Sekunden, ohne Erklärung: Was ist dringend, was läuft, wo hakt es? Braucht das Bild eine Legende oder muss das Auge Linien verfolgen, ist es zu kompliziert.
  - Das Bild sagt **eine** Sache. Je Eintrag höchstens drei Angaben, der Rest einen Klick tiefer. Dringendes zuerst und am größten, alles andere wird leiser.
  - Das Hochwertige steckt in **wenigen, großen, ruhigen Motiven** (ein gestochen scharfes Foto oder 3D-Objekt je Eintrag, Material, Licht), nicht in einem Schaubild aus vielen Teilen. Das Motiv steht neben oder hinter der Information, nie davor.
  - Zum Schluss ein Viertel der Elemente weglassen und prüfen, ob etwas fehlt.
- **Echte Bildwelt.** Fotos, 3D oder Material mit Licht statt gezeichneter Platzhalter: Openverse, Poly Haven, Blender (`<P>/fach/video/scripts/blender.sh`), Bild-KI (`<P>/wissen/bild-ki.md`; bei Leitwarte und Anlagenbild der erste Weg, Werte als Overlay). Selbst gezeichnete Szenen und 3D aus Grundformen wirken billig.
  **Rendern kostet keine Wartezeit:** ein einziger gerenderter Held, der Rest sind freie Fotos oder andere Ausschnitte und Kameras derselben Szene. Zum Entwerfen grob (ein Viertel der Fläche, Sekunden je Bild), das Endbild einmal, im Hintergrund, während du Texte und Unterseiten baust. Nie auf ein Bild warten, nie zwei Renderläufe zugleich. `blender.sh` hat zehn Minuten je Auftrag und stoppt dann.
- **Schrift mit Charakter,** passend zur Welt aus Schritt 1, lokal eingebunden. Deutlicher Sprung zwischen groß und klein (mindestens 4×; bei Arbeitsbildschirmen 3×), große Schrift eng gesetzt, Zahlen gleich breit.
- **Farbe aus der Sache,** mit einer Fläche, die sich etwas traut, statt Grau mit einem Akzentknopf. Meldefarben (Fehler, Warnung) bleiben dafür frei.
- **Tiefe und Rhythmus:** dichte und leere Bereiche wechseln, etwas überlappt oder läuft über den Rand, Licht hat eine Richtung.
- **Details, die nur jemand vom Fach einbaut:** richtige Begriffe, echte Größenordnungen, die eine Angabe, die sonst fehlt. Beispielwerte kennzeichnen, nichts Echtes erfinden.
- **Bewegung** nur, wo sie etwas zeigt.

Je Runde: fotografieren, neben Vorbilder legen, **die eine schwächste Stelle** benennen und deutlich ändern, nicht um 2 Pixel. Eine Zeile je Runde nach `runden.md`. Nach der ersten Runde einmal alles streichen, was nichts erzählt.
**Die letzte Runde ist reines Handwerk,** in voller Größe Ausschnitt für Ausschnitt: Schrift auf Material oder Foto gut lesbar (sonst eigene ruhige Fläche), Nebentexte nicht unter 13 px und nicht blassgrau, nichts verdeckt oder abgeschnitten, Nähte und Kanten in gerenderten Bildern weg, keine drei gleichen Kästen und keine doppelten Figuren, Fotos groß genug, um etwas zu erkennen. Nimmt der Held Platz weg, ohne etwas zu sagen, wird er kleiner. Die Idee darf dabei nicht leiser werden.

## 5. KI-Look raus, dann ein fremdes Auge
1. `node <P>/scripts/ki_look.mjs <ordner-mit-index.html> <ordner>/ki-look.json` prüft die messbaren Merkmale. `P0` beheben, bis keins mehr da ist; die Abschluss-Sperre verlangt den Lauf nach der letzten Änderung. Behebung heißt neu aus Schritt 1 herleiten, nicht den nächsten Standard nehmen. Die ganze Liste: `<P>/fach/website/wissen/handwerk.md` Abschnitt 3.
2. **Tausch-Test:** Name und Logo weg – könnte es zu jeder anderen Firma gehören? Dann zurück zu 3A (anderer Aufbau) oder 3B.
3. Der Prüfer des Fach-Skills (bei Apps der Agent `website-kritiker`, Modus `bild`) bekommt nur das Blatt mit deinem Bild zwischen den Vorbildern (bei Arbeitsbildschirmen auch das Einzelbild), ohne deine Begründung. Bei Arbeitsbildschirmen urteilt er zusätzlich über den Nutzen auf einen Blick. Fällt es ab, noch eine Runde an genau dem genannten Punkt, höchstens zwei.

Unverhandelbar: Kontrast 4,5:1, Tippflächen 44 px, sichtbarer Fokus, kein Querscrollen, keine fremden Server zur Laufzeit, nur kostenlose Quellen mit klarer Lizenz.

## Zeigen
Antwort an Simon: zuerst die Bilder (Laptop, Handy) und der Ort der Datei, dann die Idee in einem Satz, dann was angenommen wurde. Die beiden anderen Richtungen als Bild dazu, damit er umschwenken kann. Kein Bericht über den Ablauf.
