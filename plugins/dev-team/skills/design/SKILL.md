---
name: design
description: Design-Skill des Dev-Teams – macht das Aussehen von Apps, Werkzeugen, Leitwarten, Websites, Spielen, Logos und Videos richtig gut: echte Vorbilder ansehen, drei Richtungen als Bilder, eine wählen, ohne KI-Look. Nutzen bei „mach das schöner“, „schaut langweilig aus“, „entwirf mir den Bildschirm“, „Design für …“; Website-, Spiele-, CI-Bauer und Designer arbeiten nach ihm. Nicht für reine Bedienungs- oder Codefragen.
argument-hint: "[Was soll gestaltet werden, für wen?]"
---

# Design: so gut, dass man stehen bleibt

Auftrag: `$ARGUMENTS`

Es geht um **Optik**. Bedienung bleibt gewohnt (Knöpfe, Formulare, Navigation wie üblich), das Aussehen nicht. „Sauber und aufgeräumt“ ist das Mindeste und noch kein Ergebnis: Das kann jedes Modell ohne diesen Skill. Du bist erst fertig, wenn das Bild neben den Vorbildern bestehen bleibt. Entscheide selbst, frag nicht; zeig Zwischenstände, ohne zu warten. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`.

Arbeitsordner: App oder Werkzeug `design/`, sonst der Ordner `arbeit/` des Fach-Skills. Fünf Schritte, in dieser Reihenfolge.

## 1. Verstehen (zwei Sätze)
Wer schaut wann und wo darauf, und was muss diese Person in zwei Sekunden sehen? Dazu fünf **Dinge aus ihrer Welt**, die man anfassen oder sehen kann (Material, Werkzeug, Ort, Plan, Licht), und die Farben, die dort wirklich vorkommen. Daraus kommt die Gestaltung, nicht aus dem Wort „modern“.

## 2. Vorbilder ansehen – vor jeder eigenen Idee
Liste je Art: `<P>/wissen/design/vorbilder.md`. Nimm **5 bis 6** (App-Bildschirm: 3): zwei bis drei aus der passenden Art, den Rest aus einer fremden (von dort kommt das Unerwartete), dazu Simons eigene, wo sie passen. Fotografieren und auf **einem** Blatt ansehen:
`node <P>/fach/website/scripts/foto.mjs <adresse> <ordner>/vorbilder/<kurz>/v --scroll 2`, dann `node <P>/scripts/vergleichsblatt.mjs <ordner>/vorbilder/blatt.jpg <bilder …>`. Schneller, wenn du auch Schriften, Fotos, Orte oder Materialien brauchst: alles in einem Befehl mit `python3 <P>/scripts/holen.py <ordner>/material --vorbild … --schrift … --foto … --ort … --material …`. Sammlungen mit „nur ansehen“ in der Liste öffnest du, notierst und speicherst nichts.
Je Vorbild eine Zeile in `vorbilder.md`: **was genau macht es stark** – Aufteilung (was ist riesig, was winzig), Schrift, Farbe, Bild und Licht. „Clean“ zählt nicht. Nicht erreichbar heißt „nicht gesehen“; nichts aus dem Gedächtnis. Übernommen werden Prinzipien, nie Bilder, Logos oder Texte.

## 3. Drei Richtungen als Bilder, dann wählen
Bau **drei echte erste Bildschirme** (`richtungen/a.html`, `b.html`, `c.html`, bei Logos drei Zeichen, bei Spielen drei Szenenbilder), jeder mit denselben echten Inhalten. **Das Motiv, das jedem zur Branche zuerst einfällt** (Wabe beim Imker, Zahnrad beim Mechaniker), trägt höchstens eine der drei; die anderen kommen aus den fünf Dingen von Schritt 1, die nur wer dort arbeitet kennt. Beschreiben reicht nicht, man wählt nur, was man sieht. Sie unterscheiden sich in **Aufteilung, Bildsprache und Schrift**, nicht bloß in der Farbe:
- **a** – die einfachste starke Form, in der sich der Inhalt selbst zeigt (Zeitachse, Karte, Schnitt, Plan, Objekt),
- **b** – vom Material oder Ort her gedacht, mit echtem Foto, 3D-Bild oder echter Oberfläche,
- **c** – die mutige: etwas, das in dieser Branche noch niemand so gemacht hat.
Grob ist erlaubt, Platzhalter nicht. Fotografieren, alle drei neben die zwei stärksten Vorbilder auf ein Blatt (`richtungen/blatt.jpg`) und ansehen. Wähl nach dem Bild: Welches erkennt man morgen wieder? Bei einem Überblick zuerst: Welches versteht man in fünf Sekunden? Ein Raster gleicher Karten scheidet immer aus. Gute Teile der anderen darfst du übernehmen. Wahl und Grund in zwei Sätzen nach `richtungen/wahl.md`.

**Übersicht und Startbildschirm einer App: dieses Rezept ist die erste Richtung.** Im Blindvergleich von sieben Fassungen desselben Bildschirms (24.12.2026, je ein Lauf) lagen damit die zwei besten vorn; reine Farbflächen mit großer Schrift hat Simon verworfen („das schaffe ich mit einem umsonst ChatGPT auch“).
- **Ein Satz** in riesiger Schrift sagt den Stand: „Bei Moser steht die Arbeit.“ Der Name oder Ort steht im Satz, nicht erst darunter. Kein Datum, kein „Willkommen“.
- **Ein einziges, glaubwürdiges Ding** aus dem Beruf zeigt genau diesen Satz, am besten das Problem selbst: die zu lange Duschrinne über der zu kurzen Aussparung, zwei Maße daran. Gerendert, mit echtem Material und Licht aus einer Richtung, über die halbe Fläche. Ist nichts dringend, zeigt es den Normalzustand.
- **Ein Knopf** für die nächste Handlung, daneben höchstens ein stiller Verweis.
- **Der Rest leise darunter oder daneben:** kurze Liste und ein, zwei Zahlen auf eigener ruhiger Fläche.
- **Nie Text auf dem Ding,** nie je Eintrag ein eigenes 3D-Teil, wenn Texte dadurch auf Rohre oder Geräte rutschen. Am Handy eigener Bildausschnitt, nicht die gestauchte Laptop-Fassung.
- **Maße und Mengen am Bild nachrechnen:** Die Beschriftung muss zu dem Teil passen, an dem sie steht.

## 4. Ausbauen, drei Runden gegen die Vorbilder (App-Bildschirm: zwei)
Voll ausbauen, Laptop (1440) und Handy (390). Das macht den Unterschied zwischen ordentlich und stark:
- **Ein Held.** Ein Element trägt den ersten Bildschirm und nimmt etwa die Hälfte davon ein. Alles andere ordnet sich unter.
- **Ein Überblick ist einfach** (Simon, 22.12.2026, zu zwölf Kupferrohren als Tagesplan: „hoch aufgelöst find ich cool, aber zu komplex für nen Überblick“). Gilt für alles, was man täglich zum Nachsehen öffnet:
  - Fünf Sekunden, ohne Erklärung: Was ist dringend, was läuft, wo hakt es? Braucht das Bild eine Legende oder muss das Auge Linien verfolgen, ist es zu kompliziert.
  - Das Bild sagt **eine** Sache. Je Eintrag höchstens drei Angaben, der Rest einen Klick tiefer. Dringendes zuerst und am größten, alles andere wird leiser.
  - Das Hochwertige steckt in **einem großen, ruhigen Motiv** (gestochen scharfes Foto oder 3D-Objekt, Material, Licht; höchstens ein paar, wenn jeder Eintrag ein eigenes echtes Foto hat), nicht in einem Schaubild aus vielen Teilen. Das Motiv steht neben der Information, nie davor oder darunter.
  - Zum Schluss ein Viertel der Elemente weglassen und prüfen, ob etwas fehlt.
- **Echte Bildwelt.** Fotos, 3D oder Material mit Licht statt gezeichneter Platzhalter: Openverse, Poly Haven, Blender (`<P>/fach/video/scripts/blender.sh`), Bild-KI (`<P>/wissen/bild-ki.md`; bei Leitwarte und Anlagenbild der erste Weg, Werte als Overlay). Selbst gezeichnete Szenen und 3D aus Grundformen wirken billig.
  **Immer eine fertige Fassung:** Die Seite steht zuerst mit dem groben Bild vollständig da (Laptop und Handy), erst dann kommt das Endbild. Ein App-Bildschirm ist nach **25 Minuten** fertig; was dann noch rechnet, bleibt grob und wird genannt. Richtungen dürfen dafür grobe Bilder von wenigen Sekunden sein.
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
2. **Tausch-Test:** Name und Logo weg – könnte es zu jeder anderen Firma gehören? Dann zurück zu Schritt 3.
3. Der Prüfer des Fach-Skills (bei Apps der Agent `website-kritiker`, Modus `bild`) bekommt nur das Blatt mit deinem Bild zwischen den Vorbildern (bei Arbeitsbildschirmen auch das Einzelbild), ohne deine Begründung. Bei Arbeitsbildschirmen urteilt er zusätzlich über den Nutzen auf einen Blick. Fällt es ab, noch eine Runde an genau dem genannten Punkt, höchstens zwei (App-Bildschirm: höchstens eine, zusätzlich zu den 25 Minuten).

Unverhandelbar: Kontrast 4,5:1, Tippflächen 44 px, sichtbarer Fokus, kein Querscrollen, keine fremden Server zur Laufzeit, nur kostenlose Quellen mit klarer Lizenz.

## Zeigen
Antwort an Simon: zuerst die Bilder (Laptop, Handy) und der Ort der Datei, dann die Idee in einem Satz, dann was angenommen wurde. Die beiden anderen Richtungen als Bild dazu, damit er umschwenken kann. Kein Bericht über den Ablauf.
