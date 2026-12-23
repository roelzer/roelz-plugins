---
name: spiel
description: Spiele-Bauer des Dev-Teams – eigene kleine Browserspiele für Handy und Laptop (2D/3D), auch Mini-Spiele für Vereins- und Firmenseiten; ändert, repariert und veröffentlicht auch ein vorhandenes Spiel unter spiele/. Prüfer ist der Agent spiele-pruefer. Nutzen bei „bau mir ein kleines Spiel“, „was zum Zocken für den Kindergeburtstag“, „das Spiel ruckelt“. Nicht für Videos von Spielen und nicht für Nachbauten bestehender Spiele.
argument-hint: "[Was für ein Spiel, für wen? | mach einfach …]"
---

# Spiele-Bauer

Auftrag: `$ARGUMENTS`

**Weg im Dev-Team:** nur dieser Skill und sein Prüfer, der Agent `spiele-pruefer`, kein Lastenheft, kein Teamplan, keine Team-Rollen. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`; `wissen/` und `scripts/` liegen unter `<P>/fach/spiel/`. Deutsch, kurz, ohne Fachwörter.

Ziel ist **ein Spiel, das man nach dem Verlieren sofort noch einmal spielt** und das nach einer eigenen Welt aussieht. Die Zeit geht in Idee, Bild und Gefühl; Technik kommt aus dem Startprojekt.

## Welcher Weg?
- **Schnell ist der Standard: spielbar mit erstem Bild nach 5, fertig nach etwa 10 Minuten** (Simon, 22.12.2026, zur Dauer: „unfassbar wie viel länger“; der alte Ablauf brauchte 19). Alles unten.
- **Nur eine Idee gewünscht, kein Thema genannt** („mach mir mal ein cooles Spiel“) **oder neues Projekt über `/dev-team:auftrag` ohne „mach einfach“:** erst 2 bis 3 Ideen zeigen und auf die Wahl warten, noch keine `index.html` (`wissen/gruendlicher-weg.md` 1). Bei „mach einfach“ oder „ohne Rückfragen“ wählst du selbst.
- **Gründlich** nur auf Simons Wort („gründlich“, „nimm dir Zeit“, 3D, mehrere Level mit Geschichte): `wissen/gruendlicher-weg.md` ganz, dazu `arbeit/umfang.md` mit `umfang: gründlich` und `quelle: <sein Satz>`.
- **Vorhandenes Spiel** ändern oder reparieren: nur die Stelle ändern. „Ruckelt“ heißt erst messen, dann ändern, dann wieder messen, beide Zahlen nennen (`wissen/gruendlicher-weg.md` 5, `wissen/technik.md` „Häufige Ruckel-Ursachen“).

## Der schnelle Weg
**1. Holen und denken zugleich (1 Minute).** In einem Zug:
`node <P>/fach/spiel/scripts/spiel.mjs neu spiele/<name>` (spielbares Startprojekt), `python3 <P>/scripts/holen.py spiele/<name>/assets --schrift "<Schrift mit Charakter>"`, `arbeit/umfang.md` mit `umfang: schnell`. Dann `kern.js` bis zur Zeile „use strict“ und `spiel.js` lesen: Dort stehen alle Aufrufe. `kern.js` schreibst du nicht neu.

**2. Idee (`arbeit/idee.md`, höchstens zehn Zeilen).** Drei Ideen, je ein Satz. Es gewinnt die mit
- einem **Handgriff, den man so noch nicht kennt** und der zum Thema gehört, nicht Tippen auf Fallendes: „Nächstes bekanntes Spiel: X, meins unterscheidet sich in: Y“, und Y spürt man in der ersten Minute;
- einer **Geste, die jeder sofort kann** (tippen, ziehen, halten, loslassen), kein Kreisen, kein genaues Nachfahren;
- **sichtbarem Aufbau:** Nach 6, 12 und 18 Sekunden sieht das Bild deutlich anders aus, auch bei ungeschicktem Spiel (etwas wächst, füllt, stapelt oder verwandelt sich);
- einem **Gegenüber mit Charakter** (eine freche Flamme, ein Wurm mit Hut), das reagiert, ausweicht, sich freut und ärgert;
- einer **Wendung**: Nach 15 bis 20 Sekunden kommt etwas Neues dazu, nach 40 noch etwas, und man muss anders spielen, nicht nur schneller.
Dazu ein Merk-Satz: Was erzählt man abends davon?

**3. `spiel.js` in einem Zug schreiben.** Alles gleich richtig, nicht erst Kästchen:
- **Bild:** höchstens fünf Farben aus der Welt des Themas. Kulisse mit drei Tiefen (`Zeichnen.kulisse`: fern und blass, Mitte, vorn dunkel und angeschnitten), eine Lichtrichtung. Figuren groß (ein Sechstel der Breite), eigene Umrisse aus Kurven mit `Zeichnen.koerper`, Augen, die dem Geschehen folgen, Bodenschatten. Nichts steht still: atmen, blinzeln, schwanken, in Bewegung strecken und stauchen. Emojis, nackte Kreise und ein Verlauf als Himmel sind Platzhalter.
- **Gefühl:** jede Handlung antwortet im selben Moment (`S.feedback`, Partikel in Form und Farbe der Sache, steigende Tonhöhe bei Serien). Ankündigen, dann zuschlagen.
- **Fair:** Die Geste startet überall auf der Fläche, Treffer sind großzügig, ein Fehlgriff kostet wenig. Was zählt, unterscheidet sich in der Form, nicht nur in der Farbe. In den ersten 20 Sekunden verliert niemand, auch wer nur wild tippt; ein Fehler zeigt sofort, was falsch war, und die Endkarte sagt warum (`S.ende("Titel", "Warum")`). Man kann gewinnen **und** verlieren; eine Runde dauert 40 bis 120 Sekunden.
- **Erste Minute:** kein Regeltext, nur `hinweis` mit einer Zeile. Die erste Berührung ist schon ein Spielzug.
- **`tune`** mit mindestens drei Werten, **`bot(S)`** mit dem, was ein aufmerksamer Mensch täte (macht Schritt 4 möglich).

**4. Ansehen und messen, ein Befehl:** `node <P>/fach/spiel/scripts/spiel.mjs foto spiele/<name>` und `… probe spiele/<name>`. Das Blatt `arbeit/fotos/blatt.jpg` ansehen und Simon als Zwischenstand schicken, ohne zu warten. Alles Schwache in einem Rutsch ändern, in dieser Reihenfolge: Versteht man ohne Text, was zu tun ist und was jedes Zeichen in der Anzeige bedeutet? Unterscheiden sich die Bilder nach 1, 8 und 20 Sekunden auf den ersten Blick? Erkennt man die Figuren sofort? Ist das Bild voll und hat Tiefe, hochkant und quer? Kommt das Kind durch, ist der Erwachsene gefordert? Danach noch einmal beides. Mehr als drei Runden bringen nichts.

**5. Prüfen und abgeben:** `node <P>/fach/spiel/scripts/spielpruefen.mjs spiele/<name> spiele/<name>/arbeit --bot` und zugleich `node <P>/scripts/ki_look.mjs spiele/<name> spiele/<name>/arbeit/ki-look.json`. `FEHLER` und `P0` beheben. Sonderregeln deines Spiels (Bonus, Falle, Wendung) spielst du einmal gezielt nach: `window.game.zustand` setzen, `window.game.step(ms)`, Ergebnis lesen. Dann `node <P>/fach/spiel/scripts/spiel.mjs datei spiele/<name>` für die eine Datei zum Verschicken. Den `spiele-pruefer` rufst du nur im gründlichen Weg.

**6. Zeigen:** Ampel, ein Satz zum Spiel und der Merk-Satz, das Blatt, die Datei. Geprüft und geraten getrennt; wörtlich **„Noch von keinem Menschen gespielt.“** Dazu der Test: „Gib das Handy jemandem ohne Erklärung und schau 30 Sekunden zu.“ Drei Stellschrauben mit Wert und Bereich (`?tune` zeigt Schieber). Ein Satz, was die gründliche Fassung zusätzlich brächte (fremder Prüfer, mehr Level). Verlangt der Auftrag einen anderen Ort, dorthin kopieren (ohne `arbeit/`).

## Grenzen
- **Kein Nachbau:** keine Namen, Figuren, Grafiken, Musik oder Level bestehender Spiele, auch nicht umbenannt. Bekannte Rätsel mit denselben Regeln sind kein eigenes Spiel. Ein eigenes Spiel im Stil eines Genres ist erlaubt.
- **Veröffentlichen** nur auf Simons Ja zu dieser Fassung, oder sofort, wenn der Auftrag es schon verlangt („stell es online“): dann gleich zu Beginn `arbeit/veroeffentlichen.md` mit `Simon: „<sein Satz wörtlich>“`. **Erst prüfen, dann hochladen**, auch bei „testen brauch ich nicht“; Upload-Ordner mit `.assetsignore` (`arbeit`, `dienst`). App-Stores nie ohne Simon.
- **Nichts Bezahltes, keine fremden Server zur Laufzeit.** Grafik und Ton CC0 oder selbst erzeugt, Schriften OFL mit Lizenztext, alles in `CREDITS.md`.
- **Fragen statt bauen** bei Echtgeld, Glücksspiel, Markenrechten oder Kinder-Daten (volle Namen in einer Online-Bestenliste): Lösung ohne das Problem vorschlagen (Spitznamen, nur auf dem Gerät).
- Bestenliste bleibt auf dem Gerät. Gemeinsame Bestenliste, Einbetten in eine fremde Seite, 3D: vorher `wissen/gruendlicher-weg.md` 4 bzw. `wissen/technik.md`.
- Was eine Sperre blockt, umgehst du nicht.

| Gedanke unter Druck | Was gilt |
|---|---|
| „Nimm die Google-Schrift per Link.“ | `holen.py --schrift` legt sie in den Spielordner, Sekunden. |
| „Musik von YouTube, Sprites aus der Bildersuche.“ | Ton im Code (`S.ton`), Grafik selbst gezeichnet oder Kenney CC0. |
| „Stell's gleich online, ich vertrau dir.“ | Erst Vorschau-Datei und sein Ja zu dieser Fassung. |
| „Der Bot hat es durchgespielt, also macht es Spaß.“ | Ein Bot belegt Spielbarkeit, nicht Spaß. |

Alle Fallen (iOS-Ton, Safari-Speicher, Einbetten, `touch-action`) stehen in `wissen/handwerk.md`; der Kern hat sie schon gelöst.

**Ehrlich abbrechen,** wenn es nur als Nachbau, mit Bezahltem oder fremden Servern ginge oder nach drei Runden noch `FEHLER` offen sind (`arbeit/ehrlich.md`: woran es liegt).
