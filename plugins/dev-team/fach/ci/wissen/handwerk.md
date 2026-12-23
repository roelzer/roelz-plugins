# Handwerk des CI-Bauers

Grundlage: `docs/personal/ci-bauer/recherche.md` (Haviv, Airey, Wheeler, Rat für Formgebung, Koto). Was hier steht, gilt für jeden Auftrag. Simons Grundsätze aus dem Website-Bauer (`plugins/dev-team/fach/website/wissen/geschmack.md`) gelten genauso: hochwertig statt billig, jeder Auftrag neu gedacht, Stil aus dem Wesen, nur bauen, was er gesagt hat.

## 1. Erst das Wesen, dann der Strich
- Ein Erscheinungsbild ist **eine Idee** in vielen Anwendungen, nicht ein Logo mit Zubehör (Koto: „grounded in … strategy“, ein Konzept je Marke).
- Die Idee kommt aus einem **benannten echten Merkmal**: Werkzeug, Material, Verbindung, Ort, Geschichte, Name, Arbeitsweise. „Holz und Handwerk“ ist kein Merkmal, „die Schwalbenschwanz-Verbindung, die in jeder Schublade steckt“ schon.
- **Markentausch-Test:** Würde das Zeichen genauso zu einem Wettbewerber auf dem Bildblatt passen? Dann ist es keine Idee, sondern Branchenstandard.
- **Gegenprobe:** Jede Route einmal gegen den Branchenstandard und einmal gegen sein Gegenteil legen. Liegt sie genau auf dem Standard, verwechselt man sie. Liegt sie am Gegenteil, versteht sie niemand.

## 2. Silhouette zuerst (Haviv)
„We don't even touch colour until we've found a distinctive own-able silhouette.“
- Jedes Zeichen entsteht **schwarz auf weiß**. Farbe kommt erst, wenn die Form allein trägt.
- **Think small** (Airey): Es muss bei 16 px als Favicon, im Stempel und gestickt funktionieren. Das Prüfskript misst das (P1, P2), der Kritiker schaut es an.
- **Focus on one thing**: eine Idee je Zeichen. Zwei Ideen in einem Zeichen heißen meistens: keine.
- **Commit to memory**: Kann man es nach einmal Ansehen grob aus dem Gedächtnis zeichnen?
- Keine Haarlinien, keine Tagline im Zeichen, keine Verläufe, keine Schatten. Verläufe und Struktur dürfen in die Bildwelt, nie ins Hauptlogo.

## 3. Das Wortzeichen wird gesetzt, nicht getippt
- Schrift aus dem Wesen begründen, nicht aus der Gewohnheit. Standard-Sans (Inter, Montserrat, Poppins, Open Sans) nur mit Grund.
- **Laufweite und Kerning von Hand**, Buchstabenpaare einzeln prüfen (AV, LT, Ra, ei). Großbuchstaben brauchen mehr Laufweite als Kleinbuchstaben.
- **Mindestens ein eigenes Detail**: Ligatur, gekürzter Strich, Ausschnitt, ein Buchstabe, der das Merkmal trägt. Ein Wortzeichen ohne Detail ist eine Schriftprobe.
- Den Text dann in Pfade umwandeln (Inkscape `--export-text-to-path`, oder Glyphen mit fontTools als Pfade holen) und die Pfade nachbessern. Im Liefer-SVG steht kein `<text>`.
- Optische Korrekturen: Rundungen ragen 1–3 % über Grund- und Versallinie, die optische Mitte liegt etwas über der geometrischen, Spitzen (A, V) ragen über.

## 4. Drei Routen, wirklich verschieden
- Gezeigt werden 2–3 fertig gedachte Routen, nie Skizzen (Haviv: „We will never, ever expose any sketches“). Bei klarer Strategie darf es eine sein (Airey).
- Vor dem Zeichnen Tabelle **Route × Bauweise × Quelle**; gleiche Bauweise oder gleiche Quelle zählt nicht als eigene Route (c1: zwei H-Monogramme; c2: zwei Routen aus „halb acht“).
- Verschieden heißt: verschiedene **Ideen und Bauweisen**. Zum Beispiel A Bildzeichen aus einem Werkzeug, B reines Wortzeichen mit einem Detail, C Emblem oder Stempel aus der Herkunft. Drei Farben derselben Idee sind eine Route.
- Jede Route hat: Name, Idee in einem Satz aus einem benannten Merkmal, Markentausch-Test mit Antwort, Risiko, Zeichen, Wortzeichen, Farbe (2 + 1 mit Herkunft), Schriftrollen, Bildsprache in drei Regeln, einen Satz im Ton.
- **Eine Route, die du nicht gern liefern würdest, fliegt raus.** Unsichere Kunden wählen oft genau die.
- **Kein Wiederholen:** die letzten drei Aufträge in `geschmack.md` danebenlegen. Gleicht eine Route einer früheren in Bauweise und Look, fliegt sie raus.

## 5. Im Zusammenhang zeigen (Qualitätsbeweis)
- Ein Logo allein auf Weiß kann niemand beurteilen (Airey zeigte statt eines neuen Logos das System, und die Meinung drehte sich). Jede Route geht in **4–6 Anwendungen**: Visitenkarte, Schild oder Fahrzeug, Website-Kopf am Handy, Social-Profil, eine Branchen-Anwendung (Stempel, Etikett, Arbeitsjacke).
- **PowerPoint-Test für Mockups:** Würde das Bild so in einer Folie mit Clipart stehen (flaches Auto, Logo drübergelegt, kein Licht, kein Maßstab)? Dann ist es kein Qualitätsbeweis. Echt wirkt: Papier mit Struktur, weiches Licht, Schatten mit Kontakt, richtiger Maßstab, leichte Perspektive, ein freies Foto mit perspektivisch gesetztem Logo.
- Die Routen-Seite selbst trägt den **Look jeder Route** in ihrem Kapitel (Schrift, Farben, Ton). Simon will die Qualität sehen, nicht beschrieben bekommen.
- Präsentation beginnt mit einem Satz: Ein neues Zeichen wirkt beim ersten Ansehen fremd (Haviv).
- **Keine Schablonen** (Kritik c1/c2): je Route mind. 2 Szenen, die nur aus ihrer Idee kommen; gleiche Komposition in allen Routen ist P0. Social mit Bildraster, Website-Hero mit Bildfläche, Fahrzeug nur als Foto ohne fremde Beschriftung oder gar nicht.
- **Selbstprüfung ist kein Urteil:** Wer gebaut hat, bewertet 1–2 Stufen zu milde. Ohne unabhängigen Kritiker höchstens „nachbessern“.

## 6. Ausarbeitung
- Nach Simons Wahl eine Route ausarbeiten: Varianten (quer, gestapelt, Zeichen), Fassungen (farbig, schwarz, weiß), Prüfung bei 800 % auf Knoten, Lücken, krumme Kurven.
- **Schutzraum und Mindestgröße aus der Geometrie** ableiten (z. B. Schutzraum = Höhe des x im Wortzeichen; Mindestgröße = Breite, bei der P1 noch grün ist) und im Brandbook nennen.
- Schrift und Farbe mit höchstens 1–2 Varianten zur Wahl (Airey).
- Don'ts im Brandbook zeigen: verzerrt, gedreht, falsche Farbe, auf unruhigem Grund, mit Schatten.

## 7. SVG sauber bauen
- `viewBox` immer, ganzzahlige oder auf eine Nachkommastelle gerundete Koordinaten, wenige Knoten.
- Aussparungen als **Löcher im Pfad** (`fill-rule="evenodd"` oder gegenläufiger Teilpfad), nie als weiße Fläche obendrauf – die verschwindet im Negativ.
- Formen, die sich nur durch Farbe trennen, verschmelzen einfarbig: Luft dazwischen lassen.
- Keine `<image>`, `<text>`, Filter, Masken mit Transparenz, `<style>` mit Schriften. Nur Palettenfarben.
- Hauptlogo unter 15 KB: Koordinaten auf eine Nachkommastelle runden (Probelauf: ungerundete Schriftpfade 23 KB, gerundet 7 KB).
- **Formdetails als eigene Kontur** (Füllung, Kerbe, Fase, Fuge) und mit pathops verrechnen – nie durch Füllen eines Schriftzeichens oder seines Zählers. Bei **800 %** ansehen: Kerben, Knicke am Stamm, Füllkanten, die nicht auf der Mitte sitzen. `logo_pruefen.py` meldet Kanten unter 1 % der Breite und Ecken mit Versatz unter 1 Einheit (P2-Hinweis).
- **Treppen-Handwerk** (Kritik c1): Stufen aus Rechtecken mit pathops vereinigen, Steigung/Auftritt aus echtem Treppenmaß (17/29) ableiten, Wange überall gleich stark, Fuß der Treppe auf der Grundlinie oder klar abgesetzt, keine Kerbe zwischen letzter Stufe und Pfosten, keine 0,5er-Versätze. Wenige große Stufen statt Pixel-Treppchen.
- Bänder mit gleicher Wandstärke (Treppe, Winkel, Rahmen) und Aussparungen mit **Booleans** bauen (skia-pathops: Vereinigen, Abziehen), nicht durch Verschieben einzelner Punkte. Der Versatz einer Treppe um die Wandstärke ist die Verschiebung um (d, d).

## 8. Grenzen von Claude beim Zeichnen (ehrlich)
- Claude schreibt Pfade ohne Auge in der Hand. Darum nach jedem Zeichen **rendern und ansehen** (Prüfbild aus `logo_pruefen.py`, eigene Vergrößerung) und nachbessern, bevor eine Route gezeigt wird.
- Kurvige, organische Formen gelingen schlechter als geometrische. Lieber eine klare geometrische Idee sauber als eine organische halbgar.
- Eine eigene Schrift zeichnen geht nicht; einzelne Buchstaben einer OFL-Schrift abwandeln schon (OFL erlaubt Logos).

## Von Hand, wenn `logo_bauen.py` nicht passt
Bis 3.91 der Weg im Skill, gilt weiter für Sonderfälle:
- Zeichen mit Skript bauen (skia-pathops, `scripts/wortzeichen.py` für Schrift als Pfade), alle drei auf ein Blatt `arbeit/richtungen/blatt.jpg`, je Zeichen groß, bei 32 px und mit Namen.
- Logos nach `arbeit/routen/a/logo/` (`logo-zeichen.svg`, `logo-quer.svg`, bei Bedarf `logo-klein.svg`), dann `logo_pruefen.py` auf diesen Ordner.
- Blindtest: Zeichen allein und Name allein als neutral benannte PNG (`1.png`, `2.png`, 64 und 256 px) nach `arbeit/blindtest/bilder/`.
- Anwendung: freies Foto, in das das Logo perspektivisch einmontiert wird (`scripts/szene_foto.mjs`). Karte 85 × 55 mm plus 3 mm Beschnitt als PDF, Schild als SVG und PDF in Pfaden mit Maßen (`wissen/formate.md`).
- Findet sich in fünf Minuten kein Foto, **eine** kleine Blender-Szene für Schild und Karte mit echten Texturen (`fach/video/scripts/blender.sh`, stoppt bei kleinen Aufträgen nach drei Minuten): einmal grob (400 px), dann einmal fein im Hintergrund.
- Übersichtsbild: Logo groß, einfarbig und klein, Karte, Schild, darunter die Idee in einem Satz und die beiden anderen Zeichen.
- Was länger als 20 Sekunden läuft, startet im Hintergrund, du machst solange die Druckdaten.
