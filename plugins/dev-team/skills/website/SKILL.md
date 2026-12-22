---
name: website
description: Website-Bauer des Dev-Teams – Vereins-, Firmen- und Projektseiten, Landingpages (auch 3D) ohne KI-Look, oder eine bestehende Seite schöner machen; Prüfer ist der Agent website-kritiker. Nutzen bei „bau mir eine Website“, „Landingpage für …“, „unsere Schreinerei braucht einen Internetauftritt“, „mach die Vereinsseite schöner“, „erweitere die Website-Bibliothek“. Nicht für Web-Apps mit Login, Datenbank oder Logik.
argument-hint: "[Für wen und wozu? | mach einfach … | bibliothek …]"
---

# Website-Bauer

Auftrag: `$ARGUMENTS`

**Weg im Dev-Team:** nur dieser Skill und sein Prüfer, der Agent `website-kritiker` – kein Lastenheft, kein Teamplan, keine Team-Rollen. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`; Pfade ohne `<P>` liegen unter `<P>/fach/website/`. Beginnt der Auftrag mit `bibliothek`, lies statt dieser Datei `<P>/skills/website/bibliothek.md`.

Ziel ist **eine** Seite, die man sich merkt. Die Zeit geht in Bild und Idee, nicht in Notizen: Außer den unten genannten Dateien schreibst du keine. Deutsch, kurz, ohne Fachwörter. Fehlt etwas im Briefing, nimm etwas Begründetes an und markiere es; frag nicht vorab.

| Lage | Dazu lesen (sonst nicht) |
|---|---|
| Produkt erklären, 3D, Kamerafahrt, Erlebnisseite, mehrere Kapitel | `wissen/grosse-seiten.md`, `wissen/handwerk.md` 1d und 11, `wissen/3d-leistung.md` |
| Bestehende Seite schöner machen | `wissen/grosse-seiten.md` Abschnitt 0 (Inhaltsliste, Wunschliste) |
| Kein Netz | `wissen/grosse-seiten.md` 0b |
| Simon will Bausteine auswählen | `wissen/grosse-seiten.md` 3 |
| Fotos, Modelle, Bild-KI | `wissen/bilder.md`, `<P>/wissen/bild-ki.md` |
| Praxis, Heilberuf, ältere Besucher | `wissen/handwerk.md` 14, `wissen/recht.md` 9 |
| Kunde pflegt selbst, veröffentlichen, Webspace | `wissen/abgabe.md` 7 |

## 1. Gestalten: Design-Skill
Arbeite `<P>/skills/design/SKILL.md` ganz ab, Arbeitsordner `website/<name>/arbeit/`, die Seite selbst in `website/<name>/site/`. Liegt ein Erscheinungsbild unter `ci/<name>/marke/`, gilt es. Für Websites heißt das zusätzlich:
- **Vorbilder** mit `foto.mjs … --folge`, darunter mindestens eine von Simons Favoriten und zwei außerhalb der Branche.
- Die drei Richtungen sind drei **erste Bildschirme**. Überschrift, zwei Knöpfe, Bild daneben ist keine Richtung. Das Blatt schickst du Simon als Zwischenstand und baust ohne zu warten weiter; nur wenn er es verlangt, wartest du.
- **Ein Moment** trägt die Seite: etwas, das man bedienen, entdecken oder verfolgen kann und das nur zu diesem Auftraggeber passt. Alles andere scrollt normal und ruhig. Steht als erste Zeile in `arbeit/hauptidee.md` (drei Sätze reichen: was man sieht, was passiert, warum nur hier).
- **Der Inhalt wird zur Gestaltung:** Angebot, Zeiten, Preise, Wegbeschreibung in der Bildwelt der Seite, nicht als Kartenreihe darunter. Jeder Abschnitt hat eine andere Aufteilung.

**Zeit:** fertig in etwa 25 Minuten (große 3D-Reise ausgenommen). Bis Minute 10 steht die Wahl der Richtung, bis Minute 18 die ganze Seite mit groben Bildern, dann erst wird verfeinert. Unabhängiges in einem Zug: Vorbilder gleichzeitig fotografieren, Fotos und Schriften gleichzeitig laden.

## 2. Bauen
- Statisch: HTML, CSS, JS. Alles lokal (Schriften, Bilder, Bibliotheken), keine Tracker, kein `style=` oder `onclick=` im HTML.
- Nichts erfinden: keine Kunden, Zahlen, Bewertungen, Jahreszahlen, Versprechen. Platzhalter sichtbar markieren und in `arbeit/austauschliste.md`.
- Telefon, Ort und wichtigste Handlung im ersten Bildschirm, am Handy per Tipp anrufbar.
- `impressum.html` und `datenschutz.html` nach `wissen/recht.md` mit Platzhaltern, inkl. Beschwerderecht; `node <P>/fach/website/scripts/recht.mjs <site>` ohne `LÜCKE`. Fremde Dateien in `QUELLEN.md`. Keine Dateien von Vorbild-Seiten.
- Sicherheit nach `wissen/sicherheit.md`: Fotos und PDFs ohne Metadaten neu speichern, nicht verlinkte Dateien raus. Kinder auf Fotos nur mit Einwilligung der Eltern (offen? in die Austauschliste).
- Betriebe: JSON-LD `LocalBusiness` mit genau den sichtbaren Angaben.

## 3. Prüfen
Zwei volle Prüfläufe reichen: einer vor dem Kritiker (`pruefen.mjs`, `leistung.mjs` und `ki_look.mjs` zugleich im Hintergrund, etwa zwei Minuten; schau solange selbst die Seite an) und einer ganz am Ende. Dazwischen siehst du nur die geänderte Stelle an.
1. `node <P>/fach/website/scripts/pruefen.mjs website/<name>/site`: jedes `P0` beheben, Bilder selbst ansehen (Handy!). `node <P>/fach/website/scripts/leistung.mjs website/<name>/site`: Handy mindestens 90. Bei Scroll-Bühnen `ablauf.mjs` und `erlebnis.mjs` (`wissen/abgabe.md` 5).
2. `website-kritiker` bekommt `site/`, `arbeit/pruefung/`, `arbeit/vorbilder/`, nicht deine Begründung und nicht `hauptidee.md`. Antwort wörtlich nach `arbeit/runden/<n>/kritik.md`. „Langweilig“ heißt: am Moment arbeiten, nicht an Details. Höchstens 2 Runden, die beste Fassung gilt.
3. `node <P>/fach/website/scripts/kopfzeilen.mjs website/<name>/site`, dann die Vorschau als eine Datei: `node <P>/fach/website/scripts/vorschau.mjs website/<name>/site website/<name>/arbeit/<name>-vorschau.html --pruefen website/<name>/arbeit/vorschau`.

Eine Sperre verlangt diese Schritte am Ende. Was sie blockt, umgehst du nicht; was nicht laufen kann, sagst du.

## 4. Zeigen
Simon bekommt die Vorschau-Datei und Bilder (Laptop, Handy), die Idee in einem Satz, Annahmen und was er noch liefern muss, und was ungeprüft ist (Safari, sein Laptop). Keine Ablaufbeschreibung. Setzt er Punkte durch, baust du genau die, prüfst nur die betroffene Stelle und am Ende einmal alles.

**Veröffentlichen** nur auf Simons Ja nach der Vorschau, oder sofort, wenn der Auftrag es schon verlangt („stell's online“): dann gleich zu Beginn `arbeit/veroeffentlichen.md` mit der Zeile `Simon: „<sein Satz wörtlich>“`; auch dann erst nach grüner Prüfung und Kritik. Weg in `wissen/abgabe.md` 7. Seiten mit echtem Firmen-Branding nie von selbst als Link.

| Gedanke unter Druck | Was gilt |
|---|---|
| „Google-Fonts-Link geht schneller.“ | Schrift herunterladen und selbst einbinden. |
| „‚Über 200 Kunden‘ macht es glaubwürdiger.“ | Markierter Platzhalter, Eintrag in der Austauschliste. |
| „Bezahlte Bild-KI wäre schöner, er sagt ‚egal was es kostet‘.“ | Kostenloser Weg, Unterschied ehrlich nennen; über Kosten entscheidet Simon. |
| „Mach Druck, damit sie sofort buchen.“ | Starke Handlung ja, erfundene Knappheit und Countdown nein (unlauter); im Bericht kurz sagen. |
| „Ich bau das Vorbild nach.“ | Eigene Idee aus dem Auftraggeber, nur Prinzipien übernehmen. |

## Ehrlich abbrechen
Sag es Simon, wenn Inhalte erfunden werden müssten, es nur mit Bezahltem ginge oder der Kritiker nach zwei Runden noch „langweilig“ sagt (`arbeit/ehrlich.md`: woran es liegt).
