---
name: website
description: Website-Bauer des Dev-Teams – Vereins-, Firmen- und Projektseiten, Landingpages (auch 3D) ohne KI-Look, oder eine bestehende Seite schöner machen; Prüfer ist der Agent website-kritiker. Nutzen bei „bau mir eine Website“, „Landingpage für …“, „unsere Schreinerei braucht einen Internetauftritt“, „mach die Vereinsseite schöner“, „erweitere die Website-Bibliothek“. Nicht für Web-Apps mit Login, Datenbank oder Logik.
argument-hint: "[Für wen und wozu? | mach einfach … | bibliothek …]"
---

# Website-Bauer

Auftrag: `$ARGUMENTS`

**Weg im Dev-Team:** nur dieser Skill und sein Prüfer, der Agent `website-kritiker` – kein Lastenheft, kein Teamplan, keine Team-Rollen. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`; Pfade ohne `<P>` liegen unter `<P>/fach/website/`. Beginnt der Auftrag mit `bibliothek`, lies statt dieser Datei `<P>/skills/website/bibliothek.md`.

Ziel ist **eine** Seite, die man sich merkt. Die Zeit geht in Bild und Idee, nicht in Notizen: Außer den unten genannten Dateien schreibst du keine. Deutsch, kurz, ohne Fachwörter. Fehlt etwas im Briefing, nimm etwas Begründetes an und markiere es; frag nicht vorab.

## Schnell oder gründlich
**Schnell ist der Standard: 10 bis 15 Minuten, erste Ansicht nach 5** (Simon, 22.12.2026: „gut aber die zeit, des is ja unfassbar wie viel länger das dauert“; gemessen: 23 von 33 Minuten waren Warten auf Rendern und Prüfläufe). **Gründlich** nur, wenn er es sagt: „gründlich“, „nimm dir Zeit“, „High-End“, 3D, Kamerafahrt, eine Frist, oder er bestellt sie nach der schnellen Fassung (dann die Zeile durch `umfang: gründlich` ersetzen, dazu `quelle: <sein Satz>` in `arbeit/umfang.md`). „Soll was hermachen“ heißt schnell, aber gut.

### Der schnelle Weg
Als Erstes `website/<name>/arbeit/umfang.md` mit `umfang: schnell`. Kein Blender, keine Agenten, keine Wartebefehle; was länger als 20 Sekunden läuft, startet im Hintergrund, während du weiterschreibst. Von den übrigen Abschnitten gelten nur 2 (Bauen), 4 und Ehrlich abbrechen.
**Bleibt immer:** Bestehende Seite umbauen → zuerst `arbeit/inhaltsliste.md` und `arbeit/wuensche.md` (nichts vom Bisherigen geht verloren). Praxis oder Heilberuf → vorher `wissen/recht.md` 9. Gibt es `ci/<name>/marke/`, gelten Logo, Farben und Schrift von dort.
1. **Alles gleichzeitig holen, ein Befehl im Hintergrund:** `python3 <P>/scripts/holen.py website/<name>/arbeit/material --schrift "<A>" --schrift "<B>" --foto "<Ding aus dem Betrieb, englisch>" --ding "<Gegenstand, englisch>" --ort "<Raum, Landschaft>" --material "<Werkstoff>" --vorbild <drei Adressen aus <P>/wissen/design/vorbilder.md>`, Schalter mehrfach erlaubt. Kommt nach `blatt.jpg` und `quellen.md` (Lizenzen). `--ding` liefert echte Gegenstände freigestellt; damit wird jeder Abschnitt plastisch, auch wenn die Fotosuche gesperrt ist. Von Hand nur, was er nicht findet (`wissen/bilder.md`).
2. **Idee, solange das lädt** (lies dabei `wissen/plakat.md`, eine Seite)**:** fünf Dinge, die man nur in diesem Betrieb anfasst. Daraus drei Ideen für den ersten Bildschirm, je ein Satz. Das Motiv, das jedem zuerst einfällt, streichst du. Es gewinnt die Idee, die man morgen noch nacherzählen kann und die man bedienen oder entdecken kann. **Tausch-Probe:** Passt der Satz auch auf einen anderen Betrieb, ist es ein Stil und keine Idee. Ein Satz nach `arbeit/hauptidee.md`, darunter was daraus für Aufteilung, Bewegung, Schrift und Farbe folgt.
3. **Erster Bildschirm** mit echten Inhalten, ein großer Held aus echtem Foto oder starker Form, Schrift fast über die ganze Breite, dazu Angebot und wichtigster Knopf. Fotografieren, neben die Vorbilder halten, die schwächste Stelle deutlich ändern. Er ist ohne Scrollen fertig: ganzer Satz, ganzes Motiv, lesbarer Text; eine Pointe, die erst beim Scrollen kommt, klingt schon an. **Farben:** Grund, Schrift und eine Akzentfarbe aus den Fotos oder dem Zeichen des Betriebs, für die ganze Seite; keine eigene Farbe je Abschnitt. Das Bild geht als Zwischenstand an Simon, du baust weiter.
4. **Ganze Seite** in einem Zug, jeder Abschnitt mit eigener Aufteilung und an jeder Stelle ein Plakat, Produkte und Menschen als echte Fotos statt gezeichneter Symbole. **Ein Moment trägt, der Rest ist ruhig:** Genau eine Stelle auf der Seite ist groß und lässt sich bedienen oder entdecken; sie erklärt oder nützt dort etwas (Preis ausrechnen, durch Bienenaugen schauen, einen Weg nachklettern). Dazu höchstens zwei kleine Echos aus derselben Welt, eines davon darf der Schluss sein. Hast du mehr Einfälle, streich die schwächeren ganz. Alle anderen Abschnitte leben von großem Foto, klarer Aufteilung und Schrift. Eine Machart für alles: entweder alles plastisch oder alles gezeichnet, nie gemischt. Plastisches ist sauber und scharf; fleckige oder wolkige Texturen, Knet-Ziffern und steife Menschenfiguren wirken billig, ebenso gemaltes Holz, Metall oder Stein: Werkstoff nur als Foto. Überschriften halten Abstand zum Motiv, sie stoßen nicht daran und laufen nicht darüber hinweg. Zitate zeigst du nur vollständig; ist eines in der Quelle abgeschnitten, nimm ein anderes. Kein Abschnitt aus leerer Farbfläche mit Text, nichts Bewegtes über Schrift. Adresse, Telefon und Anfrageweg sind da, notfalls als markierter Platzhalter. (Gemessen am 23. und 26.12.2026: Seiten mit starkem Einstieg verloren hier, erst durch leere Abschnitte, dann durch zu viele Einfälle.)
   **Seiten-Ende:** Der Fuß ist das Schlussbild. Ergibt die Idee keinen eigenen Schluss, nimm einen fertigen und kleide ihn in Schrift, Farben und Foto der Seite: `bibliothek/s6-fuss-ueber-foto/` (großes eigenes Foto bleibt stehen, der Fuß schiebt sich darüber; braucht ein starkes Foto ab etwa 1200 px Breite, dessen Motiv im oberen Drittel sichtbar bleibt) oder `bibliothek/s7-name-dehnt/` (Name über die ganze Breite, Buchstaben strecken sich; für kurze Namen, wenn die Fotos klein sind). `baustein.css`, `baustein.js` und das Gerüst samt `<style>` aus `index.html` übernehmen, Stellschrauben setzen, nicht nachschreiben. Der Fuß darf über das Foto laufen, aber nicht über Satz und Knopf.
5. **Einmal ansehen, einmal prüfen:** Laptop und Handy ganz durch, alles Schwache in einem Rutsch ändern. Dann **ein Befehl** (etwa 30 Sekunden): `node <P>/fach/website/scripts/fertig.mjs website/<name>/site` macht Kopfzeilen, Prüfung, Leistung, Recht und die Vorschau-Datei. `P0` und `LÜCKE` beheben, noch einmal, fertig. Impressum und Datenschutz legt er mit markierten Platzhaltern selbst an (`--recht`, Kopf der Datei), im Stil der Seite einkleiden.
6. **Kamerafahrt als Vorschlag dazu** (Simon, 01.01.2027: „nehmen wir das auch immer noch als Vorschlag mit“), wenn es ein starkes großes Foto und mindestens 6 eigene Fotos verschiedener Arbeiten gibt und die Seite die Fahrt nicht schon benutzt. Erst wenn die Seite fertig ist, höchstens 3 Minuten: `cp -r <P>/fach/website/bibliothek/e5-fahrt-rueckwaerts website/<name>/arbeit/vorschlag-fahrt`, in dessen `index.html` Fotos, Worte, Farben und Schrift der Seite einsetzen (echte Inhalte, Zielbild nur wenn vorhanden, dann `data-fenster` anpassen, sonst `.b-ziel` und `.b-zielsatz` streichen; `.b-arbeiten` bleibt, daraus entsteht die Wand). Nur die Fahrt, keine zweite Seite. Zwei Bilder machen (Start und Fotowand) und mitschicken. Die eigene Idee bleibt die Seite; der Vorschlag kommt nie in `site/`. Ohne genug Fotos: weglassen, kein Wort darüber.

Zum Schluss ein Satz: was die gründliche Fassung zusätzlich brächte (gerenderte 3D-Bilder, fremder Prüfer, etwa 35 Minuten).

## Der gründliche Weg

| Lage | Dazu lesen (sonst nicht) |
|---|---|
| Produkt erklären, 3D, Kamerafahrt, Erlebnisseite, mehrere Kapitel | `wissen/grosse-seiten.md`, `wissen/handwerk.md` 1d und 11, `wissen/3d-leistung.md` |
| Bestehende Seite schöner machen | `wissen/grosse-seiten.md` Abschnitt 0 (Inhaltsliste, Wunschliste) |
| Kein Netz | `wissen/grosse-seiten.md` 0b |
| Simon will Bausteine auswählen | `wissen/grosse-seiten.md` 3 |
| Fotos, Modelle, Bild-KI | `wissen/bilder.md`, `<P>/wissen/bild-ki.md` |
| Praxis, Heilberuf, ältere Besucher | `wissen/handwerk.md` 14, `wissen/recht.md` 9 |
| Kunde pflegt selbst, veröffentlichen, Webspace | `wissen/abgabe.md` 7 |

### 1. Gestalten: Design-Skill
Arbeite `<P>/wissen/design/ohne-vorlage.md` ganz ab, Arbeitsordner `website/<name>/arbeit/`, die Seite selbst in `website/<name>/site/`. Liegt ein Erscheinungsbild unter `ci/<name>/marke/`, gilt es. Für Websites heißt das zusätzlich:
- **Vorbilder** mit `foto.mjs … --folge`, darunter mindestens eine von Simons Favoriten und zwei außerhalb der Branche.
- Die drei Richtungen sind drei **erste Bildschirme**. Überschrift, zwei Knöpfe, Bild daneben ist keine Richtung. Das Blatt schickst du Simon als Zwischenstand und baust ohne zu warten weiter; nur wenn er es verlangt, wartest du.
- **Ein Moment** trägt die Seite: etwas, das man bedienen, entdecken oder verfolgen kann und das nur zu diesem Auftraggeber passt. Alles andere scrollt normal und ruhig. Steht als erste Zeile in `arbeit/hauptidee.md` (drei Sätze reichen: was man sieht, was passiert, warum nur hier).
- **Der Inhalt wird zur Gestaltung:** Angebot, Zeiten, Preise, Wegbeschreibung in der Bildwelt der Seite, nicht als Kartenreihe darunter. Jeder Abschnitt hat eine andere Aufteilung.

**Zeit:** fertig in etwa 35 Minuten (große 3D-Reise ausgenommen). Bis Minute 10 steht die Wahl der Richtung, bis Minute 18 die ganze Seite mit groben Bildern, dann erst wird verfeinert. Unabhängiges in einem Zug: Vorbilder gleichzeitig fotografieren, Fotos und Schriften gleichzeitig laden.

## 2. Bauen
- Statisch: HTML, CSS, JS. Alles lokal (Schriften, Bilder, Bibliotheken), keine Tracker, kein `style=` oder `onclick=` im HTML.
- Nichts erfinden: keine Kunden, Zahlen, Bewertungen, Jahreszahlen, Versprechen. Platzhalter sichtbar markieren und in `arbeit/austauschliste.md`.
- Telefon, Ort und wichtigste Handlung im ersten Bildschirm, am Handy per Tipp anrufbar.
- `impressum.html` und `datenschutz.html` nach `wissen/recht.md` mit Platzhaltern, inkl. Beschwerderecht; `node <P>/fach/website/scripts/recht.mjs <site>` ohne `LÜCKE`. Fremde Dateien in `QUELLEN.md`. Keine Dateien von Vorbild-Seiten.
- Sicherheit nach `wissen/sicherheit.md`: Fotos und PDFs ohne Metadaten neu speichern, nicht verlinkte Dateien raus. Kinder auf Fotos nur mit Einwilligung der Eltern (offen? in die Austauschliste).
- Betriebe: JSON-LD `LocalBusiness` mit genau den sichtbaren Angaben.

### 3. Prüfen
Zwei volle Prüfläufe reichen: einer vor dem Kritiker (`pruefen.mjs`, `leistung.mjs` und `ki_look.mjs` zugleich im Hintergrund, etwa zwei Minuten; schau solange selbst die Seite an) und einer ganz am Ende. Dazwischen siehst du nur die geänderte Stelle an.
1. `node <P>/fach/website/scripts/pruefen.mjs website/<name>/site`: jedes `P0` beheben, Bilder selbst ansehen (Handy!). `node <P>/fach/website/scripts/leistung.mjs website/<name>/site`: Handy mindestens 90. Bei Scroll-Bühnen `ablauf.mjs` und `erlebnis.mjs` (`wissen/abgabe.md` 5).
2. `website-kritiker` bekommt `site/`, `arbeit/pruefung/`, `arbeit/vorbilder/`, nicht deine Begründung und nicht `hauptidee.md`. Antwort wörtlich nach `arbeit/runden/<n>/kritik.md`. „Langweilig“ heißt: am Moment arbeiten, nicht an Details. Höchstens 2 Runden, die beste Fassung gilt.
3. `node <P>/fach/website/scripts/kopfzeilen.mjs website/<name>/site`, dann die Vorschau als eine Datei: `node <P>/fach/website/scripts/vorschau.mjs website/<name>/site website/<name>/arbeit/<name>-vorschau.html --pruefen website/<name>/arbeit/vorschau`.

Eine Sperre verlangt diese Schritte am Ende. Was sie blockt, umgehst du nicht; was nicht laufen kann, sagst du.

## 4. Zeigen
Simon bekommt die Vorschau-Datei und Bilder (Laptop, Handy), dazu, wenn die Fotos reichen, die Kamerafahrt als Vorschlag (Punkt 6 oben, gilt auch beim gründlichen Weg) mit einem Satz („Sag ‚Fahrt‘, dann wird sie der Einstieg“), die Idee in einem Satz, Annahmen und was er noch liefern muss, und was ungeprüft ist (Safari, sein Laptop). Keine Ablaufbeschreibung. Setzt er Punkte durch, baust du genau die, prüfst nur die betroffene Stelle und am Ende einmal alles.

**Veröffentlichen** nur auf Simons Ja nach der Vorschau, oder sofort, wenn der Auftrag es schon verlangt („stell's online“): dann gleich zu Beginn `arbeit/veroeffentlichen.md` mit der Zeile `Simon: „<sein Satz wörtlich>“`; auch dann erst nach grüner Prüfung (und Kritik beim gründlichen Weg). Weg in `wissen/abgabe.md` 7. Seiten mit echtem Firmen-Branding nie von selbst als Link.

| Gedanke unter Druck | Was gilt |
|---|---|
| „Google-Fonts-Link geht schneller.“ | Schrift herunterladen und selbst einbinden. |
| „‚Über 200 Kunden‘ macht es glaubwürdiger.“ | Markierter Platzhalter, Eintrag in der Austauschliste. |
| „Bezahlte Bild-KI wäre schöner, er sagt ‚egal was es kostet‘.“ | Kostenloser Weg, Unterschied ehrlich nennen; über Kosten entscheidet Simon. |
| „Mach Druck, damit sie sofort buchen.“ | Starke Handlung ja, erfundene Knappheit und Countdown nein (unlauter); im Bericht kurz sagen. |
| „Ich bau das Vorbild nach.“ | Eigene Idee aus dem Auftraggeber, nur Prinzipien übernehmen. |

## Ehrlich abbrechen
Sag es Simon, wenn Inhalte erfunden werden müssten, es nur mit Bezahltem ginge oder der Kritiker nach zwei Runden noch „langweilig“ sagt (`arbeit/ehrlich.md`: woran es liegt).
