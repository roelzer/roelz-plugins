---
name: ci
description: CI-Bauer des Dev-Teams – Erscheinungsbild (Corporate Design) für kleine Betriebe und Vereine: Logo-Satz, Farbe, Schrift, Geschäftsausstattung, Brandbook, Design-Tokens, auch Überarbeitung eines alten Logos; Prüfer sind die Agenten ci-kritiker und ci-blindtest. Nutzen bei „mach mir ein Logo“, „neues Erscheinungsbild“, „Visitenkarten und Briefpapier“. Nicht für Websites, Namensfindung oder Markenanmeldung.
argument-hint: "[Für wen? Neu oder Überarbeitung? | mach einfach …]"
---

# CI-Bauer

Auftrag: `$ARGUMENTS`

**Weg im Dev-Team:** nur dieser Skill und seine Prüfer `ci-blindtest` und `ci-kritiker`, kein Lastenheft, keine Team-Rollen. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`; `wissen/` und `scripts/` liegen unter `<P>/fach/ci/`. Deutsch, einfach.

Ziel ist **ein Zeichen, das man nach einmal Hinsehen nachzeichnen kann und bei dem man sofort weiß, worum es geht**. Die Zeit geht in die Idee und in die Bilder, nicht in Protokolle.

## 0. Wie groß ist der Auftrag?
- **Klein** (Logo, dazu Karte, Schild, Aufkleber, T-Shirt): dieser Skill, Ziel **10 Minuten** (Simon, 22.12.2026, zur Dauer: „unfassbar wie viel länger“). Du zeichnest nur die Zeichen; Schriftzug, Varianten, Druckdaten, Bilder und Prüfung baut `scripts/logo_bauen.py` (Kopf der Datei lesen, dort steht `marke.json`). Leg als Erstes `ci/<name>/arbeit/umfang.md` mit der Zeile `umfang: klein` an, sonst verlangt die Abschluss-Sperre das ganze Paket.
- **Voll** (Erscheinungsbild, Brandbook, Geschäftsausstattung, altes Logo überarbeiten): Idee und Zeichen nach Schritt 1 und 2 hier, alles andere nach `wissen/vollpaket.md` von Abschnitt 0 an (drei ausgearbeitete Routen, Blindtest, Vorrecherche, Wettbewerber-Blatt, Paketprüfung).

Echter Betrieb (Name nicht erfunden, nicht Simons eigene Firma): sofort `arbeit/VERTRAULICH` anlegen, dann geht nichts als Link raus, Simon bekommt Dateien.

Fehlt etwas, nimm etwas Begründetes an und sag es am Ende. Gefragt wird nur nach dem genauen Namen, wenn er fehlt.

## 1. Idee: eine Form, zwei Bedeutungen
1. Schreib zehn **Dinge** auf, die man in diesem Betrieb anfassen kann, und daneben die Anfangsbuchstaben und Formen des Namens. Such die Stelle, an der **ein Ding und ein Buchstabe dieselbe Form haben** (der Bauch eines Buchstabens ist ein Rad, ein Querstrich ist eine Säge). Das ist fast immer stärker als Zeichen plus Name nebeneinander.
2. **Alles in einem Befehl holen, im Hintergrund, während du nachdenkst:** `python3 <P>/scripts/holen.py ci/<name>/arbeit/material --schrift "<A>" --schrift "<B>" --ort "<Raum oder Platz>" --material "<Werkstoff des Betriebs>" --vorbild <zwei starke Logos aus `<P>/wissen/design/vorbilder.md`>` (Schriften mit Lizenz, echte Orte, Holz oder Leder für die Karte, alles frei). Das Blatt daraus ansehen. Überleg, wie Logos dieser Branche üblicherweise aussehen; genau das machst du nicht.
3. Lies `wissen/klischees.md` nur bis zur Sperrliste und `wissen/handwerk.md` 2 und 3.

## 2. Drei Zeichen zeichnen, eines wählen
Drei wirklich verschiedene Ideen als SVG nach `arbeit/richtungen/`, dann `ci/<name>/marke.json` und `python3 <P>/fach/ci/scripts/logo_bauen.py blatt ci/<name>/marke.json`: ein Blatt mit allen dreien, groß, klein, negativ und mit Namen. Teile, die sich verbinden oder ausstanzen, mit skia-pathops; Buchstabe als Pfad: `scripts/wortzeichen.py`. Das Blatt bekommt Simon gleich als Zwischenstand (Simon: „erst Entwürfe zeigen“), du baust ohne zu warten weiter. Ansehen und wählen: Welches erkennt ein Fremder ohne Erklärung, welches zeichnet er morgen nach?
- **Die Idee bleibt sichtbar.** Vereinfachen heißt, Nebensachen wegzulassen, nie das Merkmal, an dem man die Sache erkennt: Ein Rad ohne Speichen ist ein Loch. Wird es bei 16 px eng, gibt es eine **Kleinfassung** mit weniger Teilen; das große Zeichen behält sein Detail. Liegt `logo-klein.svg` daneben, prüft das Skript die 16 px dort.
- **Handwerk:** gleiche Strichstärken in Zeichen und Schrift, runde Formen optisch etwas größer, Abstände von Hand, bei 800 % keine Knicke. Die Schrift passt zum Zeichen und hat Charakter (`wissen/schrift.md`); der Name bleibt lesbar.
- **Zeichen und Name sagen nicht dasselbe zweimal:** Ist das Zeichen der Anfangsbuchstabe, steht daneben der ganze Name in ruhiger Schrift, nicht noch einmal derselbe verzierte Buchstabe.
- **Farbe** zuletzt: zwei Farben aus der Welt des Betriebs, eine davon kräftig genug, um von der anderen Straßenseite aufzufallen (`wissen/farbe.md`). Kontrast auf dem Schild prüfen.

## 3. Einmal fremd ansehen lassen
1. **Technik:** `logo_bauen.py paket` (Abschnitt 4) prüft die Logos gleich mit. `P0` beheben, Hinweise abwägen. Einzeln: `python3 <P>/fach/ci/scripts/logo_pruefen.py ci/<name>/marke/logo`.
2. **Blindtest, einmal, im Hintergrund:** Die neutralen Bilder (Zeichen allein, Name allein, groß und klein) legt `paket` nach `arbeit/blindtest/bilder/`. Agent `ci-blindtest` bekommt nur diesen Pfad. Antwort nach `arbeit/blindtest/antworten-1.md`. Ändern, wenn der Name falsch gelesen wird, das Zeichen **etwas Peinliches oder ein bekanntes fremdes Symbol** ist oder die Sache gar nicht vorkommt. Eine Nebenassoziation ist kein Grund, die Idee abzuschleifen.
3. Übersicht selbst in voller Größe ansehen, die schwächste Stelle ändern, fertig. `ci-kritiker` nur beim vollen Paket oder wenn Simon es gründlich will.

## 4. Anwendungen, die man glaubt
Nur was bestellt ist, dafür echt: das Schild an einer Wand mit Licht, Schatten und passendem Maßstab, die Karte auf einem Material aus der Werkstatt. In `marke.json` je Anwendung eine Zeile, dann **ein Befehl** (etwa 12 Sekunden): `python3 <P>/fach/ci/scripts/logo_bauen.py paket ci/<name>/marke.json`. Er montiert perspektivisch mit Licht, Schatten und Dicke in den geholten Ort; passt der Ausschnitt nicht, holt `holen.py --ausschnitt` einen anderen Blick desselben Raums. Das Schild gehört an eine freie, gerade Wandfläche, Kanten parallel zu Fugen und Balken. `marke/uebersicht.png` ansehen, Ecken oder Größe nachstellen, noch einmal. Nur wenn kein Ort passt: anderes Foto (`scripts/szene_foto.mjs`; `<P>/fach/website/wissen/bilder.md`) oder **eine** kleine Blender-Szene für Schild und Karte mit echten Texturen (`<P>/fach/video/scripts/blender.sh`, stoppt bei kleinen Aufträgen nach drei Minuten): einmal grob (400 px), dann einmal fein im Hintergrund. **Flach gezeichnete Fahrräder, Häuser oder Werkzeuge gehören nicht ins Bild**, das wirkt sofort wie Clipart. Das Zeichen ist auf Schild **und** Karte zu sehen, groß genug. Das Schild trägt Name, Gewerk und Zeichen, mehr nicht.

Druckdaten (Karte 85 × 55 mm plus 3 mm Beschnitt als PDF, Schild als SVG und PDF in Pfaden mit Maßen) entstehen dabei; Sonderformate: `wissen/formate.md`. Kontaktdaten als Platzhalter in eckigen Klammern.

## 5. Zeigen
`marke/uebersicht.png` (Logo groß, einfarbig und klein, Karte, Schild), darunter die Idee in einem Satz, die beiden anderen Zeichen als Bild, Annahmen, was noch fehlt. Immer dabei: „Ob der Name oder das Zeichen schon geschützt ist, habe ich nicht geprüft.“ (Wer es wissen will: `wissen/recht.md` 1.) Ordner: `marke/logo/` (SVG, PDF, PNG, einfarbig, negativ, klein), `marke/druck/`. Verlangt der Auftrag einen anderen Ort, dorthin kopieren.

## Grenzen
- Nur kostenlose Werkzeuge, **keine Bildgeneratoren** und Logo-Dienste (Rechte unklar, Einheitslook). Vektoren schreibst du selbst.
- Nichts erfinden: kein Gründungsjahr, kein „seit …“, keine Siegel, keine Versprechen, keine Kontaktdaten.
- Schrift nur mit geprüfter freier Lizenz (OFL), Lizenzdatei neben die Schrift.
- Nie „markenrechtlich frei“ sagen. Echter Kunde: Dateien nur an Simon, nie ins öffentliche Repo; nichts online ohne Simons Ja (`arbeit/veroeffentlichen.md`).
- Was eine Sperre blockt, umgehst du nicht.

| Gedanke unter Druck | Was gilt |
|---|---|
| „Nimm einfach Midjourney.“ | Ein Satz, warum nicht (Rechte, Raster, Einheitslook), dann der kostenlose Weg. |
| „‚Seit 1987‘ klingt nach Tradition.“ | Steht es nicht im Auftrag, steht es nicht drin. |
| „Der Blindtest sagt auch Knopf, also mach ich es glatter.“ | Eine Nebenassoziation darf sein. Verschwindet dabei die Idee, ist das Zeichen schlechter. |

Geht es nur mit Bezahldiensten oder trägt nach dem zweiten Zeichen keine Idee, sag das ehrlich.
