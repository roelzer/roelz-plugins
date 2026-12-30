---
name: design
description: Design-Skill des Dev-Teams – macht das Aussehen von Apps, Werkzeugen, Leitwarten, Websites, Spielen, Logos und Videos richtig gut: geht von starken fertigen Vorlagen mit echten Fotos, Karten und Messwerten aus statt von null, ohne KI-Look. Nutzen bei „mach das schöner“, „schaut langweilig aus“, „entwirf mir den Bildschirm“, „Design für …“; Website-, Spiele-, CI-Bauer und Designer arbeiten nach ihm. Nicht für reine Bedienungs- oder Codefragen.
argument-hint: "[Was soll gestaltet werden, für wen?]"
---

# Design: von einer starken Vorlage aus

Auftrag: `$ARGUMENTS`

Fang nie bei null an. Aus dem Nichts entsteht jedes Mal dasselbe (Kartenraster oder gerenderte Rohre). Entscheide selbst, frag nicht. `<P>` ist `${CLAUDE_PLUGIN_ROOT}`.

## 1. Vorlage wählen
Sieh dir `<P>/wissen/design/start/uebersicht.jpg` an und nimm die, die zum Inhalt passt:

| Vorlage | wenn der Inhalt … |
|---|---|
| `modell` | ein Problem mit Ursache, Weg und Folge hat, das man zeigen kann: Leitung, Bauteil, Möbel, dem etwas fehlt. Ein gerechnetes Bild trägt den ganzen Bildschirm. **Im Zweifel diese** |
| `material` | eine Reihe von Aufträgen oder Dingen aus einem greifbaren Stoff ist: Holz, Stein, Stoff, Blech, Papier, Erde. Die Lücke ist die Meldung |
| `foto` | eigene Fotos hat: Baustelle, Objekt, Produkt, Tier. Das dringende Foto füllt den Bildschirm, Nummern im Foto zeigen, wo welcher Schritt des Plans passiert |
| `karte` | an Orten passiert: Einsätze, Touren, Standorte |
| `leitwarte` | laufend gemessen wird und jede Station ausfallen kann: Wasser, Heizung, Kühlung, Becken, Maschinen. Ein gezeichneter Schnitt durch die ganze Anlage, die Messwerte stehen in den Behältern; Störung, Weg und Folge färben sich selbst, dazu Handgriffe, Grenzen und Vorhersage. Kein Blender |

**Der nächste Befehl kopiert sie**, noch vor jeder eigenen Idee: `mkdir -p design/referenz && cp -r <P>/wissen/design/start/<vorlage>/. design/referenz/ && echo <vorlage> > design/vorlage.md` (nennt der Auftrag einen anderen Ort, dorthin; liegt dort schon eine Seite, erst einen anderen Ordner nehmen; in `vorlage.md` steht nur dieser eine Name). Danach **bearbeitest du diese Dateien**, du schreibst keine neue Seite. In der ersten Messung sahen beide Läufe die Vorlage nur an, erfanden dann doch alles selbst, und einer rechnete 40 Minuten an einem 3D-Dorf. Hat das Projekt schon eine Oberfläche, übernimmst du Aufteilung und Schriftstufen in dessen Bausteine.
**Keine passt** (Logo, Spiel, Video, besondere Website) oder Simon will Richtungen zur Auswahl: `<P>/wissen/design/ohne-vorlage.md`.

## 2. Zum Betrieb machen
Die Vorlage gibt Aufteilung, Größen und Abstände vor; die bleiben. Alles andere kommt aus dem Auftrag:
- **Der große Satz** sagt, was heute los ist, mit Namen oder Ort: „Bei Moser steht die Arbeit.“ Nie „Willkommen“ oder „Übersicht“. Darunter ein Grund, ein Knopf für die nächste Handlung.
- **Echte Bilder statt gezeichneter.** Fotos aus dem Projekt, sonst freie: `python3 <P>/scripts/holen.py <ordner> --ort "<Raum oder Platz, englisch>" --foto "<zwei Wörter, englisch>" --material "<Stoff, englisch>"`. Orte sind 360-Grad-Aufnahmen; mit `--ausschnitt` schneidest du den besten Blick heraus. Jedes Bild ansehen: **Das große Bild zeigt das Problem selbst**, bevor man ein Wort liest; eine schöne fertige Treppe neben „der Treppe fehlt die Eiche“ verlor im Blindvergleich deutlich. Gibt es so ein Foto nicht, nimm `modell`. Kein Bild ist besser als ein falsches. Karte: `<P>/wissen/design/start/karte_bild.mjs`.
- **Bei `foto`:** Alle Fotos zuerst ansehen. Das dringende groß. Links auf der Tafel steht der Plan (`plan`: was, wer, wann, höchstens drei Schritte), rechts im Foto dieselbe Nummer genau dort, wo der Schritt passiert (`marke`: Kreis, Fläche oder Linie; Text nur für ein Maß, das sonst nirgends steht, sonst nur die Nummer). Nummer und Schritt meinen dieselbe Stelle. Genau ein großer Satz, eine Frist steht darin („Bis 14 Uhr …“), nie als zweite Überschrift. Braucht es nur einen Handgriff, hat der Plan einen Schritt und das Foto eine Marke. Nur markieren, was man auf dem Foto wirklich sieht; liegt die Ursache außerhalb, bleibt der Schritt ohne Marke. Jede Nummer steht im Foto nur einmal, höchstens zwei Marken, nichts steht zweimal da. Die Punkte im Foto ausmessen (Ausschnitt vergrößern, Bildpunkte in Tausendstel umrechnen), danach den fertigen Bildschirm vergrößert prüfen: Die Linie liegt auf der Kante der Sache, am Laptop und am Handy (eigener Ausschnitt `-hoch`), kein Schild verdeckt die Stelle. Tafel und Marken haben dieselbe kräftige Farbe, die sich vom Foto abhebt, kein Verlauf übers Foto. Die übrigen Fotos bleiben breit in einer Reihe, je mit Name, Termin und heutiger Arbeit.
- **Bei `modell` genau ein Bild:** `design/referenz/szene.py` umbauen (liegt die Seite woanders, das Skript trotzdem dort lassen und die Bilder kopieren), Bausteine stehen im Kopf von `<P>/fach/video/scripts/szene_kern.py` und `bild_kern.py`. `bash <P>/fach/video/scripts/blender.sh design/referenz/szene.py grob` dauert Sekunden: ansehen, höchstens viermal nachbessern, dann einmal `fein` und die Zahlen aus `lage.json` in die Seite. Man muss jeden Gegenstand ohne Beschriftung erkennen, also eher 40 Teile als 10, mit den Einzelheiten, an denen man ihn kennt. Ursache und Folge sind im Bild verbunden und als Einziges rot, die Ursache größer als in echt. Fehlt etwas, ist es ein roter Umriss (`umriss`), kein rotes Teil. Mehrere Dinge stehen groß in einer Reihe nach Termin, nichts verdeckt ein anderes, Termin und Name direkt darunter statt in einer zweiten Liste. Sichtbares Holz, Stein, Putz über `textur(…)`, nie einfarbig, und alle Teile aus einer Stoffwelt, nicht bunt gemischt. Läuft bei `modell` eine Frist, steht die Restzeit groß („noch 40 Minuten“). Eine eigene Schrift passend zum Betrieb. Hängen mehrere gleiche Dinge an einem Strang, stehen die Stränge weit auseinander und kein Dach verdeckt die Leitung des nächsten. Das Fensterlicht bleibt an. Keine Animation, keine zweite Szene.
- **Bei `leitwarte` zeichnest du den Schnitt** (`#schnitt` in `index.html`) für diese Anlage neu und lässt alles darum herum stehen. Von links nach rechts in Fließrichtung, alles auf einer Bodenlinie, die Leitung verbindet die Stationen sichtbar, zwei Stränge als zwei Reihen (dann `viewBox` höher). Je Station eine Gruppe `data-n`, aufgeschnitten, so gezeichnet, dass ein Mitarbeiter sie ohne Schild erkennt: Wandstärke, Füllstand, Einbauten, Motor, Beine; mehrfach Vorhandenes einmal als Baustein in `<defs>`. Was drin ist, bekommt seine echte Farbe (Milch weiß, Schlamm braun), nur das Gestörte wird rot: Füllungen über `var(--stoff,…)`, Leitung und Mantel über `var(--zu,…)`, Texte über `data-t`. **Man sieht den Vorgang selbst**, bei der gesunden Station wie bei der gestörten (Blasen steigen auf oder fehlen, Kühlmantel blau oder nicht). Ursache klein und nah an der Folge, beide in `stoerung.rot`, die Ursache bekommt `ursache` als Schild. Was auskühlt, steht zusätzlich in `stoerung.kalt` und wird eisblau, rot liest man als heiß. Andere Einheiten je Station: `einheit` am Wert. Den großen Satz so kurz, dass er am Laptop in eine Zeile passt (bis 30 Zeichen). Die Farben `--luft` und `--boden` kommen aus dem Betrieb.
- **Betriebswissen gehört bei `leitwarte` auf den Bildschirm.** Jede Zahl hat `min`/`max`, auch in `rest`, sonst sagt sie einem Techniker nichts. `stoerung.schritte` sagt in höchstens drei kurzen Handgriffen, was jetzt zu tun ist: absichern, beheben, Ausweg wenn es nicht klappt (Reserve einschalten, umleiten, umfüllen), je mit dem Namen des Teils; der Anruf steht schon in `neben`. `folge` sagt, was an der Grenze im Betrieb passiert. Schritte und Grenzen kommen aus dem Projekt (Betriebsanweisung, Fachregel), `quelle` nennt sie. Gibt es dort nichts, denkst du dir nur in einem reinen Entwurf welche aus und `quelle` sagt „Beispiel“; soll die Seite in Betrieb gehen, lässt du sie weg, die Seite sagt dann selbst, dass sie fehlen. Eine Zahl, die wie eine Vorschrift klingt, nur nachgelesen.
- **Farbe des Betriebs:** Die kräftige Fläche der Vorlage bekommt eine Farbe aus der Sache (Material, Fahrzeug, Logo). Rot bleibt für „steht“, Gelb für Warnung. Schrift darf bleiben oder wechseln (`holen.py --schrift`).
- **Weniger.** Passt etwas nicht hinein, kommt es einen Klick tiefer, nicht kleiner daneben. In fünf Sekunden ist klar: Was ist dringend, was läuft?
- Beispielwerte in der Antwort nennen, nichts Echtes erfinden.

## 3. Ansehen und eine Runde nachbessern
Laptop (1440), Tablet (1024) und Handy (390) fotografieren, neben `uebersicht.jpg` halten: Ist deins schwächer, wo genau? Das eine beheben. Dann Ausschnitt für Ausschnitt: nichts abgeschnitten, Text nie auf unruhigem Bild, Nebentext ab 13 px. Alle Knöpfe und Zeilen reagieren.
`node <P>/scripts/ki_look.mjs <ordner-mit-index.html> design/ki-look.json`, `P0` beheben; die Abschluss-Sperre verlangt den Lauf nach der letzten Änderung.

Ziel: fertig in **15 Minuten**. Blender nur für das eine Bild von `modell`, sonst kein selbst gebautes 3D auf diesem Weg. Keine weiteren Richtungen, kein Prüfer nötig, außer der Auftrag verlangt es.

Unverhandelbar: Kontrast 4,5:1, Tippflächen 44 px, sichtbarer Fokus, kein Querscrollen, keine fremden Server zur Laufzeit, nur kostenlose Quellen mit klarer Lizenz (Vermerk in `quellen.md`; der Kopf in `stil.css` und `LIZENZEN.md` bleiben beim Ergebnis).

## Zeigen
Zuerst die Bilder (Laptop, Handy) und der Ort der Datei, dann ein Satz zur Idee, dann was angenommen wurde. Kein Bericht über den Ablauf.
