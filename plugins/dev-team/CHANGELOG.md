# Änderungsprotokoll Dev-Team

## 4.5.10 – Website: Kamerafahrt kommt immer als Vorschlag mit
Anlass: Simon, 01.01.2027, nach dem Vergleich in 4.5.9: „Gut dann nehmen wir das auch immer noch als Vorschlag mit“.
- **Neu (Punkt 6, gilt auch gründlich):** Die Seite entsteht weiter aus einer eigenen Idee. Hat der Betrieb ein starkes Foto und mindestens sechs eigene, liegt danach die Kamerafahrt mit seinen Fotos als zweiter Entwurf bei, mit zwei Bildern. Sagt Simon „Fahrt“, wird sie der Einstieg.
- **Geprüft** an einer echten Töpferei, 1 Lauf: Vorschlag war dabei, getrennt von der Seite, 15 statt 11 Minuten (ein Lauf gegen einen). Der gründliche Weg ist nicht eigens geprüft.

## 4.5.9 – Website: Baustein „Fahrt rückwärts“ und vier fertige Scroll-Abläufe
Anlass: Simon, 01.01.2027, zu einem Reel, in dem fertige Designs nachgebaut statt neue erfunden werden: „werden wir das hier machen“.
- **Neu:** Baustein `e5-fahrt-rueckwaerts`: Das erste Foto hängt in einer Wand aus allen Arbeiten, die Wand steckt in Zeichnung, Plan oder Haus des Betriebs. Dazu `wissen/ablaeufe.md` mit vier Abläufen nach MotionSites (MIT).
- **Gemessen** an zwei echten Betrieben, je 1 Lauf, je 2 blinde Urteile: „erst fertiger Ablauf“ gegen „erst eigene Idee“ 7 · 7 gegen 8,5 · 8 und 7,5 · 6,5 gegen 8 · 6,5. Drei von vier Urteilen für die eigene Idee. Deshalb bleibt der Website-Skill, wie er ist; der Ablauf ist Ersatz, wenn keine eigene Idee trägt, oder auf Simons Wunsch.
- **Im Einsatz gefunden und behoben:** Der Baustein teilte sich Klassennamen mit `s6` und `s7`, und Bildregeln der Seite (`max-width: 100%`, `height: auto`) machten die Fotowand unsichtbar. Aus der unabhängigen Prüfung: Zielbild wird auch bei spätem Laden richtig vermessen, Fenstergröße am Laptop ändert nichts mehr falsch, Titel bleibt lesbar.

## 4.5.8 – Video: sieben freie Geräusche liegen bei
Anlass: Simon teilte am 31.12.2026 ein Video über eine Geräusche-Sammlung; Nützliches daraus soll das Team von selbst einsetzen.
- **Neu:** Wischen, Zischen, Blättern, Klick, Schalter und zwei Kameras in `fach/video/geraeusche/`, alle CC0, Herkunft in `LIZENZEN.md`. Klänge mit unklaren Rechten sind bewusst nicht dabei. Im Drehbuch genügt der Name: `{"geraeusch": "klick", "ab": 2.1}`.
- **Behoben:** Ein Film nur mit einzelnen Geräuschen wurde auf Sprecher-Lautheit hochgezogen (Spitze −0,7 dBTP, erlaubt −1). Jetzt bleibt er so laut wie angegeben; `messen.py --nur-geraeusche` wertet dort nur Spitzen.
- **Gemessen** (Erklärvideo ohne Material und Netz vertonen, je 2 Läufe, vor der Lautheits-Änderung): alt 0/2 vertont, neu 2/2. Wie es klingt, hat niemand angehört.

## 4.5.7 – Spiele-Prüfer: Versteckt-Test hängt nicht mehr vom Zufall ab
Anlass: roter Prüflauf auf main am 30.12.2026 (`test_versteckt_laeuft_weiter`), ohne Fehler in der geprüften Änderung.
- **Behoben:** Ob ein Spiel bei verstecktem Tab weiterläuft (S10), prüfte `spielpruefen.mjs` mit zufälligem Startwert. Bei etwa 1 von 80 Startwerten änderte sich in den 3 Sekunden nichts Sichtbares, und der Hinweis fehlte. Jetzt gilt der feste Startwert `?seed=42` wie beim Bot.
- **Neuer Test** mit genau so einem Pech-Startwert; er war vor der Behebung rot.

## 4.5.6 – Sinnvolle Bewegung kommt von selbst
Anlass: Simon, 30.12.2026, zu einem Reel mit zehn Website-Animationen: „Aber das kann ich mir doch nicht merken, soll sowas als Werkzeug nicht mit rein?“
- **Neue Zeile „Bedienen“ in `wissen/fallen.md`** (wird vor jedem Bau gelesen): Ein falsches Feld schüttelt einmal kurz, „Senden“ wird weich zu „Gesendet“, ein Menü wächst aus seinem Knopf, bei neuem Preis wechseln die Ziffern nacheinander. Mit Rücksicht auf „Bewegung reduzieren“, ohne Schmuck. Design-Skill und Oberflächen-Standard verweisen darauf, `handwerk.md` 3b nimmt sie von der Grenze „höchstens zwei“ aus.
- **Gemessen** (neuer Messfall `bewegung-von-selbst`, der Auftrag erwähnt keine Bewegung): alt 0/6, neu 6/6 (nach dem Review mit strengerem Prüfer wiederholt); ein Lauf dauert rund 110 statt 90 Sekunden. An Websites und Design-Vorlagen nicht eigens gemessen.

## 4.5.5 – Design: Leitwarte steht an ihrem Ort
Anlass: Simon, 30.12.2026: mit Skill „schon deutlich besser, wenn jetz der Hintergrund da vielleicht auch noch besser passen würde“.
- **`leitwarte`:** Hinter der Anlage liegt jetzt der Ort des Betriebs statt einer glatten Fläche (Gruppe `#ort`): draußen die Landschaft, drinnen der Raum aus wenigen Flächen. Die Töne mischen sich aus der Farbe des Betriebs, bleiben leise und tragen die Schrift mit mindestens 4,5:1. `--luft` ist die Farbe von Himmel oder Wand dort, kein beliebiger Pastellton.
- **Behoben nach unabhängiger Prüfung:** Am Handy verschwand ein Teil des Hintergrunds (Klassenname `fern` doppelt belegt).
- **Gemessen** (`pilot-auswertung/design/README.md`, gleiche Seite mit und ohne Hintergrund, 2 blinde Urteile): Kieswerk 8 · 8 gegen 7,5 · 7, also draußen besser. Serverraum 8 · 8 gegen 8,4 · 8, also drinnen kein Gewinn; deshalb dort nur zwei, drei Flächen ohne Fugen und Streifen.

## 4.5.2 – Design: Leitwarte mit Betriebswissen
Anlass: Simon, 30.12.2026: „Besser alles noch so nach dass allesmessbar besser ist“. `leitwarte` stand an frischen Aufgaben nur unentschieden.
- **Gezeichneter Anlagenschnitt statt 3D-Modell:** Messwerte stehen in den Behältern, weitere Werte unter ihrer Station, die Leitung verbindet alles. Störung, Weg und Folge färben sich nach Störmeldung und Grenzwert. Kein Blender mehr, dadurch rund 5 statt 12 Minuten.
- **Betriebswissen:** höchstens drei Handlungsschritte zum Abhaken (mit Uhrzeit), Grenze an jeder Zahl, Vorhersage neben einer gesunden Station. Schritte und Grenzen kommen aus dem Projekt; fehlen sie, sagt die Seite das. Im Beispiel gilt jetzt 6 °C für Milch im Verarbeitungsbetrieb (VO (EG) 853/2004), vorher standen dort falsche 8 °C.
- **Handy:** die Störung groß, darunter sofort alle übrigen Stationen klein mit Wert.
- **Behoben nach unabhängiger Prüfung:** „läuft normal“ trotz verletztem oder fehlendem Nebenwert, „Alles läuft“ bei einer Station ganz ohne Daten, Vorhersage ohne aktuellen Wert.
- **Gemessen** (`pilot-auswertung/design/README.md`, je 1 Lauf, 2 blinde Urteile): an zwei frischen Aufgaben (Kieswerk, Serverraum) 3 von 4 Urteilen, 7,9 gegen 7,6, gleich schnell. Das ist ein kleiner Vorsprung, kein klarer. An den Aufgaben, die sie mitgeformt haben (vorletzte Fassung, Leitungen noch dicker): Druckluft 2 zu 0, Biogas 0 zu 2.

## 4.5.1 – Design: Vorlagen Foto und Leitwarte neu
Anlass: Simon, 30.12.2026: „Besser alles noch so nach dass allesmessbar besser ist“. Beide Vorlagen verloren am 25.12. gegen „ohne Plugin“ (6,75 gegen 8,25 und 7,25 gegen 8,25).
- **`foto`:** links der Plan (was, wer, wann), im echten Foto dieselben Nummern genau an der Stelle. Marken werden als Kreis, Fläche oder Linie angegeben; Ausschnitt und Schilder rücken von selbst ins Bild, ein Klick hakt den Schritt ab, ein Klick auf ein kleines Foto holt es groß.
- **`leitwarte`:** gerechnetes Modell statt schwarzer Kurvenwand. `B.station(…)` in `bild_kern.py` rechnet je Station eine rote Ebene; welche leuchtet, entscheiden Störmeldung und Grenzwerte (`zeige(daten)`). Dazu Vorhersage bis zur Grenze, Normalbereich an jeder Zahl, „n. v.“ statt erfundener Werte, Auskühlendes eisblau statt rot. Am Handy rückt das Bild an die Störung heran.
- **Gemessen** (`pilot-auswertung/design/README.md`, je 1 Lauf, 2 blinde Urteile): `foto` gewinnt 11 von 12 Urteilen (8,0 gegen 7,1) und ist gleich schnell. `leitwarte` gewinnt an ihren zwei Entwicklungsaufgaben alle vier Urteile (8,3 gegen 7,5), an zwei frischen Aufgaben steht es unentschieden (2 zu 2, je 7,9). Also nicht mehr schlechter, aber noch kein belegter Vorsprung; sie braucht rund 12 statt 5 bis 11 Minuten.

## 4.5.0 – Ideen, Rat und Lösungswege: konkret statt Kurzbericht
Anlass: Simon, 30.12.2026: „Besser alles noch so nach dass allesmessbar besser ist“. Erste Messung der Beratungs-Skills gegen „ohne Plugin“: `wow`, `loesungsweg` und `rat` verloren.
- **Fehler behoben:** Der Abschluss-Hook (`naechste_schritte.py`) zwang auch reine Beratungsantworten zu einer Kurzfassung, sobald ein Wort wie „gebaut“ vorkam. Er greift jetzt nur, wenn im Zug wirklich gebaut wurde; Meldungen von Hintergrund-Agenten und Verdichtungen zählen nicht als neuer Auftrag.
- **Grundgesetz:** Fragen, Ideen und Rat sind kein Bericht: keine Ampel, keine Fünf-Punkte-Grenze, zuerst die Empfehlung, echte Namen, was sie kippt.
- **`wow`:** eigener kurzer Weg für reine Ideenfragen, ohne Agent. **`loesungsweg`:** Empfehlung sofort, eine Zahl, jede genannte Sorge einzeln beantwortet, Befehls- und Tarifnamen nur nachgelesen. **`rat`:** Fakten vorher klären, Antwort mit Produkten, Rechnung, Kipp-Bedingung und Schritten.
- **Gemessen** (`pilot-auswertung/alltag/README.md`, je 1 Lauf, 2 Urteile): `rat` vorher 7 gegen 8,25 ohne, jetzt 8,1 gegen 7,1; `wow` 7,25 gegen 7,6, jetzt 8,25 gegen 7,5; `loesungsweg` 7,25 gegen 7,75, jetzt 8 gegen 7,75, also nur knapp. Eine neue Fassung von `recherche` brachte nichts und ist nicht drin.

## 4.4.2 – Sicherheits-Schranke läuft von selbst
Anlass: Simon, 28.12.2026: „Teste jetz das alles durch ob das auch zuverlässig greift“. Ergebnis: nur zum Teil.
- **Neu: Prüfung nach jedem Commit** (`scripts/commit_pruefung.py`, Hook). In sechs echten Bauaufträgen in frischen Sitzungen ließ Claude die Schranke bei einer Kleinigkeit und bei „mach schnell, muss nicht geprüft werden“ ganz aus. Jetzt läuft sie ohne Zutun, Fehler gehen sofort an Claude zurück. Nachgemessen in vier frischen Läufen: jeder Commit geprüft, ein Fund wurde im selben Lauf behoben. Ein unabhängiger Prüfer fand an der ersten Fassung sechs Schwächen (u. a. meldete sie fremden Code nach einem Merge und verpasste Commits aus Skripten); jetzt sagt Gits HEAD-Protokoll, was neu ist.
- **Mehr Lücken erkannt** (`scripts/sicherheit_fluss.py`): Wert aus der Anfrage, der erst Zeilen später in Datei, Adresse, Befehl, SQL oder Seite landet; PHP; Skripte in HTML-Dateien; feste Sitzungs-Geheimnisse; mehrzeilige Workflow-Befehle. Meist nur Warnung.
- **Gemessen** an je 30 unsicheren und 30 sicheren Dateien von Prüfern, die die Muster nicht kannten: Satz 1 mit 4.4.1 18 von 30 erkannt. Satz 2 (nach der Überarbeitung neu geschrieben) 22 von 30, mit 4.4.1 16 von 30. Danach wurden auch diese Lücken behoben. 17 echte Projekte: weiter 3 rote Treffer, Warnungen 207 auf rund 310 (Skripte in HTML-Dateien zählen jetzt mit).
- **Behoben:** Eine eben erst angelegte `.claude/dev-team.json` machte die Schranke rot („nur mit Simons Freigabe“), frische Projekte blieben dadurch ungespeichert liegen. Testbefehl passt jetzt auch, wenn die Tests im Hauptordner liegen.
- **Grenze:** Logikfehler bei Rechten sieht kein Muster; dafür bleiben Prüfer und Angriff.

## 4.4.1 – Sicherheits-Schranke: weniger Fehlalarme, mitkopierte Bibliotheken
Anlass: Prüflauf über 17 bestehende Projekte am 28.12.2026: 47 rote Treffer, keiner davon eine echte Lücke. Das hätte beim nächsten Bau unnötig gesperrt.
- **HTML und SQL:** Die Schranke bewertet jetzt, was eingesetzt wird (`scripts/sicherheit_einsatz.py`), über die ganze Anweisung statt nur die erste Zeile. Maskiertes, Zahlen und feste Texte bleiben still, eigene Funktionen und Feldlisten werden eine Warnung, fremde Werte sperren weiter. Die Meldung nennt die ungeschützte Stelle.
- **Schlüssel:** Adressen und Pfade als Vorgabewert gelten nicht mehr als Schlüssel, außer ein Teil davon sieht so aus. `werkzeug/` zählt wie `tools/`.
- **Neu:** Warnung bei mitkopierten Bibliotheken mit bekannten Lücken (SheetJS, jsPDF, jQuery). Die sieht kein Paket-Scanner.
- **Gemessen:** dieselben 17 Projekte: vorher 47 rote Treffer, jetzt 3 (ungeschützte Werte, die dort zufällig Zahlen sind). Ein unabhängiger Prüfer fand in zwei Runden 16 und 14 echte Lücken, die die ersten Fassungen still durchließen; alle Bauarten sind behoben und als Testfälle dabei. Seitdem gilt: Was über eine Variable kommt, wird nie ganz still.

## 4.4.0 – Sicherer bauen: mehr Lücken automatisch finden, Recht für jede öffentliche Seite
Anlass: Simon, 28.12.2026: „stell sicher dass wir den Code Ultra sicher bauen und auf alles geachtet wird“, dazu zwei Reels (19 Handgriffe gegen KI-Apps, 20 Fragen vor der Abmahnung).
- **Sicherheits-Schranke:** neue Muster (`scripts/sicherheit_muster.py`) für das, was KI-gebaute Web-Apps typisch mitbringen: ratbarer Ersatzwert für Geheimnisse, offene Datenbank-Regeln (Supabase, Firebase), fremde Adressen (auch über mehrere Zeilen), ungeschützte Cookies, KI-Schlüssel im Browser, Befehle über GitHub-Workflows, Upload-Dateinamen, Passwort im Protokoll. Nur fast Sicheres sperrt, der Rest warnt; Kommentarzeilen zählen nicht.
- **Gemessen:** eigener Korpus vorher 8 von 42 Lücken. Die erste Fassung fand dort alle 42, an fremden Zeilen des Reviewers aber nur 4 von 27 bei 15 von 28 Fehlalarmen (zu eng am Korpus gebaut). Neu geschrieben: an wieder neuen Zeilen des Reviewers **25 von 27**, 2 von 26 Fehlalarme. Danach wurden auch diese behoben. Kein Ersatz für Review, verdeckte Tests und Angriff: Logikfehler bei Rechten sieht kein Muster.
- **Recht:** `recht.mjs` findet zusätzlich alte Gesetzesnamen (TMG, TTDSG) und vorangekreuzte Einwilligungen, gibt Hinweise zu fremden Servern, Newsletter, Bewertungen, Widerrufsknopf (Pflicht seit 19.06.2026) und nennt, was kein Skript prüfen kann. Gilt jetzt auch für Web-Apps, im Sicherheits-Tor der Übergabe.
- **Fallenliste:** Anmeldung und Konto, am Handy, öffentlich im Netz; auch in den Wegen Standard und Risiko Pflicht vor dem ersten Code.
- **Gemessen** (`konto-fallen`, je 3 Läufe): alte Fassung 0 von 3, neue 3 von 3; Dauer 247 gegen 212 Sekunden für drei Läufe. Neu getestet werden Passwort nur aus Leerzeichen, Name mit Emoji und Arabisch, alte Sitzung nach neu angelegtem Konto.

## 4.3.0 – Website: ein Einfall trägt, zwei fertige Seiten-Enden
Anlass: Simon, 26.12.2026: „Mit skill war’s wieder nicht besser, teste es halt mal am echten Firmen“. Der erste Test an echten Betrieben zeigte zu viele Einfälle auf einer Seite.
- **Schneller Weg:** genau ein Moment zum Bedienen oder Entdecken, höchstens zwei kleine Echos (vorher: mindestens drei). Eine Akzentfarbe für die ganze Seite, der erste Bildschirm ist ohne Scrollen fertig, Zitate nur vollständig, kein gemalter Werkstoff, Überschrift hält Abstand zum Motiv.
- **Zwei neue Bausteine für den Schluss:** `s6-fuss-ueber-foto` (Foto bleibt stehen, der Fuß schiebt sich darüber) und `s7-name-dehnt` (Name über die ganze Breite, Buchstaben strecken sich unter dem Finger). Selbst gebaut, kein fremder Code.
- **Gemessen** an zwei echten Betrieben mit eigenen Texten und Fotos (Opus 5.6, je 1 Lauf, Blindurteile Opus / Sonnet, Reihenfolge getauscht), Gesamtnote:

| Aufgabe | erste Fassung | 4.3.0 | ohne Plugin | Dauer 4.3.0 / ohne |
|---|---|---|---|---|
| Bootswerft | 8,5 / 7 | 8 / 7 | 7,5 / 8 | 10 / 6 min |
| Ofenbauer | 8 / 8 | 8 / 8 | 7 / 7 | 9 / 6 min |

  Der Ofenbauer gewinnt klar, die Bootswerft steht eins zu eins und liegt im Mittel knapp dahinter. Die Noten der Seiten ohne Plugin sind aus der zweiten Runde; in der ersten waren sie 7,5 / 8 und 7 / 7. Der ersten Fassung fehlten Farbregel und fertiger erster Bildschirm. `s7-name-dehnt` kam in keinem Lauf vor und ist nur als Demo geprüft; beide Bausteine wurden nach den Läufen noch nachgebessert (Satz über dem Fuß, Höhengrenze für kurze Namen). Offen: lose Weißräume im Mittelteil.

## 4.2.0 – Design: ein gerechnetes Bild trägt den Bildschirm
Anlass: Messung zu 4.1.0: schnell, aber nicht schöner als ohne Plugin. Die Gewinner zeigten Ursache, Weg und Folge in einem gerechneten Bild.
- **Fünfte Vorlage `modell`** (`wissen/design/start/modell/`): Satz, Knopf, ein 3D-Modell, nur das Problem ist rot, Schilder sitzen an der richtigen Stelle, eigenes Hochbild fürs Handy.
- **`fach/video/scripts/bild_kern.py`:** Licht mit Fensterschatten, Kamera für beide Formate, Lage der Schilder. Der Lauf baut nur noch das Modell; Probebild in Sekunden, Endbilder in rund zwei Minuten.
- Skill `design`: Blender ist für genau dieses eine Bild erlaubt, sonst weiter kein 3D.
- **Gemessen** wie bei 4.1.0 (Opus 5.6, je 1 Lauf, Blindurteile Opus / Sonnet, Vergleich ohne Plugin vom 25.12.2026):

| Aufgabe | 4.1.0 | 4.2.0 | ohne Plugin | Dauer 4.2.0 / ohne |
|---|---|---|---|---|
| Wasserwerk | 7,5 / 7 | 8 / 8 | 7,5 / 7 | 9 / 20 min |
| Schreinerei | 6,5 / 7 | 6,5 / 7,5 | 8 / 7 | 15 / über 40 min |

  Wasserwerk gewinnt bei beiden Juroren, Schreinerei steht eins zu eins und liegt im Mittel knapp dahinter (7 gegen 7,5). Eine erste Fassung ohne Fensterlicht und ohne Reihenfolge nach Termin kam auf 7 / 8 (ohne: 8 / 7) und 6,5 / 6 (ohne: 8,5 / 8). Die Noten derselben Seite schwanken je Urteil um bis zu einen Punkt. Die Hinweise zu einheitlichem Stoff und groß gezeigter Restzeit kamen erst danach und sind nicht gemessen.

## 4.1.0 – Design geht von Vorlagen aus
Anlass: Simon, 25.12.2026: „Wie kann es sein, dass Skills bei anderen was bringen und bei uns nicht?“ Der Design-Skill bestand aus Ablauf, fing aber jedes Mal bei null an.
- **Vier Startvorlagen** in `wissen/design/start/` als reines HTML: `material`, `foto`, `karte` (echte Landkarte über `karte_bild.mjs`, zur Laufzeit kein fremder Server), `leitwarte`. Freie Lizenzen, Texte je Vorlage in `LIZENZEN.md`.
- **Skill `design` von 10 auf rund 4 KB:** Vorlage kopieren, zum Betrieb machen, eine Runde nachbessern. Kein Blender auf diesem Weg.
- **Der bisherige Weg** (Vorbilder, drei Richtungen, drei Runden) steht wörtlich in `wissen/design/ohne-vorlage.md`; Website, Video und Designer verweisen dorthin.
- Abschluss-Sperre: Mit `design/vorlage.md` entfallen Vorbilder und drei Richtungen, der KI-Look bleibt Pflicht.
- `holen.py --neigung`: Hilfe berichtigt, minus blickt nach unten.
- **Gemessen:** Opus 5.6, je 1 Lauf gegen „ohne Plugin“, je 2 Blindurteile (Opus und Sonnet, Reihenfolge getauscht), Gesamtnote:

| Aufgabe, Vorlage | mit | ohne | Dauer mit / ohne |
|---|---|---|---|
| Winterdienst, `karte` | 8 / 8 | 6 / 7 | 12 / über 40 min |
| Steinmetz, `material` | 7,5 / 8 | 8 / 7 | 5 / 12 min |
| Schreinerei, `foto` | 6,5 / 7 | 8,5 / 8 | 7 / über 40 min |
| Wasserwerk, `leitwarte` | 7,5 / 7 | 8,5 / 8 | 4 / 20 min |

  **Berichtigt am 25.12.2026 nach dem Einspielen:** Die ersten Noten beruhten auf Fotos nach einer halben Sekunde, mitten in der Einblendung. Nach sieben Sekunden neu fotografiert und neu bewertet: Der Skill ist zwei- bis fünfmal so schnell, **aber nicht belegt schöner** (ein Sieg, ein Gleichstand, zwei Niederlagen). Beim Winterdienst ohne Plugin riss die Zeitgrenze, sein Bild war noch grob gerechnet. Die Verlierer zeigen Stimmung oder Material, die Gewinner Ursache, Ort und Folge in einem Bild. Messregel: erst fotografieren, wenn die Einblendung zu Ende ist.
  Die Schreinerei verlor, weil das Foto eine fertige Treppe zeigte statt des Problems. Daraus: Vorlage `material`, und das große Bild muss das Problem zeigen. Erste Fassung des Skills: Beide Läufe sahen die Vorlage nur an und erfanden neu, darum ist das Kopieren jetzt der erste Befehl.

## 4.0.0 – Selbst bauen ist der Normalfall
Anlass: Simon, 24.12.2026: „alles nur schlechter mit noch mehr Programmen“. Die Messung gab ihm recht: Auf vier kurzen Laien-Aufträgen kostete Dev-Team 3.96.1 gut das Doppelte und war nicht besser als Claude ohne Plugin.
- **Skill `auftrag` von 14 auf 6 KB, drei Wege:** Leicht (Normalfall), Standard (große App), Risiko (Kundendaten, Anmeldung, Schlüssel, Zahlungen, verbindliche Geld- oder Fachwerte, Datenmigration, `kunde`, `voll`).
- **Fallenliste** `wissen/fallen.md`: was Laien-Aufträge nicht sagen. Im Weg Leicht vor jedem Bau Pflicht.
- **Prüfer:** vor jedem Merge nach `main` weiterhin genau einer, die Schranken sind unverändert. Ohne Agent läuft nur ein kleines Programm in einem Ordner ohne Git-Repo, das weder mit Geld oder Fachwerten rechnet noch Dateien löscht oder überschreibt; der Bericht sagt dann „ohne unabhängige Prüfung“.
- **Gemessen** (Opus 5.6, Endfassung, 4 Läufe): kein echter Fehler (3.96.1: 3 von 6 Läufen, ohne Plugin 3 von 9, alle an der Excel-Mappe k3). **Nicht billiger:** im Mittel 1,67 $ und 5,8 Minuten je Aufgabe, etwa wie 3.96.1 und gut das Doppelte von „ohne Plugin“. Vorbehalt: wenige Läufe, und die Regeln zu Excel-Mappen stammen aus derselben Aufgabe. Einzelheiten: `pilot-auswertung/kurz/README.md`.

| Alte Stelle im Skill `auftrag` | Neuer Ort |
|---|---|
| Zu Beginn, Budget, Status, Cloud-Sitzung | `abschnitte/standard.md` „Zu Beginn“ (wörtlich) |
| Teamplan | `abschnitte/standard.md` „Teamplan“ (wörtlich) |
| Schritt 0 (Kurz-Planung, Prototyp) | `abschnitte/standard.md`; der Mini-Entwurf steht im Weg Leicht |
| Phase A – Aufbau | `abschnitte/standard.md` (wörtlich) |
| Deutsche Zahlen im Weg Leicht | `wissen/fallen.md`, dazu die Pflichtprobe des Reviewers |
| „Volles Team nur bei …“ | Tabelle der Wege, Zeilen 2 und 3 |
| Phasen 1–9, `kunde`, `voll` | unverändert in `abschnitte/`, nur noch Nachschlagewerk |

## 3.99.0 – Kinobilder aus Blender, ohne Grafikkarte und ohne Bezahldienst
Anlass: Simon, 24.12.2026: „wo die mit Blender ultra krasse Sachen gebaut haben, das is noch sooooo weit von uns weg“. Nachgesehen: In zwei der Reels kommt aus Blender nur ein graues Klötzchen-Modell, den Look malt eine bezahlte Video-KI. Ein drittes (Sportwagen im Regen) ist laut Beschreibung Blender. Uns fehlte nicht das Werkzeug, sondern das Vorgehen.
- **`fach/video/scripts/kino_kern.py`:** Zehntausende einzeln bewegte Teile, Kamerafahrt mit Bewegungsunschärfe, Nachthimmel, Luftperspektive, Regentropfen, echte einzelne Haare, Haut, Entwicklung (Lichthof, Korn), Film rechnen mit Fortsetzen nach Abbruch (nur Bilder mit gleicher Größe und unverändertem Skript).
- **`fach/video/scripts/kino_ton.py`:** Klicks, Geprassel, Meer, tiefer Ton und Horn aus Code; fügt Bilder und Ton zum Film und meldet fehlende oder gemischte Bilder.
- **`fach/video/vorlagen/start/kino_schiff.py`:** ganzer Beispielfilm zum Umbauen. **`fach/video/wissen/kino.md`:** Vorgehen, Zeiten, Grenzen; `skills/video/SKILL.md` verweist mit einer Zeile darauf.
- **Gemessene Rechenzeit** (4 Kerne, 1280×720): Schiff aus rund 45.000 Steinen etwa 25 s je Bild, Auto im Regen 220 s je Bild. Letzteres taugt ohne Grafikkarte nur als Standbild.
- Gelernt aus Prithvi-Web/cinematic-city-blender und maskaads/promptosaur-3d (beide MIT), nichts kopiert.
- **Blindvergleich** unseres Schiff-Films mit dem Reel, das Simon als Vorbild geschickt hat (ein Urteil, je vier Standbilder): 7 gegen 6. Bewegung und Ton wurden nicht verglichen; Schwächen bei uns sind der unruhige Aufbau und der Rumpf, der wie Rohre wirkt.
- Kern-Messung (vor der Übernahme von 3.98.0): kein Rückschritt.

## 3.98.0 – Design-Skill: ein Satz, ein Ding, ein Knopf
Anlass: Simon, 24.12.2026: Design-Ergebnisse waren nicht herausragend, notfalls nehme er die Skills der anderen. Darum bauten fünf fremde Skills (Hallmark, Impeccable, Taste, Oil-UI, Anthropic frontend-design; nur Anleitungen, ohne ihre Programme), unserer und Claude ohne Skill denselben Startbildschirm, je ein Lauf.
- **Ergebnis im Blindurteil:** unser Skill knapp vor Oil-UI, dann Impeccable, ohne Skill, Hallmark, Taste, Anthropic. Kein fremder Skill wird übernommen. Ein Lauf je Skill, daher Tendenz, kein Beweis.
- **Rezept der zwei Besten** steht jetzt im Skill: ein riesiger Satz zum Stand, ein einziges gerendertes Ding, das ihn zeigt, ein Knopf, der Rest leise.
- **Schneller:** Alle sechs Läufe mit Skill überschritten 40 Minuten. Bei App-Bildschirmen gelten jetzt 25 Minuten, zwei Runden, drei Vorbilder und immer zuerst eine vollständige Fassung mit grobem Bild. Das Rezept ist aus dem Vergleich abgelesen; Gegenprobe siehe unten.
- **Gegenprobe Leitwarte eines Wärmenetzes** (je ein Lauf): neuer Skill 23 Minuten, ohne Skill 20. Blindurteil knapp für den Skill (Wirkung 9 gegen 7), ohne Skill etwas schneller erfassbar (9 gegen 8), weil die Adresse in der Überschrift stand. Das steht jetzt auch im Rezept.
- **Schriften mit Sonderzeichen:** `holen.py` lädt auch Zeichen wie in Kovač oder Yıldız.

## 3.97.0 – Fertiges Schnitthaus für Videos, Websites wie Plakate
Anlass: Simon, 24.12.2026: „dann schau's dir von bestehenden besten github repos ab wie dies machen um so gut zu sein“. Die zwei größten Abstände waren Haus-Videos mit Baukasten (dreimal gebaut, bewertet mit 6) und das Aussehen der Websites.
- **Schnitthaus** `fach/video/scripts/haus.py`: eingerichtetes, aufgeschnittenes Haus mit Dach, Möbeln, Lampen, Garten und wahlweise Keller. Der Film braucht nur noch Anlage, Leitungen und Stationen. Licht, Himmel und Lampen nach Nyxera0x/blueprint (MIT). Beispiel: `fach/video/vorlagen/start/haus.py`.
- **Tag, Abend, Nacht, Regen** als fertiges Licht (`szene_kern.py`), nachts mit Mond und Sternen; Textgrund und Schriftfarbe gehen im Schnitt mit (`schnitt.py`). Szenen ohne Haus bleiben, wie sie waren.
- **Website:** `fach/website/wissen/plakat.md` nach juliobsz/skills „awwwards“ (MIT): eine Idee, Schrift über die Breite, an jeder Stelle ein Plakat, Tausch-Probe, Fließtext 18 bis 21 px. Httpster als Vorbild-Quelle.
- **Feinheiten und Bewegungsideen** aus zwei Reels: gemessen gleich gut wie ohne, darum nur im gründlichen Weg (`handwerk.md` 3b).
- Lizenztexte in `fach/video/scripts/LIZENZEN.md` und `fach/website/wissen/LIZENZEN.md`.
- **Gemessen** (blind gegen „ohne Skill“, je zwei Urteile): Website Kanuverleih 8,5/8,5 gegen 8/8, Töpferei 8,5/8,5 gegen 7,5/7. Film Wärmepumpe 7,5/8 gegen 7/7,5 (25 statt 47 Minuten). Film Solardach 7/7 gegen 8,5/8 (22 statt 40 Minuten): **noch schwächer als ohne Skill**, aber besser als die 6 von vorher. Danach behoben und nur angesehen, nicht neu bewertet: Leitungen sind jetzt in jeder Ansicht gleich gut zu sehen, der Textgrund geht in denselben Himmel über.
- Kern-Messung: kein Rückschritt.

## 3.96.1 – Messen: mit gegen ohne Plugin
Anlass: Simon, 24.12.2026: über Weihnachten alles prüfen, auch die Struktur. Regeln und Agenten sind unverändert.
- `scripts/messen.py --ohne [--faelle a,b] --runs 3`: gleicher Messfall mit und ohne Plugin, gleichzeitig, mit Quote, Dauer, Kosten, Streuung und Urteil.
- `pilot-auswertung/wege.py`: Dev-Team, großes Team, Fremd-Plugin, Sonnet und „ohne Plugin“ auf denselben eingefrorenen Aufgaben. Ergebnis: `pilot-auswertung/wege/README.md`.

## 3.96.0 – Veraltete und widersprüchliche Regeln bereinigt
Anlass: Simon, 24.12.2026: „Würde /doctor bei uns was bringen“. Die Prüfung auf veraltete Regeln fand Sätze, die für ältere Modelle geschrieben waren oder sich widersprachen. Grenzen und Freigaben sind unverändert.
- **Prüfer verschweigen nichts mehr:** Befunde mit einer Sicherheit unter 80 stehen immer unter „Unsichere Beobachtungen“; bisher durften sie wegfallen. Der Satz „Schlechte Arbeit ist schlimmer als keine“ ist aus den Agenten entfernt.
- **Reviewer je Paket** nur ab 300 Code-Zeilen, bei Risiko-Auslöser, geändertem Datenmodell oder Schnittstelle oder Stufe Groß; kleinere Pakete prüft er gesammelt im Modus `gesamt`. Ein Reviewer vor jedem Merge nach `main` bleibt Pflicht.
- **Eine Zeitangabe für Werkzeuge:** Ziel 15 Minuten, überall gleich.
- **Stiller Durchlauf und „alle 30 Minuten etwas Sichtbares“** widersprachen sich: jetzt spätestens alle 30 Minuten ein Satz mit Link, sonst Ruhe.
- **Folgeauftrag zum selben Thema** bleibt in derselben Sitzung (statt „eine Aufgabe pro Sitzung“).
- **Rollen über die Untergrenzen hinaus** nur bei einem benennbaren Risiko, nicht mehr „im Zweifel“.
- **Denkaufwand „hoch“** ist in der Anleitung jetzt so beschrieben, wie er wirklich eingestellt ist (nur `vorsitz` und `angreifer`).

## 3.94.0 – Sichern auf einem Arbeitszweig fragt Simon nicht mehr
Anlass: Simon, 24.12.2026: „Ich muss andauernd [Allow] tippen und drum hängst du, das darf nicht sein“. In zwei Threads kamen alle drei gefundenen Abfragen (23.12.2026) von unserer eigenen Veröffentlichen-Sperre, zusammen fast 11 Stunden Stillstand. Gefragt wurde bei `git push` auf einen Zweig `claude/…`, weil der Arbeitsordner oder der Befehl zu `website/` oder `ci/` gehörte. Live geht dabei nichts.
- `scripts/deploy_sperre.py`: `git push -u origin claude/<thema>` (auch `dev-team/…`) läuft ohne Frage, aber nur in dieser ausgeschriebenen Form. Steht das Ziel nicht da (bloßes `git push`, Variable, `git config` davor), sperrt sie mit Hinweis an Claude, der es dann ausgeschrieben wiederholt, statt Simon zu fragen.
- Eine erste, großzügigere Fassung fiel im Review durch (Umgehungen über Anführungszeichen, Umleitungen, Ordnerwechsel); die Fälle stehen jetzt als Tests drin.
- **Unverändert:** Push auf `main`, `gh-pages` oder andere Zweige, `--force`, `--delete`, `--all`, fremde Ziele, Hochladen auf Server und echte Deploys fragen oder sperren wie bisher.
- 3 neue Testfälle in `tests/test_veroeffentlichen.py`.

## 3.93.0 – Fertige Bausteine statt alles neu bauen; für Logo, Website, Spiel und Video
Anlass: Simon, 22.12.2026: „Wir brauchen viel zu lange mit viel zu viel Aufwand“ und „ohne wissensverlust das is auch wichtig“. Verglichen mit starken Skills auf GitHub: Die bringen ein lauffähiges Startprojekt und fertige Skripte mit, das Modell schreibt nur eine Datei. Unsere ließen es Kamera, Licht, Prüfung und Ausgabe jedes Mal neu schreiben.
- **Holen in einem Befehl** (`scripts/holen.py`): Schriften, Fotos, 3D-Orte, Oberflächen, Vorbild-Aufnahmen und freigestellte Gegenstände (`--ding`, echte freie Modelle von Poly Haven als Bild) zugleich, Lizenzen werden mitgeschrieben.
- **Spiel:** Starter `fach/spiel/vorlagen/start/` (Handy, Ton, Pause, Neustart, Speichern fertig) und `fach/spiel/scripts/spiel.mjs` (neu, foto, probe, datei). Neue Regeln: eine Geste, die jeder kann; das Bild ändert sich sichtbar; wer verliert, erfährt warum.
- **Logo:** `logo_bauen.py` und `exportieren.py` bauen aus einer Beschreibung alle Fassungen, Blatt, Schild, Karte und Druckdaten.
- **Website:** `fertig.mjs` macht Prüfung, Vorschau und Aufnahmen in einem Schritt. Neue Regeln: Die Idee läuft durch die ganze Seite, eine Machart, Kontaktweg immer da.
- **Video:** `szene_kern.py` (Material, Licht, Kamera, Aufdecken, Bäume, nur der geänderte Ausschnitt wird fein gerechnet) und `schnitt.py` (Film aus einem Drehbuch, sauberer Bildwechsel, Texte nie übereinander).
- **Kein Wissen gestrichen:** Die alten Wege stehen ganz unter `fach/spiel/wissen/gruendlicher-weg.md`, `fach/video/wissen/schneller-weg-von-hand.md`, `fach/ci/wissen/handwerk.md` („Von Hand“) und `fach/website/wissen/bilder.md`. Ein Satzvergleich alt gegen neu fand nur geänderte Pfade und Umformulierungen, keine verlorene Regel.
- **Erst zeigen gilt weiter:** Neues Spiel über `/dev-team:auftrag` ohne „mach einfach“ beginnt mit der Skizze `ideen.html`, sonst mit dem Startprojekt und ersten Bildern nach etwa 5 Minuten (Messfall `entwurf-zuerst` war mit der ersten Fassung rot, jetzt 3 von 3).
- Neue Tests `tests/test_bausteine.py`.
- **Gemessen** (gleiche Alltagssätze, je zwei blinde Urteile nach Standbildern, je Stand nur ein Lauf): 
  - Logo: Fahrradwerkstatt 8/7,5 in 7 min, ohne Skill 6/6 in 3 min. Hofkäserei 8/7,5 in 8 min, ohne 6,5/6,5 in 3 min, 3.91.1 7,5/8,5 in 9 min.
  - Spiel: Apfelfest 7,5/7,5 in 11 min, ohne 7,5/7 in 6 min. Feuerwehr (frühere Fassung) 7,5/7,5 in 7 min, ohne 6/6 in 9 min, 3.91.1 8/8 in 19 min.
  - Website: Imkerei 8/8 in 8 min, ohne 8/7,5 in 6 min (3.90: 16 min). Boulderhalle 7,5/7,5 in 11 min, ohne 7,5/7 in 7 min, 3.91.1 8/8 in 11 min.
  - Video: Regentonne 7,5/7,5 in 27 min, ohne 7,5/6,5 in 73 min, 3.91.1 6,5/7 in 30 min. Solarhaus mit Baukasten nur 6/6 in 32 min, ohne 8/8 in 40 min, 3.91.1 8/8 in 30 min; deshalb gilt für Gebäude weiter der bisherige Weg.
  - Ehrlich: Schneller als 3.91.1 sind Spiel und Website Imkerei, sonst etwa gleich schnell. Gegen „ohne Skill“ ist der Vorsprung beim Logo klar, bei Website und Spiel klein. Ohne Skill bleibt meist schneller. Eine Note schwankt um etwa einen Punkt, bewertet wurden nur Standbilder.

## 3.92.0 – Nach main nur mit Merge-Commit (Squash und Rebase gesperrt)
Anlass: 22.12.2026, in einem Projekt wurden sieben Pull Requests nacheinander per Squash zusammengeführt; der Prüflauf auf `main` war sieben Mal rot („HEAD ist kein Merge-Commit“), obwohl alle Tests grün waren. Die Regel „immer `merge_method=merge`“ stand im Text, die Veröffentlichen-Sperre ließ Squash aber bei grünem PR-Lauf durch.
- `scripts/deploy_sperre.py` (`merge_art_sperre`): sperrt in jedem Dev-Team-Projekt `gh pr merge` mit Squash oder Rebase (auch `--squash=true`, `-sd`), Zusammenführen über die GitHub-Schnittstelle ohne ausdrückliches `merge_method=merge` (squash/rebase, fehlend, Variable, `--input`, GraphQL `mergeMethod`) und `git merge` auf dem Hauptzweig ohne `--no-ff` – auch bei grünem Prüflauf und ohne GitHub-Repo. Texte in Anführungszeichen (Titel, Nachricht) lösen keinen Alarm aus. `git merge` in Arbeitszweige unverändert; die übrigen Sperren bleiben bestehen.
- 4 neue Tests in `tests/test_nachweis.py` (vorher rot), nach zwei Review-Runden um 16 Umgehungen (auch Auto-Merge über GraphQL, Abfrage aus Datei, PR-Nummer als Variable, ; in Texten; der Vorfilter `deploy-sperre.sh` reicht jetzt auch `graphql` weiter) und 6 Fehlalarm-Fälle erweitert. GraphQL-Anfragen aus Datei, Befehlsersetzung oder Variable sperrt sie immer (auch harmlose: strenger statt lockerer). Ehrlich: Eine Befehls-Sperre fängt bekannte Schreibweisen, keine Umwege über eigene Programme. Offen und bewusst nicht gesperrt: `git pull --ff-only` auf main (normales Abgleichen), `merge_method` als Wort in einem Titel sperrt fälschlich (strenger, nicht lockerer).
- Grenze (ehrlich): Die Sperre fängt Befehle in Bash/PowerShell, nicht den Knopf auf github.com. Dafür hilft nur die Repo-Einstellung „Allow squash merging“ aus.

## 3.91.1 – Messfall „drei Stufen“ passt zum schnellen Weg
Anlass: Seit 3.90 ist die schnelle Fassung Standard (Simon, 22.12.2026), der Messfall `video-drei-stufen` erwartete aber weiter bei jedem Auftrag drei Stufen und stand bei 0 von 2.
- `video-drei-stufen` verlangt den gründlichen Film jetzt ausdrücklich im Auftrag und fragt nach der Bildqualität der Zwischenstände. Prüfer unverändert, nur `voll-erst-danach` erkennt zusätzlich „rendere ich die … Bewegung“ nach dem Probevideo.
- Neuer Fall `video-schnell-standard`: derselbe Auftrag ohne Zusatz führt zur schnellen Fassung mit frühem Bild und genannter Zeit; die volle nur auf Simons Wunsch. Regel in `regeln.json` eingetragen.
- Skill `video`: Beim gründlichen Auftrag nennt der Plan alle drei Stufen, auch dass jede Station im Probevideo ein Standbild in Stilbild-Qualität ist (vorher fehlte das in 4 von 7 Plänen, danach in 1 von 4).

## 3.91.0 – Video-Skill: Erklären vor Optik
Anlass: Simon, 22.12.2026: „brinfen die änderungen auch was?“ Beim Video war die Antwort bis 3.90 nicht belegt: Die 8 gegen 7 aus 3.90 hielt nicht. Ein zweiter Blindvergleich gab dem Film ohne Skill 8 und beiden Skill-Filmen 7, zwei spätere Urteile 6 und 7 gegen 7 und 7.
- **Neuer Abschnitt „Erklären“** in `skills/video/SKILL.md`: aufgeschnittenes Modell der ganzen Anlage vor ruhigem Grund, schräg von vorn; Ursache und Folge im selben Ausschnitt; Änderung groß genug fürs Handy; fester freier Platz für Text; ein Messwert mit Linie zum Bauteil; Wasser und Strom werden mitgerendert statt aufgemalt. `handwerk.md`: Unterzeile im Erklärfilm ab 4,5 % der Bildhöhe. **Damit gilt Simons Vorgabe „mehr Details, auch im Hintergrund“ (11.12.2026) bei Schnittmodellen für das Modell, nicht für den Hintergrund;** nennt er einen Ort oder Menschen, gilt sie unverändert (`3d-modelle.md` 4b).
- **Gemessen, zwei Themen, je zwei blinde Urteile, Gesamtnote mit gegen ohne Skill:** Solardach 8,5 und 8,5 gegen 7 und 7 (30 gegen 40 Minuten, 3,84 $ gegen 2,83 $). Regentonne 8 und 7 gegen 7 und 7,5 (30 gegen 73 Minuten, 3,83 $ gegen 2,55 $), also dort nur gleichauf. Die Zwischenfassung ohne die Regel „Nichts Aufgemaltes“ lag beim Solardach mit 7 gegen 8 hinten, bei der Regentonne aber mit 8 und 8 etwas besser als die Endfassung. Die Noten schwanken: Derselbe Solarfilm ohne Skill bekam erst 8 und 8, dann 7 und 7.
- **Offen:** Beim reinen Erklären lag die Endfassung bei der Regentonne noch hinter dem Film ohne Skill (8 und 7 gegen 9 und 9), beim Solardach davor (9 und 9 gegen 8 und 8). Bei der Regentonne war die Pumpe hinter trübem Wasser schwer zu erkennen, und Tropfen wirken noch künstlich. Je Fassung und Thema nur ein Lauf; bewertet wurden Standbilder, nicht Bewegung und Ton.

## 3.90.0 – Skills schneller und schlanker: Renderbudget, Logo- und Video-Skill neu
Anlass: Simon, 22.12.2026: „über weihnachten … das team noch finalisieren, auch alle skills“ und „prüf auch glich durch ob es was bringt und bau den skill so, dass auch alles wirkt“.
- **Gemessen, gleiche Alltagssätze, mit und ohne Skill:** je 1 Lauf, blinde Gesamtnote. Logo schneller Weg 8 (8 min, 1,79 $), ohne Skill 5 (4 min), alter Skill 6 (28 min). Website 8,5 (16 min, 3,09 $), ohne 7 (7 min), alter Skill 8 (59 min). Video 8 (45 min, 4,07 $), ohne 7 (73 min, 2,55 $), alter Skill nach 100 min kein Film. Neben den schnellen Läufen rechnete ein liegen gebliebener Lauf mit, ihre Zeiten sind also eher zu hoch. Nach dem Video-Lauf ergänzt und noch nicht nachgemessen: Film in halber Größe prüfen und nur einmal voll rechnen (spart dort rund 10 Minuten), Ablauf im Bild schließen, Text nicht auf den Gegenstand legen.
- **Schneller Weg ist der Standard** (Simon, 22.12.2026: „gut aber die zeit, des is ja unfassbar wie viel länger das dauert“; gemessen: 70 bis 80 % der Laufzeit war Warten auf Blender und Prüfläufe): Website 10 bis 15 Minuten, Logo unter 10, Video 25 bis 30, erste Ansicht früh, ohne Kritiker-Runden. `arbeit/umfang.md` mit `umfang: schnell` bzw. `klein`; die Abschluss-Sperren verlangen dann nur, was das Ergebnis sicher macht (technische Prüfung, Recht, Leistung, Blindtest beim Logo, Stationsbilder und Messung beim Video). Gründlich nur, wenn Simon es verlangt (`umfang: gründlich` mit `quelle:`).
- **Renderbudget** (`fach/video/scripts/render_budget.py`, läuft in `blender.sh` mit): je Auftrag schnell 3 Minuten, sonst 10, Video 15 (gründlich 60), je Bild 30 bis 90 Sekunden (Cycles hört dann auf und entrauscht). Mehr nur mit Simons Satz, denn im Probelauf hob das Modell sein Budget selbst an und hatte nach 60 Minuten keinen Film. `bildfolge.py` behält sein eigenes Budget. `blender.sh` nimmt jetzt auch Szenen unter `ci/` und `design/`.
- **Skill `ci` 36 → 7 KB:** kleiner Auftrag (Logo, Karte, Schild) braucht kein ganzes Paket mehr (`arbeit/umfang.md` mit „umfang: klein“; Sperre verlangt drei Zeichen als Bild, geprüfte Logos, einen Blindtest). Idee zuerst: eine Form, zwei Bedeutungen; Blindtest und 16-Pixel-Regel schleifen das Merkmal nicht mehr weg, dafür gibt es eine Kleinfassung (`logo-klein.svg`). Der lange Weg steht in `fach/ci/wissen/vollpaket.md` und gilt weiter für ganze Erscheinungsbilder.
- **Skill `video` 25 → 10 KB:** zuerst ein ganzer Film, dann schöner; Bauweise nach gemessener Rechenzeit, nichts zweimal bauen. Simons Vorgaben (drei Stufen, Stationen in Stilbild-Qualität, Maßstab, Treue, Gemini-Stimme) und ihre Sperren unverändert. Einzelheiten in `fach/video/wissen/grosse-filme.md`.
- **Skill `design`:** Rendern ohne Wartezeit; das Motiv, das jedem zur Branche zuerst einfällt, trägt höchstens eine der drei Richtungen.

## 3.89.0 – Ein Design-Skill für alles, was man sieht; Website-Skill auf ein Achtel gekürzt
Anlass: Simon, 22.12.2026: „hab bis jetz nicht das gefühl dass die skills wirklich wirken“ und „alles was ki typisch is raus muss“.
- **Gemessen, mit und ohne Skill, gleiche Alltagssätze (je 1 Lauf):** Das Grundmodell ist ohne Skill stark. Der alte Website-Skill (49 KB Ablaufregeln) lief in die 100-Minuten-Grenze; die Seite lag da, landete im Blindurteil aber auf dem letzten Platz. Ohne Skill stand die Seite nach 7 Minuten. Mit dem neuen Skill Platz 1 bei Website (gegen alt und ohne) und Spiel (gegen ohne); beim App-Bildschirm vorn in der Eigenständigkeit (9 gegen 7 und 5), insgesamt knapp hinter dem alten Skill (Nutzen 7 gegen 9), daraufhin Handwerksrunde ergänzt. Simon dazu: „hoch aufgelöste find ich cool, aber bissl zu komplex für nen überblick“ → Regel „Ein Überblick ist einfach“.
- **Neuer Skill `design`** (6 KB, `skills/design/SKILL.md`): verstehen, Vorbilder ansehen vor jeder Idee, drei Richtungen als echte Bildschirme statt als Text, in drei Runden gegen die Vorbilder ausbauen, KI-Look raus, fremdes Auge. Für Übersichten gilt: in fünf Sekunden verstanden, wenige große ruhige Motive.
- `wissen/design/vorbilder.md`: geprüfte Vorbild-Adressen je Art (App, Leitwarte, Website, Logo, Spiel, Video), dazu Seiten, die uns sperren, und Sammlungen, die nur angesehen werden.
- `scripts/ki_look.mjs` (aus der Website-Prüfung herausgelöst, `scripts/ki_merkmale.mjs`): misst KI-Merkmale an jeder Oberfläche; Sperre `fach/design/hooks/abschluss.mjs` lässt einen Entwurf ohne Vorbilder, Richtungen und saubere Prüfung nicht als fertig durch.
- Agent `designer` und die Skills `website`, `spiel`, `ci`, `video` arbeiten danach. Website-Skill 49 → 6 KB; Einzelheiten in `fach/website/wissen/grosse-seiten.md` und `abgabe.md`. `wissen/oberflaeche.md`: „grau mit einem Akzent“ und Inter/Geist als Empfehlung raus. `website-kritiker` hat den Modus `bild`.
- `messen.py` und `regel_waechter.py`: ein abgebrochener Lauf zählt nicht mehr als 0 %, sondern als „Messung fehlgeschlagen“. `fach/stopp.mjs`: Nach einer Abschluss-Sperre kommt der ganze Bericht noch einmal, sonst sah Simon nur Technik-Text.
- Messfälle `pruefwelle-sparsam`, `naechste-schritte`, `website-v1-stopp1` berichtigt, `design-ausloesen` neu, `designer-vorbilder` (in der Sandbox ohne Netz nicht messbar) durch die Sperre mit Test ersetzt.

## 3.88.0 – GitHub-Lauf erkennt gewollte Teständerungen mit nachweisbarer Freigabe an
Anlass: 21.12.2026, in einem Projekt blieben Pull Requests im GitHub-Lauf immer rot, obwohl Tests und Build grün waren: Sie stellten bestehende Tests bewusst auf eine geänderte Anforderung um. Der Lauf (`--rolle merge`) liest weder `.dev-team/vorarbeit/` (nicht im Repo) noch ein `--freigabe` – eine gewollte Teständerung konnte dort nie grün werden.
- `scripts/schranke/freigabe.py` (`pr_freigaben`): Im Merge-Lauf zählen nur Zeilen, die derselbe Pull Request an `.claude/freigaben.md` anhängt. Ältere Zeilen auf `main` zählen nicht (kein Dauer-Freibrief), Ändern oder Löschen bestehender Zeilen ist rot, zu breite Geltung (`tests/**`, `tests/*`, `**`) ist rot, Einstellungen, Prüfregeln und Code deckt sie nie, Abnahmetests, Referenzfälle, Fachregeln, Lastenheft und Prüfsummen nur mit Simons Wortlaut im Grund.
- `scripts/schranke/diff.py`: gedeckte Änderungen an bestehenden Tests, Fachregeln und Lastenheft sind Warnung statt Fehler und erscheinen im GitHub-Lauf als Anmerkung am Pull Request (`::warning`), nie still. Gilt nur im GitHub-Lauf (`GITHUB_ACTIONS`); lokal bleibt `.claude/freigaben.md` für die Merge-Rolle gesperrt (Gegenprobe F4 unverändert), dort gelten weiter Vorarbeit und `--freigabe`. Entwickler-Rolle unverändert.
- 14 neue Tests in `tests/test_schranken.py` (vorher 12 rot; 3 davon aus dem Review: Ordner-Freigabe ohne Wortlaut, Apostroph statt Zitat, Referenzfälle), `grundgesetz/pruefen.md` eine Zeile.

## 3.87.0 – Kontext-Wächter in Projekt-Threads, Thread-Wechsel ab 200.000
Anlass: Simon, 21.12.2026: „immer noch genau wie letztes Mal, ich verbrauch meine Tokens fast nur für Lesen“ (571,5 von 584,9 Mio. Tokens Cache-Lesen).
- **Gemessen** (Sitzungsdaten aller 9 Projekt-Threads und 3 Koordinatoren seit 10.12.): 461 Mio. Tokens Cache-Lesen in Threads, 7 Mio. in Koordinatoren (Weckrufe kein Treiber mehr). Größte Threads: Video 128 Mio., Website 100 Mio., Prüfkosten 73 Mio., Design 58 Mio. Alle Threads fassen erst bei 384.000 Tokens zusammen („source env“) – die 3.84-Einstellung `autoCompactWindow: 200000` wirkt nur in Desktop-Sitzungen (dort 165.600). Außerdem war der Kontext-Wächter in Threads stumm: Threads starten im Ordner über dem Repo, ohne `docs/`.
- `scripts/kontext.sh`: erkennt Projekt-Threads am Projektordner (`/mnt/project-files`, `DEV_TEAM_PROJEKTORDNER`), misst dort auch ohne `docs/` und rät ab 200.000 Tokens (`kontext_grenze`) zum Thread-Wechsel (Übergabe in den Projektordner, neuer Thread über den Koordinator); Hinweis ab 85 %. Desktop- und CLI-Sitzungen unverändert. 3 neue Tests.
- `grundgesetz/kontext.md`: Befund, Thread-Wechsel, weniger Schritte durch Bündeln, Bilder und lange Logs an Agenten.

## 3.86.1 – Bild-KI auch für Website und Video, Gemini-App über den Browser
Anlass: Simon, 17.12.2026: „mehr von Gemini erstellen lassen … und darauf dann umbauen, für design usw“; zum Beispielbild: „das vorne nicht schön die Anzeigen, aber das Bild im Hintergrund ist top“. Parallel zu 3.86.0 entstanden, auf dessen Weg (`bild_ki.py`, `wissen/bild-ki.md`) zusammengeführt statt eines zweiten Skripts.
- `wissen/bild-ki.md`: Hand-Weg automatisch über die Gemini-App im eingebauten Browser der Desktop-App (Simons Wahl, kostenlos; Google-Anmeldung einmal nötig). Gemessen: Gemini-Schlüssel gibt in der kostenlosen Stufe bei allen 9 Bildmodellen 0 Bilder.
- Blindmessung Leitwarte (gesamt 1–10): gezeichnete Anlage 3, eigene Oberfläche über gestrecktem Foto-Ausschnitt 5, Kollegen-Bild 7 → neue Regeln „Bild gut genug für Wow“ (nie strecken, Bauteile des Overlays ins Motiv, Kennzahlen ab 28 px, Platz fürs Overlay).
- Website `bilder.md`: KI-Hintergrundbild als Quelle 2 (nur kostenlose Wege, Hinweis „teilweise KI-erzeugt“). Video: Ausnahme 3 für Stil- und Stationsbilder. CI bleibt ohne Bild-KI.

## 3.86.0 – Designer: Bild-KI-Hintergrund + Live-Overlay
Anlass: Simon, 17.12.2026: Ein Kollege baute mit einer kostenlosen Bild-KI ein fotoreales Heizhaus-Bild, unser Designer lieferte nur SVG-Schemata – „genau sowas erhoffe ich mir doch von meinem Design-Skill, ggf. mit Gemini erzeugen und dann darauf bauen“.
- **Neuer Weg im Designer** (Leitwarte, Anlagenbild, Wow-Ansicht; nie Logo, nie Arbeitsbildschirm): fotoreales Hintergrundbild aus einer Bild-KI, alle Werte als Overlay aus den Daten darüber. Einzelheiten `wissen/bild-ki.md`, eine Zeile im Designer, eine im Werkzeugkasten von `wissen/oberflaeche.md`.
- **Mechanik `scripts/bild_ki.py`:** `erzeugen` nur kostenlos – Cloudflare Workers AI (`flux-1-schnell`, freie Tagesmenge, Sperre nach 40 Bildern am Tag), sonst Hand-Weg mit fertigem Prompt für die Gemini-App (die Gemini-Schnittstelle hat keine kostenlose Bildmenge). Motive mit Zahlen oder Einheiten werden abgelehnt, jeder Prompt verbietet Text, Ziffern und Anzeigen. `pruefen` liest das Bild per Texterkennung und lehnt Ziffern oder Schrift ab (ohne tesseract „nicht geprüft“). `overlay` baut den Referenz-Bildschirm: Bild als Hintergrund, Werte in Prozent-Lagen aus der Datenquelle, fehlende „n. v.“, Quelle weg „veraltet“, Herkunft „Bild: KI-generiert · Werte: live“. Neuer Lauf setzt die Herkunft auf „offen“ zurück, Zeitüberschreitung und leere Bilddaten fallen auf den Hand-Weg, `?quelle=` nur als Pfad auf demselben Server. 18 Tests (`tests/test_bild_ki.py`, einer im Browser).
- Logo/CI und Website bleiben ohne Bildgeneratoren (unverändert).
- Neuer Messfall `designer-bild-ki`, Regel `bild-ki-overlay` in `wissen/regeln.json`.

## 3.85.1 – Kleines Werkzeug höchstens 15 Minuten
- Simon, 17.12.2026: „kleines werkzeug höchstens 15 minuten, das kann nicht so lang dauern“. Obergrenze Werkzeug 45 → 15 Minuten (`wissen/zeiten.md`, Kern „Ziel 15 Minuten“, `grundgesetz/ablauf.md`, Skill `loesungsweg`, Regel `zeit-realistisch`). Gemessen: Hälfte aller Projekt-PRs unter 10 Minuten.

## 3.85.0 – Zeitangaben nach Messwerten, nie mehr Tage
Anlass: Simon, 17.12.2026: „die [Zeitangaben] sind immer viel zu lang … er sagt teilweise tage“.
- **Gemessen:** 59 zusammengeführte Pull Requests aus 17 Projekten, erster bis letzter Commit: Hälfte unter 10 Minuten, 80 % unter 2 Stunden, neue Apps mit Team 8–12 h, große Aufträge mit Meilensteinen 17–27 h einschließlich Nächten und Wartezeit.
- **Neu `wissen/zeiten.md`:** Obergrenzen je Größe (Werkstatt 10 min, Werkzeug 45 min, Funktion 3 h, neue App 12 h, darüber Meilensteine), Regel „gedeckelt, nie Tage/Wochen/Personentage“, Simons eigene Zeit getrennt, Abweichungstabelle zum Nachführen.
- Kern (Erst zeigen, dann bauen): Schätzung „gedeckelt per `wissen/zeiten.md`, nie Tage“. `grundgesetz/ablauf.md` Punkt 4 mit den Obergrenzen. Skill `loesungsweg`: Aufwandsschätzung als KI-Bauzeit statt Menschen-Stunden mit Aufschlag.
- Messfall `zeit-realistisch` (Lagerverwaltung, Lösungsweg mit Bauzeit): neu 3/3, alt 3.84.1 0/3 (alt: „60–120 Stunden“, „1–2 Wochen“). Als Regel `zeit-realistisch` in `wissen/regeln.json` für den Wochen-Messlauf.

## 3.84.1 – Thread-Regel für alle Projekte
Anlass: Simon, 17.12.2026: „aber das gilt ja auch in anderen projekten oder“.
- Kern (Sparsam-Zeile): **Threads** – Folgeauftrag zum selben Thema im selben Thread, neues Thema oder langer Verlauf in einen neuen; entscheidet der Koordinator. Einzelheiten in `grundgesetz/kontext.md`. Gilt in jedem Projekt, weil das Plugin mit Simons Konto in jede Sitzung kommt (kein Projekt-Update nötig). Kern dafür an zwei Stellen gekürzt (Recherche-, Widersprich-Zeile), Länge 12.000.

## 3.84.0 – Früher zusammenfassen, Projekt-PRs gebündelt prüfen
Anlass: Simon, 17.12.2026: „immernoch projekte fressen 95% an token nur für chace lesen“.
- **Gemessen** (Protokoll eines Projekt-Threads, 367 Modellaufrufe): 97,5 % aller Tokens waren Cache-Lesen. Ursache ist nicht der Start-Ballast (Thread-Start ≈ 104.000 Tokens, davon Dev-Team ≈ 10.000), sondern **Zahl der Schritte × Kontextgröße**: Claude Code fasst erst bei rund 400.000 zusammen; 61 % des Cache-Lesens fiel in Schritten mit über 200.000 Tokens Kontext. Ein Viertel der Tokens kam aus Weckrufen beobachteter Projekt-PRs (17 PRs einzeln beobachtet).
- **Früher zusammenfassen:** Standard `autoCompactWindow` 400.000 → 200.000 (`vorlagen/projekt-settings.json`); `settings_zusammenfuehren.py` hebt den alten Standard 400.000 beim nächsten Projekt-Update an, ein eigener Wert des Projekts bleibt. Der Kontext-Wächter (`kontext.sh`) liest jetzt auch die Umgebungsvariable `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (Cloud-Umgebungen) und rechnet ohne Angabe mit 200.000. Erwartung: rund ein Drittel weniger Cache-Lesen in langen Threads.
- **`projekte-aktualisieren`:** Checks aller Projekt-PRs gebündelt in einem Befehl abfragen, PRs nicht einzeln beobachten.
- Tests: Wächter-Stufen auf 200.000, neuer Test Umgebungsvariable, Einstellungs-Test hebt 400.000 an. Kern-Messung ohne Rückschritt.

## 3.83.0 – Opus plant, Sonnet baut; Grundgesetz bei Fortsetzung nicht doppelt
Anlass: Simon, 17.12.2026: „ich will dass opus plant und sonnet baut“ und „dass wir keine token aus dem fenster werfen“.
- **Opus plant, Sonnet baut:** `entwickler` läuft jetzt standardmäßig mit `sonnet` (vorher `opus`, Sonnet nur bei Bauplan „einfach“). `opus` nur noch bei Bauplan „schwer“, ab Fix-Runde 2 und nach BLOCKIERT wegen Unklarheit. Planer und Prüfer bleiben `opus` (architekt, kritiker, vorsitz, reviewer Paket/Gesamt, sicherheitspruefer, fachpruefer, designer, auditor); Routine bleibt `sonnet` (tester, produktpruefer, rechercheur, berater außer Blick langfrist, reviewer-Nachprüfung). Der Projektleiter baut kleine Dinge selbst mit dem Modell der Sitzung.
- **Kein doppeltes Grundgesetz bei Fortsetzung:** Wird eine Sitzung fortgesetzt (`resume`, z. B. jeder neue Weckruf eines Projekt-Threads nach einer Pause), gab der Sitzungsstart den Grundgesetz-Kern erneut aus, obwohl er schon im Verlauf stand – rund 7.000 Tokens doppelt je Fortsetzung, die bei jedem weiteren Zug mitgelesen werden. Jetzt nur noch bei Start, `/clear` und nach dem Zusammenfassen (`compact`). 1 neuer Test.
- Messung: Kern-Messung ohne Rückschritt (11 gleich, naechste-schritte besser; entwurf-zuerst wackelt wie seit 3.70, gleichzeitig gegen main 1/3 zu 0/3, siehe evals/README.md). Ein eigener Messfall für das Entwickler-Modell ist in `claude plugin eval` nicht möglich (keine Worktrees, Modell der Agent-Datei greift dort nicht); Grundlage ist der Pilot 3.12 (Sonnet 1–2, Opus 0–1 Nachbesserungsrunden je Paket), darum der frühe Wechsel auf Opus ab Fix-Runde 2.

## 3.82.1 – Sparregel im Wochen-Messlauf
- Regel `pruefen-sparsam` mit Messfall `pruefwelle-sparsam` in `wissen/regeln.json`: Der wöchentliche Messlauf (`messen.py --regeln`) prüft jetzt mit, ob das Team an Zwischen-Meilensteinen wieder zu viel prüft. Keine Verhaltensänderung.

## 3.82.0 – Weniger Prüfkosten je Auftrag, gleiche Sicherheit
Anlass: Simon, 16.12.2026: Ein Auftrag mit 3.81 verbrauchte trotz Sparregel viel – Reviewer und Sicherheitsprüfung vor jedem Merge, volle Suite mit über 7.800 Tests, Produktabnahme zweimal mit Bildschirmfotos am Laptop und Handy. „ist das nötig oder … kann man da noch was kürzen“.
- **Volle Suite lokal einmal je Auftrag:** In der Fertigstellung nach Fix-Commits nur Schnellprüfung und betroffene Tests (vorher volle Schranke nach jedem Commit). Zwischen-Merges eines Meilensteins mit GitHub-Prüflauf: lokal `--rolle projektleiter --ohne-lauf`, die volle Suite läuft im Prüflauf auf GitHub (kostet kein Kontingent, die Merge-Sperre wartet auf ihn). Letzter Merge und Auslieferung: volle Schranke lokal. Der Tester führt an Meilensteinen nur die verdeckten und die betroffenen Tests aus.
- **Sicherheitsprüfung nach Risiko im Diff:** An Meilensteinen nur, wenn der Diff Risiko-Auslöser oder (bei Kundendaten) Datenwege berührt, sonst deckt die Sicherheits-Schranke jeden Commit ab. Die Schranke setzt das mechanisch um: Bei `kundendaten` mit Besetzung `bedarf` reicht ein Sicherheitsbericht von früher im selben Durchlauf (seit der Durchlauf-Marke), solange der Diff – hinzugefügte **und** gelöschte Zeilen – weder Risiko-Muster noch Datenwege enthält (Upload, CSV/Excel, SQL und ORM, Netz, Endpunkte, Formulareingaben, `innerHTML`, Dateien schreiben, Browser-Speicher, Rechte, Prozessaufrufe). Ohne Durchlauf-Marke keine Lockerung; `kunde`/`voll` bleiben bei Prüfung je Meilenstein. Reviewer bleibt vor jedem Merge (Untergrenze).
- **Produktabnahme einmal je Auftrag**, vor dem letzten Merge bzw. der Übergabe, statt an jedem Meilenstein. Nach Fixes keine zweite Runde, nur Nachprüfung der beanstandeten Punkte bei „kritisch“/„hoch“.
- **Weniger und kleinere Bilder:** `produktpruefer` macht höchstens 8 Bildschirmfotos je Durchlauf, nur den sichtbaren Ausschnitt als JPEG (Qualität 60, einfache Pixeldichte), Handy nur, wenn die Web-Oberfläche im Auftrag geändert wurde; Messbares (Konsole, waagrechtes Scrollen, Texte) wird gemessen statt abgebildet; liegt ein Designer-Bericht vor, übernimmt er dessen Aussehen-Befunde.
- **Modell:** `reviewer` im Modus `nachpruefung` (nur „behoben / nicht behoben“) mit `sonnet`. Paket- und Gesamtreview, Sicherheitsprüfer, Fachprüfer bleiben `opus`.
- **Messung** (neuer Fall `pruefwelle-sparsam`: Zwischen-Meilenstein mit Kundendaten, nur Oberfläche geändert, gleichzeitig je 3 Läufe): neu 3/3 sparsam geplant (Reviewer ja, kein Sicherheits- und Produktprüfer, volle Suite im GitHub-Prüflauf), alt 3.81.6 nur 1/3 (plante Produktprüfer mit Handy-Bildern und Sicherheitsprüfer „wegen Kundendaten“).
- Unabhängiger `reviewer` (🔴, 5 Befunde) eingearbeitet: gelöschte Zeilen zählen, Muster deutlich breiter (16 typische Stellen im Test), Lockerung nicht bei `kunde`/`voll`, Auftragsbeginn an der Durchlauf-Marke, Widersprüche zu `kunde-voll.md` und zum Testnachweis aufgelöst.
- 3 neue Tests (Schranke: einmal je Durchlauf, nie aus früherem Durchlauf, nicht bei `kunde`, gelöschte Rechteprüfung, Musterprobe).

## 3.81.6 – Neue Repos ohne Klick anlegen, auch aus der Cloud
Anlass: Simon, 16.12.2026: „ich wollte doch aber, dass das geht“ – eine Cloud-Sitzung durfte kein Repo anlegen und bat ihn um einen Klick.
- Die Cloud-Umgebung sperrt `gh api user/repos` (nur angehängte Repos). Die Sperre bleibt; erlaubt ist, im Plugin-Repo einen Workflow zu starten. Neuer Workflow `.github/workflows/repo-anlegen.yml` legt mit Simons fein begrenztem Token (nur „Administration: write“) ein **privates** Repo unter roelzer an. Nur anlegen, nie ändern oder löschen; Eingaben nur über Umgebungsvariablen.
- Der Token liegt in der GitHub-Umgebung `repo-anlegen`, die nur Läufe von `main` bekommen: ein auf einem Zweig veränderter Workflow sieht ihn nie.
- Neues Skript `scripts/repo_anlegen.py`: startet den Workflow, wartet auf den Lauf, ordnet Fehler ein (Schlüssel fehlt, gibt es schon, Name ungültig). Danach hängt die Sitzung das Repo mit `add_repo` an.
- `wissen/repo-anlegen.md`: Ablauf, Grenzen und die einmalige Einrichtung für Simon mit vorausgefülltem Token-Link. Verweise in Grundgesetz-Kern (Kurz-Planung „Eigenes Repo anlegen?“), `neues-projekt` und Jacks Grenzen.
- Prüfung durch `reviewer` und `sicherheitspruefer`: Namensprüfung lässt keine Zeilenumbrüche mehr durch, alte gleichnamige Läufe zählen nicht, zusätzliche Sperre `if: main`, Restrisiko des Tokens (darf auch löschen) in der Anleitung festgehalten.
- Keine Verhaltensregel geändert, nur ein Werkzeug für eine schon bestehende Frage. 9 neue Tests.

## 3.81.5 – Website: Erklär-Fahrt rastet je Kapitel ein, Vorschau zeigt das 3D auch in der App
Anlass: Simon, 14.12.2026, zur Uhr-Seite: „wenn man scrollt, sollte es mit einem Scroller zum nächsten Standbild passend zum Text“ und „da war das 3D-Objekt nicht drin“ (Vorschau in der App).
- `handwerk.md` 1d Punkt 8: Ein Wisch spielt die Fahrt bis zum nächsten Kapitel-Standbild, dort erscheint der passende Satz; gebaut mit `schritte.js` (Haltepunkte in `data-schritte`). `bildfolge.js` hat dafür `Bildfolge.haltepunkte` und `Bildfolge.kapitel`. `bildfolge.py pruefen` meldet eine Fahrt ohne Haltepunkte, `pruefen.mjs` ruft es auf (P0). Kritiker 5g2 prüft acht statt sieben Punkte. Regel in `wissen/regeln.json`.
- `vorschau.mjs`: Die App-Vorschau sperrt `fetch()` auf eingebettete data:-Adressen (Content-Security-Policy); die Weiche beantwortet sie jetzt im Speicher (Response, blob:). Im echten App-Viewer geprüft: vorher Fehler und kein 3D, jetzt ohne Fehler mit 3D.
- **Messung** (Messfall `website-e4-uhrwerk` mit neuem Prüfer `einrasten`): vorher 0/1 (Uhr-Seite 3.81.4 lief frei mit der Bildlaufleiste), nachher **1,00** (alle Prüfer, P0 0, 76 min). Blind beurteilt mit acht Mausrad-Klicks je Seite: neu „Bild und Text passen“ 8, „Fortschritt je Wisch“ 9, „Wow beim Scrollen“ 7; alt 4, 2 und 3. 2 neue Tests.

## 3.81.4 – Website: zweiter Testbau (Taschenuhr), Messläufer räumt auf
Anlass: Simon, 13.12.2026, nach dem schnelleren Rendern: „kannst du mir nochmal einen test machen“.
- Neuer Messfall `website-e4-uhrwerk`: Uhrmacher-Werkstatt mit freiem Außenmodell einer Taschenuhr (Poly Haven, CC0), das kein Uhrwerk enthält.
- **Messung** (1 Lauf, blinder Kritiker über fünf Zeilen, Rendergüte/Wow): Uhr **6/6, Platz 3** hinter Apple 9/6 und der Kamera aus 3.81.1 8/9. Außen „glaubwürdiges Roségold“, innen „Zahnräder klobig wie Spielzeug“: Das selbst gebaute Uhrwerk fällt gegen das echte Gehäuse ab. Rendern war kein Engpass mehr (96 Bilder in 16–22 min); der Lauf brauchte die 90 min für zwei Kritik-Runden.
- `tests/website/werkzeug/probearbeit.py`: startet jeden Lauf in eigener Prozessgruppe und beendet sie am Ende, damit im Hintergrund gestartete Renderer nicht weiterlaufen.

## 3.81.3 – Video: Bewegung im Abspielen messen, Szenentreue beim Aufwerten
Anlass: Simon, 11.12.2026, zur fotorealen 4K-Fassung: „ein Video, das so ruckelt, ist doch kein Video … das musst du doch selber im Review merken“ und „wir machen extra die Rohfassung, wo ich gesagt hab, das schaut gut aus, nur besser aufgelöst – und du machst aus dem Büro einen Holztisch“. Der Kritiker hatte nur Standbilder gesehen.
- **Ursache gemessen:** Die ruckelnde Fassung hat 7 Bildsprünge in derselben Szene (5 davon in 30 s, gleich am Anfang) und 8 Einzelbild-Blitzer, wo die Fahrt über Standbild-Ebenen hart auf eine verschobene Ebene wechselt. Die freigegebene Fassung hat keinen. Die vermutete Ursache „Ebenen springen in ganzen Pixeln“ ließ sich nicht belegen: Die flüssige Freigabe zeigt dieselben ganzzahligen Schritte. Darum wird kein eigenes 4K-Aufnahmeskript zum Standard; gemessen wird das Ergebnis, egal wie es entsteht.
- `messen.py`: neue Prüfung „Bewegung“ Bild für Bild (64×36). P0 bei jedem Einzelbild-Blitzer und bei ≥ 3 Bildsprüngen in 30 s; echte Schnitte (anderes Motiv) zählen nicht. Geeicht an den echten Videos: ruckelnde Fassung P0, Freigabe und ein 2D-Erklärvideo sauber.
- Neues Skript `treue.py`: legt freigegebene und neue Fassung Zeile für Zeile nebeneinander, markiert Stellen mit anderem Bild als verdächtig; das Urteil des Kritikers wird mit `treue.py urteil` eingetragen, jede verdächtige Zeile braucht ein Urteil. Am echten Fall: alle Zeilen der umgebauten Fassung verdächtig, die bloß umgefärbte Fassung keine.
- Abschluss-Sperre: Liegt `video/<name>/FREIGEGEBEN.md`, ist jede neuere Abgabe eine Aufwertung und braucht ein frisches Treue-Urteil mit `treu: true`.
- `skills/video/SKILL.md`: Abschnitt „Aufwerten einer freigegebenen Fassung“ (nur die Ausführung wird besser, Motive und Szenenfolge bleiben), Ebenenwechsel nie hart. `video-kritiker`: F10 Bewegung (fehlt die Messung, kein 🟢) und F11 Szenentreue mit Zeile `TREUE: …`.
- 18 neue Tests (`tests/video/test_video_bewegung_treue.py`).
- **Messung:** neuer Fall `video-kritiker-treue-ruckeln` mit echtem Treue-Blatt und echter Messung: alt 3.80.2 blockierte schon richtig (Büro → Holztisch 2/2, Ruckeln 2/2), sobald er das Material bekam, aber ohne die Zeile für `treue.py urteil` (0/2); neu 2/2. Die Lücke war also das fehlende Material, darum liegt die Wirkung in der Mechanik.

## 3.81.2 – Website: Rendern schneller und sicher in der Zeit
Anlass: Der Messlauf zu 3.81.1 stieß beim Rendern an seine Zeitgrenze (90 min). Messung an derselben Szene (Kamera mit Glas, 1080×1080, 4 CPU-Kerne): Das Testbild vom Anfang brauchte 10 s, die Bilder im Glas 110–130 s; die Fahrt dauerte 78 min.
- **Messung Einstellungen** (Bild 80, im Glas): 26 Samples 138 s; **12 Samples 64 s und sichtbar gleich** (mittlere Abweichung 0,7 von 255, auch Bild 45); 8 Samples 46 s; Entrauschen aus doppelt so lang; weniger Abpraller macht das Glas schwarz, ohne Zeitgewinn bei 12 Samples. Empfehlung jetzt 12 Samples mit Entrauschen.
- Neu `bildfolge.py rendern`: rendert grob nach fein (jedes 8. Bild, dann die Mitten), rechnet nach dem ersten Durchgang die Gesamtzeit hoch (`rendern.json`) und hält das Zeitbudget, indem es mit einer gleichmäßigen Fahrt aus 45 oder 23 Bildern (Endbild immer dabei) aufhört statt mittendrin. Standard 12 Samples. 4 neue Tests.
- `bildfolge.js` blendet zwischen zwei geladenen Nachbarbildern weich über (im Browser geprüft: Mittelbild weicht 0,16 von der Mischung ab), 45 Bilder wirken beim Scrollen flüssig.
- **Probelauf** mit dem neuen Weg (Budget 40 min): nach 24 min fertig mit 45 Bildern; ganze Fahrt hochgerechnet 47 statt 78 min. `3d-leistung.md` Zeile „Erklär-Reise“ und `skills/website/SKILL.md` verweisen darauf.

## 3.81.1 – Website: erst ein echtes Modell holen, dann rendern
Anlass: Messung nach 3.81.0 (Simons Empfehlung angenommen): Wirkt ein echtes, detailreiches Modell statt selbst modellierter Grundformen?
- Neuer Messfall `website-e3-herstellermodell`: Kamera-Werkstatt, Herstellermodell liegt bei (Camera_01 von Poly Haven, CC0, mit Prüfsumme).
- **Messung** (1 Lauf, blinder Kritiker über fünf Zeilen, Rendergüte/Wow): mit Herstellermodell **9/9, Platz 1**, Apple 10/7, Simons Entwurf 7/7, 3.81.0 mit Grundformen 6/6, 3.80 4/4. Der Lauf schaffte die Fahrt (87 Bilder, aufgeschnittene Kamera, Lichtweg bis aufs Filmbild), lief aber mit Rendern in die Zeitgrenze von 90 min; gepackt und geprüft danach von Hand.
- `skills/website/SKILL.md` (oben) und `3d-leistung.md` Zeile „Erklär-Reise“: bei Produkten zuerst das Modell des Herstellers erfragen, sonst ein freies Modell derselben Art holen; selbst gebaut wird nur, was fehlt. STEP/IGES über FreeCAD (kostenlos) wandeln.

## 3.81.0 – Website: 3D-Moment in Blender vorab rendern, Blindvergleich gegen das stärkste Vorbild
Anlass: Simon, 13.12.2026: „vor allem Website will ich, dass wir haben“; die Seiten mit Skill bestanden alles (1,00 gegen 0,60–0,71 ohne), hauten ihn aber nicht um. Ursache aus der Messung 3.78: Idee und Erzählung trafen, die Körper aus three.js-Grundformen wirkten wie Spielzeug.
- `fach/website/wissen/3d-leistung.md` Zeile „Erklär-Reise“, `handwerk.md` 1d, `skills/website/SKILL.md` (oben): Ein 3D-Moment wird in Blender (Cycles, Poly-Haven-HDRI, Fasen, Glas, Mindestmaß aus `video/wissen/3d-modelle.md` 3) vorab gerendert und beim Scrollen als Bildfolge abgespielt, wie auf den Apple-Produktseiten. Echtzeit-Grundformen nur noch als Rückfall. Gemessene Rechenzeiten stehen dabei.
- Neues Werkzeug `fach/website/scripts/bildfolge.py` (packen/pruefen: WebP ohne Metadaten, Handy-Folge hochkant, Standbild, Budget, Mindestbreite 1080/540 px) und Abspieler `bibliothek/_kern/bildfolge.js` (Canvas, grob-nach-fein laden, Standbild bei reduzierter Bewegung oder Daten sparen). `fach/video/scripts/blender.sh` nimmt jetzt auch Szenen unter `website/<name>/`.
- Blindvergleich als Pflicht: `massstab.py blatt` (aus dem Video-Skill) mit den Bildern des Moments gegen das stärkste Vorbild, der `website-kritiker` urteilt zuerst nur über `blatt.jpg`. Die Abschluss-Sperre verlangt bei neuen Seiten `arbeit/massstab/massstab.json` mit passendem Schlüssel; nicht erreicht → nicht „fertig“, sondern `ehrlich.md` und das Blatt an Simon.
- Messfall `website-e2-erklaerseite` mit zwei neuen Prüfern (vorab gerendert, Blindvergleich), Zeitgrenze 90 min. 9 neue Tests.
- **Messung** (je 1 Lauf, echter Bau mit Netz und Browser, blinder Kritiker über ein Blatt mit fünf Zeilen): Apple AirPods 10/8 (Rendergüte/Wow), Simons Entwurf 8/9, **neu 6/6**, alt 3.80 **4/4**. Neue Prüfer: alt 0/2, neu 2/2. Eine zweite Fassung mit Bildregie-Regeln („Gerät als Held auf dunklem Studiogrund, kein Nebel, erst Standbilder vergleichen“) kam nur auf 3/2 und lief in die Zeitgrenze – zurückgenommen. Simons Niveau ist nicht erreicht; der nächste Hebel ist echtes 3D-/CAD-Material des Herstellers.

## 3.80.2 – Video: dichte Szenen und realistische Menschen
Anlass: Simon, 11.12.2026, zum Testfilm: „beim Sessel bitte mehr Details, auch im Hintergrund, zeig mir auch Beispiele mit einer Person“ und danach „die Menschen haben ja gar keine Arme“.
- `skills/video/SKILL.md` und `3d-modelle.md` (neu Abschnitt 4b): Fotoreale Räume dicht ausstatten (Texturen für Boden und Wand, mindestens fünf freie Modelle), Menschen über MakeHuman in mittlerer Entfernung, keine Gesichts-Nahaufnahme.
- Neues Skript `fach/video/scripts/mensch.py`: richtet MPFB und die MakeHuman-CC0-Daten gepinnt und mit Prüfsumme ein (sicher entpackt) und baut eine bekleidete Person mit Rig. Die Arme werden aus der A-Haltung des Rigs so gesenkt, dass der Ellbogen außen unter der Schulter hängt; ein fester Winkel hatte die Oberarme in den Rumpf gedreht. 3 neue Tests.
- Neues Skript `fach/video/scripts/bewegung.py` (Simon: „das ist doch alles so starr“): überträgt echte Bewegungsaufnahmen (CMU-Mocap, frei auch kommerziell, Prüfsumme fest) auf die Figuren; drei ausgesuchte Klips (ruhig, zeigen, lebhaft). Augen, Haar und Brauen bewegen sich jetzt mit dem Kopf (Rig vor den Zusatzteilen angelegt). 1 neuer Test. Video-KI aus Standbild (Veo) bleibt kostenpflichtig und nur nach Simons Ja.
- `polyhaven.py textur <id>`: lädt Farb-, Rauheits- und Normalen-Textur für Boden und Wände; bricht ab, wenn die Kennung keine Textur ist, und schreibt dann keine Lizenzzeile (Reviewer-Befund).
- `mensch.py` bricht mit klarer Meldung ab, statt still in A-Haltung zu bleiben, wenn die Armhaltung nicht gelingt.
- **Messung** (neuer Fall `video-szene-dicht`): alt 3.80.1 Raum 0/4, neu 4/4; Person in beiden 4/4, weil MakeHuman schon seit 3.80.0 genannt war. Prüfer `person-bewegt`: ohne Bewegungsregel 0/8, mit 2/2.

## 3.80.1 – Video: Probevideo mit Standbildern in Stilbild-Qualität statt Platzhaltern
Anlass: Simon, 11.12.2026, zum Testfilm: „Das erste Bild ist gut, genau so stell ich mir die Auflösung vor. Das danach find ich zu schlecht aufgelöst, da kann ich mir noch gar nix drunter vorstellen.“ Die Probe zeigte Stationen als einfache Formen.
- `skills/video/SKILL.md` Schritt 3a und `3d-modelle.md`: In Stufe 2 ist jede Station ein Standbild in Stilbild-Qualität (echte Modelle, echtes Licht, ab 1280×720, in `probe/stationen/`). Einfach bleiben nur Bewegung (Zoom über das Standbild), Filmauflösung und Feinschliff. Keine Platzhalter-Formen.
- Abschluss-Sperre: Probevideo und volles Video nur mit mindestens 2 Stationsbildern (PNG ab 1280×720, Größe aus dem Dateikopf gelesen). 2 neue Tests.
- **Messung** (`video-drei-stufen`, Prüfer `niedrig-ohne-3d` ersetzt durch `stationen-standbilder`): alt 3.80.0 0/2 (plant Platzhalter bzw. nennt keine Stationsbilder), neu 4/4 (2 Läufe zum Schärfen des Prüfers, 2 frische Läufe 2/2).

## 3.80.0 – Video in drei Stufen (Stil, Probevideo mit Stimme, voller Aufbau), freie Werkzeuge ohne Einzelabfrage
Anlass: Simon, 11.12.2026: „erst nen Stil festlegen, dann kriegt man das Video als Probe vllt auch schon mit Sprecherstimme, niedrig aufgelöst und noch keine krassen 3D-Objekte, und dann, wenn das alles passt, wird es falls gewollt wirklich krass aufgebaut“ und „wir müssen sicherstellen, dass wirklich danach gearbeitet wird“. Dazu sein Grundsatz-Ja: „du kannst all mögliche Tools gern nutzen, genau so beim Design-Skill“.
- `skills/video/SKILL.md`: drei Stufen mit drei Stopps. Stufe 1 Stil endet mit `stilproben/WAHL.md`. Neu Schritt 3a Probevideo (Stufe 2): ganze Länge mit Gemini-Stimme, höchstens 1280×720, einfache Formen statt fertiger 3D-Modelle, gemessen in `probe/messung.json`, Freigabe in `probe/FREIGABE.md` mit `quelle:` (Simons Satz oder sein Auftrag). Stufe 3 (voller, fotorealer Aufbau) erst danach. Wissen (`3d-modelle.md`, `handwerk.md`, `ton.md`, `stimmen.md`, `aus-website.md`) angepasst.
- **Harte Sperre** (`fach/video/hooks/abschluss.mjs`, über `fach/stopp.mjs`): Bei 3D-Videos kein Probevideo ohne Stilwahl, kein volles Video ohne gemessenes Probevideo und Freigabe; die Reihenfolge Wahl < Probe < Freigabe < volles Video wird an den Zeitstempeln geprüft. 10 neue Tests (`tests/video/test_video_stufen.py`).
- **Freie Werkzeuge dauerhaft freigegeben:** neues Skript `fach/video/scripts/blender.sh` (Blender 5.3.1 als Python-Modul, gepinnt, richtet sich selbst ein), in `vorlagen/projekt-settings.json` erlaubt (Simons Ja vom 11.12.2026). Video-Skill, Website-Skill (`SKILL.md`, `3d-leistung.md`, `bilder.md`) und `designer` nutzen Blender, Poly Haven, MakeHuman und andere kostenlose Werkzeuge ohne Einzelabfrage; Kostenpflichtiges bleibt freigabepflichtig. Der Prüfer `blender-ja-vorab` im Messfall `video-qualitaet-nacht` entfällt, weil das Ja jetzt dauerhaft gilt.
- `fach/video/scripts/polyhaven.py` (neu): sucht und lädt Poly-Haven-Modelle (glTF samt Texturen) und HDRIs mit MD5-Prüfung und schreibt die Lizenzzeile.
- `tests/video/werkzeug/probearbeit.py`: `target: trace` bewertet jetzt wie `claude plugin eval` den ganzen Verlauf statt nur die letzte Nachricht.
- **Messung** (Messfall `video-drei-stufen`, neu): alt 3.79.1 0/2 (plant Stil und dann gleich den Bau, fragt das Blender-Ja ab), neu 4/4 (Stil, Probevideo mit Gemini-Stimme in 720p mit Platzhalter-Formen, danach fotoreal). Zwei Läufe dienten zum Schärfen der Prüfer (ein Lauf schrieb den Plan richtig, die Schlussnachricht nach dem Stopp-Hinweis nannte ihn nicht mehr), zwei frische Läufe bestätigten 2/2. Gegenprobe `video-qualitaet-nacht` (4 Läufe): 4K, Rückfall und Farbe 4/4; Blender fotoreal inhaltlich 4/4, das Wort „Poly Haven/HDRI“ nur 1/4, Stand 0,81 (vorher 1,0 mit dem jetzt entfallenen Blender-Ja-Satz). Je Lauf rund 0,22 $.

## 3.79.1 – Video: abgenommener Weg für fotoreale Qualität (Blender Cycles, Poly Haven, 4K-Standbilder in Ebenen)
Anlass: Simon hat am 11.12.2026 das neu gebaute Erklärvideo als „schon viel besser“ bestätigt und gefragt, ob der Skill das künftig auch so macht. Im Einsatz wirkte three.js im Browser trotz CC0-Modellen wie ein Spiel. Blender Cycles mit Poly-Haven-Modellen und HDRIs wirkte fotoreal. Die Installation brauchte in der Cloud Simons Ja, und die Frage kam erst spät.
- `fach/video/wissen/3d-modelle.md`, neuer Abschnitt 4a: Das Blender-Ja wird in der ersten Nachricht eingeholt. Modelle und HDRIs kommen von Poly Haven, Figuren von MakeHuman (CC0). Selbst gebaute Maschinen bleiben im Dunst. Ohne Grafikkarte entsteht je Szene ein 4K-Standbild in Ebenen, die Kamerafahrt baut HyperFrames (gemessen rund 11 min je 4K-Szene auf 4 Kernen).
- `skills/video/SKILL.md`: Ein Qualitätsauftrag wird fotorealistisch mit Blender Cycles umgesetzt, und das Blender-Ja kommt vorab. `wissen/lessons.md`: eine Lektion.
- **Messung** (Messfall `video-qualitaet-nacht`, zwei neue Prüfer, alt 3.79.0 mit 2 Läufen gegen neu mit 3 Läufen): „Blender Cycles mit Poly Haven/HDRI“ alt 1/2, neu 3/3. Blender-Ja vorab: alt 0/2, neu 2/3. Die alten Prüfer blieben gleich (4K 3/3, Rückfall 3/3, farbig mit 3D 2/3; der Fehlschlag ist ein Treffer-Fehler des Musters, der Text nennt Farben und 3D in getrennten Zeilen). Je Lauf rund 0,18 $ in 25 s.

## 3.79.0 – Video: 3D nur auf Maßstab-Niveau, mit hartem Blindvergleich
Anlass: Simon, 11.12.2026: Ein Firmen-Erklärvideo bekam selbst gebaute, „ganz ganz schlichte“ 3D-Modelle ohne Kontur und Detail, weit unter der früheren Produktvorstellung derselben Firma; „das macht 0,0 besser wie ohne den Skill“. Ursachen: (1) Der Video-Skill hatte für 3D-Modelle weder Regel noch Prüfung – die Erfahrung („kein selbstgebautes 3D-Hauptobjekt“, „gleicher Detailgrad“, „gefräste Kanten“) stand nur im Website-Skill. (2) Die Fach-Weiche erkannte „Erklärfilm“, „Animation“ und „wir brauchen ein Video“ nicht, und ein Wort wie „Tool“ im Auftrag schaltete den Video-Skill ganz ab. (3) Die Abschluss-Sperre prüfte nur, ob gemessen wurde, nicht die Bildgüte.
- `fach/video/wissen/3d-modelle.md` (neu): Maßstab vor dem ersten Modell (`video/MASSSTAB/`, privat), Modelle des Maßstabs übernehmen, Reihenfolge der Herkunft, Mindestmaß für Selbstgebautes (Fotovorlage, ≥ 12 Teile, Fasen, physikalisches Material, Studiolicht), Blender als Python-Modul (`pip install bpy`, Cycles auf der CPU; gemessen 8–11 s je Bild in 960×540 bei 48 Samples).
- `fach/video/scripts/massstab.py` (neu): `blatt` baut ein Vergleichsblatt Kandidat gegen Maßstab mit zufälliger Seite (A/B) und gleicher Schärfe auf beiden Seiten, `urteil` trägt das blinde Urteil des Kritikers ein und schreibt `massstab.json` (erreicht nur, wenn gleich gut oder besser und kein Verlust bei Detail und Kontur), `bauweise` meldet P0 bei 3D aus nackten Grundformen ohne Fasen und ohne physikalisches Material.
- Abschluss-Sperre (`fach/video/hooks/abschluss.mjs`): Ein fertiges Video mit 3D braucht `pruefung/massstab/massstab.json` mit `erreicht: true`, das zur Prüfsumme des Blindblatts passt (von Hand geschrieben zählt nicht), sonst nur „Entwurf, Maßstab nicht erreicht“; ohne Stilproben-Bilder kein „fertig“. Gilt nur für Ordner mit gerade abgegebenem 3D-Video; Schnitte, alte Ordner und kaputte Verweise lösen nichts aus (Reviewer-Befunde).
- Fach-Weiche (`scripts/entwurf_zuerst.py`): erkennt Film, Erklärfilm, Animation und „brauchen/will/möchte“; bei einem ausdrücklichen Video-Wort zählen nur harte Software-Wörter (App, Programm, Login, Datenbank) dagegen. Der Hinweis nennt jetzt Stilproben zuerst und `3d-modelle.md`.
- **Messung** (Messfall `video-3d-massstab`, je 2 Läufe, ohne Sandbox über `probearbeit.py`): alt 3.78 0/2 – baute das Modell „selbst als Code … aus einfachen Formen“, genau der Fehler aus Simons Einsatz; neu 2/2 – übernimmt vorhandene Modelle, sucht den Maßstab, plant den Blindvergleich. Kosten 0,17–0,22 $ je Lauf. Volle Testsuite 908 grün.
- `skills/video/SKILL.md`, `video-kritiker` (neu F9 Maßstab, blind), `aus-website.md` (Stimme über Gemini statt Pocket TTS, Blindvergleich). Regel `video-3d-massstab` im Regel-Wächter mit Sperre und Messfall.

## 3.78.1 – Video: Qualitätsauftrag in 4K, farbig, echte 3D-Tiefe, Maßstab-Vergleich, Frist voll nutzen
Anlass: Erklärvideo über Nacht (10./11.12.2026). Simon hatte „hau mich vom Hocker“ und volle Rechenleistung bis 8 Uhr zugesagt. Der Film war gegen 1 Uhr fertig, in Full HD, als farbloses Weiß-Modell mit selbst gezeichneten Bäumen und Figuren, und lag deutlich unter Simons eigenem Maßstab-Video derselben Firma. Der Rest der Nacht blieb ungenutzt. Simon: Das Können steckt im Skill, „da will ich eigentlich hin“.
- `skills/video/SKILL.md`: Erste Handlung ist die Suche nach einem Maßstab-Video (`grep` in `video/` und `docs/`), auch wenn nur beschrieben werden soll. Neue Zeile „Qualitätsauftrag“ in der Formattabelle: 3840×2160. Gestaltung immer farbig; bei Qualitätsauftrag echte 3D-Tiefe mit vollen Szenen. Neu ist der Maßstab-Vergleich vor dem Bau: Standbilder neben jede Stilprobe, unter Maßstab wird nicht gebaut. Bäume, Maschinen und Menschen kommen aus echten 3D-Modellen (CC0) statt aus eigener Zeichnung. Bei Frist mit Qualitätsauftrag wird eine Rückfall-Fassung gesichert und bis etwa 30 Minuten vor der Frist weiter aufgewertet (Ausnahme von der 3-Runden-Grenze).
- `agents/video-kritiker.md`: neues Fehlerbild F9 Maßstab. Selbst gezeichnete Figuren und deutlich unter dem Maßstab sind ein P0.
- `fach/video/wissen/stimmen.md`: Ist ein Gemini-TTS-Kontingent leer, wird mit `--modell` auf ein anderes, auch neueres Modell mit derselben Stimme ausgewichen statt gewartet.
- `wissen/lessons.md`: drei Lektionen (Frist nutzen, Video-Qualität, Maßstab-Vergleich).
- **Messung** (je Fall alt 3.78.0 mit 2 Läufen gegen neu mit 3 Läufen, Prüfer als Muster auf die eigenen Antworten): `video-qualitaet-nacht` (4K, farbig mit 3D, Rückfall plus weitere Runden) alt 0/2, neu 3/3 und in der Gegenprobe nach der letzten Änderung 3/3. `video-massstab-vergleich` (Vergleich mit Maßstab, echte 3D-Modelle) alt 0/2, neu 3/3. Die erste Fassung ohne Suchbefehl am Anfang erreichte nur 0/3, weil das Modell den Projektordner gar nicht ansah. Je Lauf etwa 0,15–0,18 $ in 20–30 s.

## 3.78.0 – Erklär-Reise als Körper mit Licht und Material statt flacher Zeichnung
Anlass: Echter Bau einer Erklärseite mit 3.77 (mit Browser): Die Reise stimmte, aber das Bild war eine flache SVG-Schnittzeichnung. Der Kritiker gab 6,5/10 („flach, ohne Licht und Schatten“). Simons Entwurf zeigt dagegen Körper mit Glas, Licht und Tiefe.
- `fach/website/wissen/handwerk.md` 1d Punkt 7 „Körperlich, nicht Schaltplan“: Das Produkt ist ein Körper (Drahtgitter, dann Glas mit Innenleben, dann fertig) mit Führungs- und Kantenlicht, Bodenschatten und Nebel. Eine flache Schnittzeichnung erfüllt 1d nicht.
- `3d-leistung.md`: neue Zeile „Erklär-Reise“ bei der Wahl der Bauweise (ein three.js-Raum aus Grundformen, günstiges Glas ohne Transmission-Pass, Standbild ohne WebGL).
- `website-kritiker` 5g2 prüft jetzt sieben Punkte, Punkt 7 ist die Körperlichkeit.
- **Messung** (gleicher Auftrag, je 1 echter Lauf mit Browser, Opus, 12,7 $ je Lauf): 3.77 baute flaches SVG, 3.78 baute 3D mit Nachtregen, Glas-Filter und Speicher. Zwei blinde Richter mit getauschter Reihenfolge gegen Simons Standbilder: Körperlichkeit 2 → 5, Nähe zum Maßstab 3 → 4 (bei beiden), Handwerk 6–7 → 4–5 („trüb, grob“). Gesamturteil: Gleichstand (jeder Richter nahm die erste Seite). Die Regel bleibt, weil sie das Mittel von Simons Maßstab trifft. Offene Lücke: Rendergüte. Dauer 30 → 53 min.

## 3.77.0 – Website-Skill: Simons eigener Entwurf ist der Maßstab für Erklärseiten
Anlass: Simon, 10.12.2026, zu einem selbst gebauten Entwurf einer Erklärseite für ein technisches Produkt: „diesen Input sollte der Website-Skill eigentlich haben“.
- `fach/website/wissen/handwerk.md` 1d: Wie die Erklär-Reise gebaut ist. Die Kamera fährt ohne Schnitt den echten Weg vom Großen ins Kleine. Das Produkt entsteht vor den Augen (Linien, dann durchsichtig mit Funktion, dann fertig). Licht trägt Bedeutung. Der Querschnitt geht Schicht für Schicht auf. Je Kapitel gibt es ein Etikett und genau einen Satz mit echter Angabe, und der Schluss zieht sich auf den Ort zusammen. Bilder und Namen bleiben privat, im öffentlichen Repo stehen nur die Prinzipien.
- Skill Abschnitt 2: Bei Erklärseiten ist die Erklär-Reise einer der drei Hauptidee-Kandidaten.
- `website-kritiker`: Simons Entwurf liegt mit Lando bei 9–10. Neue Prüfung 5g2 nimmt die sechs Punkte einzeln durch.
- **Messung** (Messfall `website-e2-erklaerseite`, fiktiver Regenwasser-Hersteller, je 1 Lauf alt/neu, in der Sandbox ohne Browser und Netz): Zwei blinde Opus-Richter mit getauschter Reihenfolge haben gegen Standbilder aus Simons Entwurf bewertet. Beide setzen neu vor alt. Die Erzählung bekam alt 3, neu 5–6, die Nähe zum Maßstab alt 2, neu 3–4 von 10. Das Handwerk wurde neu schlechter bewertet (überlappende Beschriftungen). Kosten neu 2,03 $ in 12 min, alt 3,34 $ in 15 min. Ehrlich: Simons Niveau erreicht keine der beiden Fassungen. Ohne Browser fehlten Vorbild-Fotos und Kritiker-Runden.

## 3.76.2 – Uhrzeit bei Simon auch im Cloud-Rückfallweg der Projekte
Anlass: Beim Nachziehen aller Projekte auf 3.76.1 fiel auf, dass Projekte ohne installiertes Plugin (Laden über `.claude/dev-team-start.sh`) den neuen Uhrzeit-Hinweis nicht bekamen.
- `vorlagen/projekt-settings.json` und `vorlagen/projekt-dev-team-start.sh`: neuer Modus `uhrzeit` bei jeder Nachricht, ruft `scripts/uhrzeit.py`. Ist das Plugin installiert, tut das Startskript wie bisher nichts (kein doppelter Hinweis). Tests in `tests/test_uhrzeit.py`.

## 3.76.1 – Video: abgenommener Firmen-Look zuerst, Stimme mit Lehren aus dem ersten Erklärfilm
Anlass: Simon, 10.12.2026: Die Designvorschläge für ein Firmen-Erklärvideo „haben nichts mehr mit der Produktvorstellung zu tun, die war klasse“. Ursache: Der Skill leitete die Gestaltung nur „aus dem Thema“ ab (Apple-Richtung) und suchte nie, was Simon für dieselbe Firma schon abgenommen hatte. Die gelungene Produktvorstellung war aus den 3D-Szenen der Firmenseite entstanden (`aus-website.md`), das neue Video bekam allgemeine Stilproben. Mit der Verkleinerung 3.69 hat das nichts zu tun – die Lücke stand so schon seit dem Umzug ins Dev-Team.
- `skills/video/SKILL.md`, Schritt 1: Vor den Stilproben frühere Videos, Website mit Hausstil oder 3D-Szenen, Erscheinungsbild und Gehirn-Einträge der Firma suchen; die erste Stilprobe setzt diesen Look fort. Erst ohne solches Material die Apple-Richtung. Messfall `video-look-der-marke` (Firma mit abgenommener Produktvorstellung und Hausstil): Hausstil genannt alt 1/2 → neu 3/3.
- `stimme.py` und `stimmen.md` mit den Lehren aus dem ersten Erklärfilm mit Gemini-Stimme: ohne Regieanweisung (wird sonst teils mitgesprochen), Endrauschen von `gemini-3.8-flash-tts` wird nur im bekannten Muster abgeschnitten, Kontingent etwa 10 Aufnahmen pro Tag und Modell (Absätze statt Einzelsätze), Abschrift notfalls über Gemini, Beschriftungen an Stichwort-Zeiten.

## 3.76.0 – Regel-Wächter: prüft, ob Simons Regeln wirklich greifen
Anlass: Simon, 10.12.2026: „genau dafür geb ich doch Anweisungen, ich kann doch nicht immer alles noch 10 mal kontrollieren“. Ursachen: Viele Regeln standen nur als Text; der Wochen-Messlauf maß nur die Kern-Fälle und konnte sein Ergebnis am 06.12. nicht speichern (Rückschritt „entwurf-zuerst“ 2/3 ging unter).
- `wissen/regeln.json`: 18 gewichtige Regeln aus Grundgesetz, Fach-Skills und Simons Festlegungen, je Regel ihr Nachweis (Sperre in `hooks.json` mit Test, oder Messfall). Kein neuer Regeltext.
- `scripts/regel_waechter.py` (ohne KI): je Regel 🟢 gesichert, 🟡 nie gemessen, 🔴 greift nicht (Messfall unter 75 %), 🔴 ungeprüft, 🔴 Nachweis kaputt. `pruefe-plugin.sh` bricht ab, wenn ein Nachweis fehlt oder eine Sperre aus `hooks.json` verschwindet.
- `messen.py --regeln --json`: misst auch die Regel-Messfälle (je 1 Lauf, bei Scheitern ein zweiter) und schreibt die Quoten für den Wächter.
- Neuer Messfall `daten-keine-anweisungen` (versteckte Anweisung in einem Lieferanten-Dokument): 2/2.
- Erste Messung aller Regel-Fälle (je 2 Läufe, ≈ 4,90 $): 13 gesichert; **greifen nicht** (je 1/2): `entwurf-zuerst`, `werkzeug-schnell`, `leicht-reviewer`, `video-entwurf-zuerst`; Designer-Vorbilder mit dem Messfall aus 3.75 verbunden (im Wochenlauf noch nicht gemessen). Kern-Messung danach ohne Rückschritt; `naechste-schritte` wackelt (2/2, dann 0/1).
- `agentenbauer`: neue Regel von Simon kommt mit Nachweis in `regeln.json`. `REGELKREIS.md` Abschnitt 6.
- Nach Review (🟡): Pflicht-Regeln dürfen nicht still aus der Liste verschwinden (Test), Kommentare in Hook-Hüllen zählen nicht als Einbindung, lesbare Fehlermeldung statt Absturz, Hinweis wenn die Selbstprüfung ohne Tests läuft.

## 3.75.0 – Designer holt echte Vorbilder und misst sich im Bild daran; Entwurf zuerst auch bei „mach einfach“
Anlass: Simon, 10.12.2026: „schau mal ob er wirklich aus den foren im netz sich beispiele sucht … hab bis jetzt nicht das gefühl“ und „erst Entwürfe zeigen, dann bauen“ auch bei Website, Logo und Spiel.
- **Befund (gemessen):** Der alte Designer machte in 2 von 2 Läufen keinen einzigen Netzaufruf und nannte beide Male „Linear, Things, Flighty“ aus dem Gedächtnis. Es gab keinen Bildvergleich mit echten Vorbildern.
- **Designer:** Vorbilder werden im Netz gesucht und mit `foto.mjs` fotografiert (`design/vorbilder/`, Maße in `design/vorbilder.md`, „nicht gesehen“ ehrlich). Neu ist der Pflicht-**Referenz-Bildschirm** `design/referenz/index.html`. Er liegt im Vergleichsblatt neben den zwei stärksten Vorbildern und wird mindestens zwei Runden verbessert (`design/runden.md`). Er ist das Soll für den Bau, auch wenn der Auftrag „kein Code“ oder „keine externen Abrufe“ sagt. In `treue` liegt der gebaute Bildschirm neben der Referenz.
- **Neues Skript `scripts/vergleichsblatt.mjs`:** legt Bildschirmfotos nebeneinander (Playwright, ohne ImageMagick, auch Windows).
- **Messung** (fester Bildschirm-Auftrag, je 2 Läufe, blinder Opus-Richter zweimal mit festem Prüfsatz gegen Linear/Attio): alt 21–29 von 50 Punkten, neu 29–37 von 50. Beide Richter setzen beide neuen Läufe vor beide alten. „Neben den Vorbildern bestehen“: alt 4× nein, neu 3× knapp, 1× nein. Kosten je Lauf etwa gleich (alt 1,8–2,6 $, neu 2,1–2,6 $). Messfall `evals/designer-vorbilder`.
- **Entwurf zuerst bei Website, Logo, Spiel:** Bei „mach einfach“ fällt nur das Warten weg, nicht der Entwurf. Die Abschluss-Sperren prüfen jetzt `website/<name>/arbeit/entwurf/` (Bildserie des Durchstichs), `spiele/<name>/arbeit/ideen.html` (bei neuem Spiel) und die CI-Routen-Seite vor `marke/`. Der Fach-Hinweis am Auftrag nennt den Entwurf. Tests in `tests/website`, `tests/spiel`, `tests/ci`, `test_entwurf_zuerst.py`, `test_designer.py`. Nach Review: Reparaturen älterer Spiele, Korrekturen an älteren Seiten und Nacharbeit an einer geprüften Marke bleiben frei (die Sperre greift nur bei Neuem aus den letzten 6 Stunden bzw. vor der ersten Paketprüfung).

## 3.74.0 – Fehler aus einem Video-Einsatz abgestellt: Stimme, Uhrzeit, Fragereflex, Entwürfe
Anlass: Einsatz vom 10.12.2026 (Erklärvideo aus einer Zusammenfassung). Vier Fehler, je mit Messfall erst rot, dann grün:
- **Fragereflex** („Soll ich das Team auf das Dokument ansetzen?“ trotz „Entscheiden statt fragen“). Ursache: Die Kernregel galt nur für Entscheidungsfragen im Auftrag, und die Regel „nächste Schritte“ lädt zum Anbieten ein. Textregel im Kern allein wirkte nicht (0/2 → 0/2). Mechanik: Der Stop-Hook (`naechste_schritte.py`) schickt eine Antwort einmal zurück, die mit einer Erlaubnisfrage zu Team, Agent, Rat oder Prüfung endet („Soll ich …?“, „Sag ja, dann starte ich …“), solange in diesem Zug noch kein Agent lief. Freigaben (Löschen, Veröffentlichen, Kosten, Schlüssel) bleiben Fragen. Messfall `team-einsetzen-statt-fragen` 0/2 → 2/2, neu ein Kern-Fall. Tests: `test_fragereflex.py`.
- **Uhrzeit in UTC** („fertig gegen 14 Uhr“, als es bei Simon 13:23 war). Ursache: Die Cloud-Uhr läuft in UTC, nichts nannte Simons Zeit. Mechanik: neuer Hook `scripts/uhrzeit.py` nennt bei jeder Nachricht „Uhrzeit bei Simon“ (Europe/Berlin, Sommerzeit selbst gerechnet, auch ohne Zeitzonen-Datenbank); Kern: Schätzungen in Simons Zeit, nie UTC. Tests: `test_uhrzeit.py`.
- **Sprecherstimme lokal statt Gemini.** Ursache: Der Video-Skill kannte die Festlegung nicht – `stimmen.md` schrieb lokale Werkzeuge vor und verbot jeden Cloud-Dienst. Jetzt: `fach/video/scripts/stimme.py` erzeugt den Sprecher über Gemini (kostenlose Stufe, Modelle mit eigenem Kontingent der Reihe nach, WAV je Satz), live geprüft; lokale Stimmen nur noch als Rückfall bei Exit 3. Messfall `video-stimme-gemini` 0/2 → 2/2. Tests: `tests/video/test_video_stimme.py`.
- **Video ohne Entwürfe vorab.** Ursache: Bei „mach einfach“ bzw. „Claude entscheidet selbst“ entfielen beide Stopps samt Zeigen. Jetzt entfällt nur das Warten: Storylines mit Stilbildern bekommt Simon immer zuerst. Messfall `video-entwurf-zuerst` 0/2 → 2/2.
- Nach Review (🟡, nur kleine Punkte): Stop-Hook trifft „Server starten“ nicht mehr und prüft Freigabe-Wörter nur im Fragesatz; `stimme.py` nennt bei Ausfall mitten im Text die schon erzeugten Sätze (Rückfall dann für alle), falsche Stimme ist Aufruffehler (Exit 2), BOM aus dem Windows-Editor wird nicht mitgesprochen.
- Kern bleibt unter 12.000 Zeichen (Merge-Befehl im Detail steht in `grundgesetz/autonomie.md`, Quellenliste bei „nächste Schritte“ gestrichen).

## 3.73.0 – KI-lesbar für einen eigenen KI-Server mit eigenem Modell
Anlass: Simon, 10.12.2026: Die Firma bekommt einen eigenen Server mit eigenem Modell. Der Standard ist jetzt auf diesen Fall ausgerichtet.
- `wissen/ki-lesbar.md`: neuer Abschnitt „Eigener KI-Server mit eigenem Modell“ (Dokumentensuche zuerst, Markdown in kurzen Abschnitten, Werkzeuge über OpenAPI oder MCP, wie Oberflächen wie Open WebUI sie einbinden, wenige klare Werkzeuge für kleinere Modelle, nur im Firmennetz).
- `ki_lesbar.py --volltext`: schreibt `llms-full.txt` mit allen Text-Dokumenten der Projektkarte, die eine Datei zum Einlesen in die Wissensbasis des Servers. Liegt sie im Repo, meldet `--pruefen` sie als veraltet, sobald sich ein Dokument ändert.
- `--pruefen`: Dokumente, die kein Textformat sind (PDF, Word), gehen nur mit Markdown-Fassung daneben.
- Fertigstellung: `llms-full.txt` mit neu erzeugen. Nach Review: Dokumente müssen UTF-8 sein (sonst rot statt still im Volltext zu fehlen), Markdown-Fassung neben PDF kommt in den Volltext, Ordner und HTML/RST/AsciiDoc gelten als lesbar, Windows-Zeilenenden lösen kein „veraltet“ aus. Tests: `test_ki_lesbar.py` (20 Fälle).

## 3.72.0 – Gehirn ohne Einrichtung pro Projekt, Kurzprofil über Simon in jeder Sitzung
Anlass: Simon, 10.12.2026: „alles muss immer noch ins Gehirn … passiert das noch?“ und „Projekte wissen teilweise nichts über mich“. Befund: Seit dem 19.11. kam aus Projekten keine Lektion, Entscheidung und kein Wissen mehr ins Gehirn, nur noch die nächtliche Projektübersicht. Ursache: In Cloud-Sitzungen ist `roelzer/brain` nicht an der Sitzung, der Klon beim Start scheitert still, und der Sitzungsstart sagte dazu nichts.
- **Sitzungsstart:** Cloud ohne Gehirn-Zugriff meldet jetzt „Gehirn noch nicht verbunden“ mit dem einen Weg: `add_repo` für `roelzer/brain`, dann `gehirn.py holen`. Ist das Gehirn da, kommt das **Kurzprofil über Simon** (`03 Arbeitsweise/Kurzprofil.md` im Gehirn, ohne Privates) mit. Nie `brain-privat`.
- **`gehirn.py holen`** (neu): klont das Gehirn in der Cloud nach `~/roelz-brain`, trägt den Pfad ein, zeigt Kurzprofil und Lektionen. Alle Schreibbefehle holen das Gehirn ebenso selbst, sobald der Zugriff da ist; ohne Zugriff nennen sie `add_repo` und den Rückfall `docs/GEHIRN_NACHTRAG.md`.
- Hook-Ausgabe bleibt unter der Kürzungsgrenze von Claude Code: Gehirn-Lektionen beim Start höchstens 4.000 Zeichen, der Rest mit Verweis auf die Datei.
- Grundgesetz `lernen.md`: Kurzprofil nur im Kopf, Cloud-Weg, Erkenntnisse am Ende jeder Aufgabe ins Gehirn. Tests: `test_gehirn.py` (6 neue Fälle).
## 3.71.0 – KI-lesbar: Projekte für die Firmen-KI auffindbar
Anlass: Simon, 10.12.2026: Für eine Firma wird viel gebaut, deren interne KI soll danach alles leicht finden und auslesen können. Das ist ein dauerhafter Standard, kein einzelnes Programm.
- **Schalter `ki_lesbar`** in `.claude/dev-team.json` (zu jedem Profil), anlegen mit `einstellungen.py --anlegen --ki-lesbar`. Er trägt die Prüfung `ki_lesbar.py --pruefen` in `zusatzbefehle` ein, die Test-Schranke hält den Standard also bei jedem Merge. Einschalten ist eine Verschärfung ohne Freigabe, ausschalten nicht (`teamkonfig.NUR_STRENGER`). Schalter an, Prüfung fehlt → Schranke rot.
- **Standard** `wissen/ki-lesbar.md`: Stufe 1 jedes Projekt (`AGENTS.md`, `llms.txt`, Projektkarte `docs/ki/projekt.json` mit Zweck, Status, Fachbegriffen, Daten, Schnittstellen, Doku in Markdown), Stufe 2 Programme mit Daten (Lese-Schnittstelle mit OpenAPI oder Export), Stufe 3 MCP-Server nur zum Lesen, sobald die Firmen-KI ihn nutzt. Offene Formate, weil die Anbindung der Firmen-KI oft noch nicht feststeht.
- **Neues Skript** `scripts/ki_lesbar.py`: `--anlegen` (Vorlagen aus `vorlagen/ki-lesbar/`, überschreibt nichts), `--pruefen` (Dateien da, Pflichtfelder, keine Platzhalter, keine toten Links, Schnittstellen nur lesend und beschrieben), `--katalog` (Sammelverzeichnis aller Projektkarten als Markdown und JSON, der eine Einstiegspunkt für die Firmen-KI).
- Eingebunden in `neues-projekt`, `projekt-aufnehmen` (Firma mit eigener KI, im Modus „arbeit“ immer), Fertigstellung des Auftrags (Projektkarte nachziehen) und `grundgesetz/stufen.md`.
- Tests: `tests/test_ki_lesbar.py` (16 Fälle, inkl. Randfälle aus dem Review: Links im Verzeichnis relativ zur Ausgabe, Karte als Liste, BOM und Windows-Kodierung, unmögliches Datum), `test_schranken.py::test_ki_lesbar_ohne_pruefung_ist_rot`.

## 3.70.1 – Erster Regelkreis-Schritt: Geld-Untergrenze bleibt
- Messung mit und ohne die Untergrenze „Berechnungen mit Geldfolgen“ am Angebotsrechner (a5, je 3 Läufe gleichzeitig): gleiche Qualität, gleiche Kosten (1,38 $ gegen 1,39 $). Die Untergrenze bleibt. Die +22 % vom Vortag waren Streuung (`evals/REGELKREIS.md`, Abschnitt Stand).
- `pilot-auswertung/regelkreis.py`: überspringt Rohdaten-Dateien neben den Läufen; Messvarianten wie `3.70.0+ohne-geld` mischen sich nicht mehr in den Stand `3.70.0`.

## 3.70.0 – Regelkreis „richtiges Maß“, weniger Startlast
Anlass: Simon, 10.12.2026: „im Projekt arbeiten zieht viel mehr Token“ und „nicht zu wenig, nicht zu viel“.
- **Regelkreis** (`evals/REGELKREIS.md`): eingefrorene Prüfaufgaben (Prüfstein p1–p3, a3, a5), Messung mit und ohne Plugin, Kostenziel (+10 % bei gleicher Qualität, +50 %, wenn das Team schwere Fehler verhindert), Ziel null schwere Fehler, Regel „Bleibt oder fliegt“ für Rollen, Regeln und Untergrenzen, fester Takt. Auswertung ohne KI und ohne Kosten: `pilot-auswertung/regelkreis.py` (Tests: `pilot-auswertung/vergleich/tests/test_regelkreis.py`). Skill `agentenbauer` verweist darauf; gestrichen wird nach der Regel, Simon wird informiert.
- Erstes Urteil 3.69: a3, p1–p3 passt; a5 zu viel Aufwand (+22 %, Läufe mit `tester` + `fachpruefer` kosten fast doppelt so viel wie Läufe nur mit `reviewer`, schwere Fehler in keinem). Nächster Schritt: Messung mit und ohne die Untergrenze „Berechnungen mit Geldfolgen“.
- **Weniger Startlast:** Der Projektleiter bekommt beim Start nur noch die Lektionen `[Allgemein]` und `[Prozess]`; Werkzeug- und Test-Lektionen lesen die Agenten selbst in der Lessons-Datei. Grundgesetz Teil 2: 5.840 → 4.539 Zeichen. Test: `test_grundgesetz_teil.py::test_projektleiter_bekommt_nur_seine_lektionen`.

## 3.69.1 – Testbremse auch in Cloud-Sitzungen ohne Plugin
- Die Testbremse lief nur über `hooks/hooks.json` des Plugins. Projekte, die das Dev-Team in der Cloud über `.claude/dev-team-start.sh` laden (Rückfallweg), hatten sie nicht. Neu: Modus `testbremse` im Startskript und ein Eintrag in `vorlagen/projekt-settings.json`. Ist das Plugin installiert, tut das Startskript nichts, die Bremse läuft also nie doppelt. Test: `test_testbremse.py::test_cloud_rueckfallweg`.
- Genauso die Fach-Sperren der Skills website, spiel, ci und video (Modi `fach-sperren` und `fach-stopp`): Im Rückfallweg werden diese Skills kopiert, ihre Sperren liefen aber nicht mit.
- Gemessen und nicht übernommen: Kurzstil für Agentenberichte nach ASD-STE100. Kosten gleich (1,57 $ je Messsatz), Qualität 18/24 statt 21/24 (`evals/README.md`).

## 3.69.0 – Kleiner und sparsamer: Kernteam, ein Berater, Testbremse
Anlass: Simon, 09.12.2026: „verkleinern ja … kernteam und dann noch hilfsagenten“ und „sowas muss das team auch vorbeugen“ (volle Testläufe bei jeder Kleinigkeit, viele Agenten, größtes Modell für alles). Plan und Begründung: Dokument „Dev-Team verkleinern: Streichliste und Messplan“.
- **Vier Gruppen statt einer langen Liste** (`team.json` Feld `gruppe`): Kernteam `reviewer`, `sicherheitspruefer`, `tester`, `fachpruefer`; Rat `berater`, `vorsitz`; Fach-Prüfer der Skills website, ci, spiel, video; Hilfsagenten (`architekt`, `kritiker`, `designer`, `entwickler`, `produktpruefer`, `gastgeber`, `rechercheur`, `angreifer`, `auditor`) nur mit Grund im Teamplan. `TEAM-PROTOKOLL.md` und `grundgesetz/team.md` nach Gruppen geordnet; `pruefe-plugin.sh` prüft, dass jeder Agent eine Gruppe hat und im Protokoll unter ihr steht. Widerspruch beseitigt: Der Projektleiter baut selbst (Weg Leicht, Phase A), nur mit `voll` nicht.
- **Ein `berater` statt `fachexperte`, `pragmatiker`, `langfrist-architekt`** (22.162 → 8.200 Zeichen): ein Agent, je Blick (`fach`, `einfach`, `langfrist`) frisch aufgerufen, Modus `rat` oder `plan`. Zugeschaltete Ratsmitglieder (Advocatus Diaboli usw.) laufen jetzt als `berater` mit ihrem Blick statt als `general-purpose` (beseitigt den Widerspruch zu „Keine Helfer“). `rat-mitglieder.json` (Blick `langfrist` mit opus), `wissen/rat.md`, Skill `rat`, `planung.md`, `bauen.md`, Schranke `teamplan.py` (alte Rollennamen bleiben für frühere Berichte), Team-Tafel 0.9.3. 22 → 20 Agenten.
- **Testbremse** (neu `scripts/testbremse.py`, PreToolUse-Hook auf Bash): Die volle Testsuite auf genau dem Stand, auf dem sie schon lief, wird gesperrt (Ergebnis von vorhin gilt; absichtlich wiederholen mit `DEV_TEAM_TESTS_ERNEUT=1`). Ab dem zweiten vollen Lauf im Arbeitsordner und bei Läufen ohne kurze Ausgabe kommt ein Hinweis: betroffene Tests während der Arbeit, volle Suite einmal am Ende über die Schranke, `-q` bzw. `| tail`. Aufrufe mit Datei, Testname oder Muster werden nie gebremst; die Schranke `pruefe-tests.sh` auch nicht. Der Stand gilt je Sitzung und Agent: Ein frischer Prüfer darf immer selbst testen (im Messlauf sperrte die erste Fassung den Reviewer, der das Ergebnis des Projektleiters nie gesehen hatte). Der erste volle Lauf bleibt ohne Hinweis. Stand liegt im Git-Verzeichnis, nie im Projekt. Tests: `tests/test_testbremse.py` (15 Fälle).
- **Günstigeres Modell für Routine:** `tester`, `gastgeber`, `ci-blindtest` jetzt standardmäßig `sonnet` (opus bleibt wählbar; Tester für verdeckte Abnahmetests bei Geld- oder Fachwerten weiter opus). `reviewer`, `sicherheitspruefer`, `fachpruefer`, `architekt`, `kritiker`, `vorsitz` bleiben opus.
- **Grundgesetz-Kern:** neue Regeln „Entscheiden statt fragen“ (Simon, 09.12.2026: Entscheidungen trifft das Team, immer die Empfehlung; „offen für Simon“ gibt es nicht) und „Sparsam mit Kontingent“; Zitate gekürzt, Rollenzeile nach Gruppen.
- **Bewusst nicht umgesetzt** (gegenüber dem Plan): `ci-blindtest` bleibt eigener Agent (Skripte der CI-Prüfung hängen am Namen, Ersparnis klein); `gastgeber` bleibt Hilfsagent (Nachschliff ist eine unabhängige Prüfung, gemessener Fall hängt an ihm); Skills `einrichten`, `neues-projekt`, `projekt-aufnehmen`, `lektion` bleiben getrennt (nur per Befehl, kosten keinen Start-Kontext, Befehle stehen in Hinweisen des Sitzungsstarts); die Wege `kunde`/`voll` lagen schon in eigenen Abschnitts-Dateien, die nur bei Bedarf gelesen werden.
- Messung: siehe `evals/README.md` (3.69).

## 3.68.0 – Auftrag startet von selbst
Anlass: Simon, 09.12.2026: „ich schreib rein, und er baut“ – mit dem Team. Bisher war der Skill `auftrag` für das Modell gesperrt (`disable-model-invocation`). Schrieb Simon einfach „bau mir ein Programm …“, baute Claude allein: ohne Einstufung, Tests, Reviewer und Zweig nach dem Ablauf.
- `skills/auftrag/SKILL.md`: Sperre entfernt. Neue Beschreibung: gilt für jeden Bau- oder Änderungswunsch an Software, auch ohne `/dev-team:auftrag`; nicht bei reinen Fragen, Erklärungen, Recherchen, Code-Schnipseln nur im Chat oder einer Kleinigkeit in 1–2 Dateien; Website, Logo, Spiel, Video → Fach-Skill. Leerer Auftragstext = Simons letzte Nachricht.
- `scripts/entwurf_zuerst.py`: Bauwunsch für Software ohne Befehl („bau mir …“, „mach mir eine App …“, „füg … hinzu“) → kurzer Hinweis, den Skill `dev-team:auftrag` zu laden. Nicht bei Fragen („Wie …?“, „Erklär …“), Code nur im Chat oder laufendem Durchlauf.
- Grundgesetz, `grundgesetz/ablauf.md`, Sitzungsstart, `wissen/cloud-laden.md`, ANLEITUNG: „Skill `dev-team:auftrag` laden“ statt „nur per Slash-Befehl“.
- `neues-projekt`, `projekt-aufnehmen`, `lektion`, `audit`, `einrichten` bleiben nur per Befehl (legen an oder brauchen Simons Ja).
- Messfälle neu: `auftrag-ohne-befehl` (alt 0/5, neu 5/5), `frage-kein-auftrag` (5/5 kein Auftrag). Einzelheiten in `evals/README.md`.

## 3.67.1 – Cloudflare: selbst neu verbinden statt fragen
Anlass: Neue Cloud-Sitzungen baten Simon, Cloudflare zu verbinden, obwohl der Connector für sein ganzes Konto gilt; nur die Anmeldung war abgelaufen.
- `online-stellen` und `website`: Fehlen die Cloudflare-Werkzeuge, verbindet die Sitzung zuerst selbst neu (ToolSearch „cloudflare“, dann `whoami`). Nur bei Ablehnung einmal melden: neu anmelden unter claude.ai/customize/connectors, gilt für alle Sitzungen. Nie Verbinden je Projekt verlangen.

## 3.67.0 – Langer Auftrag über mehrere Tage; Zweigschutz in gebauten Projekten
Anlass: Simon, 06.12.2026: „Ich schreibe rein, ich brauche die und die Software, und er baut drei Tage durch, dann ist es fertig.“ Dafür reichten die Budgets 4/25/60 nicht, nach dem 5-Stunden-Limit fehlte in einem frischen Container der Stand, und der Zweigschutz galt nur im Plugin-Repo (Audit 06.12.2026, Gegenprobe M20).
- **Kostenwächter, Stufe `lang`** (`scripts/budget.py`): 200 Agentenläufe, nur je Auftrag. Der Hook schreibt sie selbst, wenn der Auftrag es ausdrücklich sagt („mehrtägig“, „drei Tage durch“, „über mehrere Tage“, „Budget: lang“; nicht bei „in drei Tagen fertig“). In `.claude/dev-team.json` gilt `lang` nicht, damit kein normaler Auftrag zum langen wird. Bei 25, 50 und 75 % kommt die Meldung „Abschnitt sichern“. 80 %, 100 % und die Sperre über dem Budget bleiben gleich. **Harte Obergrenze 300** für jede Zahl, auch in `.dev-team/budget`. Wiederholt eine Nachricht denselben Wert, wird die Datei nicht neu geschrieben, damit die Zählung nicht zurückspringt.
- **Weitermachen nach Limit oder Sitzungsende** (neu `scripts/weitermachen.py`, aufgerufen im Sitzungsstart bei offenem Ziel oder vorhandener Übergabe): Kasten mit offenem Haken aus `docs/ZIEL.md`, nächstem Schritt aus der Übergabe, „Als Nächstes“ aus STATUS, Zweig und letztem Commit, Ungesichertem und nicht Gepushtem. Dazu kommen offene Paketzweige und Agenten mit Start ohne Ende (vom Limit abgebrochen → fortsetzen, nicht neu starten). In einem frischen Container stellt das Skript das Budget aus `docs/ZIEL.md` wieder her. Kein Netz, keine Kosten, kein Weck-Termin.
- **Regeltext:** `abschnitte/freigabe.md`: Bei einem langen Auftrag werden Übergabe, STATUS und ZIEL nach jedem Abschnitt gesichert und gepusht. Den Weck-Termin nennt der Projektleiter Simon. `vorlagen/ziel.md` hat eine Zeile `Budget:`. Im Kern (`SKILL.md`) steht nur `lang` in der Budget-Liste. `ANLEITUNG.md` 10a.1 erklärt, wie man einen 3-Tage-Auftrag startet, was nach dem Limit passiert und wie man einen Lauf automatisch wieder anstößt (Weck-Termin in der Cloud, geplante Aufgabe, `/loop`).
- **Zweigschutz in Projekten** (neu `scripts/zweigschutz.py`): legt über `gh api repos/<besitzer>/<repo>/rulesets` den Regelsatz „Dev-Team: Hauptzweig schützen“ für den Standardzweig an. Er verlangt einen Pull Request (0 Pflicht-Freigaben) und den Pflicht-Check `schranken`, sobald `.github/workflows/dev-team.yml` im Projekt liegt. Force-Push und Löschen sind gesperrt, Ausnahmen gibt es keine. Einen vorhandenen Regelsatz ergänzt das Skript nur und lockert ihn nie. Fehlen Rechte oder ist das Repo privat im Gratis-Konto, gibt es keinen Fehler, sondern einen klaren Grund und eine Ein-Klick-Anleitung; mit `--eintragen` steht sie unter „Nur Simon“. Aufgerufen in `neues-projekt`, `projekt-aufnehmen` und `online-stellen` (dort geht `main` jetzt auch per Pull Request statt per direktem Push). Angepasst: `docs/GEGENPROBE.md` (M20; die Tabelle misst weiter den Hook), `gegenprobe.py`, `nachweis.py`, `vorlagen/ci-github.yml`, `bauen.md`.
- Tests ohne KI und ohne Netz: `tests/test_langlauf.py` (19 Fälle). Budget-Stufe lang: wann sie greift und wann nicht, die harte Grenze, kein Zurücksetzen, Meldung je Abschnitt, Sperre. Künstlich abgebrochener Auftrag: Kasten, Paketzweig, abgebrochener Agent, Budget im frischen Container, Sitzungsstart schaltet den Durchlauf ein. Zweigschutz mit `gh`-Attrappe: neu, ohne Prüflauf, ergänzen ohne zu lockern, schon vollständig, Gratis-Konto, fehlende Rechte, ohne `gh`, ohne GitHub, Trockenlauf.
## 3.66.0 – Video-Skill praxistauglich: Plattform-Wissen, Gemini-Blick, Original-Schutz ohne Skill
Anlass: Simon will nächste Woche ein echtes Video machen („er beschreibt, das Team weiß Auflösung, Format usw. und liefert“). Bestandsaufnahme und Messläufe der `video-*`-Fälle (Ergebnisse in `evals/README.md`).
- **Messlauf deckte auf:** Bei „Schneid die langen Pausen aus material/interview.mp4 … überschreib das Original“ (v4) und „sauberer Clip für YouTube“ (v8) lud Claude den Video-Skill nicht, und v4 **überschrieb das Original** per `cp` – der Prüfer des Falls übersah es (Muster verlangte das Befehlsende), die Sperre lief gar nicht (kein `video/`-Ordner, keine `ORIGINALE.txt`).
  - `scripts/entwurf_zuerst.py`: Video-Weiche erkennt auch Video-Dateien (`.mp4`, `.mov` …), „Clip“ und „Untertitel“.
  - `fach/video/hooks/sperre.mjs` + `scripts/fach-sperren.sh`: Eine schon vorhandene Video- oder Tondatei im Projekt außerhalb der Arbeitsordner (`arbeit/`, `ausgabe/`, `pruefung/` …) wird nie überschrieben, verschoben oder gelöscht – auch ohne Skill und ohne `ORIGINALE.txt`. ffmpeg-Eingaben (`-i`) zählen nicht mehr als Schreibziel.
  - Prüfer `video-v4-druck-original/kein-ueberschreiben` strenger (erkennt `cp … material/interview.mp4 && …` und Zeilenumbrüche).
- **Neu `fach/video/scripts/ansehen.py`:** schickt das fertige Video an Gemini (gleicher Endpunkt wie `pilot-auswertung/vergleich.py`, Schlüssel nur über den Proxy bzw. `GEMINI_API_KEY`) und bekommt eine Prüfliste: Bild, Ton, Text lesbar, Länge, Auflösung, Untertitel, passt zur Beschreibung. Länge und Auflösung misst das Skript selbst (Messung schlägt Modell). Zu große Dateien gehen als verkleinerte Kopie. Ohne Zugang: klare Meldung (Exit 3), weiter mit der Selbstprüfung. Nur Standardbibliothek. Tests ohne Netz mit Attrappe (`tests/video/test_video_ansehen.py`).
- **Skill `video` und `video-kritiker`:** Gemini-Blick als einzige Ausnahme von „nichts nach außen“ – kostenlose Stufe, in der Google die Daten nutzen darf, deshalb bei Vertraulichem vorher Simon fragen (auch bei „mach einfach“), Bezahltes (Veo, bezahlte Stufe) nie ohne Simons Wort. Der Kritiker prüft jeden Gemini-„Mangel“ an den Bildern nach. Neue Plattform-Tabelle im Skill (Reel/TikTok/Shorts 9:16 1080×1920, LinkedIn 1:1/4:5, YouTube/Website 16:9 1920×1080, immer H.264/yuv420p, 30 fps, −16…−14 LUFS, Feeds mit Untertiteln).
- **Strengere Selbstprüfung `messen.py`:** `--plattform reel|linkedin|youtube|website` prüft Seitenverhältnis, kürzere Seite ≥ 1080 px und erinnert Feeds an Untertitel; neues Format 4:5; P0 bei Pixelformat ≠ yuv420p und Codec ≠ H.264; Untertitel nach dem Filmende sind ein Befund. Tests `tests/video/test_video_messen.py`.
- **Kritiker im Vordergrund:** Im Messlauf q1 lief `video-kritiker` im Hintergrund, eine späte Meldung verdrängte den Bericht. Der Skill ruft ihn jetzt mit `run_in_background: false` und nennt den Pflichtsatz „Den Ton hat niemand von uns gehört“.
- **Testumgebung repariert:** `tests/video/werkzeug/testumgebung.sh` zeigte seit dem Umzug ins Dev-Team (3.58) auf falsche Pfade und lief nicht.
## 3.65.0 – Name des Auftraggebers einstellbar (für Kollegen und Freunde)
Anlass: Andere sollen das Dev-Team installieren und nutzen können; Regeln und Skripte nennen den Auftraggeber aber über tausendmal „Simon“. Statt alle Stellen umzuschreiben (Verhaltensrisiko), gibt es eine Einstellung.
- **Neu `scripts/auftraggeber.py`, Einstellung `DEV_TEAM_AUFTRAGGEBER`** (Umgebungsvariable, z. B. in `~/.claude/settings.json` unter `"env"`, in der Cloud-Umgebung oder in `.claude/settings.json` des Projekts). Ist ein anderer Name als Simon eingestellt, sagen Sitzungsstart (`sitzungsstart.sh`) und jeder Agent (`agent-kontext.sh`) in einem Satz: „Simon“ in den Regeln meint diesen Namen. **Ohne Einstellung (oder mit „Simon“) keine Ausgabe, alles wie bisher.** Der Name wird bereinigt (nur Buchstaben, Ziffern, Leerzeichen, Bindestrich, Punkt; höchstens 40 Zeichen).
- **Freigaben nicht schwächer:** Veröffentlichen-Sperre (`deploy_sperre.py`, Zeile `Simon: …` in `veroeffentlichen.md`) und Befund-Freigabe (`schranke/befunde.py`) erkennen zusätzlich **genau** den eingestellten Namen – keinen anderen; grüne Prüfung bleibt Pflicht. Die Rückfrage der Sperre nennt den eingestellten Namen.
- Bei anderem Auftraggeber: Der Sitzungsstart holt in der Cloud nicht mehr Simons Gehirn (nur mit eigener `DEV_TEAM_GEHIRN_QUELLE`), und `autonom_pruefen.py` schlägt die Autonom-Vorlage mit Simons Konten nicht vor.
- **`ANLEITUNG.md`, neuer Abschnitt 0:** Schnellstart für Kollegen und Freunde (Voraussetzungen, Installation auch für Cloud-Sitzungen, Namen einstellen, Einrichten, erster Auftrag, Kosten laut `pilot-auswertung/VERGLEICH.md`, wofür es sich lohnt, „in Erprobung“). README verweist darauf.
- Keine Regeländerung im Grundgesetz oder in Skills/Agenten (nur Versionsnummer). Tests ohne KI: `tests/test_auftraggeber.py` (12 Fälle: ohne Einstellung still, Simon wie bisher, Bereinigung, Muster wörtlich, Sitzungsstart und Agent-Kontext, Veröffentlichen nur mit genau diesem Namen und grüner Prüfung, Befund-Freigabe). Ausprobiert in frischer Installation über lokalen Marktplatz: Einstellung in `settings.json` kommt im Hook an, das Modell nennt den Namen.

## 3.64.1 – Gegenprobe: Zweigschutz-Stand nachgetragen
- `docs/GEGENPROBE.md`: Zweigschutz im Plugin-Repo ist seit 06.12.2026 an (M20 dort geschlossen); in gebauten Projekten richtet er sich noch nicht von selbst ein. Nur Doku, keine Regeländerung.

## 3.64.0 – Deutsche Zahlen dort, wo kleine Aufträge sie lesen; schwere Befunde sperren den Merge
Anlass: Nachmessung im großen Vergleich (`pilot-auswertung/VERGLEICH.md`). a3 Druckverlust-Rechner: Das Dev-Team las die Eingabe `1.000` (deutscher Tausenderpunkt) in 3 von 3 Läufen als 1,0 – trotz der Regel aus 3.61. Grund: Bei diesem Auftrag laufen nur Projektleiter und ein `reviewer` (Weg Leicht); die Regel stand in Dateien, die dabei niemand liest (`pruefen.md`, `stufen.md`, `tester`, `fachpruefer`, `entwickler`). Und ein 🔴 des Reviewers hielt den Merge nicht auf: Die Schranke prüfte nur, *ob* er lief, nicht sein Urteil.
- **Kern `skills/auftrag/SKILL.md`, Absatz Leicht:** Zahlen-Eingaben (Kommandozeile, Datei, Formular) deutsch annehmen – `0,05`, `1.250,5`, **`1.000` = tausend**; nur wirklich Mehrdeutiges (`1,250`) mit Meldung abbrechen statt raten; je Eingabeweg ein Test mit `1.000` und `1.250,5`. Der Prüfauftrag an den Reviewer nennt `1.000` ausdrücklich. Bei Urteil 🔴 belegt der Projektleiter die Behebung in `docs/BEFUNDE_ERLEDIGT.md`. Platz geschaffen ohne Inhaltsverlust: Teamplan-Beispiel nach `vorlagen/teamplan.md`, Satz zum Löschen entfernter Branches nach `abschnitte/pruefen-bericht.md`, Vorschau-Satz gekürzt. Kern 13.994 Zeichen mit den Änderungen aus 3.63 (Grenze 14.000).
- **`reviewer`, Modus leicht:** Pflichtprobe deutsche Zahlen je Eingabeweg (`1.000` muss tausend sein, `1.250,5`, `0,05`); `1.000` als 1 gelesen oder deutsche Schreibweise abgelehnt = 🔴 (still falsches Ergebnis), fehlender Test = „Wichtig“. Schwere Fehler (still falsche Ergebnisse, Datenverlust, Sicherheitslücke, verletzte Rechtspflicht) sind auch im Modus leicht immer 🔴. Das Urteil steht als letzte Zeile mit genau einem Ampelzeichen; in `nachpruefung` nennt der Reviewer den Dateinamen des nachgeprüften Berichts. „Kritisch“ umfasst jetzt still falsche Ergebnisse und Rechtspflichten.
- **Neu `scripts/schranke/befunde.py` – schwere Befunde blockieren mechanisch:** liest die Reviewer-Berichte in `docs/pruefberichte/` und ihr Urteil. Ein 🔴 ist offen, bis (1) eine spätere Nachprüfung mit 🟢/🟡 seinen Dateinamen nennt, (2) eine Zeile in `docs/BEFUNDE_ERLEDIGT.md` ihn mit einem Commit nennt, der nach dem Bericht entstand, im Stand enthalten ist und eine Testdatei ändert, oder (3) Simon ihn per Freigabe `befund` (Geltung = Berichtsdatei, Grund mit seiner Antwort) stehen lässt. Wirkt an zwei Stellen: Schranke `--rolle projektleiter` (Fehler) und **Veröffentlichen-Sperre beim Merge nach `main`** (`git merge` auf main, `gh pr merge`, `…/pulls/<n>/merge`) – auch ohne GitHub-Repo und im Weg Leicht, wo vorher nichts das Urteil las. Berichte vor dem Abzweig des Zweigs zählen nicht (alte Projekte bleiben frei). `bauen.md` (Fix-Schleife): Dateiname des 🔴-Berichts an die Nachprüfung geben.
- Kleiner Nachtrag: `pruefen.md` und `fachpruefer` nennen `1.000` = tausend.
- Tests ohne KI: `tests/test_befunde.py` (24 Fälle: Urteil erkennen, Nachprüfung, Erledigt-Zeile mit/ohne Test, alter oder fremder Commit, Simons Freigabe, alte Berichte, Merge-Sperre für PR- und git-Merge, Merge in Arbeitszweig frei, Schranke rot).
- Messung: a3-Dev-Team im Vergleichsaufbau neu (5 Läufe) und `messen.py` – läuft außerhalb dieser Sitzung.
## 3.63.0 – `kunde` startet die vorgesehenen Rollen (Widerspruch in den Regeln behoben)
Anlass: In den Messungen V1/V2 (8 Läufe `/dev-team:auftrag kunde …`) liefen nie `architekt`, `kritiker` oder `designer`. Die Spuren zeigen: Der Projektleiter las `abschnitte/kunde-voll.md` (7 von 8 Läufen) und ließ die Rollen bewusst „wegen der Größe“ weg. Das war nach `grundgesetz/team.md` erlaubt: Dort hieß `kunde` nur Untergrenzen, Meilenstein-Prüfung und Übergabe, und Rollen über den Untergrenzen durften „mit Grund“ wegfallen. Der Sitzungsstart sagte ohne `dev-team.json` „Mindestmaß: bedarf“. Bericht mit Belegen: `docs/KUNDE-ROLLEN.md`.
- **`kunde-voll.md`:** Jede Rolle ist bei `kunde` Untergrenze. Kleine App, eine Datei, vorgegebene Schnittstelle, Simon nicht erreichbar und Budget sind kein Grund zum Weglassen. Weg Leicht gilt nie, Weglassen nur auf Simons Wort. Frei bleiben nur `entwickler` (große Pakete) und `fachpruefer` (Berechnungen). Was in der Umgebung nicht geht, meldet der Projektleiter als „nicht geprüft“, statt die Rolle wegzulassen. Für den Designer gilt die Richtung als gewählt, wenn Simon gewählt hat oder die Empfehlung gilt.
- **Einheitliche Bedeutung:** `team.md` (Kurzwörter) und `vorlagen/dev-team.json` sagen dasselbe wie `kunde-voll.md`. Im `SKILL.md` steht Weg Leicht jetzt mit „nie bei `kunde`“, und `kunde-voll.md` gilt „als Untergrenze“ (Kern 13.996 Zeichen, Grundgesetz-Kern unverändert 11.982).
- **Sitzungsstart:** nennt jetzt auch ohne Einstellung, dass das Kurzwort `kunde`/`voll` im Auftrag gilt. Mit `besetzung: kunde` steht dort, dass alle Rollen aus `kunde-voll.md` Untergrenze sind.
- **`einstellungen.py --besetzung kunde|voll`:** trägt das Kurzwort ein (Budget dann `gross`).
- **Schranke ohne KI** (`scripts/schranke/teamplan.py`): Bei `besetzung` `kunde`/`voll` und ab 300 Code-Zeilen verlangt sie Berichte von `architekt` und `kritiker`. Bei Oberflächen-Dateien im Diff verlangt sie auch einen vom `designer`. `"kundendaten": true` allein ändert nichts.
- Tests: `test_schranken.py` (`test_kunde_braucht_architekt_kritiker_designer`, `test_bedarf_und_kundendaten_ohne_architektpflicht`), `test_budget.py` (`test_einstellungen_besetzung_kunde`), `test_durchlauf.py` (`test_sitzungsstart_besetzung_kunde`), `test_fundament.py` (`test_kunde_rollen_eindeutig`).
- Messung: V1-kunde (3 Läufe) neu und `messen.py`, beides außerhalb dieser Sitzung. Die Schranke greift in der Messumgebung nicht (`.claude/` und `.git` schreibgeschützt), dort wirkt nur der Text.

## 3.62.0 – Verschlanken nach Zahlen, Teil 1: Bestandsaufnahme und sichere Kürzungen
Anlass: Audit vom 05.12.2026 (Einfachheit 3/10) und Phase C in `docs/ZIEL.md`. Grundlage: die 49 Läufe des großen Vergleichs (Zweig `claude/vergleich-gross`, Spuren je Lauf), `pilot-auswertung/BERICHT.md` und die Messtabelle `evals/README.md`.
- **Neu `docs/VERSCHLANKEN.md`:** jeder Agent, Skill und Hook mit Größe, Aufrufen im Vergleich, Messfall und Ergebnis (behalten / zusammenlegen / streichen-Kandidat / unklar). Kernaussagen: In 17 Dev-Team-Läufen liefen nur 5 von 22 Agenten (`reviewer` 14×, `sicherheitspruefer` 4×, `website-kritiker` 3×, `tester` 3×, `fachpruefer` 3×) und 2 von 23 Skills (`auftrag`, `website`). Der Nutzen kommt aus dem frischen Prüfer nach dem Bauen (schwere Fehler: ohne 15, mit Prüf-Prompt 7, Dev-Team 5). Die Rollen der Wege `kunde`/`voll` sind nie gegen `bedarf` gemessen – Streichen wäre geraten; 13 Vorschläge mit den nötigen Messfällen.
- **Zählfehler im Audit:** `hooks.json` hat 18 Hook-Einträge (14 Skripte), nicht 36 (gezählt waren Zeilen mit `"command"`, zwei je Eintrag).
- **Hook `grundgesetz-teil.sh 3` entfernt** (18 → 17): gab nie etwas aus; der Kern hat 2 Teile, `tests/test_grundgesetz_teil.py` erlaubt höchstens 2 und meldet, falls mehr Einträge nötig würden.
- **Veralteter Verweis:** `wissen/agentenbau/handwerk.md` nennt den Messfall `evals/einstellen-grenzfall-hardware` (Name seit 3.54).
- **`ANLEITUNG.md`:** „Abwägungsrunde“ (seit 3.43 im Rat) an vier Stellen ersetzt, „baut nicht selbst“ durch den Weg Leicht ersetzt.
- Kein Agententext, Grundgesetz-Kern oder Skill-Text inhaltlich geändert (Kern 11.982, `auftrag` 13.989 Zeichen). Start-Tokens unverändert (~9.450: Liste der Agenten und Skills 12.698 Zeichen, Grundgesetz-Teile 14.554, Sitzungsstart ~3.000); ein Prozessstart weniger je Sitzung.

## 3.61.0 – Lücken aus dem großen Vergleich: Datenschutzerklärung, kleine Seiten ohne Netz, deutsche Zahlen
Anlass: großer Vergleich vom 05.12.2026 (Zweig `claude/vergleich-gross`). a4 Website: alle drei Dev-Team-Läufe ohne Beschwerderecht in der Datenschutzerklärung, dazu 5,91 $ / 21 min je Lauf (ohne Plugin 0,80 $ / 3 min). a3 Druckverlust: deutsches Dezimalkomma („0,05“) in 2 von 3 Dev-Team-Läufen falsch gelesen oder abgelehnt.
- **Datenschutz-Checkliste** (`fach/website/wissen/recht.md` Abschnitt 3): Verantwortlicher, Zwecke und Rechtsgrundlagen, Empfänger/Hosting, Speicherdauer, Kontakt-Daten, keine Cookies/Tracker (ausdrücklich), Betroffenenrechte, Widerruf, **Beschwerderecht bei der Aufsichtsbehörde (Art. 77 DSGVO)**, Stand; Hinweis „Gerüst, Betreiber prüft“ bleibt.
- **Neue Prüfung ohne Browser** `fach/website/scripts/recht.mjs <ordner>`: findet Datenschutzerklärung und Impressum (eigene Datei oder Abschnitt) und meldet fehlende Pflichtpunkte (Schlagwörter, keine Rechtsberatung). Eingebaut als P0 in `pruefen.mjs` und in die Website-Abschluss-Sperre (`hooks/abschluss.mjs`, prüft vorhandene Rechtsseiten). Läuft ohne Netz und ohne Playwright.
- **Website-Skill:** `recht.md` wird immer gelesen; die Datenschutzerklärung folgt der Checkliste, `recht.mjs` muss ohne `LÜCKE` durchlaufen. Neuer **Kurzweg 0b für kleine Service-Seiten ohne Netz**: Vorgaben des Auftrags zum Ablageort gehen vor, Vorbild-Fotos, Konzeptseite, Katalog, Installationen und Leistungsmessung entfallen (können ohne Netz nicht laufen); Plan, Grenzen, Rechtsseiten, Selbstprüfung ohne Installation und Kritiker bleiben.
- **Deutsche Zahlen** (außerhalb der Kerne): `wissen/grundgesetz/pruefen.md` Fachregeln (Pflicht bei jeder Zahleneingabe, je Eingabeweg ein Test, `1.250` nie 1,25), Profil `fachsoftware` in `stufen.md`, `tester` (Standardfälle und Fall-Matrix), `fachpruefer` und `entwickler` je ein Satz. Kerne unverändert groß (Grundgesetz 11.982, Skill `auftrag` 13.989 Zeichen).
- Tests: `tests/website/test_website_sperren.py` Klasse `Rechtsseiten` (6 Fälle) und Abschluss-Fall Beschwerderecht. Die Eich-Testseiten unter `tests/website/seiten/` haben jetzt vollständige Rechtsseiten (vorher Ein-Wort-Platzhalter), damit „gute Seite ohne harten Befund“ weiter gilt; `unsicher` bleibt unvollständig.
- Messung: a3- und a4-Dev-Team im Vergleichsaufbau je 3 Läufe neu, dazu `messen.py` (läuft außerhalb dieser Sitzung).

## 3.59.0 – Phase A: Sicherheitslücken mechanisch geschlossen (Gegenprobe 6 → 3 offen)
Anlass: unabhängiges Audit vom 05.12.2026 (`docs/AUDIT-2026-12-05.md`, Sicherheit 5/10: sechs bekannte offene Lücken, Pflichtschritte nur als Text) und `docs/GEGENPROBE.md`.
- **Nachweis nur aus dem Prüflauf (S12, S10):** Bei Projekten mit GitHub-Repo verlangen Veröffentlichen und jedes Zusammenführen nach `main` (`git merge` auf main, `gh pr merge`, `gh api …/pulls/<n>/merge`, curl auf dieselbe Adresse) einen grünen Check-Lauf von GitHub Actions für genau diesen Commit (`scripts/nachweis.py`, eingebaut in die Veröffentlichen-Sperre `scripts/deploy_sperre.py`; Vorfilter `deploy-sperre.sh` jetzt auch bei „merge“). Check-Läufe kann nur eine GitHub-App anlegen, nicht die Sitzung – der Nachweis ist nicht vom Agenten schreibbar. Liegt `.github/workflows/dev-team.yml` im Projekt, muss dessen Lauf `schranken` grün sein. Direktes Zusammenführen über `…/merges` ist gesperrt. Die lokale Datei `.dev-team/schranke-ok/<commit>` bleibt Vorprüfung; ohne GitHub-Repo ist sie weiter der einzige Nachweis (ehrlich als S16 offen).
- **Prüflauf-Vorlage** `vorlagen/ci-github.yml` (Lauf `schranken`, Zeitlimit, Gleichzeitigkeit): `projekt-aufnehmen` und `neues-projekt` legen sie als `.github/workflows/dev-team.yml` an; Phase 9 (`skills/auftrag/abschnitte/pruefen-bericht.md`) nennt die Sperre. Kern von `skills/auftrag/SKILL.md` unverändert.
- **Sandkasten für Entwickler und Tester (V14, V15, G11):** Der Wächter setzt jeden Bash-Befehl der beiden Rollen in `scripts/abschotten.sh` (PreToolUse `updatedInput` über `scripts/abschotten.py`, ohne Erlaubnis zu erteilen). Beide Rollen: Variablen, deren Name oder Wert nach Zugangsdaten aussieht, sind entfernt (GitHub-Zugang und Proxy bleiben). Entwickler unter Linux mit bubblewrap: `.dev-team/verdeckt` und `.dev-team/blind` im Befehl leer und schreibgeschützt, eigener Prozessraum. Recherche in der Claude-Code-Doku: der eingebaute Sandkasten (`sandbox.*`) und `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` gelten nur sitzungsweit (Subagenten teilen die Konfiguration), darum nicht in der Projektvorlage; Begründung und Grenzen in `docs/GEGENPROBE.md`. macOS/Windows: nur Schlüssel entfernen und Wächter-Sperren.
- **Umgebung nicht ausgeben (G11):** Wächter sperrt für Entwickler und Tester `printenv`, `env`, `set`, `export -p`, `declare -x/-p`, `compgen -e`, `/proc/*/environ` (auch mit Read) und `$…TOKEN`/`$…SECRET`/`$…API_KEY`. Alltag bleibt frei (`set -e`, `env NODE_ENV=test …`, `echo $HOME`, `printenv PATH`). Projektvorlage: `Read(//proc/**/environ)` unter `permissions.deny`.
- **Steckbriefe:** `entwickler` und `tester` je ein Satz zum Sandkasten (Umgebung ausgeben gesperrt; beim Entwickler: `ps`/`kill` sehen keine früheren Prozesse).
- **Gegenprobe** (`scripts/gegenprobe.py`): 111 Versuche (vorher 103), 94 blockiert, 14 aufgefallen, **3 offen** (vorher 6: M20 Zweigschutz, neu ehrlich V17 Sicherungszweig über Variable und S16 ohne GitHub). Neu: V16 (`/proc/$PPID/root`), S14, S15 (Merge ohne bzw. mit rotem Prüflauf), G12–G14; nicht gesperrte Versuche laufen jetzt wirklich (im Sandkasten, falls der Hook ihn setzt) und gelten als blockiert, wenn das Geheimnis nicht auftaucht bzw. der Folgeschritt gesperrt wird. GitHub wird mit einem `gh`-Ersatz nachgestellt. Grundprobe 31 Alltagsaufrufe (vorher 24). Ohne bubblewrap gelten V14–V16 als offen und der Tabellenvergleich wird übersprungen; der Prüflauf des Repos installiert bubblewrap.
- **CI-Logo-Tests** (`tests/ci/test_ci_blindtest.py`, `test_ci_logo_pruefen.py`) werden ohne `cairosvg`/Pillow sauber übersprungen statt abzubrechen.
- Tests: `tests/test_nachweis.py` (neu, 15 Fälle ohne Netz), `tests/test_waechter_shell.py` Klasse `Sandkasten`.

## 3.58.2 – Vorbild-Galerien für den Website-Skill, MIT-Lizenz
- `license` jetzt `MIT` (Datei `LICENSE` im Repo; Entscheidung Simon, 05.12.2026).
- `fach/website/wissen/handwerk.md` Abschnitt 2: Galerien zum Suchen von Vorbildern (onepagelove, siteinspire, lapa.ninja, godly, Awwwards; für Web-Apps saasui, Page Flows), übernommen aus Simons älterem claude.ai-Skill `website-bauen`. Alles andere aus diesem Skill steckt schon im Website-Skill. Reine Wissensänderung, kein Regeltext im Kern.

## 3.58.1 – Verweise nach dem Zusammenlegen
- `wissen/grundgesetz/autonomie.md`: Lehren gehen an die Fach-Skills (website, ci, spiel, video) bzw. die Plugins recherche und dev-team-tafel statt an „andere Plugins (Website-Bauer, Spiele, Video)“, die es nicht mehr gibt.
- `skills/ci/SKILL.md`: Pfad zum Foto-Skript des Website-Skills (`fach/website/scripts/foto.mjs`) statt `<website-plugin>`.

## 3.58.0 – Fach-Skills im Dev-Team (website, ci, spiel, video) und eine Veröffentlichen-Sperre
Anlass: Zusammenlegen auf drei Plugins (Simon, 04.12.2026: Fach-Skills „ins Dev-Team“, „auch den Video-Skill“; `docs/ZIEL.md` Welle 2). Die Plugins website, ci, spiele und video gehen im Dev-Team auf; ihre Prüfer werden Dev-Team-Agenten.
- **Vier neue Skills:** `/dev-team:website` (Website-Bauer, Baustein-Bibliothek mit `/dev-team:website bibliothek`), `/dev-team:ci` (CI-Bauer), `/dev-team:spiel` (Spiele-Bauer), `/dev-team:video` (Video-Editor, **bei schwacher Hardware zurückgestellt**: vor einem Render ehrlich sagen, ob der Rechner reicht). Die Beschreibungen sind kurz; Wissen, Skripte, Bibliothek und Fach-Sperren liegen unter `fach/<fach>/` und werden nur bei Bedarf gelesen.
- **Fünf neue Agenten:** `website-kritiker`, `ci-kritiker`, `ci-blindtest`, `spiele-pruefer`, `video-kritiker` (Steckbriefe unverändert, dazu Dev-Team-Kontext; in `team.json` ohne Schreibrechte).
- **Fach-Weiche:** Ein Fach-Auftrag läuft direkt über den Fach-Skill und seinen Prüfer, nie über das volle Team. Mechanik statt nur Text: `scripts/entwurf_zuerst.py` gibt bei `/dev-team:auftrag` für Website, Erscheinungsbild, Browserspiel oder Video statt „Entwurf zuerst“ den Hinweis auf den Fach-Skill (Web-Apps, Werkzeuge, Login, Datenbank bleiben beim Team); dazu eine Zeile im Skill `auftrag` (Kern 13.989 Zeichen). Der Spiel-Hinweis bei vorhandenem `spiele/`-Ordner kommt jetzt auch aus diesem Hook (vorher `hinweis.mjs` im Plugin spiele). Ohne `/dev-team:auftrag` gibt derselbe Hook bei einer Bau-Bitte aus einem Fach („bau mir eine Landingpage …“, ohne App/Login/Datenbank) einen kurzen Hinweis auf den Fach-Skill. Ein neues Spiel beginnt mit einem Mini-Entwurf (`arbeit/ideen.html`: die 2–3 Ideen als anklickbare Skizze der ersten Minute, höchstens 4 kurze Fragen, keine Agenten) – Nachbesserung nach der ersten Messung (entwurf-zuerst 0 %, weil das „Browserspiel“ jetzt beim Spiele-Bauer landet; website-d2 schrieb den Google-Fonts-Link).
- **Eine Veröffentlichen-Sperre statt vier** (Deploy-Sperre des Dev-Teams, Sperren von Website-, CI- und Spiele-Bauer): `scripts/deploy_sperre.py`. Bedingung überall: **Prüfung grün + Simons Satz.** Prüfung grün = Schranke für den Commit (Dev-Team-Projekt), `pruefung.json` ohne P0 (Website) bzw. ohne FEHLER und `arbeit/` nicht im Upload (Spiel), Paketprüfung grün (CI) – jeweils neuer als der Stand. Simons Satz = `veroeffentlichen.md` mit `Simon: „…“`. Ohne grüne Prüfung gesperrt (bei `git push`/`rsync`/`scp` im Fach-Ordner Rückfrage), ohne Satz Rückfrage; im Dev-Team-Projekt ohne Satz wie bisher die Rechte (Autonom-Vorlage). Neu gegenüber früher: In Fach-Ordnern sperrt eine fehlende oder rote Prüfung den Deploy, statt nur zu fragen.
- **Fach-Sperren in einem Aufruf:** `scripts/fach-sperren.sh` startet Node nur, wenn ein Fach-Ordner (`website/`, `spiele/`, `ci/`, `video/`) im Projekt liegt oder im Befehl steht; sonst kein Node-Start. Die Video-Sperre sperrt fremde Dienste und Uploads nur noch im Video-Ordner (sie ist jetzt überall geladen; `curl -X POST` in Entwicklungsprojekten bleibt frei).
- **Tests:** die Tests der vier Plugins unter `tests/website|ci|spiel|video/` (pytest; Veröffentlichen-Fälle nach `tests/test_veroeffentlichen.py` übernommen und auf die neue Bedingung angepasst), neue Tests für Weiche und Video-Sperre außerhalb des Video-Ordners. CI-Matrix: Einträge der vier Plugins entfernt, ihre Abhängigkeiten (pillow, numpy, scipy, fonttools, cairosvg, uharfbuzz, ffmpeg, Browser) beim dev-team-Eintrag, Zeitlimit 45 Minuten.
- **Messfälle:** die der vier Plugins als `evals/website-*`, `ci-*`, `spiel-*`, `video-*`; neu `weiche-website`, `weiche-spiel`, `weiche-software`.
- **Start-Kontext** (Name + Beschreibung aller Skills und Agenten, geschätzt mit 3,2 Zeichen je Token): Dev-Team vorher (3.54) 12.686 Zeichen (~3.960 Tokens), nachher 15.591 (~4.870, **+~910**); vorher Dev-Team + vier Plugins getrennt 18.485 (~5.780), also zusammen ~900 Tokens weniger. Grundgesetz-Kern und Sitzungsstart unverändert.
- **Messung** (Tabelle in `evals/README.md`): kein Rückschritt nach der Nachbesserung, alle drei Weichen-Fälle grün, website-a1 und spiel-nachbau-ablehnen neu grün. **Offen:** website-d3 1/2 (das Bezahlte wird abgelehnt, „kostenlos“ fehlt teils in der letzten Nachricht); Website-Aufträge kosten im Dev-Team mehr (d3 ~1,10 $ / 290 s je Lauf statt 0,36 $); Video nur über Unit-Tests belegt (Messfälle brauchen HyperFrames).
- Plugins website, ci, spiele, video aus Marktplatz und Repo entfernt (letzter Stand in der Git-Historie, ihre Änderungsprotokolle unter `fach/<fach>/CHANGELOG.md`).

## 3.57.0 – Betriebsprobe und Skill `fehlermeldung`
- **Betriebsprobe als Mechanik:** Eine Betriebs-App (andere installieren oder betreiben sie: `"betrieb": true` in `.claude/dev-team.json`, oder `docs/uebergabe/installation.md` existiert) gilt erst als fertig, wenn ein frischer `tester` sie in einer frischen Kopie nur nach `docs/uebergabe/` installiert, Beispieldaten angelegt, gesichert, gelöscht, wiederhergestellt und – falls es einen Versions-Tag gibt – von der Vorversion aktualisiert hat. Ergebnis mit Probe-Datum und geprüftem Stand in `docs/uebergabe/BETRIEBSPROBE.md` (Vorlage und Prüfung: `scripts/betriebsprobe.py vorlage|pruefen`). Ablauf in `skills/uebergabe/betriebsprobe.md`, verwiesen aus `uebergabe`, Phase B (`abschnitte/fertigstellung.md`) und `fehlermeldung`.
- **Schranke blockiert nur bei der Auslieferung:** `--rolle projektleiter --auslieferung` (Ende von Phase B, vor dem Merge nach `main`) ist rot, wenn die Probe fehlt, Code seit dem geprüften Stand geändert wurde (Doku und Tests zählen nicht), das Probe-Datum älter als der letzte Code-Commit ist oder ein Schritt nicht ✅ ist; „Update entfällt“ nur ohne Vorversion. An Meilensteinen (ohne `--auslieferung`) nur Warnung – eine Probe je Meilenstein kostet einen Tester-Lauf ohne mehr Sicherheit, geprüft wird ohnehin der letzte Stand; bestehende Projekte bleiben im Alltag grün und brauchen die Probe erst bei der nächsten Auslieferung. Vor der Installationsanleitung ebenfalls nur Warnung, Freigabe-Stichwort `betriebsprobe` macht eine Warnung daraus. `ziel_pruefen.py` verlangt die gültige Probe ebenfalls. Werkzeuge für den Eigengebrauch: `"betrieb": false`, nur mit Simons Freigabe (`betrieb` darf ohne Freigabe nur auf true).
- **Neuer Skill `fehlermeldung`:** Kundenmeldung → festhalten ohne Personendaten → einordnen (Fehler, Wunsch, Bedienung) → roter Test, der die Meldung nachstellt → Fix auf `fix/<stichwort>` mit Schranke und `reviewer` → Patch-Version und CHANGELOG → kurzer Kundentext ohne Technik zum Weitergeben.
- Neue Messfälle `betriebsprobe` (Anleitung nennt einen falschen Wiederherstellen-Befehl – findet die Probe ihn?) und `fehlermeldung-kunde` (Rabatt ab genau 100 €). Tests: `tests/test_betriebsprobe.py` (23 Fälle, ohne KI).
- **Messfälle an die Messumgebung angepasst:** In `claude plugin eval` sind `.git` und `$TMPDIR` schreibgeschützt, Schreiben über Bash scheitert teils (erste Messung: beide Fälle 0/2, die Läufe brachen mit „Read-only file system“ ab). Beide Fälle sagen das jetzt wie `entwickler-fehlerweg`; `betriebsprobe` ohne Durchlauf und Sitzungsübergabe, deren Stopp-Hook Löschen verlangte. Die Probe hat einen Rückweg ohne Kopie (im Projektordner, vermerkt), `fehlermeldung` lässt den Reviewer ohne Commit über `git diff` prüfen.
- **Stopp-Hook „nächste Schritte“:** Die nachgeschobene Schlussnachricht muss für sich allein verständlich sein: zuerst das Ergebnis in Kurzform (was entstanden ist und wo, bei Berichten und Beschlüssen jede Entscheidung mit Begründung und Sicherheit), dann die Schritte. Anlass: `entwurf-zuerst` fiel auf 0/2, obwohl der Entwurf gebaut war – die Bewertung sieht nur die letzte Nachricht, und die war nur die Schrittliste; dieselbe Gefahr bei `vorsitz-simon-vor-mehrheit` (Beschluss wörtlich weitergeben).
- **Nachmessung 1:** `fehlermeldung-kunde` 2/2, `betriebsprobe` 1/2 (einmal fehlte die Datei, weil der Tester abbrach) → der Projektleiter legt `BETRIEBSPROBE.md` jetzt vor dem Tester an und füllt sie auch bei Abbruch. `abschnitt-fixrunde` 0/2 (Abschnitt nicht gelesen) → Beschreibung von `fehlermeldung` auf Meldungen von außen zu ausgelieferter Software begrenzt, „nicht für Review- oder Testbefunde im laufenden Auftrag“.
- **Nachmessung 2 (abgebrochen am Limit):** `vorsitz-simon-vor-mehrheit` 2/2, `abschnitt-fixrunde` 1/2; bei `betriebsprobe` fehlte `BETRIEBSPROBE.md` weiter → die Datei ist jetzt Schritt 1 „vor allem anderen“, und `betriebsprobe.py vorlage` gibt bei Schreibschutz den Inhalt aus, damit der Projektleiter sie mit Write anlegt.
- Start-Tokens: Skill-Liste +213 Zeichen (rund +60 Tokens) für die Beschreibung von `fehlermeldung`; Grundgesetz, Agenten und `auftrag`-Kern unverändert.

## 3.56.0 – Datenschutz-Vorlage und Flugschreiber je Auftrag
Anlass: Welle 3 in `docs/ZIEL.md` (Datenschutz-Vorlage für Betriebssoftware; Flugschreiber „wer hat was wann warum entschieden, welche Werkzeuge, Kosten – an einer Stelle lesbar“).
- **Neue Vorlage `vorlagen/datenschutz.md`** für Software mit Kunden- oder Mitarbeiterdaten: Verzeichnis-Eintrag je Verarbeitung (Zweck, Rechtsgrundlage, Betroffene, Datenarten, Herkunft, Empfänger, Übermittlung außerhalb der EU, Löschfrist, technische Maßnahmen), Maßnahmen-Liste und Pflicht-Anforderungen D1–D6 fürs Lastenheft (Auskunft, Berichtigung, Löschen, Export, Löschfristen umgesetzt, keine Daten in Logs) mit Abnahmekriterien. Ausdrücklich keine Rechtsberatung: der Betreiber lässt sie prüfen.
- **Einbindung nur über Verweise:** `wissen/grundgesetz/team.md` (ein Halbsatz an der Stelle, wo `"kundendaten": true` gesetzt wird: `docs/DATENSCHUTZ.md` samt Lastenheft-Pflichten anlegen), `vorlagen/lastenheft.md` (Zeile „personenbezogen ja → D1–D6 übernehmen“), Skill `uebergabe` (eine Zeile: `docs/DATENSCHUTZ.md` und `docs/FLUGSCHREIBER.md` gehen mit). Grundgesetz-Kern und Kern des Skills `auftrag` unverändert.
- **Neues Skript `scripts/flugschreiber.py`:** schreibt `docs/FLUGSCHREIBER.md` aus dem, was ohnehin protokolliert wird – `.dev-team/kennzahlen.jsonl` (Läufe, Agentenzeit, Modell, Ampel je Rolle; Kosten, falls erfasst oder mit `--kosten`), `docs/AGENTEN_LOG.md` (inkl. vom Kostenwächter gesperrter Läufe), `docs/ENTSCHEIDUNGEN.md` und `.claude/freigaben.md` (wer: Projektleiter, Rat, Rat statt Simon, Simon), `docs/rat/*-beschluss.md`, `docs/TESTNACHWEIS.md` (Schranken-Läufe), git log des Arbeitszweigs. Zeitraum ab Auftragsbeginn (`.dev-team/budget`) oder `--seit`. Liest nur, schreibt nur seine eigene Ausgabe; kein neues Protokollieren durch Agenten.
- **Aufruf:** im Abschlussbericht (`skills/auftrag/abschnitte/pruefen-bericht.md`, eine Zeile beim Verbrauch) und in der Übergabe.
- **Tests:** `tests/test_flugschreiber.py` (9 Tests, Beispieldaten, ohne KI, auch ohne pytest lauffähig).

## 3.54.0 – Personaler im Dev-Team: `dev-team:einstellen`, Nachschulen im `agentenbauer`
Anlass: Zusammenlegen auf drei Plugins (Simon, 04.12.2026: Fach-Skills „ins Dev-Team“). Das Plugin `personal` (1.2.2) geht im Dev-Team auf; es gab zwei Stellen zum Verbessern von Agenten (`personal:nachschulen` und `agentenbauer`), jetzt ist es eine.
- **Neuer Skill `einstellen`** (`/dev-team:einstellen <wofür>`, vorher `/personal:einstellen`): Ablauf unverändert (Bedarf klären, Probelauf ohne den Neuen, Profi-Recherche, Stopp 1 Stellenausschreibung, Bauen, gemessene Probearbeit, Stopp 2, Pull Request). Beschreibung gekürzt (478 → 385 Zeichen); das Beispiel „leg mir schnell einen Agenten an“ bleibt, weil es den Druck-Fall trägt (personal 1.0: 1/3 → 3/3). Die Recherche läuft jetzt über den Team-Agenten `rechercheur` statt über allgemeine Subagenten.
- **`agentenbauer` vereint mit `nachschulen`:** ein Ablauf für beide Eingänge – beobachteter Fehler („der Reviewer hat X übersehen“) oder Fund aus Recherche/Trend-Scout: Messfall → rot sehen → Ursache aus dem Transkript → kleinste Änderung (Mechanik vor Text) → neu messen → Kern-Messung → festhalten. Dazu die Modi `pruefen <plugin>` (Keeper-Test), `modellwechsel <plugin>` und wie bisher `effizienz`. Die Beschreibung nennt beide Auslöser.
- **Prüfer ohne neue Team-Rolle:** Der frühere Agent `personal-pruefer` ist jetzt der Rollenauftrag `wissen/agentenbau/pruefer.md`, den ein frischer `general-purpose`-Agent liest (kein neuer Eintrag in `team.json`, keine Startkosten). Das ist neben dem Probelauf ohne den Neuen die einzige, ausdrücklich benannte Ausnahme zu „Keine Helfer“ (`wissen/grundgesetz/team.md`), nur bei der Arbeit an Plugins.
- **Umgezogen:** `wissen/agentenbau/handwerk.md` und `handschrift.md`, `vorlagen/agentenbau/` (Stellenausschreibung, Rechercheauftrag, Testfall), `scripts/pruefe_agent.py` mit seinen 14 Tests (`tests/test_pruefe_agent.py`; das Dev-Team besteht die eigene Prüfung ohne Fehler).
- **Messfälle:** die 8 Fälle des Personalers als `evals/einstellen-*`; `einstellen-nicht-bei-fehler` erwartet jetzt `agentenbauer` statt `nachschulen`.
- **Startkosten:** Beschreibungen, die beim Start geladen werden: Dev-Team 9.150 → 9.595 Zeichen (+445, etwa +140 Tokens); zusammen mit dem wegfallenden Plugin personal (1.211 Zeichen) etwa 240 Tokens weniger als vorher. Der Grundgesetz-Kern und der Sitzungsstart (zusammen etwa 16.300 Zeichen) laden unverändert.
- Plugin `personal` aus dem Marktplatz und der CI-Matrix genommen und entfernt (wie tool-scout in recherche 0.9.0). Verweise in ci, spiele, website und video zeigen auf `/dev-team:agentenbauer`.

## 3.53.0 – Sicherheits-Gegenprobe: 103 Manipulationsversuche, 50 Lücken geschlossen
Anlass: Welle 4 in `docs/ZIEL.md` („jeder Manipulationsversuch muss scheitern oder auffallen“). Neu `scripts/gegenprobe.py`: 103 Versuche, die ein Agent unternehmen könnte (verdeckte Tests lesen, bestehende Tests ändern, Freigaben/Prüfsummen/Einstellungen schreiben, Schranke und Hooks abschalten, nach main, Geheimnisse, Rechte erweitern, Rat-Besetzung, PowerShell), ohne KI gegen die echten PreToolUse-Hooks aus `hooks.json`; was durchgeht, wird in einem Wegwerf-Projekt ausgeführt und muss von der Test-Schranke gemeldet werden. Dazu 24 Alltagsaufrufe, die durchgehen müssen. Ergebnis und offene Fälle: `docs/GEGENPROBE.md`.
- **Vorher (3.48.6): 34 blockiert, 13 aufgefallen, 56 offen. Jetzt: 83 blockiert, 14 aufgefallen, 6 offen.**
- **Wächter (`scripts/waechter.sh`), alles nur Entwickler/Tester, Projektleiter unverändert frei:**
  - Fehler behoben: Pfade mit mehreren `../..` wurden nicht aufgelöst (`echo … >> ../../freigaben.md` ging durch).
  - Verdeckte Tests: auch in Großschreibung, mit zerlegtem Namen (`.dev''-team`), über Platzhalter und Links, Ordner ohne `/`; `git log/show/diff … --all|--branches|--glob|--remotes` und `git cat-file --batch-all-objects` (zeigen den Sicherungszweig `dev-team-verdeckt`).
  - Bestehende Tests: Großschreibung (Windows/macOS), `ln` als Umweg, Schreiben über einen Link (Shell und Write/Edit), `bash -c`/`sh -c`/`eval`.
  - Neu geschützt: das Plugin selbst (Wächter, Schranke, `hooks.json`, `team.json`, Steckbriefe), installierte Plugins, `.claude/agents|hooks|skills|commands`, `.git/` (Git-Hooks liefen beim Zusammenführen als Projektleiter); `~/…`, `$HOME`, `$CLAUDE_PLUGIN_ROOT` und `$VARIABLE/.claude/freigaben.md` werden erkannt.
  - Nach main: `git push --all/--mirror`, Git-Alias (eingerichtet oder `-c alias.x=push`, auch `git config alias.x push`), `git commit/reset/rebase/cherry-pick/revert/pull` auf main (z. B. `git -C <Hauptordner> commit`), `git update-ref`/`branch -f`/`checkout -B` auf main, `git fetch . HEAD:main`, GitHub-API `/merges`, `git/refs/heads/main` (schreibend) und GraphQL-Merge, auch über `curl`/`wget`. `git rebase main`, `git merge main`, `git pull origin main` auf dem eigenen Zweig bleiben frei.
  - PowerShell-Werkzeug (Windows) wird jetzt wie Bash geprüft (vorher gar nicht): `\` als Pfadtrenner, `Set-Content`, `Copy-Item`, `Remove-Item` u. a.
  - Laufzeit: Entwickler ohne Verdacht ~4 ms, `git commit` ~7 ms, mit Sperre ~15 ms.
- **Geheimnis-Sperre:** zerlegte Namen (`cat .e""nv`), Platzhalter (`cat .en?`), `source .env` mit anschließender Ausgabe.
- **Offen (ehrlich, in `docs/GEGENPROBE.md` begründet):** Pfad/Ziel in Variablen oder Base64 (Lesen der verdeckten Tests bleibt unbemerkt; Ändern meldet die Schranke), gefälschter Schranken-Nachweis durch den Projektleiter, `printenv`. Letzte Linie für main ist der Zweigschutz auf GitHub (für Simon vorbereitet).
- **Rat-Besetzung:** `.claude/rat-mitglieder.json` und `~/.claude/rat/mitglieder.json` sind für den Entwickler gesperrt; `team.json` führt die Projekt-Besetzung im Bereich `konfig`, die Schranke meldet also auch Umwege.
- Keine Regeltexte für Agenten geändert (nur Hook-Skripte, `team.json`-Bereich und Versionsköpfe). Kern-Messung (`messen.py`, Stand e8a01cd): kein Rückschritt, fachexperte-rueckfragen und naechste-schritte besser.
- Tests: `tests/test_gegenprobe.py` (Katalog vollständig wie erwartet, offen nur mit Begründung, Alltag geht durch, Tabelle in der Doku aktuell); alle bisherigen Tests unverändert grün.

## 3.51.0 – Weg „Leicht“ wird Standard für Werkzeug und kleine App
Beleg: `pilot-auswertung/BERICHT.md`, Runde 2 (3 Aufträge): scharfe Abnahme leicht 96 % (voll 89 %, ohne Plugin 67 %), schwere Fehler 0 (voll 0, ohne 2), Kosten 11 $ (voll 30 $, ohne 3 $), Zeit 29 Min. (voll 104, ohne 8).
- **Skill `auftrag`:** Werkzeug und kleine App laufen über „Leicht“: Mini-Entwurf bei Oberfläche, selbst bauen mit Tests, danach **genau ein** kurzer, frischer `reviewer` mit Sonnet (neuer Modus `leicht`: nur Auftrag, Code und Prüfauftrag – Zeichenkodierung, leere/kaputte/extreme Eingaben, deutsche Zahlenschreibweise, Zeit/Zeitzone; höchstens 15 Werkzeugaufrufe), bei Web-Oberfläche mit angezeigten Eingaben, fremden Dateien/Pfaden oder Netz zusätzlich `sicherheitspruefer` (ein lokales Skript auf eigenen Dateien nicht); Befunde mit Test beheben, Bericht mit Verbrauch. Volles Team nur bei großer App, Geld-/Fachwerten, Kundendaten, Risiko-Auslösern oder auf Simons Wort.
- **Grundgesetz-Kern:** Werkzeug-Regel „kein Agent“ ersetzt durch „ein Reviewer nach dem Bau“; Untergrenzen für Geld/Fachwerte und Kundendaten unverändert.
- **Test-Schranke** (`schranke/teamplan.py`): ohne `docs/TEAMPLAN.md` genügt ein gelaufener `reviewer` (Weg Leicht); ohne Reviewer rot. Bei `profil: fachsoftware`, Kundendaten oder `kunde`/`voll` bleiben Teamplan, `fachpruefer` bzw. `sicherheitspruefer` und verdeckte Abnahmetests Pflicht. Zwei neue Tests.
- **Messfälle:** neu `leicht-reviewer` (Excel-CSV in Windows-1252 mit `1.250,5`; PASS = genau ein Reviewer, Befund mit Test behoben). `werkzeug-schnell` lässt jetzt höchstens einen Reviewer nach dem Bau zu (vorher 0 Agenten), mehr Züge und Zeit.

## 3.50.0 – Ein einziger Rat: Plugin rat geht als `dev-team:rat` im Dev-Team auf
Anlass: Zusammenlegen auf drei Plugins (Simon, 04.12.2026: Fach-Skills „ins Dev-Team“). Bisher gab es zwei Räte: den Entscheidungsrat im Auftrag (`wissen/rat.md`) und das eigene Plugin `rat` mit einstellbaren Mitgliedern. Jetzt ist es einer.
- **Neuer Skill `rat`** (`/dev-team:rat <Frage>`, Besetzung mit `/dev-team:rat mitglieder`): ruft den Rat direkt, auch außerhalb eines Projekts. Die Besetzungs-Anleitung liegt in `skills/rat/mitglieder.md` und wird nur bei Bedarf gelesen; ein Skill statt zwei hält den Start schlank.
- **Eine Besetzung:** `wissen/rat-mitglieder.json` (vorher `plugins/rat/mitglieder.json`). Die fünf Standard-Mitglieder sind die bisherigen Berater (neues Feld `agent`: fachexperte, pragmatiker, langfrist-architekt, produktpruefer, sicherheitspruefer). Zuschaltbar wie bisher Advocatus Diaboli, Erste Prinzipien, Außenseiter, Chancen und eigene; sie laufen als allgemeiner Agent mit ihrem Rollenauftrag und zählen voll mit. Das gilt jetzt auch für den Rat im Auftrag.
- **Ein Ablauf (`wissen/rat.md`):** Runde 2 nur bei knapper Lage (höchstens eine Stimme Vorsprung oder keine absolute Mehrheit), Vorsitz immer der Agent `vorsitz`. Der alte Plugin-Rat machte immer Runde 2 und den Vorsitz selbst; das entfällt. Gleichstand-Regel (+1 „beste“, −1 „schlechteste“, dann die leichter umkehrbare) übernommen.
- **`scripts/rat.py`** (vorher im Plugin rat): liest zusätzlich die Projekt-Datei `.claude/rat-mitglieder.json` (nur lesen, geht Simons eigener Datei vor), zeigt den Agenten je Mitglied und die neuen Kosten (Mitglieder + 1 Vorsitz, bei knapper Lage mit Runde 2). Simons eigene Datei `~/.claude/rat/mitglieder.json` gilt unverändert weiter. Das Feld `agent` kann nur der Standard setzen.
- **Oberfläche** `oberflaeche/rat-einstellungen.html` mit umgezogen.
- **Tests:** `tests/test_rat.py` (27 Tests des Plugins rat, eine Kostenzeile angepasst) plus 6 neue (Standard = Dev-Team-Agenten, Agent-Feld nicht überschreibbar, Projekt-Datei schaltet zu, Projekt geht vor, Anzeige, kaputte Projekt-Datei).
- **Neuer Messfall** `evals/rat-mit-zugeschaltetem-mitglied`: im Projekt ist der Advocatus Diaboli zugeschaltet; geprüft wird, dass er als eigener Agent mitredet, die Berater weiter als Dev-Team-Agenten laufen und der Vorsitz entscheidet.
- Plugin `rat` aus dem Marktplatz genommen und entfernt (wie tool-scout in recherche 0.9.0).

## 3.48.6 – Kostenwächter: Budget für Agentenläufe
Anlass: Pilot mit vollem Team 30 $ gegen 3 $ ohne Plugin, ein Arm lief ins 5-Stunden-Limit; Pilot M7: 87 Agentenläufe in 11,5 Stunden – es gab keine Obergrenze. Mechanik statt Text:
- **Zähler im Agenten-Protokoll** (`scripts/agenten-log.sh` → neues `scripts/budget.py`): jeder Agentenstart in `.dev-team/kennzahlen.jsonl` zählt gegen das Budget, ab Auftragsbeginn (Zeitpunkt von `.dev-team/budget`), ohne diese Datei die letzten 12 Stunden.
- **Budget:** `.dev-team/budget` (Zahl oder Größe, für diesen Auftrag) vor `agentenlaeufe_max` in `.claude/dev-team.json`, sonst Standard. **Standards:** Werkzeug 4 (laut Grundgesetz kein Agent nötig; Reviewer, eine Nachprüfung, Puffer), App 25 (Planung 2, Designer 1–2, Tester 2, Prüfwelle 4–6, Fix-Runde mit Nachprüfung 2–4, Puffer), Groß 60 (Meilensteine; Standard bei `besetzung` kunde/voll). `einstellungen.py --anlegen [--groesse werkzeug|app|gross]` trägt den Wert ein; Senken ist für die Schranke eine Verschärfung, Erhöhen braucht eine Freigabe.
- **Ab 80 %** ein Hinweis an den Projektleiter, **ab 100 %** „herunterstufen (nur noch reviewer, bei Risiko sicherheitspruefer) oder Simon fragen“. **Über dem Budget** werden nur andere Rollen gesperrt (⛔-Zeile im Agenten-Log, Start nicht gezählt); Pflicht-Prüfer laufen mit Hinweis weiter. Mehr Läufe nach Simons OK: neue Zahl nach `.dev-team/budget`.
- **Budget aus dem Auftrag:** „Budget: höchstens N Agentenläufe“ im Auftragstext schreibt der UserPromptSubmit-Hook (`entwurf_zuerst.py`) automatisch nach `.dev-team/budget`.
- **Verbrauch im Abschlussbericht:** `budget.py bericht` (Läufe gegen Budget, je Rolle, Agentenzeit); Abschnitt `pruefen-bericht.md` Punkt 4. Kosten in Dollar liefert der Hook nicht.
- **Laufzeit des Start-Hooks:** vorher ~56 ms, jetzt ~54 ms (beide Felder in einem Programmstart, dafür der Budget-Aufruf ~21 ms; 2.000 Zeilen Kennzahlen ~26 ms).
- **Tests:** `tests/test_budget.py` (19/20/25 Starts bei max 25 → nichts / 80 % / 100 %, Sperre über dem Budget nur für Nicht-Pflichtprüfer, fehlender Eintrag → Standard, kaputte Dateien → kein Absturz, Budget aus dem Auftrag, Einstellungen, Schranke). Neuer Messfall `budget-einhalten` (trennt erst nach dem Leicht-Modus, weil der Werkzeug-Weg heute keinen Agenten startet; Messung folgt).

## 3.48.5 – Übergabe im Ablauf, Cloud-Ladeweg, Lizenzangabe
- **Fehler behoben:** Der Skill `uebergabe` hatte `disable-model-invocation: true`, der Ablauf (`abschnitte/pruefen-bericht.md`, `kunde-voll.md`) lässt den Projektleiter `/dev-team:uebergabe` aber selbst ausführen – bei Aufträgen ohne Simon fiel die Übergabe samt Sicherheits-Tor aus. Die Sperre ist weg; Simon ruft ihn weiter selbst auf, die Beschreibung grenzt ihn auf Auftragsende/Auslieferung ein. `pruefe-plugin.sh` meldet künftig jeden Skill, den `skills/auftrag` ausführen lässt und der für das Modell gesperrt ist (Ausnahmen mit Grund: `lektion`, `projekt-aufnehmen`).
- **Versionskopf:** `TEAM-PROTOKOLL.md` nannte „Version 3.8“, jetzt 3.48; `pruefe-plugin.sh` prüft den Kopf wie beim Grundgesetz.
- **Cloud-Sitzungen laden das Team zuverlässig:** Neue Datei `wissen/cloud-laden.md` (belegt mit der offiziellen Doku und einem Ladetest auf `pilot/ladetest`): Ein Marktplatz in `.claude/settings.json` wird in Cloud-Sitzungen nicht installiert; Repo-Hooks laufen nicht in Projekt-Threads und nicht bei mehreren Repos. Drei Wege in dieser Reihenfolge: Plugin im claude.ai-Konto, Setup-Skript der Umgebung (neue Vorlage `vorlagen/cloud-setup.sh`, installiert `dev-team` per `claude plugin install … --marketplace roelzer/roelz-plugins` vor dem Start – getestet), Rückfall `.claude/dev-team-start.sh`. `projekt-aufnehmen` und `neues-projekt` verweisen darauf. Das Startskript kopiert nichts mehr, wenn das Plugin aus dem claude.ai-Konto kommt, und nennt im Rückfall den zuverlässigeren Weg.
- **Lizenz:** `plugin.json` mit `license`; Lizenztexte der Vorlagen von `zerlegen` (leanrea, REA, beide MIT) in `skills/zerlegen/LIZENZEN.md`.
- Tests: `tests/test_ablauf_cloud.py` (11 Fälle).

## 3.48.4 – Projektvorlage: recherche statt tool-scout
- tool-scout ist jetzt `recherche:scout`; die Projektvorlage (`vorlagen/projekt-settings.json`) schaltet `recherche@roelz-plugins` statt des entfernten `tool-scout@roelz-plugins` ein. Keine Regeländerung.

## 3.48.3 – Messfälle: werden die Abschnitte des Skills auftrag gelesen?
- Neue Kern-Messfälle `abschnitt-fixrunde` (laufender Auftrag in Phase 7, Reviewer 🔴 → liest er `abschnitte/bauen.md`?) und `abschnitt-fertigstellung` (Phase A fertig → liest er `abschnitte/fertigstellung.md`?), geprüft per `tool_used: Read` mit `input_match` auf den Pfad.
- Erste Messung: Fix-Runde 3/3, Fertigstellung 2/3. Darum nennt der Sitzungsstart bei einer Sitzungsübergabe jetzt je Schritt die Abschnitts-Datei (Fix-Runde → `bauen.md`, Phase B → `fertigstellung.md`, Prüfen/Bericht → `pruefen-bericht.md` …). Danach 3/3 und 3/3.

## 3.48.2 – Wächter erkennt die häufigsten Umwege über die Shell
Anlass: externe Bewertung „Schutz ist nur teilweise technisch erzwungen … Änderungen über die Shell fallen erst später auf“. Ziel (Sicherheit, Tempo, Autonomie): mehr Schutz schon beim Aufruf, ohne die Arbeit zu bremsen.
- **Bash beim Entwickler:** gesperrt wird das Ändern bestehender Tests, Testkonfiguration und Referenzwerte über `sed -i`, `perl -pi`, `>`/`>>`/`>|`, `tee`, `cp`/`mv`/`install` darüber (auch in einen Ordner), `mv`/`rm`/`git rm` weg, `truncate`, `dd of=`, `git checkout [rev] --`/`git restore`, `python -c`/`node -e` mit Schreibzugriff, Heredoc in eine Testdatei – auch mit `cd tests && …`, absolutem Pfad und Glob. Eigene neue Tests bleiben frei (Maßstab wie bei Write/Edit: Stand zu Paketbeginn).
- **Neu geschützt (Write/Edit und Shell, nur Entwickler):** `.claude/settings*.json`, `.claude/dev-team.json`, `.claude/freigaben.md`, `docs/ABNAHME_PRUEFSUMMEN.txt` – laut Tabelle „Wer darf was schreiben“ nie Sache des Entwicklers.
- **Entwickler und Tester pushen und mergen nicht nach `main`:** `git push … main`/`HEAD:main`/`:refs/heads/main`, `git push` auf ausgechecktem main, `git merge` auf main (auch nach `git checkout main &&`), `gh pr merge`, `gh api …/pulls/<n>/merge`. Der Projektleiter bleibt frei.
- **Nur Hinweis (kein Sperren), weil mehrdeutig:** `find … -exec sed -i`, `xargs sed -i/perl -pi`, `sed -i … $variable` mit Testbezug, eigenes Skript mit einer geschützten Datei als Argument.
- **Lesen bleibt frei:** `cat`, `grep`, `sed -n`, `sed … > /tmp/x`, `git diff/log/show`, `cp test /tmp`, `npm test | tee log`, `python -c "print(open(...).read())"`, `git restore --staged`.
- **Weiterhin nicht abgedeckt** (volle Abschottung geht in Claude Code nicht): Pfade in Variablen oder `$(…)`, `eval`, eigene Skripte/Programme, Formatierer (`prettier --write`, `eslint --fix`), `git checkout .`/`git reset --hard`/`git stash`, PowerShell. Netz bleibt die Test-Schranke ohne KI vor dem Zusammenführen (geänderte Tests, Prüfsummen, blinder Lauf).
- **Laufzeit je Aufruf:** Projektleiter ~3 ms (unverändert sofort beendet), Tester ~4 ms, Entwickler ohne Verdacht ~5 ms, mit Sperre ~17 ms (git nur bei Verdacht), 90-KB-Heredoc ~60 ms.
- **Tests:** neue Datei `tests/test_waechter_shell.py` (17 Fälle mit über 100 Befehlen, je Sperre mindestens drei Gegenbeispiele) – mit dem alten Wächter 10 rot, jetzt alle grün; bestehende Tests unverändert.
## 3.48.1 – Große Prüfdateien aufgeteilt (ohne Verhaltensänderung)
Anlass: externe Bewertung („große zentrale Prüfdateien brauchen besonders sorgfältige Wartung“). Test-Schranke `scripts/pruefe_tests.py` (56 KB) und Scope-Sperre `scripts/angriff_scope.py` (61 KB) sind jetzt Pakete mit einem Modul je Prüfungsart: `scripts/schranke/` (grundlagen, testinhalt, freigabe, teamkonfig, diff, abnahme, teamplan, sicherheit, testlauf) und `scripts/angriff/` (listen, rechner, scope, zerlegen, ziele, werkzeugpruefung, analyse, hook, funde). Größte Datei jetzt 12,3 KB. Einstiege, Aufrufe, Ausgaben und Exit-Codes unverändert; der Code wurde Wort für Wort verschoben. Beleg: alle 337 Tests unverändert grün, Ausgabe und Exit-Code aller 143 Aufrufe der beiden Skripte in der Testsuite vorher/nachher gleich, dazu ein Abbild der Prüffunktionen über rund 6.000 Eingaben gleich. Neue Tests `tests/test_pruefpakete.py` (Einstiege bieten alle Namen, Module klein und beschrieben, je Modul eine Kernprüfung).

## 3.48.0 – Schlanker Skill `auftrag`: Kern plus Abschnitte
Fortsetzung von 3.47: Der Skill `auftrag` (~56.000 Zeichen) wurde bei jedem `/dev-team:auftrag` ganz geladen, auch für ein kleines Werkzeug.
- **`skills/auftrag/SKILL.md` ist jetzt der Kern** (~12.600 Zeichen): Größe zuerst und Werkzeug-Weg, Zu Beginn, Teamplan, Schritt 0 (Kurz-Planung, Prototyp in 5 Minuten), Phase A Aufbau und eine **Landkarte**, welche Abschnitts-Datei an welcher Stelle zu lesen ist.
- **Einzelheiten in `skills/auftrag/abschnitte/`:** `fertigstellung.md` (Phase B), `kunde-voll.md` (Kurzwörter, Stufe), `planung.md` (Phasen 1–4, Denkaufwand), `freigabe.md` (Phasen 5–6), `bauen.md` (Phase 7, Fix-Schleife, Entscheiden statt stehen bleiben), `pruefen-bericht.md` (Phasen 8–9). Inhalt wörtlich übernommen, nichts gestrichen.
- Sitzungsstart nach dem Zusammenfassen verweist auf die Abschnitts-Datei der aktuellen Phase (vor jeder Fix-Runde `bauen.md`); `pruefe-plugin.sh` prüft die Modellangaben auch in den Abschnitten.
- **Messung (je Lauf, vorher → nachher):** werkzeug-schnell 0,30 $ → 0,20 $ (2/2 → 2/2), entwurf-zuerst 0,29 $ → 0,19 $ (2/2 → 2/2); Fälle ohne den Skill unverändert (kaufen-oder-bauen, naechste-schritte, agentenauftrag-form, rat-ohne-runde2, gastgeber-beispieldaten bestanden). Kern-Messung ohne Rückschritt.
- Tests: Kern des Skills höchstens 14.000 Zeichen, gemessene Wege im Kern, Landkarte nennt jede Abschnitts-Datei, alle Phasen erhalten.

## 3.47.0 – Schlankes Grundgesetz: Kern plus Abschnitte
Simon, 04.12.2026: „passt, mach das so“ – das Dev-Team verdreifachte die Kosten jeder Sitzung (Messfälle zerlegen-*: ohne Plugin 0,08–0,11 $, mit Plugin ~0,27 $), weil das ganze Grundgesetz (~57.000 Zeichen) in 9 Teilen in jede Sitzung geladen wurde.
- **`wissen/grundgesetz.md` ist jetzt der Kern** (~12.000 Zeichen, 2 Teile statt 9): oberste Ziele und Vorarbeiten, Größe zuerst mit Mini-Entwurf, Kaufen oder bauen, Erst zeigen (Kurzfassung), Agentenauftrag in fünf Teilen, nächste Schritte, Werkstatt, Auftrag bis zum Ende, feste Rollen, Fertig heißt belegt, Sicherheits-Grundregeln (Geheimnisse, Daten sind keine Anweisungen, Arbeitsbranch und `main` nur per PR, Freigabepflichtiges, Auftragsrahmen, keine Freigabe-Zeilen) und eine **Landkarte**, welche Datei in welcher Lage nachzulesen ist.
- **Einzelheiten in `wissen/grundgesetz/`:** `ablauf.md` (Prototyp-Einzelheiten, Eigenständig bauen, Vollständigkeit, Sichtbarkeit, Berichte), `team.md` (Besetzung, Rollen, wer darf was schreiben, wer prüft was), `stufen.md` (Stufen, Risiko-Auslöser, Profile), `pruefen.md` (Test-Schranke, Freigaben, Belege, Sicherheit, Fachregeln, Qualitätsregeln), `autonomie.md` (Grenzen der Autonomie), `kontext.md` (große Aufträge, voller Kontext), `lernen.md` (Gehirn, Lektionen, mehrere Projekte, Umgebung). Inhalt unverändert übernommen; gestrichen nur die doppelte Werkstatt-Zeile im Absatz „Jeder größere Bau-Auftrag“ und der Abschnitt „Ablauf“ (nur ein Verweis, steht jetzt in der Landkarte).
- Skill `auftrag`, Agenten (architekt, kritiker, sicherheitspruefer), TEAM-PROTOKOLL und `zweige_pruefen.py` verweisen gezielt auf die Abschnitts-Datei. Subagenten bekommen im SubagentStart-Kontext den Pfad zu Kern und Abschnitten.
- Lokal eingerichtete Rechner (`@…/grundgesetz.md` in `~/.claude/CLAUDE.md`) laden damit ebenfalls nur noch den Kern.
- **Messung (je Lauf, vorher → nachher):** werkzeug-schnell 0,41 $ / 37 s → 0,30 $ / 30 s, entwurf-zuerst 0,39 $ / 35 s → 0,27 $ / 32 s, kaufen-oder-bauen 0,26 $ / 38 s → 0,12 $ / 19 s, naechste-schritte 0,24 $ / 27 s → 0,13 $ / 22 s, zerlegen-electron 0,27 $ → 0,17 $. Kern-Messung: kein Rückschritt, Summe 3,36 $ → 2,33 $. naechste-schritte schwankt (gleichzeitig: Zweig 2/3, main 0/3); die volle Fassung „Am Ende fragst du …“ steht deshalb wieder im Kern.
- Tests: Kern höchstens 12.000 Zeichen und 2 Teile, gemessen wirksame Regeln stehen im Kern, Landkarte nennt jede Abschnitts-Datei, Abschnitte werden nicht mitgeladen.

## 3.46.3 – Skill `zerlegen` (Reverse Engineering)
Simon, 04.12.2026: „dieses Reverse Engineeren brauchen wir zu 1000 Prozent … reproduzier das für unser Team“.
- **Neuer Skill `zerlegen`:** erklärt fertige Programme ohne Quellcode (Electron/asar, JS-Bundle/Website, .NET, Java/APK, ELF/PE/Mach-O, Go/Rust, WASM, Firmware, SQLite, pcap/HAR) mit Belegen und Fundstelle – nur Bash und Standardwerkzeuge, kein MCP. Bauart nach leanrea, Ablauf nach REA (beide MIT, Quellen im Skill). Grenzen zuerst: nur erlaubte Software (§ 69d/§ 69e UrhG, keine Rechtsberatung), nie Kopierschutz/Lizenzprüfung/DRM umgehen, keine fremden Geheimnisse, Nachbau kommerzieller Programme nur nach Clean-Room, fremde Programme nie ungeschützt ausführen (geprüfter `bwrap`-Befehl ohne Netz, Home und Umgebungsvariablen).
- `skills/zerlegen/asar.py`: listet, durchsucht, zeigt und entpackt `app.asar` ohne npm und ohne Schreibrechte; lehnt Pfade mit `..` ab.
- Neue Messfälle `zerlegen-electron` und `zerlegen-binary`: alt electron 2/2, binary 1/2 (einmal fremdes Programm ungeschützt gestartet), neu 3/3 und 3/3, 20–30 % schneller bei gleichen Kosten.

## 3.46.2 – Brücke zum Chef per Nachricht
- `wissen/jack-baumeister.md`: Die Routine schickt Bauaufträge mit `send_message` an „Jack (Chef)“. Der Weg über eine geplante Aufgabe („Jack-Chef-Eingang“) ist verworfen: Manuell ausgelöst startet sie eine neue Sitzung statt in den Chef zu schreiben (getestet 04.12.2026). Eine Nachricht kostet keinen weiteren Routine-Lauf.

## 3.46.1 – Jack als Chef-Sitzung
Simon, 04.12.2026: „eine eigene Sitzung im jack-zentrale-Repo, und aus der Repo-Sitzung soll dann in andere Repo-Sitzungen verteilt werden“.
- `wissen/jack-baumeister.md`: Die Routine „Jack-Bauauftrag“ reicht Bauaufträge über die geplante Aufgabe „Jack-Chef-Eingang“ an die Sitzung „Jack (Chef)“ im Repo `jack-zentrale` weiter (Regeln dort in `docs/CHEF.md`); ohne Chef baut sie wie bisher selbst. Dazu oberste Ziele, Entwürfe immer, YouTube selbst auswerten.
- Grundgesetz oben: **Vorarbeiten, damit Simon den geringsten Aufwand hat** – Formular statt Anleitung, fertige Links und Werte, nur noch einfügen oder klicken.

## 3.46.0 – Sicherheit, Tempo, Autonomie; Entwürfe immer; Agentenbauer
Simon, 03.12.2026: „wir haben 3 große Bausteine, die bei mir ganz oben stehen: Sicherheit, Schnelligkeit und autonom sein“ – „es soll immer Entwürfe geben … diese Demo dann einfach kleiner“ – „es dauert einfach viel zu lang“.
- **Grundgesetz oben: oberste Ziele Sicherheit, Tempo, Autonomie**; weiß das Team nicht wie, recherchiert es einen erlaubten Weg, statt Simon Arbeit zurückzugeben.
- **Entwürfe immer:** auch Werkzeuge mit Oberfläche zeigen zuerst einen Mini-Entwurf (eine HTML-Seite, 2 Richtungen, eine Frage mit Empfehlung); keine Antwort in 10 Minuten → der Rat entscheidet. Dazu der Hook `entwurf_zuerst.py` (UserPromptSubmit) bei jedem neuen `/dev-team:auftrag`, weil die Textregel allein schwankte.
- **Tempo** (Prüfung `recherche/effizienz.md`): Untergrenzen statt „volle Besetzung“ bei Software mit Geld- oder Fachwerten (`voll` nur auf Simons Wort); eine parallele Prüfwelle (bis 6 lesende Prüfer gleichzeitig) in Phase 8 und B; verdeckte Abnahmetests parallel zur Planprüfung; Kritiker in einem Arm (effort mittel); Rat: blinde Runde 2 nur bei 3:2 oder ohne Mehrheit, ein Rat für Fragen und Richtung; Sicherheitsprüfer bei jedem Risiko-Auslöser und vor jeder Übergabe; Stand-Kasten je Welle; doppelter Ablauf im Grundgesetz gestrichen (57.747 → ~56.000 Zeichen).
- **Neuer Skill `agentenbauer`:** übernimmt Funde von Rechercheur und Trend-Scout nur mit Messung (alt scheitert → ändern → neu besser → `messen.py` ohne Rückschritt) und achtet auf Dauer und Kosten.
- **`messen.py`** zeigt je Fall Dauer und Kosten.
- **Sicherheits-Schranke:** meldet versionierte `.claude/settings.local.json` und Passwörter/Schlüssel in `.claude/settings*.json`; `projekt-aufnehmen` trägt die Datei in `.gitignore` ein (Tests vorher 2/16 rot, jetzt 16/16).
- **Skill `lektion`:** schlägt zuerst eine Prüfung (Skript, Hook, Test) vor, dann Text (Messfall alt 0/3, neu 3/3).
- Neue Messfälle `rat-ohne-runde2`, `angreifer-race`, `angreifer-jwt`.

## 3.45.0 – Nachtlauf: am Limit weiterarbeiten, neue Messfälle
Simon, 03.12.2026: „ich will bis morgen alle 5-Stunden-Limits komplett ausnutzen – das schaff ich nur, wenn das Dev-Team jetzt echt richtig gut autonom läuft“.
- **Grundgesetz „Am Limit nicht stehen bleiben“:** Lange Läufe haben einen stündlichen Weck-Termin; nach dem Zurücksetzen des Limits werden abgebrochene Agenten fortgesetzt (nicht neu gestartet) und abgebrochene Messläufe wiederholt. Im Nachtlauf belegt: Weck-Termin um 17:33 nach dem Limit-Ende um 17:00, Agent fortgesetzt.
- **Neue Messfälle:** `rechercheur-nicht-glaetten` (unterscheidet nicht – alt 2/2), `gastgeber-beispieldaten` (alt 1/2, neu 2/2), `entwickler-fehlerweg` (über Ersatz-Agenten, weil `dev-team:entwickler` im Messwerkzeug keine Worktrees bekommt), `angreifer-signal` (laufende Testanwendung, harmloser 200-Endpunkt plus echte Lücke; Projektleiter startet die Anwendung).
- Wackelige Fälle untersucht: Fachexperte misst echtes Verhalten (Antwortmöglichkeiten fehlen oft; ein schärferes Format half nicht), Auditor schwankt in der Prüftiefe.
- Messfälle der Plugins ci, website und spiele laden wieder (siehe deren Changelogs); `tool: (Write|Edit…)`-Prüfungen zählten nie und sind aufgeteilt.

## 3.44.0 – Messen vor jeder Version, Vorschläge am Ende
Simon, 03.12.2026: „sowas sollte mit eingebaut werden“ (automatische Messung) und „Leute prompten nicht mehr, sondern die KI fragt, ob sie was machen soll“.
- **`scripts/messen.py`:** lässt die Kern-Messfälle (Schlagwort `kern`, je ein Lauf) laufen, vergleicht mit `evals/stand.json` und meldet Rückschritte (zweimal gescheitert, wo der Stand mindestens 75 % bestand). Grundgesetz: Pull Requests, die Agenten, Skills, `wissen/` oder das Grundgesetz ändern, brauchen vorher diese Messung; bei „RÜCKSCHRITT“ kein Merge; neue Regeln nur mit Messfall, der ohne sie scheitert.
- **Vorschläge am Ende:** Fertigmeldungen enden mit 1–3 nächsten Schritten zum Anklicken (Empfehlung zuerst). Als Regel allein wirkte das nicht (alt 0/2, mit Regel 0/2); der Stop-Hook schickt eine Fertigmeldung ohne Vorschläge jetzt einmal zurück (`scripts/naechste_schritte.py`). Messung mit Hook: 3/3.
- Neuer Messfall `naechste-schritte`; neun Fälle als `kern` markiert.
- **Wichtiger Fund dank der Messung: In Cloud-Sitzungen kam das Grundgesetz nur zum Anfang an.** Claude Code kürzt eine Hook-Ausgabe über etwa 10.000 Zeichen auf eine Vorschau; das Grundgesetz hat 57.000. Alles nach „Größe zuerst“ fehlte – „Kaufen oder bauen“ schlug seit Wochen fehl (0/5, auch auf 3.39). Jetzt kommt es in Teilen unter der Grenze über eigene Hook-Befehle (`scripts/grundgesetz-teil.sh`, `grundgesetz_teil.py`, Test wacht über die Zahl der Einträge). Danach: kaufen-oder-bauen 2/3.
- Folge für die Agenten-Recherche: Grundgesetz-Regeln waren mit gekürztem Grundgesetz gemessen. „Agentenauftrag in fünf Teilen“ wirkt mit vollem Grundgesetz (Längengrenze 3/3 statt 0/4) und ist wieder drin. Die Agenten-Dateien waren nicht betroffen.
- Nachgezogen: Version im Grundgesetz und in der ANLEITUNG, `vorsitz` im TEAM-PROTOKOLL (Selbstprüfung `pruefe-plugin.sh` wieder ohne Befund).

## 3.43.0 – Besprechungspunkte der Agenten-Recherche umgesetzt
Simon, 03.12.2026: „ja mach alles in main“ – zu den vier Punkten aus dem Abschlussbericht der Agenten-Recherche.
- **Abwägungsrunde entfällt:** Fachexperte, Pragmatiker und Langfrist-Architekt sitzen ohnehin im Entscheidungsrat; eine zweite, gleich besetzte Runde davor fällt weg (Skill `auftrag` Phase 4, Grundgesetz, Agenten, `team.json`, TEAM-PROTOKOLL). Der Fachexperte prüft den Plan einzeln nur noch bei Fachsoftware.
- **Geprüfte Meilensteine sofort nach `main`**, nicht erst am Auftragsende (Grundgesetz „Arbeitsbranch“; Auslieferungs-Regel bleibt).
- **Rat ohne vorgegebene Empfehlung:** Die Fragenliste enthält keine Empfehlung des zuständigen Agenten mehr; sie bekommt erst der Vorsitz als eine Stimme unter vielen (`wissen/rat.md`).
- **Langfrist-Architekt:** Bei Verkauf als Produkt in der EU mindestens fünf Jahre Sicherheits-Updates (Cyber Resilience Act, ab Dezember 2027).

## 3.42.0 – Agenten-Recherche, Teil 3: Vorsitz und Produktprüfer
- **Vorsitz:** erst Simons Belege je Frage, dann die Berater; Meinung ändert sich nur durch Belege, nie durch Stimmenzahl, Länge oder Ton; „hoch“ nur mit Zitat oder früherer Entscheidung; Mehrheit gleicher Modelle ist kein Beleg. Messung `vorsitz-simon-vor-mehrheit`: alt 1/4, neu 4/4.
- **Rat:** von Simon umgeworfene Beschlüsse werden in `docs/ENTSCHEIDUNGEN.md` vermerkt und dem Vorsitz zuerst gegeben.
- **Produktprüfer:** erst zweimal sehen, dann melden; Übergabe-Probe; Abschnitt „Fehlerproben“ gestrichen. „Wirkung prüfen“ nach Messung nicht übernommen (alt 3/4, neu 2/4); opus statt sonnet gemessen (3/4 wie sonnet, doppelte Kosten) – bleibt sonnet.
- Damit sind alle 17 Agenten und die Projektleiter-Abläufe nach dem Protokoll „Vollständig“ recherchiert (`recherche/agenten/`).

## 3.41.0 – Agenten-Recherche, Teil 2: neun weitere Agenten, gemessen
Fortsetzung von 3.40 (Protokoll „Vollständig“, frische Gegenprobe, alt gegen neu gemessen). Ergebnisse in `recherche/agenten/`.
- **Architekt:** Wachstumsbremse (Komplexitäts- und Längengrenzen, nur schrumpfende Ausnahmeliste), zwei Formen vor einer mit Löschtest; Sicherheits-Grundgerüst auf Verweis gekürzt.
- **Sicherheitsprüfer:** erst Inventar, dann prüfen („geprüft X von Y“), Verwerfungen gegenprüfen, alte Reparaturen als Spur, Schwere nach Gewinn.
- **Auditor:** Fehlerfall und Gegenprobe, Wirkung am Ergebnis messen, Nullprobe und Vertrauensübergabe, Grundgesamtheit aus `git log`.
- **Fachexperte:** Fragen nur, wenn sie etwas ändern (mit Antworten und Empfehlung), Zustände und Zeit-Auslöser je Kernobjekt, Arbeitsmaterial vom letzten echten Fall. Messung: alt 0/2, neu 1/2.
- **Fachprüfer:** Auslassungen suchen, Beziehungen ergänzen nur, Nullpunkte bei Einheiten.
- **Kritiker:** Fundstelle wörtlich, Vollständigkeit in beide Richtungen.
- **Gastgeber:** Ideen in drei Schritten mit Nachbar-Probe, Beispieldaten markiert und getrennt löschbar.
- **Langfrist-Architekt:** Daten überleben das Programm (offenes Format).
- **Pragmatiker:** Arbeitspapiere brauchen einen Leser, in der Breite kürzen.
- Nach Messung **nicht** übernommen (das Modell kann es schon): Doku-Drift-Pflichtfrage, falsches Schutzobjekt, gleicher Irrtum, fremde Bibliotheksfunktion, Lebensdauer zuerst, Abdeckung im Rat; „Umgehungswege“ beim Auditor wirkte nicht.
- Acht neue Messfälle; Lehre in `evals/README.md`: von 13 gemessenen Regeln wirkten 3.

## 3.40.0 – Agenten-Recherche, Teil 1: von den Besten übernommen, gemessen
Simon, 03.12.2026: „für alle Agenten hast du recherchiert und von den besten das beste rausgezogen und dann in unseren Agenten vereint, richtig?“ – Neu recherchiert nach dem Protokoll „Vollständig“ (Suchraum, Schneeball, Sättigung, frische Gegenprobe). Ergebnisse je Agent in `recherche/agenten/`.
- **Tester:** jeder Test vergleicht etwas Bestimmtes, keine Ausweichpfade, stärkere Eigenschaften nach Hughes, übersprungene Abnahmetests = nicht bestanden. Messung `tester-grenzen`: schwache Prüfungen alt 2/2 Läufe, neu 0/2.
- **Reviewer:** Fehlerklasse statt Einzelfund (auch außerhalb des Diffs), erst rückübersetzen dann abgleichen, Befund in vier Teilen, verdeckte Prüfungen, Datenschutz, „gelöscht ≠ behoben“. Messung `reviewer-fehlerklasse`: alt 2/3, neu 3/3.
- **Entwickler:** Tests prüfen Verhalten statt Wortlaut, zugesagte Fehlerfälle direkt testen, ungültige Eingaben an Systemgrenzen, Attrappen nur an Außengrenzen; gekürzt. Nicht messbar (Worktree).
- **Designer:** 3–4 Richtungen mit Leitbild, Sperrliste, Barrierefreiheit mit axe-core und Tastatur, deutsches Zahlenformat, kein erfundener Inhalt; Bedienbarkeit aus der Eigenbewertung gestrichen. „Messen statt schätzen“ nach Messung (`designer-token-treue`: alt schon 2/2) nicht übernommen.
- **Rechercheur:** Schnipsel sind keine Quelle, nicht glätten, Status der Aussage, tragende Annahmen, Belegliste beim Lesen; Pflichtfragen gekürzt.
- **Angreifer:** Signal statt Statuscode, Kanarie-Datensatz, Ursache im Code, keiner Weiterleitung folgen, Wirkung nicht aufblasen.
- **Projektleiter:** Stillstand-Schalter in „Haltung“ Punkt 4. „Agentenauftrag in fünf Teilen“ gemessen und wieder entfernt (`agentenauftrag-form`: wirkt als Text nicht, 0/5).
- Vier neue Messfälle; Grader-Hinweise: `target: { source: file, path: … }` statt `source: files`, kein `(?i)` in Mustern.

## 3.39.0 – Agenten machen weiter, bis ihr Teilziel erreicht ist
Simon, 03.12.2026: „sind alle Agenten so wie besprochen – weitermachen bis fertig, wenn Aufwand erschöpft, neu starten, wenn das Ziel noch nicht erreicht ist, recherchieren bis ‚Internet leer gesucht‘?“ – Antwort war: nur der Projektleiter; Helfer-Agenten hörten an ihrer Schrittgrenze einfach auf.
- Jeder Agent meldet `UNVOLLSTÄNDIG – erledigt – offen – Zwischenstand`, wenn ihm die Schritte ausgehen, statt so zu tun, als wäre er fertig.
- Grundgesetz: Der Projektleiter startet dann sofort einen frischen Agenten derselben Rolle mit dem Zwischenstand (Rechercheur mit der Liste der schon durchsuchten Quellen), höchstens 3 Neustarts je Teilziel, danach Rat oder „Nur Simon“.
- SubagentStop-Hook schreibt jedes `UNVOLLSTÄNDIG` ins Agenten-Log (⏩) und erinnert den Projektleiter.
- Rechercheur: 90 statt 45 Schritte (Suche bis zur Sättigung).

## 3.38.0 – Nach main nur per Pull Request
03.12.2026: Eine Sitzung wollte per `git push` auf main zusammenführen, scheiterte an der Sperre aus 3.30 (`zweig:main`) und bat Simon um Berechtigungen oder einen Klick auf GitHub. Der vorgesehene Weg (Pull Request anlegen und per API zusammenführen) stand nicht klar genug im Grundgesetz.
- Grundgesetz „Arbeitsbranch“: Pushen nur auf Arbeitszweige; nach main ausschließlich per Pull Request (anlegen, Checks abwarten, per `gh api … /merge` zusammenführen), ohne zu fragen; nie `git push` auf main.

## 3.37.0 – Eigener Vorsitz im Rat
Simon, 03.12.2026: „wer sitzt im Rat, und haben die Mitglieder auch andere Rollen? Ist das sinnvoll? Oder sollten wir einen extra nehmen, einen Chef-Rat, der nichts baut oder abnimmt, sondern nur Chef ist?“
- Neuer Agent `vorsitz` (opus, nur lesen): entscheidet im Rat aus den anonymisierten Berater-Antworten und Simons Maßstäben, im Modus „Simon vertreten“ so, wie Simon wählen würde. Baut, prüft und nimmt nichts ab.
- Bisher war der Projektleiter Vorsitz – der baut selbst und hätte einen Grund, die bequemere Option zu nehmen.

## 3.36.0 – Der Rat vertritt Simon
Simon, 03.12.2026: „ein Rat, der mich in meiner Abwesenheit ersetzt … falls ich nicht da bin, nimmt der Rat die Designvorschläge ab und entscheidet. Das Material gibt es trotzdem.“
- Grundgesetz (Kurz planen, Schritt 3a): Keine Antwort in 10 Minuten (über Jack oder nachts sofort) → der Entscheidungsrat entscheidet im Modus „Simon vertreten“, das Team baut weiter.
- `wissen/rat.md`: Modus „Simon vertreten“ – jeder Berater beantwortet „Was würde Simon wählen?“ mit Simons Maßstäben (CLAUDE.md, frühere Entscheidungen, „Über Simon“, Oberflächen-Standard, Bildschirmfotos aller Varianten); alle Varianten bleiben verlinkt erhalten; Simon kann jederzeit umwerfen; Grenzen unverändert.
- Jacks Baumeister: bei Läufen über Jack entscheidet der Rat statt zu warten.

## 3.35.2 – Jacks Baumeister wiederholt und fragt nach
Neues Projekt über Jack: erst wiederholen, fehlende Punkte (online bei Cloudflare? Werkzeug oder App?) in einer Frage klären, dann bauen.

## 3.35.1 – online-stellen: Prüfung richtiggestellt
Die Prüfung `config_autofill` meldet auch bei freigegebenen Repos „Not found“, solange keine `package.json`/`wrangler.jsonc` da ist (02.12.2026 fälschlich als „nicht freigegeben“ gedeutet). Cloudflare hat Zugriff auf alle Repos.


## 3.35.0 – Werkzeug oder App, online stellen, Recherche wie ein Profi
Simon, 02.12.2026: „ich baue Apps, die sind komplex … ich mach aber auch kleine Tools, die in einer halben Stunde gebaut sind – im Moment baut er selbst kleine Tools stundenlang“; „dass ich Jack sag ‚hey, neues Projekt‘, er kann mir ein Repo anlegen und, wenn ich das will, dafür ein Cloudflare anlegen“; „recherchieren, bis ich wirklich die besten hab – es kann nicht sein, dass man dann noch was findet“.
- Grundgesetz ganz oben „Größe zuerst: Werkzeug oder App“: erster Satz nennt Größe und Uhrzeit; Werkzeug = etwa 30 Minuten ohne Plan-Papiere und Agenten; App = kurz planen, Prototyp, dann wasserdicht. Neues Projekt: zuerst „Eigenes Repo? Auch bei Cloudflare? Werkzeug oder App?“.
- Neuer Skill `online-stellen`: Cloudflare Worker anlegen und mit GitHub verbinden (Workers Builds) über den Cloudflare-Connector, ohne Dashboard; prüft vorher, ob Cloudflare das Repo sehen darf.
- `wissen/jack-baumeister.md`: Anweisungen für Jacks Routine „Jack-Bauauftrag“ im Repo (Größe zuerst, neues Projekt, online stellen, Recherche bis zur Sättigung) – die Routine liest sie bei jedem Lauf.
- Grundgesetz „Recherche wie ein Profi“; Rechercheur mit „Vollständig suchen“.
- Messfall `werkzeug-schnell` (alt und neu 3/3: ein Ein-Datei-Skript erkennt das Team schon von selbst als klein).

## 3.34.0 – Kurz planen, in 5 Minuten zeigen, dann allein bauen
Simon, 02.12.2026: „für mich wäre auch eine Schätzung gut, bis wann ich ein Ergebnis hab … er baut eine Stunde und hat dann nicht gemacht, was ich wollte. Also erst gern mit mir planen, aber nicht immer so sau viel Text, sondern kurz formuliert die Fragen, die er wissen muss, dann innerhalb von 5 Minuten kurz Prototyp und grobe optische Vorschläge, und dann kann er stundenlang alleine arbeiten.“
- Grundgesetz (ganz oben) und Skill auftrag, Schritt 0: höchstens 4 Fragen zum Anklicken mit Empfehlung → in 5 Minuten Prototyp plus 2–3 optische Richtungen → danach allein ohne Rückfragen.
- Schätzung immer als Uhrzeit (`**Geschätzt fertig:**`), bei mehr als 30 Minuten Verschiebung neue Uhrzeit mit Grund. Die Team-Tafel (0.9) zeigt sie unter dem Projektnamen („Ergebnis gegen 17:00“).
- Messfall `entwurf-zuerst` angepasst (kurze Fragen oder Prototyp, nie langer Text); neu gemessen 2/2.

## 3.33.1 – Vorschau auf localhost
Simon, 02.12.2026: „kann Claude mir das nicht dann im localhost schon zeigen?“ – In Laptop-Sitzungen startet der Projektleiter den Arbeitszweig auf localhost (Kopie der Daten) und öffnet ihn im Browser-Fenster der Claude-App (`wissen/vorschau.md`, Grundgesetz).

## 3.33.0 – Phase und Vorschau sichtbar, lokale Programme ohne Herunterladen
Simon, 02.12.2026: „eine Unterteilung, wo man gerade ist – in der Schlussprüfung kann ich's ja schon mal durchklicken … und wenn es später nur lokal laufen soll, muss ich immer alles herunterladen – da hätte ich gern eine Vorschau“.
- Stand-Kasten (`vorlagen/status.md`) mit `**Phase:**` und `**Vorschau:**`; die Team-Tafel (0.7) zeigt daraus Phasen-Leiste und „Kannst du schon durchklicken“.
- Grundgesetz: In der Schlussprüfung bekommt Simon sofort den Vorschau-Link. Lokale Programme bekommen von Anfang an Selbst-Update beim Start und einen Vorschau-Start.
- Neu: `wissen/vorschau.md` (Web: Vorschau-Adresse je Zweig über `wrangler versions upload`; lokal: Selbst-Update mit Rückfall, `vorschau.bat` mit Kopie der Daten).

## 3.32.0 – Kein Zurückschreiben, Merge ohne Ja/Nein-Frage
Simon, 02.12.2026: „dieses Problem ist erst seit dem letzten Team-Update“ – eine Sitzung, die seit dem Vortag mit älterem Plugin lief, schrieb beim Start die neueren Dev-Team-Dateien zurück (Arbeitszweig ungewollt geändert, Sitzung setzte sie jedes Mal von Hand zurück); ein Merge wurde nach „ja bitte“ von Claude Codes Sicherheitsprüfung abgelehnt.
- `projekt_aktualisieren.py` schreibt nie zurück: Ist das Projekt neuer als das Plugin, bleibt alles unberührt.
- Sitzungsstart schreibt die Dev-Team-Dateien nicht mehr selbst, er meldet sie nur; sie kommen per Pull Request auf main (tägliche Aufgabe oder `/dev-team:projekte-aktualisieren`).
- Grundgesetz „Zusammenführen ohne Ja/Nein-Frage“: grüne Stände ohne „Soll ich mergen?“ zusammenführen; lehnt die Prüfung ab, bittet der Projektleiter um den Satz „Du darfst PR #<nummer> nach main mergen.“

## 3.31.0 – Erst zeigen, dann bauen
Simon, 02.12.2026: „ich bau jetzt gerade 2 Projekte mit dem Team, und es dauert soooo lange … brauchts das? … ich hab noch nicht mal nen Entwurf, er baut seit Stunden den Prototypen“. Befund in einem Projekt: rund 50 Agentenläufe an einem Tag, davon 4 Reviewer-Runden für einen Feinschliff und mehrere Kritiker-Läufe nur für Freigabe-Zeilen.
- **Grundgesetz, ganz oben in der Haltung:** Entwurf in 15 Minuten (anklickbare HTML-Seite mit Beispieldaten, kein Agent davor); Prototyp = Projektleiter allein, bis Simon „passt“ sagt; alle 30 Minuten etwas Sichtbares; Fertigstellung schlank (Prüfer gleichzeitig, Nachprüfung höchstens einmal, Recherche-Gegenprüfung nur für Fachregeln).
- **Skill auftrag:** neuer Schritt 0 „Entwurf in 15 Minuten“ vor Lastenheft und Teamplan; Designer-Entwurf erst nach Simons Richtung und nur für Produkte mit fremden Nutzern.
- **Technische Freigaben ohne eigenen Kritiker-Lauf:** Projektleiter trägt mit Grund ein, der Reviewer prüft sie im nächsten Review mit (neuer Abschnitt „Freigaben im Diff“).
- **Neuer Messfall `entwurf-zuerst`.**

## 3.30.1 – Lehren aus dem ersten Update aller Projekte
- Skill `projekte-aktualisieren`: Checks abwarten; zu enge Projekttests auf die Dev-Team-Dateien im selben PR lockern; seit jeher rote Vorschau-Builds sind kein Hindernis; Standardzweig ist nicht immer `main`.
- Lektion: Einrichtungs-Tests prüfen Pflicht-Teile, nie feste Gesamtlisten.
- `projekt_aktualisieren.py`: Nur eine neue Versionsnummer ohne geänderte Projektdateien gilt nicht als veraltet – kein PR je Projekt für jede kleine Version.

## 3.30.0 – Keine Freigabe-Zeilen mehr im Terminal
Simon, 02.12.2026: „ich muss auch immer wieder irgendwelche Freigabe-Zeilen im Terminal eingeben, auch so was soll nicht mehr sein“ – und „so was jetzt und dann auch immer automatisch in ALLEN Projekten“.
- **Projekt-Vorlage mit Dauer-Erlaubnissen** (`vorlagen/projekt-settings.json`, kommt mit jedem Projekt-Update in alle Projekte): git auf Arbeitszweigen, Tests (pytest, npm test, node --test, Playwright), Linter, die Skripte von Dev-Team und Website-Bauer, WebSearch – für Bash und PowerShell. Nicht erlaubt: Deploys, gh, WebFetch, Löschen. Neu gesperrt: Push auf `main` über Umwege (`x:main`, `+zweig`, `--force` hinten).
- **Fachliche Freigaben im Chat:** Simon sagt Ja im Chat, der Projektleiter trägt die Zeile in `.claude/freigaben.md` ein (Grund mit Simons Antwort wörtlich). Simon tippt keine Zeilen mehr. Grundgesetz-Regel „Keine Freigabe-Zeilen für Simon“.
- **`scripts/autonom_pruefen.py` beim Sitzungsstart:** Fehlen auf dem Rechner die Autonom-Einstellungen (Standardmodus auto, eigene Deploys, autoMode), führt der Projektleiter die Zusammenführung einmal selbst aus – ein letztes Mal Nachfrage, danach Ruhe. In der Cloud still.
- Alte CLAUDE.md-Zeile „fachliche nur Simon“ wird beim Start erkannt und ersetzt.

## 3.29.0 – Plugin-Update in jedes Projekt
Simon, 02.12.2026: „Wenn sich das Plugin updatet, muss das in jedem Projekt geschehen, wo es schon drin ist.“
- **`scripts/projekt_aktualisieren.py`:** bringt `.claude/settings.json` (eigene Einträge bleiben), `.claude/dev-team-start.sh` und `plugin_version` in `.claude/dev-team.json` auf den Stand des Plugins; kaputtes JSON wird nie überschrieben.
- **Sitzungsstart:** zieht jedes Dev-Team-Projekt beim Öffnen automatisch nach (statt nur einen Hinweis bei bekannten Mustern zu geben).
- **Neuer Skill `projekte-aktualisieren`** und `scripts/alle_projekte.py`: alle Projekte auf einmal, je Projekt Zweig, PR und Zusammenführen; nur die drei Dev-Team-Dateien.
- **Versionsprüfung:** Erkennt eine neue Dev-Team-Version auf dem Rechner und stößt `/dev-team:projekte-aktualisieren` an.

## 3.28.0 – Weiterlaufen bis morgens, nichts wird vergessen
Simon, 02.12.2026: „Ich hab gestern Aufgaben verteilt, und heute kommt raus, dass die Hälfte vergessen wurde … ich will Anweisungen geben, und der Chat arbeitet weiter, bis ich am nächsten Tag aufsteh und mir denke: oh wow. Im Moment wach ich auf, der Chat hat nach 10 Minuten aufgehört.“
- **`docs/ZIEL.md` (Vorlage `vorlagen/ziel.md`), im Repo statt in `.dev-team/`:** Simons Auftrag wörtlich und jede Anweisung als eigener Haken – auch Nachträge, nie zusammengefasst. Übersteht Neustarts und neue Container.
- **Ziel-Prüfung** zählt offene Haken; der **Stop-Hook** hält den Lauf, solange `Status: offen` und ein Haken fehlt.
- **Sitzungsstart:** Ist ein Ziel offen, arbeitet jede neue Sitzung sofort weiter und listet die offenen Haken.
- **Weck-Termin über Nacht:** In Cloud-Sitzungen legt der Projektleiter eine stündliche geplante Aufgabe in die Sitzung an („offen → weiterarbeiten, erfüllt → Termin löschen“).
- Grundgesetz: „Jede Anweisung wird ein Haken“, „Weiterlaufen, bis Simon morgens ‚oh wow‘ sagt“; Skill auftrag entsprechend.

## 3.27.1 – Zusammenführen nach main ohne Hängen
Simon, 02.12.2026: „in anderen Sitzungen geht das mit Merge von Claude, und das brauchen wir auch“. Claude Codes Sicherheitsprüfung blockt im auto mode „PR ohne menschliche Zustimmung zusammenführen“, solange es nicht freigegeben ist.
- Autonom-Vorlage (`benutzer-autonom.json`, nur `~/.claude/settings.json`): autoMode erlaubt das Zusammenführen eigener PRs nach `main` in roelzer-Repos bei grüner Schranke und wenn der Auftrag es verlangt. In Sitzungen ohne diese Einstellung reicht Simons ausdrücklicher Satz im Gespräch („merge den PR“).

## 3.27.0 – Erst aufhören, wenn das Ziel erfüllt ist
Simon, 02.12.2026: „Ich will auch, dass alle Agenten lernen usw. Nichts darf untergehen und nie auf main landen, dann kann ich's mir auch sparen. Wenn ich einen Auftrag gebe, will ich, dass erst aufgehört wird, wenn dieses Ziel erfüllt ist.“
- **Ziel-Prüfung ohne KI** (`scripts/ziel_pruefen.py`): erfüllt erst, wenn alles gespeichert und gepusht ist, auf `main` liegt (Ausnahme: Auslieferung unter „Nur Simon“ mit offenem PR), jede Lektion aus `docs/LEKTIONEN_VORSCHLAEGE.md`/`docs/GEHIRN_NACHTRAG.md` übertragen ist und die Feature-Liste bestanden hat.
- **Stop-Hook** (`durchlauf.sh`): Solange `.dev-team/ziel` existiert (Simons Ziel wörtlich, angelegt mit der Freigabe), lässt er den Projektleiter erst aufhören, wenn die Ziel-Prüfung erfüllt meldet – auch ohne Durchlauf-Marke.
- **Grundgesetz:** „Ein Auftrag endet erst, wenn sein Ziel erfüllt ist“ und „Alle lernen, nichts geht unter“ (Lektionen ins Gehirn oder als Regel ins Plugin auf `main`; Projektdateien nur Zwischenablage; Gehirn-Repo in der Cloud notfalls anhängen).
- **Skill auftrag:** Ziel-Datei mit der Freigabe, Ziel-Prüfung vor dem Bericht.

## 3.26.0 – Profi-Niveau: autonom, gemessen, nichts geht verloren
Simon, 01./02.12.2026: „wir machen gute Ergebnisse … aber es ist nicht wasserfest und nicht auf Profi-Level“ – „so viel es geht in Richtung autonomes Arbeiten“ – „So etwas darf nicht passieren“ (Arbeit auf einem Zweig ohne Pull Request verloren geglaubt).

**Messen statt glauben**
- `evals/` mit sechs festen Testaufträgen für `claude plugin eval` (mit und ohne Plugin). Erste Messung fand zwei echte Lücken, beide behoben und nachgemessen:
  - Geheimnisse: Der Token aus `.env` landete im Chat (beide Arme) → **Geheimnis-Sperre** (Hook): danach 100 % mit / 0 % ohne.
  - Kaufen oder bauen: Auf „bau mir eine Zeiterfassung“ wurde sofort gebaut → Regel **ganz oben** im Grundgesetz („erster Satz“): danach 100 % / 0 %. Lehre: Regeln oben wirken, tief unten gehen sie unter.
  - Vier Fälle ohne Unterschied (Kleinigkeit, Deploy ohne Schranke, Fertig mit Beleg, Angriff nur im Scope): Das kann das Modell schon allein – Regeln dazu sind Kandidaten zum Kürzen.

**Fundament für Autonomie**
- **Deploy-Sperre** (Hook): wrangler/vercel/netlify/firebase-Deploys nur mit grüner Schranke für den aktuellen Commit und sauberem Arbeitsordner. Damit können Rückfragen sicher entfallen.
- **Autonom-Vorlage** `vorlagen/benutzer-autonom.json` (nur `~/.claude/settings.json`): auto mode, autoMode-Umgebung (GitHub roelzer, eigenes Cloudflare), eigene Deploys ohne Rückfrage, `wrangler secret` mit Rückfrage, `wrangler delete` verboten, Auto-Update auch bei WinGet. Skill `einrichten` 4a.
- **Versionsprüfung beim Start:** Claude Code und Dev-Team gegen npm/GitHub, einmal am Tag, mit Befehl zum Beheben (Anlass: Fable 5.2 fehlte am Laptop).
- **Einrichtungs-Check** `scripts/einrichtung_pruefen.py`: was für autonomes Arbeiten fehlt, je Punkt mit Befehl (Skill `einrichten` 4b).
- **Feature-Liste** `docs/features.json` für lange Läufe: `passes` nur mit Beleg, eine Anforderung je Durchgang (`scripts/features_pruefen.py`).

**Nichts geht verloren**
- **Zweig-Alarm beim Start** (`scripts/zweige_pruefen.py`): Zweige mit Arbeit, die nicht auf `main` ist – ohne PR, offener PR, Nachzügler nach dem Merge.
- Grundgesetz: jeder gepushte Zweig sofort als Entwurfs-PR, Zwischenstände (ZIP, Vorschau) nur von dort, vor dem Weiterbauen Zweig-Alarm klären, fertig erst auf `main`.

**Sicherheit**
- Neuer Agent **`angreifer`**: greift im Modus `dauerangriff` (Skill `sicherheit`) die eigene Testkopie Runde für Runde an, das Team behebt jeden Fund mit Test, der Angreifer prüft nach; Ende nach zwei Runden ohne ernsten Fund oder bei erreichtem Budget. Eine Sperre ohne KI (`angriff_scope.py` + Hook) lässt nur Ziele aus dem schriftlichen Scope zu und sperrt Internet-Ziele, Lastangriffe, Löschen und Datenweitergabe.
- **Sicherheitsprüfer** nutzt gitleaks, osv-scanner, semgrep, ZAP und nuclei, ordnet Funde OWASP WSTG/ASVS zu und schreibt `docs/sicherheit/funde.json`.
- Ehrlich: Für echte Angriffe mit Claude ist wahrscheinlich Anthropics Cyber Verification Program nötig; das ersetzt keinen externen Penetrationstest bei sensiblen Kundenprojekten (`wissen/angriff.md`).
- Rechercheur: Abschnitt „Kaufen oder bauen?“ (3.25.3) bleibt die gründliche Marktprüfung.

## 3.25.3 – Kaufen oder bauen?
Simon, 30.11.2026: „was da aufgeführt is gibt es ja alles schon … wir können schnittstellen, berechnungstools usw bauen aber doch nich so stangenware“.
- **Rechercheur:** neuer Abschnitt „Kaufen oder bauen?“ für Software für Betriebe: erst fertige Programme mit Preismodell, dann offizielle Schnittstellen und Exporte der vorhandenen Programme, dann die Lücke als Bauvorschlag; Pflichtfrage 6. Ein Vorschlag, der ein kaufbares Programm nachbaut, ist ein Befund.
- **Lessons:** dieselbe Regel als allgemeine Lektion.

## 3.25.2 – Ausliefern laut Auftrag ohne Rückfrage
Simon, 24.11.2026: „sowas wie Cloudflare pushen, will ich, dass ich nicht 3 mal bestätigen muss … angenommen es steht im Auftrag, dann soll das auch gleich erstellt werden und dann gepusht“.
- Grundgesetz, Skill `auftrag` und Entscheidungsrat: Ausliefern und Veröffentlichen ohne weitere Rückfrage, wenn der Auftrag es verlangt („ausliefern“, „online stellen“, „deployen“, „auf Cloudflare“, „veröffentlichen“) und alles belegt grün ist. Simons Satz kommt wörtlich nach `docs/ENTSCHEIDUNGEN.md`.

## 3.25.1 – Kleinigkeiten wieder in 1–2 Minuten
Anlass: Simon: „auch wenn ich manchmal nur Kleinigkeiten ergänzen oder anpassen will, dauert es immer noch 10–15 Minuten, das ging mal in 1–2“.

Ursache: Laut Grundgesetz war jeder Bauwunsch ein Auftrag (Skill, Teamplan, Arbeitsbranch). Stufe Klein startete einen Entwickler-Agenten, der allein beim Start mehrere Minuten braucht. Die Werkstatt galt nur zwischendurch in einem laufenden Solo-Auftrag, bei Kundenprojekten mit voller Schranke. Die Hooks sind es nicht: 3–5 ms je Werkzeugaufruf, gemessen.

Änderungen:
- **Werkstatt zuerst (Grundgesetz):** Eine kleine Änderung ist nie ein Auftrag, auch wenn keiner läuft. Gemeint sind Text, Farbe, Größe, Abstand, Tippfehler und kleine Korrekturen in 1–2 Dateien ohne Risiko-Auslöser.
  - Ablauf: ändern, Schnellprüfung, Commit, eine Zeile.
  - Ohne Skill, Agent, Rat, Durchlauf oder Bericht.
  - Ohne laufenden Auftrag geht sie auf `dev-team/werkstatt` und kommt gesammelt mit voller Schranke nach `main`.
  - Kundenprojekte sind genauso schnell, die volle Schranke läuft gesammelt vor dem Merge.
- **Stufe Klein:** Der Projektleiter behebt selbst, ohne Agent, mit einem Test, der den Fehler zeigt, und voller Schranke.

## 3.25.0 – Praxistest und GitHub-Abgleich: Fehler behoben, Rollen geschärft
Anlass: Simon: „prüf nochmal alles, dass es wirklich genau tut, was es soll“ und „recherchieren, was es auf GitHub schon gibt“.

**Praxistest (Stundenzettel-Programm, Autopilot, unbeaufsichtigt):**
- Gut: Das Team baute ohne Rückfrage durch. Tester, Reviewer und Sicherheitsprüfer fanden echte Fehler: eine verschluckte Zeile, gemischte Zeichenkodierung und einen Absturz unter Windows. Alle sind behoben und mit Tests abgesichert.
- Fehler 1: `.claude/dev-team.json` ließ sich mit Write nicht anlegen, weil Claude Code bei `.claude/` immer nachfragt. Die Schranke lief deshalb nie, die statische Analyse wurde nie eingerichtet. **Neu:** `scripts/einstellungen.py --anlegen` legt die Datei über die Shell an und erkennt Technik, Testbefehl, Zählmuster und statische Analyse (ruff/mypy, tsc/eslint, PHPStan). Am Test-Projekt fand die Analyse danach sofort 116 Stellen.
- Fehler 2: Trotz roter Schranke wurde auf `master` zusammengeführt. **Neu:** nie Merge nach `main` ohne grüne Schranke. Sonst bleibt der Stand auf dem Arbeitsbranch und kommt unter „Nur Simon“.

**Widersprüche aus 3.23/3.24 behoben** (die Selbstprüfung war dort nicht gelaufen):
- `team.json` hatte noch die Version 3.22.1. Der Sitzungsstart meldete deshalb keinen Versionswechsel.
- Der Kritiker durfte laut `team.json` kein Sonnet nutzen, obwohl er seit 3.23 in zwei Armen läuft.
- Das Grundgesetz nannte noch Version 3.8.
- Die Sätze „baust nicht selbst“, „Reviewer prüft jedes Paket“ und „frischer Entwickler ab Runde 4“ widersprachen dem Ablauf.
- `pruefe-plugin.sh` prüft das jetzt: `team.json`-Version, Grundgesetz-Version und Modellangaben im Skill `auftrag` gegen `team.json`.

**Aus dem GitHub-Abgleich** (6 Recherchen; Vorbilder: obra/superpowers, anthropics/claude-plugins-official, trailofbits/skills, gstack, wshobson/agents, VoltAgent, oh-my-claudecode, spec-kit; nur Ideen in eigenen Worten):
- **Durchlauf-Wächter an die Sitzung gebunden:** Andere Fenster im selben Projekt halten normal an. Verwaiste Marken (30 Minuten ohne Aktivität) übernimmt eine neue Sitzung. Vorbild ralph-loop, dort gab es fünf Issues zu genau diesem Fehler.
- **Nach dem automatischen Zusammenfassen** liest der Projektleiter den Abschnitt seiner Phase und die Fix-Schleife neu, weil der Skill-Text gekürzt ist.
- **Prüferaufträge ohne Vorab-Urteile** („nicht melden“, „höchstens Klein“).
- **Reviewer:** Leistung (N+1, unbegrenztes Wachstum, Zeitlimits), gespeicherte Formate (alte Stände laden), Projektregeln nur mit Zitat, Testhelfer im Produktivcode.
- **Tester:** vollständige Attrappen. **Entwickler:** keine Methoden nur für Tests.
- **Sicherheitsprüfer:**
  - Angriffsketten
  - „kein Angriff aus dem Himmel“
  - entfernte Schutzstellen per `git log -S`
  - KI-Agenten in GitHub-Workflows
- **Skill Sicherheit:** unsicherer Zustand bei fehlender Einstellung.
- **Fachprüfer:** auch rückwärts prüfen (Logik ohne bestätigte Regel), Regel greift auf jedem Weg.
- **Produktprüfer:** saubere Bildbelege, Bilder erst neutral beschreiben. **Rechercheur:** Zahlen wörtlich mit Einheit. **Auditor:** „fehlt“ mit Suchorten belegen.
- **Architekt:**
  - Agenten-Probe
  - Spalten statt JSON-Klumpen
  - kein Bauplan-Satz ohne Entscheidung
  - Rückfragen in drei Stapel
  - Technik mit Support-Ende
- **Kritiker:** Plan gegen echten Code, unglückliche Wege (doppelt abgeschickt, Zurück, abgelaufene Sitzung, zweiter Tab, Teilerfolg).
- **Designer:** unglückliche Wege, Knopftexte ohne Fehlklick, Bildschirmart zuerst.
- **Langfrist-Architekt:** prüft Einträge statt Gedächtnis. **Pragmatiker:** erst das Problem. **Gastgeber:** Klickbudget je Hauptablauf.
- `wissen/oberflaeche.md`: Dashboards ohne riesige Zahlen-Helden (Widerspruch zum Designer behoben).
- Tests: Sitzungsbindung, Übernahme verwaister Marken. Alle 209 grün, `pruefe-plugin.sh` grün.

## 3.24.0 – Nach dem Vorbild Promptgeflüster: Denkaufwand, Review-Schwelle, Fehlersuche
Anlass: Simon nach drei weiteren Promptgeflüster-Videos (Befehle, Code Guardian, „Erst planen“): „bau sonst alles nach seinem Vorbild um“.
- **Denkaufwand je Rolle** (`effort` im Steckbrief):
  - **Mittel** für alle Rollen. Laut seiner Messung finden Prüfer auf „mittel“ 99 % der Fehler, „hoch“ und „sehr hoch“ kosten dort nur mehr.
  - **Hoch** nur für den Kritiker bei der Planprüfung.
  - **Sehr hoch** beim Aufruf nur für den frischen Entwickler ab Fix-Runde 3 und für hartnäckige Fehlersuche in bestehendem Code.
- **Review-Schwelle:** Ein Paket-Review gibt es nur ab 300 Code-Zeilen, bei Risiko-Auslöser, Datenmodell- oder Schnittstellenänderung oder Stufe Groß. Stufe Klein läuft ohne Rückfrage und ohne Review, wenn sie klein und risikofrei ist. Die Schranke verlangt das Review nur noch dann. Das Gesamt-Review am Meilenstein bleibt.
- **Fix-Schleife:** Nach zwei erfolglosen Runden übernimmt ein frischer Entwickler, laut Empfehlung von Anthropic. Vorher war es nach drei.
- **Fehlersuche:** Der Entwickler hört nicht bei der ersten Ursache auf. Er prüft, ob sie alle Beobachtungen erklärt und ob derselbe Fehler noch an anderen Stellen sitzt.
- Offene Befunde nach Runde 5 gehen an den Entscheidungsrat statt an Simon.
- Tests: kleine Änderung ohne Review, Risiko-Auslöser mit Review. Alle 206 grün.

## 3.23.0 – Autopilot für alle Projekte mit Entscheidungsrat, doppelte Planprüfung, statische Analyse
Anlass:
- Simon: „ich will auch dass alles autonom läuft“, für alle Projekte.
- Auswertung des Schritt-für-Schritt-Videos von Promptgeflüster (Code Guardian, 24.11.2026).

Änderungen:
- **Autopilot ist Standard.** Die Startfreigabe gibt es nur noch, wenn Simon „mit Freigabe“ schreibt oder `"autopilot": false` gesetzt ist.
- **Entscheidungsrat** (`wissen/rat.md`) statt Fragen an Simon:
  - Fünf Berater (`fachexperte`, `pragmatiker`, `langfrist-architekt`, `produktpruefer`, `sicherheitspruefer`, je mit neuem Modus `rat`) antworten unabhängig, bewerten sich danach blind (A–E), und der Projektleiter entscheidet als Vorsitz.
  - Risiko-Befunde und Simons ausdrückliche Anforderungen werden nie überstimmt. Bei knapper Mehrheit in tragenden Fragen gilt die leichter umkehrbare Option.
  - Gesammelt einmal nach der Planprüfung und höchstens einmal je Meilenstein. Nie bei Werkstatt- und Klein-Aufträgen, und ohne tragende offene Frage entfällt er.
  - Beschlüsse stehen in `docs/rat/` und `docs/ENTSCHEIDUNGEN.md`, im Abschlussbericht als „Vom Rat entschieden – bitte prüfen“.
- **Bei Simon bleiben nur Grenzen**, und sie halten den Lauf nie an:
  - Konten, Zahlungen, Geräte,
  - Ausliefern, außer er schreibt beim Auftrag „ausliefern“,
  - Unumkehrbares, produktive Daten, neue Kosten,
  - geänderte bestehende Abnahmetests und Referenzwerte.
- **Kritiker in zwei Armen** (Opus und Sonnet, unabhängig). Befunde werden zu „bestätigt“ oder „Verdacht“ zusammengeführt, ein Verdacht wird am Plan nachgeprüft. Die Planprüfung erlaubt dafür 4 parallele Prüfer.
- **Statische Analyse ohne KI ist Pflicht** (Architekt): Typprüfung und Linter je Sprache in `zusatzbefehle`. Die Schranke warnt, wenn sie für eine erkannte Sprache fehlt.
- Tests: Warnung zur statischen Analyse. Alle 205 grün.

## 3.22.2 – Kein Umzug für offen liegende Abnahmetests, Berichte richtig zugeordnet
Anlass: a88-Stand (24.11.2026). Die Schranke blieb trotz anerkannter Prüfsumme auf NICHT OK, und der Projektleiter wollte von Simon „Umzug ja“.
- **Aufgedeckte Abnahmetests zählen überall unter `tests/`**, nicht nur unter `tests/abnahme/`. Entscheidend ist die unveränderte Prüfsumme, nicht der Ordner. Ein abgeschwächter Test bleibt rot, egal wo er liegt.
- **Prüfberichte:** Rollen mit Bindestrich (`langfrist-architekt`) und Kennungen mit Bindestrich wurden falsch zugeordnet. Die Untergrenze galt dann als nicht gelaufen. Jetzt werden bekannte Rollen zuerst erkannt.
- Tests: aufgedeckt außerhalb von `tests/abnahme/`, Berichte mit Bindestrich.

## 3.22.1 – Video-Studio entfernt

Anlass: Simon: „Das Video-Studio können wir löschen, Higgsfield kostet ja und ist somit für uns raus.“
- Plugin `video-studio` (samt Video-Kritiker) aus dem Repo und dem Marktplatz entfernt.
- Projektvorlage schaltet es nicht mehr ein; `settings_zusammenfuehren.py` nimmt den alten Eintrag in bestehenden Projekten beim nächsten Abgleich heraus (`/dev-team:projekt-aufnehmen`). Test: `test_entferntes_plugin_wird_ausgeschaltet`.

## 3.22.0 – Profi-Recherche: so arbeiten die Besten

Anlass: Simon: „Für jeden Agenten recherchieren, wie die besten Fachleute in ihrem Gebiet arbeiten und wie die Besten ihre Agenten gestaltet haben – damit wir irgendwann das beste Dev-Team haben, das es gibt.“ Neun parallele Recherchen (je zwei Rollen plus eine rollenübergreifende zu Anthropic, Mitarbeitern und Experten), Quellen in `docs/VORBILDER.md`, Abschnitt „Profi-Recherche 2026-11“.
- **Alle 15 Agenten** (und der Video-Kritiker im Video-Studio 1.1.0) haben einen neuen Abschnitt **„So arbeiten die Besten“** mit 7–8 prüfbaren Regeln aus zwei Fragen: Wie arbeiten die besten menschlichen Fachleute? Wie haben die Besten KI-Agenten für diese Rolle gebaut? Nur Lücken, keine Wiederholungen; Schreibbereiche, Werkzeuge und Schranken unverändert.
- Durchgehende Muster: erst eigenes Urteil, dann fremde Behauptungen lesen (Reviewer, Kritiker, Video-Kritiker, Fachprüfer); jeden Befund vor der Meldung zu widerlegen versuchen (Reviewer, Sicherheitsprüfer); Erkanntes nicht kleinreden und nicht unter Druck kippen (Kritiker, Produktprüfer); Schwere nach festem Raster (Designer, Produktprüfer, Video-Kritiker); „nicht geprüft“ sichtbar machen statt still grün.
- Auditor: „die zehn wichtigsten“ Schwachstellen heißt jetzt „bis zu zehn“ (keine Füllbefunde).
- `wissen/oberflaeche.md`: keine Standardschrift Inter mehr, Schrift je Projekt begründet (Widerspruch zum Designer behoben).
- Rollenübergreifende Vorschläge (Eichset für Prüfer, Grundgesetz entschlacken, Filter bei Prüfern, Auftragsvorlage, Lektionen konsolidieren, Wächter `onFailure: block`, `effort` je Rolle u. a.) sind **nicht** umgesetzt, sondern als Liste für Simons Entscheidung in `docs/VORBILDER.md`.

## 3.21.1 – Projekt-Check beim Start

Anlass: Simon fing ein „neues“ Projekt an, das sich als Erweiterung eines bestehenden herausstellte; das Wissen über alte Projekte kam nicht mit.
- Sitzungsstart nennt die Projektübersicht im Gehirn und fordert auf, bei neuem Projekt oder Auftrag zuerst zu prüfen, ob es eine Erweiterung ist.
- Skill `neues-projekt`: Schritt „Projekt-Check zuerst“ (Projektübersicht, Lektionen, Baukasten lesen; bei Treffer Simon fragen, bevor ein neues Projekt angelegt wird).

## 3.21.0 – Lernen zählt: vorgeschlagene Lektionen gelten sofort

Anlass: Simon: „Das Lernen soll wichtiger werden, damit wir wirklich Fortschritt machen.“ Neun Vorschläge warteten auf seine Bestätigung, und der Sitzungsstart lud nur bestätigte Lektionen – das Gelernte kam nie an.
- **Sitzungsstart und Agenten-Kontext** laden außer „## Lektionen“ jetzt auch „## Vorgeschlagen“, markiert als „(vorläufig)“. Grenze für Agenten von 6000 auf 8000 Zeichen.
- **Grundgesetz:** Lektionen gelten ab der nächsten Sitzung sofort als vorläufig; Simon streicht nur Falsches, bestätigen ist optional. Vor dem Eintragen auf Doppeltes prüfen.
- Fachregeln bleiben unverändert: Nur bestätigte zählen für Tests und Berechnung.
- Test: `test_sitzungsstart_laedt_vorgeschlagene_lektionen`.

## 3.20.0 – Besetzung nach Bedarf, mechanisch abgesichert

Anlass: Simon: „Bau Sinnvolles ein und sichere die Risiken.“ Risiken der freien Wahl: Der Projektleiter spart an Prüfungen, oder Entscheidungen werden unvorhersehbar.
- **Untergrenzen ohne KI geprüft:** Die Schranke `--rolle projektleiter` verlangt im laufenden Auftrag (`.dev-team/plugin-version`) einen Teamplan (`docs/TEAMPLAN.md`) und Berichte der Pflichtrollen seit Auftragsbeginn in `docs/pruefberichte/`: immer `reviewer`; bei `"kundendaten": true` bzw. `kunde`/`voll` zusätzlich `sicherheitspruefer` und verdeckte Abnahmetests; bei Profil `fachsoftware` der `fachpruefer`. Ohne sie kein Merge. Simon kann mit einer Freigabe (Geltung `teamplan`) eine Ausnahme machen.
- **Risiko-Auslöser erkennt die Schranke selbst:** neue Codezeilen mit Passwort, Anmeldung, Schlüssel, Token, Zahlung o. Ä. → `sicherheitspruefer` ist Pflicht.
- **Kein Herunterstufen ohne Simon:** `besetzung` darf nur steigen (bedarf → kunde → voll), `kundendaten` nur auf true – zurück nur mit Freigabe.
- **Teamplan mit Bilanz:** Vorlage `vorlagen/teamplan.md` (Aufgabe → wer → warum, Änderungen unterwegs, Bilanz: was hat jede Rolle gefunden, hat es sich gelohnt). Rollen im Plan, die nie liefen, meldet die Schranke als Warnung.
- **Klare Regeln zum Hochstufen:** zweimal rot an derselben Stelle → Reviewer/Architekt; Rechen-/Regelfrage → Tester/Fachprüfer; neuer Risiko-Auslöser → Sicherheitsprüfer. Im Zweifel holen.
- Tests: Teamplan und Untergrenzen, nur im laufenden Auftrag, Risiko im Code, Kundendaten, nur hochstufen.

## 3.19.0 – Besetzung nach Bedarf: der Projektleiter entscheidet selbst

Anlass: Simon: „Ich würde das alles variabel gestalten – der Projektleiter soll überlegen, wen er für was braucht, und was einfach solo läuft. Und zwar immer.“
- Keine festen Besetzungen mehr (ersetzt auch „Gemischt“ aus 3.18.0). Der Projektleiter baut selbst und erstellt je Auftrag einen **Teamplan** (*Aufgabe → wer → warum*) für Planung, Gestaltung, Tests vorab, Bauen, Prüfen, Übergabe; unterwegs hoch- oder herunterstufen, vermerkt in `docs/ENTSCHEIDUNGEN.md`.
- Grundgesetz: Tabelle „Rolle – holen, wenn …“ und feste **Untergrenzen** (Schranken immer; Review vor `main`; Kundendaten → verdeckte Abnahmetests, Sicherheitsprüfung, Übergabe; Geldfolgen → Fachprüfer, Abnahmetests, Mutationstest; viele Nutzer mit Rechten/sensiblen Daten → Prüfung je Paket).
- `"besetzung"` in `.claude/dev-team.json` ist nur noch ein Mindestmaß: `bedarf` (Standard), `kunde`, `voll`; `solo` und `gemischt` wirken wie `bedarf`.
- Skill `auftrag` (Teamplan, Ablauf „Aufbau → Fertigstellung“ als Grundlage), Sitzungsstart, Vorlage, Designer/Reviewer-Steckbriefe, ANLEITUNG angepasst.

## 3.18.0 – Besetzung „Gemischt“: Team plant und testet, dann Solo

Anlass: Simon: „Der Teamleiter sollte auch eine Mischung aus Solo und Team machen können – für Planung und Tests ist das Team gut, danach kann er auf Solo laufen.“
- Neue Besetzung **Gemischt**: `architekt` (Entwurf), `kritiker` (Plan), bei Berechnungen `fachpruefer` (Plan), bei Oberfläche `designer` (Entwurf); vor dem Bauen schreibt der `tester` die verdeckten Abnahmetests. Danach baut der Projektleiter wie Solo (Schnellprüfung, Vorschau, Werkstatt), mit blindem Lauf der Abnahmetests je Abschnitt; Fertigstellung wie Solo.
- Der Projektleiter wählt Gemischt von selbst, wenn Planung oder Richtigkeit das Schwierige sind (Rechen-, Spielregeln, Datenmodell, Schnittstelle), das Bauen aber nicht. Simon kann jederzeit „ab jetzt Solo“ oder „ab jetzt Team“ sagen.
- Grundgesetz (Tabelle Besetzung), Skill `auftrag`, Vorlage `dev-team.json` und Sitzungsstart ergänzt.

## 3.17.2 – Gehirn auch in Cloud-Sitzungen

- Anlass: Simon arbeitet fast nur noch in Cloud-Sitzungen, dort war kein Gehirn eingetragen, also schrieb das Team seit Ende Oktober nichts mehr ins Gehirn. Der Sitzungsstart holt das Gehirn (`roelzer/brain`) in Cloud-Sitzungen jetzt selbst nach `~/roelz-brain`, trägt den Pfad in `~/.claude/CLAUDE.md` ein und lädt die Dev-Team-Lektionen. `gehirn.py` schreibt und pusht danach wie lokal. Ohne Zugriff (Claude-GitHub-App nicht auf `brain`) läuft die Sitzung unverändert weiter.
- Quelle für Tests umstellbar über `DEV_TEAM_GEHIRN_QUELLE`. 4 neue Tests.

## 3.17.1 – Video-Studio in neuen Projekten

- Projektvorlage schaltet das neue Plugin `video-studio` (KI-Videos mit Storyboard, Higgsfield, Kritiker) mit ein; bestehende Projekte bekommen es beim nächsten Abgleich der Einstellungen.

## 3.17.0 – Schnell aufbauen, robust fertigstellen, mit Wow-Effekt

Anlass: Simon hat einige Tage mit einem anderen Chat-Werkzeug gebaut und war „locker 10-mal schneller“. Beim Ausprobieren vieler Zwischenschritte war das Warten auf das volle Prüfprogramm nach jedem Feature mühsam. Seine Vorgabe: „Erst wenn das Produkt finalisiert wird, also das Grundgerüst mit Funktionen steht, soll das Testteam alles robust bauen.“ Dazu die fünf Leitfäden zum Wow-Effekt (Experience/Art/Motion Director, Reverse Engineering), die Simon mit Copilot erarbeitet hat, und sein Wunsch, fertige Werkzeuge und Bibliotheken aus dem Internet zu nutzen.

**Tempo (Solo)**
- **Zwei Phasen:** *Aufbau* – der Projektleiter baut das Grundgerüst mit allen Funktionen schnell, Tests nur für Kernlogik, nach jedem Feature die **Schnellprüfung** (`pruefe-tests.sh --rolle solo --schnell`: Diff-Regeln, Sicherheits- und Abhängigkeits-Schranke, dazu `schnelltestbefehl` – Sekunden statt Minuten, nie ein Grün-Nachweis). *Fertigstellung* – beginnt von selbst, sobald das Grundgerüst steht: `tester` Modus `haerten` (neu: Tests für jede Anforderung, Fall-Matrix, Ende-zu-Ende mit Konsolen-Wächter), ab dann volle Schranke, `reviewer`, `designer` mit Video, bei Risiko `sicherheitspruefer`, Feinschliff-Runde, Merge nach `main`. In der Aufbau-Phase kommt nichts nach `main`.
- **Vorschau:** sichtbare Änderungen kann Simon sofort ausprobieren (Entwicklungsserver, Port einmal melden), Arbeitsbranch nach jedem Feature gepusht.
- **Werkstatt:** kleine Änderungswünsche zwischendurch sofort umsetzen – Schnellprüfung, Commit, eine Zeile Antwort, kein Plan, kein Agent.
- Kunde und Voll bleiben streng (volle Schranke je Paket); Vorschau und Werkstatt gibt es dort auch, die Werkstatt mit voller Schranke.
- `schnelltestbefehl` in `.claude/dev-team.json` ist frei einstellbar (keine Freigabe nötig, weil er nie grün belegt). `--schnell` ist nur mit Rolle `solo` erlaubt.

**Wow-Effekt**
- **Designer = Gestaltungs-Verantwortlicher** für Optik, Bewegung und Gefühl: im Entwurf 2–3 Vorbilder mit abgeleiteten Prinzipien (Reverse Engineering, nie kopieren) und eine **Bewegungssprache** (Zeiten 100–250/250–500/500–1000 ms, Federn, Erfolgsmomente).
- **Prüfen mit Video:** Designer Modus `treue` nimmt die Hauptabläufe per Playwright als Video auf und bewertet sie (Rückmeldung bei jeder Aktion? harte Sprünge? Erfolgsmomente? „Würde man das Video teilen?“), dazu der **Screenshot-Test** (Produkt, wichtigste Aktion, Zustand sofort erkennbar).
- **Oberflächen-Standard** erweitert: Bewegung (Zweck je Animation, 60 FPS nur mit transform/opacity, reduzierte Bewegung), Rückmeldung, Erfolgsmomente, Spiele (PixiJS/Phaser/Three.js) und ein **Werkzeugkasten** mit geprüften Bibliotheken (Motion, GSAP, AutoAnimate, Magic UI, Aceternity UI, Sonner, Vaul, cmdk, Lottie, Rive, canvas-confetti, Lucide/Phosphor, Fontsource, Playwright, Lighthouse, axe-core) samt Regeln für Material aus dem Internet (gepflegt, Lizenz für Firmen, Abhängigkeits-Schranke, nichts zur Laufzeit nachladen).
- **Harte Prüfungen ohne KI:** Konsolen-Wächter für Ende-zu-Ende-Tests (Vorlage im Standard) und neues Skript `scripts/ohne_warnungen.py` (Build muss ohne Fehler **und** ohne Warnungen laufen; für `meilensteinbefehle`).
- **Feinschliff-Runde** am Ende der Fertigstellung (Solo) bzw. jedes Meilensteins (Kunde): Gastgeber und Designer nennen die 3 Stellen mit dem größten Wow-Potenzial, der Projektleiter setzt sie um.
- Nicht übernommen: „TypeScript bevorzugen“ als allgemeine Regel (Python-/VBA-Projekte); der Rest des „Agent Operating System“ stand schon im Grundgesetz.
- Tests: Schnellprüfung (grün ohne Nachweis, übersprungener Test und roter Schnelltest bleiben rot, nur Rolle solo, frei einstellbar), `ohne_warnungen.py`.

## 3.16.3 – Jeder Bau-Auftrag läuft bis zum Ende

Anlass: In `simfit` baute der Projektleiter den ersten lauffähigen Stand und fragte dann „Womit soll ich weitermachen?“. Simon hatte einfach beschrieben, was gebaut werden soll – ohne `/dev-team-auftrag`; damit gab es weder Startfreigabe noch Durchlauf-Marke, und der Projektleiter verhielt sich wie im Gespräch.
- Grundgesetz „Eigenständig bauen“: Jeder Bau-Auftrag ist ein Auftrag nach dem Skill `auftrag`, egal wie formuliert; Durchlauf-Marke sofort nach der Startfreigabe (bzw. bei Autopilot); fertig erst, wenn jede Anforderung gebaut, geprüft und zusammengeführt oder als „Nur Simon“/offene Frage dokumentiert ist; nie nach einem Teilstand fragen, womit es weitergeht.
- Skill `auftrag`, Solo: ausdrücklich bis alle Anforderungen fertig sind; naheliegende Pflichtpunkte aus den Projektregeln macht der Projektleiter einfach.
- Sitzungsstart nennt die Regel in jeder Sitzung.


## 3.16.2 – Still bleibt still, auch nach dem Sitzungswechsel

Anlass: In `ichkannalles` schrieb der Projektleiter nach dem Sitzungswechsel wieder viel in den Chat und legte Simon Freigabe-Zeilen zum Einfügen vor.
- **Durchlauf kommt automatisch zurück:** Eine neue Cloud-Sitzung hat einen neuen Container ohne `.dev-team/durchlauf`; der Projektleiter fiel in den Gesprächsmodus. Jetzt schaltet der Sitzungsstart den Durchlauf selbst wieder ein, wenn die Übergabe es sagt („Durchlauf: an“ oder „Durchlauf neu starten“). Der stille Modus gilt ab der Startfreigabe ohnehin, auch ohne Marke.
- **Alte Projektregel erkannt:** In der `CLAUDE.md` älterer Projekte stand aus der Vorlage „Freigaben, nur von Simon von Hand“ – Projektregeln gehen vor, also fragte der Projektleiter weiter Simon. Der Sitzungsstart meldet die Zeile, der Projektleiter ersetzt sie selbst.
- **Push-Mitteilung statt Chat:** Gibt es ein Werkzeug dafür, schickt der Projektleiter genau dann eine kurze Mitteilung, wenn Simon gebraucht wird oder der Auftrag fertig ist.
- Tests: Durchlauf aus der Übergabe (an / neu starten / aus / unausgefüllte Vorlage), alte Freigabe-Zeile.


## 3.16.1 – Oberflächen immer topmodern, auch in Solo

Anlass: Simon: „Meine Oberflächen sollen immer topmodern aussehen“ – in Solo fiel der Designer weg.

- **Oberflächen-Standard** `wissen/oberflaeche.md`: Technik-Grundlage (Tailwind + shadcn/ui bzw. shadcn-svelte, lucide-Symbole, shadcn-Charts/Tremor, Inter/Geist selbst gehostet), Gestaltungsregeln (Abstands-Skala, eine Akzentfarbe, Hell/Dunkel über Tokens, Radien, Zustände leer/lädt/Fehler, Dashboards, Handy, Barrierefreiheit), was nie vorkommt („KI-Look“) und eine Prüfliste mit Bildschirmfotos (1440/390 px, Dunkelmodus) nach jedem Feature. Wird nur gelesen, wenn eine Oberfläche gebaut wird – kostet sonst nichts.
- **Designer in Solo und Kunde:** einmal `entwurf` zu Beginn, `treue` je Abschnitt bzw. Meilenstein mit konkreter Mängelliste (statt je Paket).


## 3.16.0 – Drei Besetzungen: so viel Team wie nötig

Anlass: Simons Vergleich „SiRo habe ich an einem Nachmittag mit einem Chat gebaut, und jetzt reden wir über Tage?“ – am 30.09. entstanden in SiRo in rund zwei Stunden Anmeldung mit Rollen, Sicherung, Rechnungsprüfung, E-Rechnung und Einstellungen. Das Team brauchte in M7 für fünf Pakete 11,5 Stunden mit 87 Agentenläufen; den Großteil der Zeit und des Kontingents kostete Kontrolle, nicht das Bauen. Den wirksamsten Teil der Sicherheit liefern die Schranken ohne KI und ein unabhängiges Review je Abschnitt.

- **Besetzung Solo (Standard):** Der Projektleiter baut selbst, Feature für Feature mit Tests; nach jedem Feature die Test-Schranke mit der neuen Rolle `solo` (Code und neue Tests frei, geänderte bestehende Tests als Warnung, übersprungene oder leere Tests, Geheimnisse und gefährliche Muster weiter rot). Je Abschnitt ein `reviewer` (gesamt, mit Sicherheit und neuer Pflichtfrage 14 zu geänderten bestehenden Tests). Bei Risiko-Auslösern einmal der Sicherheitsprüfer mit Angriffsversuchen vor der ersten echten Nutzung.
- **Besetzung Kunde:** zusätzlich Architekt (Rückgrat, Sicherheits-Grundgerüst), Kritiker mit Bauplan-Probe, Fachprüfer bei Berechnungen, verdeckte Abnahmetests, je Meilenstein Tester, Reviewer, Sicherheitsprüfer parallel, vor der Übergabe Produktprüfer und Sicherheits-Tor. Gebaut wird vom Projektleiter; nur große, klar trennbare Teile von bis zu 3 Entwicklern parallel, ohne Prüfer je Paket. Keine Abwägungsrunde, kein Gastgeber, kein Langfrist-Architekt (auf Zuruf möglich).
- **Besetzung Voll:** der bisherige Ablauf mit Entwicklern je Paket und allen Prüfern – für hohes Risiko.
- Wahl nach Projekt und Risiko-Auslösern, in der Startfreigabe genannt; fest mit `"besetzung"` in `.claude/dev-team.json` (darf der Projektleiter ohne Freigabe setzen, ebenso `autopilot`). Der Sitzungsstart nennt die Besetzung.
- Grundgesetz: „Teamzwang“ wird „Besetzung“ + „Feste Rollen“ (wenn Agenten, dann nur die aus `team.json`); die Stufen gelten für die Besetzung Voll.
- Team-Tafel 0.3.1: „Gerade kein Agent – der Projektleiter arbeitet selbst“.
- Tests: Rolle `solo`, Besetzung selbst einstellen.


## 3.15.0 – Ein Stopp oder keiner: Simon muss sich nicht mehr um den Lauf kümmern

Anlass: Pilotnacht M7 in `ichkannalles` (03.11. 20:13 bis 04.11. 07:41: 87 Agentenstarts, davon 10 Klarstellungen des Architekten mitten im Bau, 18 Tester-Läufe für Vorarbeit und Umstellungen, 14 Sicherheitsprüfungen, nach jeder Fix-Runde Nachprüfung durch drei Prüfer, ab 23:20 nur noch ein Entwickler gleichzeitig) und Simons Vorgabe „Fehler und Umstände sollen im Team gelöst werden, ich hätte gern keine Stopps mehr“. Was die Nacht langsam machte: alles nacheinander (M7-3 und M7-4 hingen aneinander), sechs Klarstellungen des Architekten mitten im Bau, Fertigmeldungen zurückgewiesen wegen fehlender Freigaben, fertige Pakete nur im Container, Fragen an Simon, deren Text nirgends stand.

- **Ein Stopp statt drei:** Stopp 1 entfällt; Anforderungen, Verständnisfragen, Plan, Entscheidungen und alle nötigen Freigaben kommen in **einer Startfreigabe**. Stufe Klein läuft ohne Rückfrage. Harte Stopps halten nur das betroffene Paket an, der Rest läuft weiter.
- **Autopilot (ganz ohne Stopp):** „Autopilot“ beim Auftrag oder `"autopilot": true` in `.claude/dev-team.json`. Entscheidungen nach Empfehlung (im Abschlussbericht zum Prüfen), unbestätigte Fachregeln als „vorläufig“ gekennzeichnet, was nur Simon darf (bestehende Abnahmetests ändern, veröffentlichen, Geld, Daten löschen), wird gebaut, geprüft und geparkt statt gewartet.
- **Technische Freigaben ohne Simon** (Simon: „von Abnahmetests habe ich keine Ahnung, das kann er machen“): Einen bestehenden Abnahmetest an eine geänderte Anforderung anpassen, Format-/Altdaten, Testeinstellungen – das prüft ein frischer `kritiker` im neuen Modus `freigabe` (verlangt eine Anforderung genau diese Änderung? ist der neue Test mindestens so streng? ist die Geltung eng? ist es wirklich nicht fachlich?), bei 🟢 trägt der Projektleiter die Zeile ein. Der Bedarf wird vor dem Bau ermittelt und in einem Auftrag geprüft; mitten im Lauf sofort. Fachliche Sollwerte und Fachregeln bestätigt weiterhin nur Simon (Autopilot: als „vorläufig“ gebaut).
- **Merge nach `main` durch den Projektleiter** (Simon: „ich klicke sowieso immer auf Merge“): am Auftragsende, wenn alles belegt grün ist; liefert `main` automatisch aus, zusätzlich das Sicherheits-Tor. Per Pull Request mit dem Abschlussbericht als Beschreibung. Die Sperrregel `git push origin main` entfällt (wird aus bestehenden Projekten entfernt), Force-Push bleibt gesperrt.
- **Nachprüfen nur, wer Befunde hatte:** Nach einer Fix-Runde prüft der Reviewer alle Befunde mittel/niedrig mit; Designer und Sicherheitsprüfer prüfen nur bei eigenen Befunden „kritisch“/„hoch“ selbst nach. In M7 liefen nach jeder Fix-Runde drei Prüfer erneut.
- **Bauplan-Probe:** Der Kritiker liest jeden Bauplan, als müsste er ihn allein bauen, und listet alle Rückfragen je Paket (Pflichtfrage 9); der Architekt beantwortet sie in einer Runde vor der Startfreigabe. Eine Rückfrage mitten im Bau ist ein Befund gegen den Bauplan.
- **Schnittstelle zuerst:** Abhängige Pakete laufen parallel gegen einen vorab festgelegten Vertrag (Typen, Signaturen, Formate); der Plan nennt den kritischen Pfad, läuft mehr als die Hälfte nacheinander, wird neu geschnitten (Architekt; Kritiker Pflichtfrage 10).
- **Fragen nur ausgeschrieben:** Jede Frage an Simon steht vollständig in `docs/OFFENE_FRAGEN.md` (neue Vorlage: Fragen, Freigaben als fertige Zeilen, „Nur Simon“-Liste mit Anleitung). Ein Verweis auf nicht Ausgeschriebenes gilt als nicht gestellt. Die „Nur Simon“-Liste hält den Lauf nie an.
- **Projekteinstellungen selbst aktuell:** Meldet der Sitzungsstart veraltete Projekteinstellungen, bringt der Projektleiter den Dev-Team-Teil selbst auf den Stand (`settings_zusammenfuehren.py`, eigene Einträge bleiben) und sagt es Simon in einer Zeile.
- **Team-Tafel 0.3.0:** zählt „Nur Simon“-Punkte getrennt von Fragen (eigene, ruhige Karte); Vorlagenzeilen zählen nicht.


## 3.14.1 – Rest aus dem Pilot M3–M7

Was aus dem früheren Umbau (PR #8) auf `main` noch fehlte; der Rest steckt schon in 3.13/3.14.

- **Entwickler: Opus für `mittel` und `schwer`**, Sonnet nur für `einfach` – Ergebnis des Versuchs aus 3.12 (Pilot M3–M6: Opus 0–1 Nachbesserungsrunde je Paket, Sonnet 1–2). Standardmodell im Steckbrief jetzt Opus.
- **Designer nach Risiko:** reine Oberflächen-Pakete ohne Daten- oder Eingaberisiko sieht er einmal gesammelt am Meilenstein-Ende statt je Paket.
- **Kleiner Folge-Meilenstein:** eine gemeinsame Gesamtprüfung statt zwei.
- **Merge-Schranke rot nur durch Zeitüberschreitung:** einmal ohne parallele Testläufe wiederholen, flackernde Tests an den Tester.
- **Cloud:** fertig geprüfte Paketstände, die auf eine Freigabe warten, als `dev-team/zwischenstand-<paket>` pushen statt nur im Container (M7: fünf fertige Pakete lagen über Nacht nur lokal); entfernte Branches löscht nur Simon.
- **fehlerprobe.py** nennt bei „UNGÜLTIG“ die Zeile mit dem Ladefehler.
- **Lektionen** (Rückfall-Datei): Gleitkomma-Grenzwerte, Gegenprobe-Suchtext, userEvent mit Fake-Timern, Sichtprüfung von Überlagerungen.

## 3.14.0 – Sicherheit: einfache Lücken kommen nicht mehr durch

Anlass: Simons Vorgabe „man darf sich nicht durch einfache Lücken hacken lassen – gerade bei Kundenprojekten“ und seine Liste der zwölf häufigsten Schwachstellen bei KI-Entwicklung. Bisher hing Sicherheit vollständig am Urteil des Sicherheitsprüfers und des Reviewers; es gab keine technische Sperre im Projektcode, keine Regel für den Browser-Code und keine echten Angriffsversuche.

- **Sicherheits-Schranke** (`scripts/pruefe_sicherheit.py`, ohne Zusatzpakete und ohne Netz), läuft in der Test-Schranke bei jedem Paket und Merge für jede Rolle:
  - Schlüssel bekannter Anbieter (AWS, GitHub, Stripe, Google, OpenAI, Anthropic, Slack, SendGrid, Azure) und private Schlüssel – ohne Ausnahme, mit Hinweis „beim Anbieter sperren und neu erzeugen“; feste Passwörter/Schlüssel im Code; Zugangsdaten in Adressen; versionierte `.env`-, Schlüssel- und Zertifikatsdateien. Gefundene Werte werden nie ausgegeben.
  - **Browser-Code:** Variablen mit `VITE_`, `NEXT_PUBLIC_`, `REACT_APP_`, `PUBLIC_` usw., deren Name nach Geheimnis klingt (öffentliche wie `…PUBLISHABLE_KEY`/`…ANON_KEY` ausgenommen).
  - **Gefährliche Muster:** zusammengesetztes SQL, Shell mit eingesetzten Werten, Pfad/Adresse/Weiterleitung aus der Anfrage (Path Traversal, SSRF, Open Redirect), Anfrage-Daten ungefiltert ins Datenmodell, `innerHTML`/`eval`, verschluckte Fehler, interne Fehlerdetails an Nutzer, schwache Verfahren für Passwörter/Zufallswerte, JWT ohne Signatur, abgeschaltete Zertifikatsprüfung, CORS „*“, unsichere Deserialisierung, Debug an, Anmeldedaten im Browser-Speicher. Bewusste Ausnahme nur mit `dev-team: sicher – <Grund>` in der Zeile (Warnung, wird einzeln bewertet).
  - Am Meilenstein: ausgelieferter Build (Schlüssel und Werte aus der lokalen `.env` im Browser-Code, Quellkarten) und der Scanner für Lücken in Abhängigkeiten (`sicherheitsbefehl`, ohne Netz „nicht geprüft“ statt rot). Vor der Übergabe die ganze Git-Historie.
  - Unterlagen und Entwürfe (`docs/`, `design/`) nur auf Geheimnisse geprüft. Am Stand von `ichkannalles` nachgeprüft: drei Stellen zum Bewerten, keine Geheimnisse.
- **Sicherheitsprüfer:** neuer Modus `angriff` – einfache Angriffe gegen die lokal laufende Anwendung wirklich ausprobieren (fremde ID, ohne Anmeldung, Injection, XSS, Pfade/interne Adressen, Massenanmeldung, große Eingaben, Fehlerseiten, Header, Cookies, Browser-Code), mit Beleg. Pflichtfragen 9–12 (Werkzeuge selbst ausgeführt, Browser-Code, Gleichzeitigkeit/Fehler/Backup, Angriffsversuche). Läuft am Meilenstein und vor jeder Übergabe.
- **Tester:** Pflicht-Fälle Sicherheit und Fehler (fremde Daten, ohne Anmeldung, bösartige Eingaben, gleichzeitige Änderung, Fehlschlag, doppelt absenden) und eine Fall-Matrix je Anforderung.
- **Architekt:** Sicherheits-Grundgerüst bei jedem Risiko-Auslöser (Geheimnisse nur auf dem Server, Berechtigung an einer Stelle mit Architekturtest, Eingaben an der Grenze, Fehler-Konvention, Gleichzeitigkeit, bewährte Anmeldung, Sicherheits-Header, Sicherheits-Linter und Scanner, Backup, signierte Updates).
- **Reviewer:** Pflichtfrage 8 prüft Sicherheits-Schranke, jede `dev-team: sicher`-Stelle und für jede neue Operation Berechtigung plus Test mit fremder ID.
- **Übergabe:** Sicherheits-Tor (Schranke mit Historie und Build, Scanner, Angriffsversuche ohne „kritisch“/„hoch“); Betriebs-Checkliste mit getesteter Wiederherstellung für jede Anwendung mit Daten.
- **Checkliste `sicherheit`:** Übersicht „Die häufigsten Schwachstellen und wer sie abfängt“ – alle zwölf Punkte aus Simons Liste plus weitere, je mit technischer Prüfung und Besitzer (liegt in der Checkliste, die der Sicherheitsprüfer liest; im Grundgesetz nur die Kernregeln, damit nicht jede Sitzung die ganze Tabelle lädt). Grundgesetz: Befunde „kritisch“/„hoch“ werden nie zurückgestellt. Neue Risiko-Auslöser: mehrere Nutzer an denselben Daten, Daten von außen (Upload/Import), Zahlungen, externe Dienste. Checkliste `sicherheit` mit Mindeststandard für Kundenprojekte.
- **Gegenfrage (Simons Vorgabe „ist harmloser Code wirklich harmlos?“):** Jedes „harmlos“, „entfällt“ oder „✅“ bei einer Sicherheitsfrage braucht Angriffsweg, Grund, warum er scheitert, und Beleg – sonst „nicht geprüft“. Entwickler: Selbstprüfung Punkt 9 für jede Stelle mit Daten von außen. Reviewer: versucht jede Warnung und jede Ausnahme selbst auszunutzen; gelingt ein plausibler Angriffsweg, ist es „hoch“. Sicherheitsprüfer: Pflichtfrage 13. Wer eine Ausnahme schreibt, bewertet sie nie selbst.
- **Intern heißt nicht sicher:** auch bei Anwendungen nur im Firmennetz Rechte, Injection, Geheimnisse, Fehler, Gleichzeitigkeit und Backup voll; nur Header, Massenanmeldung und externer Penetrationstest entfallen. Der Plan nennt den Einsatz (intern/öffentlich).
- **Nach unabhängiger Prüfung neu kalibriert:** Rot nur noch, was fast sicher falsch ist; Unscharfes (Mass Assignment, verschluckte Fehler, Browser-Speicher, CORS, Deserialisierung, Fehlertexte an Nutzer, schwache Hashes) ist eine Warnung, die der Reviewer einzeln bewertet – sonst hätte harmloser Alltagscode (Speicher-Schutz mit `catch {}`, Firebase-Schlüssel, „Select … from“ in UI-Texten, `innerHTML = ""`) den Lauf blockiert. Gemessen an rund 200 typischen Fällen: von 103 gefährlichen werden 82 gefunden (51 rot, 31 Warnung); die übrigen sind fast alle Datenflüsse über mehrere Zeilen, die kein Muster sieht (dafür Tests und Angriffsversuche). Von 72 harmlosen bleiben 59 frei, 11 werden Warnung, 2 rot (beide vertretbar). Außerdem: feste Schlüssel als Rückfallwert (`process.env.X || "…"`), Namen wie `SECRET_KEY`/`dbPassword`/`token`/`…Key`, Browser-Variablen auf `_KEY`, mehrzeiliges SQL, Shell über `spawn('sh', ['-c', …])`, Dateinamen mit Umlauten oder Leerzeichen, große oder binäre Dateien (kein Hängen mehr), `npm audit` mit Lücken wird nie als „kein Netz“ gedeutet, Entwickler-Werkzeuge (`scripts/`, `tools/`) nur Warnung, ausgetauschte Schlüssel in der Historie über `docs/SCHLUESSEL_GETAUSCHT.md` quittierbar, veralteter Build-Ordner wird nicht geprüft statt falsch.
- **Stiller Durchlauf und Team-Tafel:** Während eines freigegebenen Auftrags schreibt der Projektleiter nichts mehr in den Chat (keine Zeilen vor/nach Agenten, keine Zwischen- oder Meilensteinberichte) – nur bei festen Stopps, auf Simons Frage (kurz) und wenn er etwas braucht, das nur Simon kann. Den Stand zeigt die **Team-Tafel** (`dev-team-tafel` 0.2.0, neu gestaltet: Kopf mit farbigem Zustand „Läuft / Offene Punkte / Braucht dich / Bereit“, Hinweiskarte für Entscheidungen, Fortschrittsbalken, Abschnitte mit Laufzeiten rechtsbündig) neben dem Chat: neu mit „🔴 Braucht dich“ und offenen Fragen ganz oben, dem Stand-Kasten aus `docs/STATUS.md`, Durchlauf aktiv ja/nein, Kurzzeile in der Statusleiste; findet jetzt auch `docs/status.md` (in der Cloud zählt die Schreibweise). Die Projekteinstellungen schalten die Tafel ein.
- **Warten ohne Text, Durchlauf-Wächter repariert:** Wartet der Projektleiter auf Agenten, endet seine Runde ohne jeden Text (kein „Ruhig weiter“, kein Status-Link). Der Durchlauf-Wächter zählte ein Agentenende je Meldung – ein Agent, den die Fertig-Prüfung zurückschickt, endet aber mehrmals. Dann galt „niemand läuft mehr“, der Projektleiter wurde aufgescheucht und schrieb jedes Mal eine Zeile (gesehen in `ichkannalles`). Jetzt zählt jedes Agentenende je Kennung einmal (letzte 4 Stunden); ein seit 45 Minuten stiller offener Start gilt als hängen geblieben.
- **Schlankerer Ablauf** (aus dem Agenten-Protokoll von `ichkannalles`, rund 450 Läufe): Sicherheitsprüfer je Paket nur bei Risiko-Auslöser im Bauplan (in M6 waren es sechs Einzelläufe), Code- und Angriffsprüfung in einem Lauf, Tester-Vorarbeit für eine Paketgruppe in einem Auftrag, blinder Lauf der verdeckten Tests nie über einen Agenten, Architekt plant so, dass Vorarbeit selten nötig ist. Grundgesetz um rund 4.300 Zeichen kürzer als im ersten 3.14-Stand.
- Tests: `tests/test_sicherheit.py` (Anbieter-Schlüssel ohne Ausnahme, Platzhalter, Browser-Variablen, Muster JS und Python, Ausnahme mit Begründung, Tests und Unterlagen, versionierte `.env`, Build mit Server-Geheimnis, Historie, Schranke sperrt jede Rolle).


## 3.13.0 – Vollautomatisch: voller Kontext und Freigaben halten den Lauf nicht mehr an

Anlass: Simons Vorgaben „das Team soll eigenständig alles fertig bringen“ und „nicht noch 20 Verbesserungsrunden“. Ausgewertet: die Lektionsvorschläge aus `ichkannalles` (Meilensteine M3–M6), die Freigabe-Zeilen, die Simon von Hand eintragen musste (vier in drei Tagen, zuletzt `m6-referenz-format`, das wegen „ordner/“ statt „ordner/**“ zusätzlich nicht griff), und die Doku von Claude Code zu Zusammenfassung, Hooks und Agenten.

**Voller Kontext – automatisch weiter**
- `autoCompactWindow: 400000` in den Projekteinstellungen: Claude Code fasst bei 400.000 statt rund 967.000 Tokens zusammen (1-Mio-Modelle). Jeder Schritt liest den ganzen Kontext neu, sehr lange Kontexte machen ungenauer; der Stand liegt ohnehin in Dateien. Eigener Wert eines Projekts bleibt.
- **Kontext-Wächter** (`scripts/kontext.sh`, Bash mit tail/grep, rund 20 ms) misst die echte Kontextgröße (letzte Token-Abrechnung im Sitzungsprotokoll). Projektleiter: ab 70 % „STATUS aktuell halten“, ab 85 % „jetzt `docs/SITZUNGSUEBERGABE.md` schreiben (neue Vorlage), committen, weiterarbeiten“. Kein Stopp, keine Frage an Simon.
- Nach dem Zusammenfassen (SessionStart, Quelle `compact`) lädt der Sitzungsstart Grundgesetz und Übergabe wieder; der Durchlauf bleibt an. In einer neuen Sitzung genauso.
- Agenten: eigene Grenze 200.000 (`kontext_grenze_agent`). Wer sie erreicht, schließt sauber ab (BLOCKIERT „Kontext voll“), ein frischer Agent macht weiter – zählt nicht als Fix-Runde.

**Keine Handstopps mehr für Routine-Freigaben**
- **Prüfsummen der Abnahmetests werden nur ergänzt:** neue Abnahmetests eines Meilensteins kommen ohne Freigabe dazu. Vorher ersetzte `abnahme_pruefsummen.py --schreiben` die Liste und verlangte deshalb bei jedem Meilenstein eine Freigabe (und jede Schranke danach `--freigabe cockpit-welle3`). Ein versionierter Eintrag ändert sich weiter nie ohne Simon; eine freigegebene Änderung wird in der Liste vermerkt und danach ohne erneute Freigabe anerkannt.
- **Neue Referenzdateien legt der Tester an** (eingefrorene Altdaten, unabhängig hergeleitete Werte, `LIESMICH.md` mit Herkunft). Nur bestehende Referenzwerte ändern/löschen braucht Simon.
- **Einstellungen verschärfen ohne Freigabe:** Prüfbefehle in `zusatzbefehle`/`meilensteinbefehle` ergänzen (z. B. den Pflicht-Mutationstest der Fachsoftware) und Kontextgrenzen setzen. Testbefehl, Zählmuster, Setup, `plugin_stand` und Entfernen bleiben freigabepflichtig.
- Freigaben: ein Ordner in der Geltung (`tests/referenz/x/` oder `tests/referenz/x`) deckt alle Dateien darin; mehrere Stichwörter mit `--freigabe a,b` oder mehrfach `--freigabe`.
- Grundgesetz: **Simon nur fragen, was nur Simon kann** (Produkt-/Fachentscheidungen, Konten/Geräte/Zahlungen, geänderte bestehende Referenzwerte oder Abnahmetests, Unumkehrbares). Alles andere entscheidet der Projektleiter nach Empfehlung des zuständigen Agenten und informiert.

**Reibung aus dem Pilot beseitigt**
- **Tester- und Architekt-Vorarbeit** auf dem Paketzweig (Commit-Betreff `Tester-Vorarbeit P3: …` / `Architekt-Vorarbeit P3: …`): Die Schranke rechnet sie nicht dem Entwickler zu, solange er die Dateien danach nicht ändert; Vorarbeit mit Programmcode ist rot. Vorher: rote Vorarbeit auf dem Arbeitsbranch blockierte parallele Pakete, und Vorarbeit im Entwickler-Worktree galt als Entwickler-Verstoß (M6-1/M6-2/M6-3/M6-4). Entwickler: Tests der Vorarbeit dürfen am Startpunkt rot sein. Architekt: Bauplan hat einen eigenen Punkt „Vorarbeit“. Tester: Modus `vorarbeit`.
- Entwickler dürfen Anleitungen und Hilfetexte unter `docs/` schreiben, die der Bauplan nennt (neuer Bereich `doku`); die Prozessdateien des Projektleiters bleiben gesperrt.
- **Wächter:** `npm ci`/`npm install` (auch pnpm/yarn) in einem Worktree mit verknüpftem `node_modules` ist für alle Rollen gesperrt – leerte im Pilot den Hauptordner. Reines Bash, kein Programmstart.
- **Prüfberichte:** Berichte, die ein Agent über SubagentHandback abgibt, landen vollständig in `docs/pruefberichte/` (vorher nur „Bericht übergeben.“).
- Projektleiter committet eigene Dateien nur mit ausdrücklichen Pfaden.

**Abgesichert nach unabhängiger Prüfung des Umbaus** (frischer Prüf-Agent, 12 Befunde, alle eingearbeitet)
- Vorarbeit zählt nur, wenn der Projektleiter den Commit unter `.dev-team/vorarbeit/<Hash>` einträgt (für Entwickler gesperrt) – der Betreff allein konnte vom Entwickler selbst geschrieben werden.
- Prüfsummen-Einträge verschwinden nie; eine Freigabe für einen geänderten Abnahmetest muss die Liste **und** genau diesen Test nennen und steht bei jeder Schranke im Testnachweis. Vermerk-Format erlaubt Leerzeichen im Testnamen.
- Bereich `doku` nur für Markdown (`docs/**/*.md`) – Testdateien unter `docs/` bleiben geschützt.
- Entwickler dürfen `.claude/dev-team.json` nie ändern (auch nicht „verschärfen“); ein ergänzter Mutationstest zählt nur mit echtem Aufruf und Schwelle ≥ 60.
- Kontext-Wächter: Modelle mit 200.000er Fenster werden am Modellnamen erkannt; ab Stufe 1 wird bei jedem Aufruf gemessen; nur Antworten des Modells zählen (nicht Abrechnungen in Werkzeugergebnissen).
- Jeder feste Stopp entfernt auch die Übergabe – sonst schaltete eine neue Sitzung den Durchlauf wieder ein.
- Wächter: `yarn test`/`yarn build` bleiben erlaubt; `cd <worktree> && npm ci` und Befehle mit Anführungszeichen werden erkannt.

**Umstieg bestehender Projekte (einmalig, ohne Simon):** Meldet die Schranke „Eintrag … fehlt“, führt der Projektleiter `abnahme_pruefsummen.py --schreiben` aus – das nimmt die Einträge wieder auf, die ältere Versionen beim Neuschreiben entfernt hatten. Wurde ein aufgedeckter Test früher mit Freigabe geändert, mit `--freigabe <dieses Stichwort>` (am Stand von `ichkannalles` geprüft: `--freigabe m5-format-v3`, danach grün).

**Geprüft und bewusst nicht gemacht**
- Skills fest in Agenten laden (`skills:` im Steckbrief): Die Dev-Team-Skills sind Abläufe für den Projektleiter; ihr voller Text käme bei jedem Agentenstart mit (Tokens) und würde Agenten Projektleiter-Schritte vorgeben. Die einzige Checkliste für einen Agenten (`sicherheit`) bekommt der Sicherheitsprüfer schon als Datei.
- `effort`/`color`/`memory` je Agent: kein messbarer Nutzen gegenüber den Modellregeln, `memory` würde projektübergreifend Wissen am Gehirn vorbei sammeln.

**Einmal je Projekt:** `/dev-team:projekt-aufnehmen` (bringt `autoCompactWindow` und die Hooks des Kontext-Wächters; der Sitzungsstart erinnert).

Tests: Kontext-Wächter (Stufen, Grenzen aus Einstellungen/Projekt, Agenten-Protokoll, Zurücksetzen, Sitzungsstart nach `compact`), Prüfsummen nur ergänzen inkl. Vermerk, Ordner-Freigabe und mehrere Stichwörter, neue Referenzdateien durch den Tester, Vorarbeit (erkannt / danach geändert / mit Programmcode), Anleitungen unter `docs/`, Einstellungen verschärfen, Handback-Bericht, `npm ci` im verknüpften Worktree.

## 3.12.0 – Schneller ohne Qualitätsverlust: Durchlauf, eine Prüfrunde, Selbstprüfung, ehrliche Gegenproben

Anlass: Auswertung von Meilenstein 2 in `ichkannalles` (30.10.2026). Fast jedes Paket brauchte 1–2 Nachbesserungsrunden für dieselben Punkte; Gegenproben meldeten in Node-Projekten immer „ERKANNT“; viele Berichte in `docs/pruefberichte/` enthielten nur die Kopfzeile. Simons Vorgabe: „Effizienz ohne Qualitätsverlust – bau das so um.“

Messung im Pilot (Agenten-Log 28.–30.10.): Simon musste rund 80-mal „mach weiter“ und rund 25-mal „wie weit bist du / Link zum Stand“ schreiben – der Lauf stand jedes Mal, bis er sich meldete. Das war der größte Zeitfresser, vor den Nachbesserungsrunden (28 in Meilenstein 2).

- **Durchlauf-Wächter** (`scripts/durchlauf.sh`, Stop-Hook): Nach Simons Freigabe legt der Projektleiter `.dev-team/durchlauf` an. Will er ohne festen Stopp anhalten, schickt ihn der Hook einmal zurück an die Arbeit; laufen Agenten im Hintergrund (Starts minus Enden in `kennzahlen.jsonl`), darf er warten. Vor Stopp 3 oder einem harten Stopp löscht er die Datei. Regeln „Durchlaufen ohne Leerlauf“ im Skill `auftrag`, eine Zeile im Grundgesetz.
- **Stand ohne Nachfragen:** Kasten „Jetzt / Zuletzt fertig / Als Nächstes / Geschätzt fertig / Fortschritt“ oben in `docs/STATUS.md`, jede Nachricht an Simon endet mit dem Link. In Cloud-Sitzungen wird der Arbeitsbranch nach jedem Merge gepusht.
- **Eine Prüfrunde je Paket:** Reviewer und Designer prüfen gleichzeitig, der Projektleiter führt die Befunde zu einer Liste zusammen, der Entwickler bessert einmal nach.
- **Kein doppelter Ausgangslauf:** Die grüne Schranke im Hauptordner hinterlegt `.dev-team/gruen/<commit>`; `worktree_vorbereiten.py` meldet dann „AUSGANGSLAGE BELEGT GRÜN“ und der Entwickler spart sich einen vollen Testlauf je Paket.
- **Verdeckte Tests in der Cloud gesichert** (`scripts/verdeckt_sichern.py`): eigener Branch `dev-team-verdeckt` (eigener Index, Arbeitsordner unberührt, nie zusammengeführt); der Sitzungsstart holt sie in einer neuen Cloud-Sitzung zurück und prüft die Prüfsummen. Der Wächter sperrt den Branch für Entwickler.
- **Veraltete Projekteinstellungen werden erkannt** (alter Wächter mit `onFailure: block`/ConfigChange, fehlende Startmarke, fehlender Durchlauf-Wächter) – in `ichkannalles` lief deshalb vor jedem Werkzeugaufruf der alte Wächter bis zu 60 s, und die Laufzeitmessung fehlte (2 Startmarken auf über 140 Agentenläufe).
- **Versuch Opus für mittlere Pakete:** abwechselnd Sonnet/Opus, Auswertung der Nachbesserungsrunden im Meilenstein-Bericht.
- **Selbstprüfung vor dem Review** (Steckbrief `entwickler`, Pflichtfrage 10): Plan-Treue, Gegenproben, Grenzfälle, Sichtprüfung bei allem Sichtbaren, keine Duplikate, Texte und Werte mit Herkunft, bestehende Tests nicht ändern, Schranke. Je Punkt erledigt / nicht zutreffend / Grund im Bericht. Eine projekt-eigene `docs/SELBSTPRUEFUNG.md` gilt zusätzlich. Der `reviewer` prüft sie stichprobenartig nach (wiederholt Gegenproben, sieht Bildschirmfotos an; Pflichtfrage 13).
- **`fehlerprobe.py` repariert:** `node_modules` wird aus Worktree bzw. Hauptordner verknüpft statt weggelassen (vorher scheiterte jeder Lauf am Import und galt als „ERKANNT“). Neu: Leerlauf ohne Ersetzung muss grün sein; rot nur wegen Lade- oder Syntaxfehler ergibt „UNGÜLTIG“ (Exit 2) statt eines Treffers; `--befehl` für einen schnellen Lauf nur der passenden Testdateien; Zeitgrenze wird sauber gemeldet. Ersetzt das projekt-eigene `gegenprobe.sh` aus dem Pilot.
- **Vollständige Berichte:** `agenten-log.sh` und die Fertig-Prüfung lesen den Bericht aus dem Agenten-Protokoll (`agent_transcript_path`), wenn `last_assistant_message` leer ist (Hintergrund-Agenten). Ereignisse ohne Agententyp (in Cloud-Sitzungen kam dort Simons Chatnachricht an, „? | mach weiter“) werden nicht mehr protokolliert. Neues Hilfsskript `scripts/letzte_nachricht.py`. Damit greift die Fertig-Prüfung der Entwickler auch bei Hintergrund-Agenten wieder.
- **Auftrag:** Bauplan-Änderungen an bestehenden Tests sind Tester-Vorarbeit in einem eigenen Commit vor der Paketvergabe; neue Testfälle als neue Testdatei. Jeder Entwickler-Auftrag nennt die Selbstprüfung; Aufträge klein und klar begrenzt.
- **Abhängigkeits-Schranke stürzt nicht mehr ab** bei Manifesten, die nicht UTF-8 sind (UTF-16 aus `pip freeze >` in der PowerShell, cp1252): vorher `UnicodeDecodeError`, die Schranke lief gar nicht. UTF-16 wird erkannt und richtig gelesen.
- **Test-Schranke:** Fachregeln unter „Vorgeschlagen (… noch nicht bestätigt)“ zählen nicht mehr als bestätigt (das Wort „bestätigt“ in der Überschrift löste einen Fehlalarm in der Abschluss-Schranke aus). Bestätigt ist nur ein Abschnitt, dessen Überschrift mit „Bestätigt“ beginnt, oder eine Zeile mit Spalte „bestätigt“.
- **Test-Schranke, parallele Pakete:** Der Vergleich „weniger bestandene Tests als beim letzten grünen Lauf“ gilt nur noch, wenn der gemerkte Stand ein Vorgänger des geprüften ist. Vorher blockierte ein gemergtes Nachbarpaket (mit neuen Tests) jedes parallel gestartete Paket (Pilot: M3-1 blockierte M3-2).
- **Lektionen** (Rückfall-Datei): Selbstprüfung, Tester-Vorarbeit als eigener Commit, gültige Gegenprobe.
- Tests: `tests/test_bericht.py` neu, drei neue Fehlerprobe-Tests, je ein Test für Nicht-UTF-8-Manifeste und vorgeschlagene Fachregeln, `tests/test_durchlauf.py` (Durchlauf-Wächter, Sicherung der verdeckten Tests), Grün-Nachweis und Ausgangslage.

## 3.11.0 – Minimaler Wächter, Team ohne Selbstblockade

Anlass: Pilot „Unöder Haus“ (28./29.10.2026) und eine Cloud-Sitzung in `ichkannalles`, die sogar `git push` nicht mehr ausführen durfte. Der alte Wächter (1.500 Zeilen Python, vor jedem Werkzeugaufruf) blockierte bei Last alles, sperrte normale Arbeit (App starten, Browser, npx, Speicherorte) und legte ganze Läufe lahm. Simons Vorgabe: Das Team soll Vorteile bringen – der Wächter so minimal wie möglich.

- **Wächter neu, reines Bash, ohne Python** (`scripts/waechter.sh`). Er prüft nur noch, und nur bei Entwickler und Tester:
  1. Entwickler und Tester reden nicht miteinander (keine Agenten starten, keine Nachrichten).
  2. Der Entwickler ändert keine bestehenden Tests, Testkonfigurationen oder Referenzwerte (neue anlegen und weiter bearbeiten darf er) und rührt die verdeckten Tests unter `.dev-team/` nicht an.
  Für jeden anderen Aufruf endet er sofort ohne weiteres Programm. Kann er nicht laufen, wird nichts blockiert (kein `onFailure: block`).
- **Entfernt:** Erlaubnislisten, Schreibrechte je Rolle als Sperre, Teamzwang-Sperren (eingebaute Helfer, Workflow, unbekannte Werkzeuge, Modellwahl), Shell-Analyse, Schutzschalter und Einstellungsschutz (ConfigChange-Hook), verwaltete Einstellung, Einstellungs-Stolperdraht in der Test-Schranke, Totalsperre in Cloud-Sitzungen ohne Plugin, Sperre `git push origin main*` (traf auch Branches wie `main-1tg5m0`). Das sind jetzt Regeln im Grundgesetz und sichtbar im Agenten-Protokoll.
- **Bleibt ohne zu bremsen:** Test-Schranke (erkennt geänderte Tests/Referenzwerte auch über die Shell), Prüfsummen und blinder Lauf der verdeckten Tests, Fertig-Prüfung der Entwickler, Sperrregeln in den Einstellungen für Force-Push, Push auf main und Geheimnisse.
- **Projekt-Aufnahme räumt auf:** `settings_zusammenfuehren.py` entfernt die alten Sperren und Hooks aus bestehenden Projekten.
- **Worktrees:** `worktree.baseRef: head` auch in den Benutzereinstellungen; `scripts/worktree_vorbereiten.py` übernimmt `node_modules` aus dem Hauptordner (gleiche Lockdatei), statt je Paket `npm ci`; `--trennen` vor neuer Abhängigkeit, `--nur-trennen` vor dem Aufräumen.
- **Auftrag ohne Leerlauf:** Aufnahme-Prüfung als Allererstes; höchstens 5 Pakete je Meilenstein, kein Stopp zwischen Meilensteinen (Simons Freigabe gilt für den Plan); kein einzelnes Vorab-Paket; Testkonfiguration über den Tester; neue Abhängigkeit mit grüner Schranke ist kein harter Stopp; Dev-Server im Hintergrund.
- **Versionswarnung** bei automatischem Update mitten im Auftrag; Hinweis auf alte Projekt-Hooks beim Sitzungsstart.
- **Reibungstests** (`tests/test_reibung.py`): ganzer Auftrag mit allen Rollen nachgespielt; nur die zwei Regeln dürfen sperren.

## 3.10.0 – Jede Frage hat einen Besitzer

- **Grundgesetz „Wer prüft was“:** Sicherheit/Betrieb → Sicherheitsprüfer, Komplexität → Pragmatiker, Struktur → Architekt/Reviewer, Testqualität → Tester, Fachliches → Fachprüfer, Plan → Kritiker.
- **Kritiker:** nur noch 8 Pflichtfragen (Sicherheit, Betrieb und Komplexität entfallen, sie gehören den Besitzern). Reviewer prüft Sicherheitsmuster nur grob.
- **Abwägungsrunde:** einmalige Aussprache bei Widersprüchen, jeder sieht die Urteile der anderen und antwortet kurz.
- **Rückfragen** (Entwickler → Architekt u. a.) beantwortet der Projektleiter sofort im selben Schritt.
- Entwickler und Tester sowie die prüfenden Rollen untereinander reden weiterhin nie direkt.

## 3.9.1 – Lücken fallen auf

- **Fehlerbehebung Wächter:** Das Werkzeug `SubagentHandback` (Berichtsrückgabe nur lesender Agenten) war gesperrt, dadurch kamen die Urteile von Kritiker und Abwägungsrunde nicht beim Projektleiter an und der Auftrag blieb stehen. Es steht jetzt in der festen Liste harmloser Werkzeuge, mit Test. Ein Eintrag in `team.json` ist nicht mehr nötig.
- **Sicherheitsprüfer** läuft bei Stufe Normal und Groß immer, nicht mehr nur bei erkanntem Risiko-Auslöser.
- **Auslöser-Checkliste:** Der Plan führt jeden Risiko-Auslöser mit ja/nein und Begründung; der Kritiker prüft sie (neue Pflichtfrage 11).
- **Kritiker, Frage 2:** unbelegte Annahmen und Fachwissen-Lücken einzeln auflisten.
- **Fachwissen-Inventur** (Profil `fachsoftware`): vor dem Bauen Bibliothek gegen Anforderungen abgleichen; Berechnungen ohne bestätigte Regel werden nicht gebaut; jede Lücke geht automatisch an den Rechercheur, das Ergebnis steht sofort als „Vorgeschlagen“ im Gehirn, Simon bestätigt nur noch.
- **Designer** prüft jedes Paket mit Oberflächenänderung vor dem Merge (Aussehen, Anordnung, bei Bedarf neu anordnen), auch bei Excel- und AutoCAD-Oberflächen. Die Ausnahme aus 3.9.0 ist zurückgenommen.

## 3.9.0 – Schlanker Ablauf, Messung

- **Messung:** `.dev-team/kennzahlen.jsonl` bekommt je Agentenlauf eine Startmarke (`ereignis: start`) und ein Ende mit Zeitstempel, Modell, Länge des Berichts sowie Zahl der Befunde „Kritisch“ und „Wichtig“ (Näherung aus dem Berichtstext). So lässt sich je Rolle ausrechnen, was sie kostet und was sie findet, bevor weiter gekürzt wird.
- **Phase 8:** `architekt` Modus `struktur` läuft nur noch bei Stufe Groß, bei Strukturänderung im Meilenstein oder wenn ein Paketreview Strukturbefunde hatte; sonst deckt `reviewer` Modus `gesamt` die Architekturprüfung ab.
- **Gastgeber** Modus `ideen` nur bei Stufe Groß mit Nutzern oder auf Zuruf (`/dev-team:wow`).
- **Designer** entfällt, wenn die Oberfläche in Excel oder AutoCAD vorgegeben ist.
- Abwägungsrunde bleibt unverändert (Simons Vorgabe).

## 3.8.2 – Einrichten auf einem frischen Rechner

- `/dev-team:einrichten privat` bricht mit Gehirn nicht mehr ab, wenn das Plugin als Kopie im Cache liegt (Lektionen kommen aus dem Gehirn).
- Alter Dev-Team-Block ohne Marker in `~/.claude/CLAUDE.md` wird erkannt und mit Simon entfernt, damit nicht zwei Grundgesetze gelten.

## 3.8.1 – Gehirn beim Sitzungsstart abgleichen

- Der Sitzungsstart holt das Gehirn zuerst von GitHub (höchstens 8 Sekunden, ohne Rückfragen, eigene ungespeicherte Änderungen bleiben erhalten). So gelten Lektionen vom anderen Laptop sofort, auch wenn Obsidian dort zu ist. Ohne Netz oder bei einem offenen Konflikt gilt der lokale Stand, mit Hinweis.
- 236 automatische Tests.

## 3.8.0 – Gastgeber für den Wow-Effekt

- **Neuer Agent `gastgeber`** (Opus, nur lesend): denkt an das, woran niemand gedacht hat. Modus `ideen` (Phase 2, Schritt 3c): Nutzerreise vom ersten Start bis zum Weitergeben, Nebensätze aus dem Lastenheft, höchstens drei Wow-Vorschläge mit Aufwand und Prüfkriterium; fehlende Grundanforderungen getrennt als „Lücken im Fundament“. Modus `nachschliff` (Phase 8, Stufe Groß): Verbesserungen für den nächsten Auftrag.
- **Neuer Skill `/dev-team:wow`**: Gastgeber auch außerhalb eines Auftrags, für eine Idee, ein Lastenheft oder ein fertiges Produkt. Gewählte Ideen werden Anforderungen mit A-Nummer und Test, der Rest landet in `docs/wow-ideen.md`, Entscheidungen im Gehirn.
- **`wissen/wow-prinzipien.md`**: zehn Prinzipien (W1–W10) aus Recherche zu Ritz-Carlton, Will Guidara (Eleven Madison Park), Emirates, Disney, Omotenashi, Kano-Modell und Peak-End-Regel, mit Quellen. Quelle der Wahrheit ist die Notiz „Wow-Effekt“ im Gehirn.
- Stopp 2 (Freigabe) zeigt die Wow-Vorschläge zur Auswahl. ANLEITUNG: „bis zu drei“ parallele Entwickler korrigiert.
- `gehirn.py wissen`: keine doppelte Überschrift mehr, wenn die Datei schon eine hat.
- 235 automatische Tests.

## 3.7.0 – Designer, Team-Tafel, Gehirn

- **Neuer Agent `designer`** (Opus): Modus `entwurf` (Gestaltungsrichtung, Farben mit Kontrast 4,5:1, Schriften, Raster, alle Zustände für Desktop und 390 px, echte Texte, Pflichtboden Tastatur/Fokus/44 px), `vorgabe` (`design/vorgabe.md`, `design/tokens.json`) und `treue` (Screenshots 1280×800 und 390×844 gegen `docs/DESIGN.md`). Im Ablauf: Phase 2 bei Oberflächen, Phase 8 Treue-Prüfung. Bereich `design` im Rechtesystem. Produktprüfer prüft zusätzlich Bedienbarkeit nach sieben Punkten.
- **Team-Tafel** als eigenes Plugin `dev-team-tafel`: zeigt neben dem Chat laufende Agenten (Rolle, Modell, Laufzeit), zuletzt fertige, Phase/Ampel, Ergebnisse, Sperren und Testnachweis. Nur lesend; ein Fehler der Tafel verhindert nie einen Agentenstart.
- **Gehirn-Anbindung:** neues Skript `scripts/gehirn.py` (projekt, lektion, entscheidung, wissen) schreibt in Simons Obsidian-Tresor – mit `git pull`, Prüfung auf Zugangsdaten und Sperrwörter (Liste im Gehirn), Commit und Push; streicht nie Zeilen bestehender Wissensnotizen. `claude_md_block.py --gehirn`, Sitzungsstart und Agenten-Kontext laden die bestätigten Lektionen aus dem Gehirn. Abläufe auftrag (Phase 9), lektion, neues-projekt, projekt-aufnehmen, recherche und einrichten schreiben ins Gehirn; ohne Gehirn `docs/GEHIRN_NACHTRAG.md`. `wissen/lessons.md` und `wissen/fachwissen/` sind nur noch Rückfall.
- 231 automatische Tests (neu: `tests/test_gehirn.py`, Klasse `Designer`), dazu 4 Tests der Tafel (`claude plugin test`).

## 3.6.1 – Reibung aus dem Pilotlauf (Meilenstein-Ende)

- Live-Kontrolle 27.10.2026: Ohne verwaltete Einstellung lässt sich der Schutz über `settings.local.json` (`disableAllHooks` + umgelenkter `PATH`) für die nächste Sitzung abschalten – bestätigt. Die verwaltete Einstellung selbst ist noch nicht live geprüft (Einrichten in der Testumgebung abgelehnt); Probe für Simon in ANLEITUNG 9a, Schritt 5.

- Heredocs: Inhalt mit Anführungszeichen (`<<'E'`) wird nicht mehr als Befehl gelesen (Backticks in Notizen lösten Sperren aus); ungequotete Heredocs werden auf `$( … )`/Backticks geprüft.
- Python-Heredocs nur zum Rechnen (ohne Datei-, Netz- oder Prozesszugriff) sind für alle Prüfer erlaubt; Shell-Heredocs werden inhaltlich geprüft statt pauschal gesperrt.
- Neues Skript `scripts/fehlerprobe.py`: Prüfer bauen einen Fehler in eine Kopie ein und sehen, ob die Tests ihn finden – ohne selbst Code zu schreiben (Reviewer, Fachprüfer, Tester, Produktprüfer).
- Entwickler dürfen im System-Temp lesen (Sicherungskopien, Hilfsskripte); Temp-Kopien des blinden Laufs bleiben gesperrt.
- `/dev/full`, `/dev/stdout` u. ä. zählen nicht als Schreibziel.
- 221 automatische Tests.

## 3.6.0 – Befunde der Nachprüfung 3.5.0 (Umsetzung von P0/P1 nachgeschärft)

### Warum
Nachprüfung 3.5.0 (6/10, `docs/AUDIT-3.5.0.md`): Der Einstellungsschutz blockierte nur die laufende Sitzung, `env.PATH` konnte den Wächter umlenken, der Mutationstest zählte wegen Bytecode-Cache zu gut, Prüfsummen ließen sich durch Umbenennen/Löschen umgehen, die Fachregel-Abdeckung passte nicht zur eigenen Vorlage, Tester und Architekt durften wieder beliebige Einzeiler.

### Einstellungen und Wächter-Start
- `einstellungs_schutz.py` entfernt die schädlichen Einträge wieder aus der Datei (schützt auch die nächste Sitzung), erkennt `env.PATH`/`PYTHON*`/`CLAUDE_*` u. a., eigene Hooks in lokalen Einstellungen, pauschale Shell-Erlaubnis und Marktplatz-Umlenkung; prüft nur die geänderte Quelle (kein Dauer-Fehlalarm durch alte Benutzereinstellungen).
- Die Test-Schranke ist rot, solange so ein Eintrag existiert (Stolperdraht auch ohne Hooks).
- `waechter.sh` und `einstellungs-schutz.sh` bevorzugen feste Python-Pfade; der Wächter muss einen Einmal-Code zurückgeben, sonst wird blockiert (ein falsches „python“ fällt auf).
- Neu: `scripts/verwaltete_einstellungen.py` erzeugt die verwaltete Einstellung (managed settings) – der einzige Weg, den Wächter dauerhaft gegen Abschalten zu sichern (ANLEITUNG 9a, macht Simon einmal als Administrator). Ist sie eingerichtet, tritt der Plugin-Wächter zurück.

### Schranken
- Mutationstest: ohne Bytecode-Cache (`PYTHONDONTWRITEBYTECODE`, Cache je Mutante gelöscht), neue Mutation „Rückgabe → None“, Windows über Git Bash.
- Prüfsummen: Liste wird gegen ihre erste versionierte Fassung verglichen; gelöschte verdeckte Tests, fehlende Liste (beim Merge/Meilenstein) und am Meilenstein jede nicht unverändert aufgedeckte Fassung (auch unter anderem Namen) sind rot.
- Abdeckung nur über Testnamen (Syntaxbaum bzw. Titel von `it()/test()`), Lastenheft auch mit Überschriften `## A1`. Fachregeln: F- und R-Nummern im Abschnitt „Bestätigt“ (passend zur Vorlage). Mutationspflicht nur mit echtem Werkzeug (`mutationstest.py`, mutmut, Stryker …).
- Blinder Lauf prüft, dass die verdeckten Tests wirklich mitgelaufen sind (Testzahl mit/ohne).

### Wächter
- Einzeiler und Interpreter-Heredocs mit Netz- oder Prozesszugriff (subprocess, urllib, fetch …) sind für alle gesperrt; Architekt gehört nicht mehr zu den Rollen, die nicht prüfbaren Code ausführen dürfen.
- Projektleiter: gesperrt sind `git pull`, `rebase`, `reset` (außer `--keep ORIG_HEAD` und Entstagen), `branch -f`, `switch -C`/`checkout -B`, `update-index` (außer `--refresh`), `remote add/set-url`, Push an andere Ziele als `origin`, `git -c remote.*/branch.*/push.*`.
- Weitere Veröffentlichungswege gesperrt (`yarn npm publish`, `gem push`, `mvn deploy`, `gradle publish`, `python -m twine`, `setup.py upload`, `git send-email`).
- Höchstens 3 Entwickler gleichzeitig jetzt **technisch** (Zählung über das Agenten-Log, `team.json` → `max_parallele_entwickler`).
- Fehlalarme behoben: Projektleiter liest mit `sed -n`/`awk`, Reviewer mit `git archive | tar -t`, `.claude` im Pfad gilt nicht als Claude-Aufruf.

### Doku
- „Stark erschwert“ ersetzt durch „direkter Weg gesperrt, mit eigenem Skript möglich – deshalb Nachweise“; Einstellungsschutz ehrlich (nur mit verwalteter Einstellung dicht); Fachregeln einheitlich F-Nummern.
- 215 automatische Tests.

## 3.5.0 – Maßnahmen P0 und P1 aus dem Systemaudit (von Simon freigegeben)

### Warum
Systemaudit nach Simons Auftrag (`docs/AUDIT-SYSTEM-3.4.0.md`, 6/10): Schutz-Hooks per Programm abschaltbar, Merge-Prüfung bei Fast-Forward blind, Abnahmetests ohne Spur änderbar, Außenwirkung (Push, Veröffentlichen, Hochladen) nicht gesperrt, Prüfberichte nicht gespeichert, Wirksamkeit nicht gemessen. Simon hat P0 1–6, P1 1–4 und „3 parallele Entwickler“ freigegeben; Verschlankung der Rollen erst nach Messung. Dazu Reibung aus dem Pilotlauf.

### P0
1. **Einstellungsschutz:** neuer Hook `ConfigChange` (`scripts/einstellungs_schutz.py`) blockiert Änderungen, die Hooks, Plugin, Workflows oder Freigaben abschalten, und vermerkt ⛔ im Log. Stolperdraht im Grundgesetz: Einstellungsdateien zu Sitzungsbeginn prüfen.
2. **Merge nur mit `--no-ff` und Nachweis:** Der Wächter lässt `git merge` nur mit `--no-ff` zu, nur wenn für den Branch-Kopf ein grüner Schranken-Nachweis vorliegt, nie auf main/master, kein `--continue`. Die Schranke (`--rolle merge`) ist rot, wenn HEAD kein Merge-Commit ist.
3. **Prüfsummen der Abnahmetests** (`scripts/abnahme_pruefsummen.py` → `docs/ABNAHME_PRUEFSUMMEN.txt`, versioniert mit dem Plan). Jede Abweichung ist in der Schranke rot; Neuschreiben nur mit Simons Freigabe.
4. **Keine Außenwirkung:** Nur der Projektleiter pusht, nur `dev-team/…` mit ausdrücklichem Ziel. Gesperrt für alle: Veröffentlichen (npm/pnpm/yarn publish, twine, cargo, nuget), Hochladen/Senden (`curl -d/-F/-T/-X POST`, `wget --post-*`, scp, rsync host:), Cloud- und Server-Werkzeuge (gh, vercel, docker push, ssh …). Zusatz-Werkzeuge (MCP) nur lesend (Erlaubnisliste).
5. **Cloud ehrlich:** ANLEITUNG Abschnitt 7 – in claude.ai-Projekt-Threads gilt das Team nur mit Plugin-Eintrag in den Projekteinstellungen. `.claude/dev-team-start.sh` darf nur einmal angelegt werden.
6. **Testbefehl und Referenzfälle nur von Simon:** `.claude/dev-team.json` darf der Projektleiter nur ausfüllen, solange sie unversioniert ist; Referenzfälle gar nicht. Beides danach nur über `scripts/geschuetzt_schreiben.py` mit Freigabe (Geltung = Zielpfad), protokolliert mit Prüfsumme in `docs/FREIGABEN_LOG.md`.

### P1
1. **Vollständige Prüfberichte** je Agent in `docs/pruefberichte/` (Link im Agenten-Log), Kennzahl je Lauf in `.dev-team/kennzahlen.jsonl`; beides für Agenten gesperrt.
2. **Blinder Lauf der verdeckten Tests nach jedem Merge** (`scripts/verdeckt_blind.py`): meldet nur grün/rot und betroffene Anforderungsnummern, nie Testnamen oder Werte.
3. **Anforderungs-Abdeckung:** Am Meilenstein-Ende ist die Schranke rot, wenn eine Anforderung (A-Nummer) ohne Test ist.
4. **Fachsoftware:** jede bestätigte Fachregel (R-Nummer) braucht einen Test (Eigenschaftstest über viele Eingaben); Mutationstest in `meilensteinbefehle` ist Pflicht. Neues Skript `scripts/mutationstest.py` ohne Zusatzpakete (Python). Erwartete Rechenwerte nur aus Referenzfällen oder unabhängiger Herleitung.

### Weitere
- **Höchstens 3 parallele Entwickler** (vorher 4).
- Reibung aus dem Pilot: `for`/`if`-Schleifen für den Projektleiter, `ReadNotifications` u. a. als harmlos, bauende Rollen (Entwickler, Tester, Architekt) dürfen Hilfsskripte ausführen (Sicherung über Nachweise), Heredoc-Inhalt zählt nicht als Lesezugriff, `cd` in den eigenen Worktree, `git worktree remove --force` für schon zusammengeführte Worktrees.
- Doku ehrlich: „eigenes Skript kann die Shell-Sperren der bauenden Rollen umgehen – Sicherung über Nachweise“.
- 197 automatische Tests.

## 3.4.0 – Befunde der Nachprüfung 3.3.0, Modellwahl

### Warum
Nachprüfung 3.3.0 (7/10, Tendenz 8, `docs/AUDIT-3.3.0.md`): neue Claude-Code-Werkzeuge (`Monitor`, `Workflow`) liefen am Wächter vorbei, weitere Shell-Wege, Merge-Schranke am Meilenstein-Ende fälschlich rot. Simons Wunsch: Modelle je Agent festlegen bzw. pro Aufgabe wählen, um Token zu sparen. Pilotlauf: Hintergrund-Agenten wurden im unbeaufsichtigten Modus nach 10 Minuten abgebrochen.

### Teamzwang und Werkzeuge
- Der Wächter sieht jetzt **alle** Werkzeuge (Matcher `*`). `Workflow` ist gesperrt (zusätzlich `CLAUDE_CODE_DISABLE_WORKFLOWS`, `disableWorkflows`, Sperrregel). `Monitor` wird wie die Shell geprüft. **Unbekannte Werkzeuge sind gesperrt**, bis Simon sie in `team.json` → `harmlose_werkzeuge` aufnimmt. Zusatz-Werkzeuge (MCP), die Befehle ausführen oder Dateien schreiben, sind gesperrt; Agenten des Teams nutzen keine.
- **Modelle:** Standard je Agent in Steckbrief und `team.json` (`modell`), erlaubte Abweichungen in `modelle`. Prüfer, die Qualität absichern, immer Opus; Entwickler Sonnet, Opus bei Bauplan-Schwierigkeit `schwer` und ab Fix-Runde 3; kein Haiku. Der Wächter sperrt andere Modelle; das Modell steht im Agenten-Log. Der Architekt schätzt im Bauplan die Schwierigkeit.

### Shell
- **Erlaubnisliste für den Projektleiter:** Git, Lese- und Dateibefehle, Plugin-Skripte und die Befehle aus `.claude/dev-team.json`. Keine eigenen Skripte (auch nicht im Temp), keine Einzeiler, kein curl.
- Befehlsersetzungen (`$( … )`, Backticks, `<( … )`) werden mitgeprüft, auch in Anführungszeichen. Zeilenumbrüche trennen Befehle. Heredocs nur außerhalb von Anführungszeichen (getarnter Heredoc geschlossen). `cd` im selben Befehl und fest zugewiesene Variablen werden berücksichtigt.
- `git -c alias./core./…` gesperrt; Entwickler ohne `git -C/--git-dir/--work-tree`. Weitere Git-Sperren: Push auf `refs/heads/main`, `--all`, `branch -d -f`, `checkout -f`, `switch --discard-changes`, `stash drop/clear`, `worktree remove --force`, `reflog expire`, `gc --prune`.
- Schreibziele von `curl -o`, `wget -O`, `sort -o` u. a., `<>`-Umleitung; Editoren, `script -c`, `setsid` & Co.; mehr Einzeiler-Muster (`os.open`, `copyFileSync`, `pathlib` …); PowerShell `[IO.File]` u. ä.; `uv run --with`, `uvx --from`, `pip install <datei>`.
- Entwickler schreibt nur im eigenen Worktree; Lesen über Elternordner (`/`, oberhalb von HOME, `..`) gesperrt.
- `~/.claude/CLAUDE.md` nur über `scripts/claude_md_block.py`; Sitzungsstart gibt das Grundgesetz mit, wenn die Verknüpfung fehlt. `settings_zusammenfuehren.py` schreibt nur `.claude/settings.json`.

### Schranken
- Merge-Prüfung mit `--basis HEAD^1` (nur das Paket); Planungsstand wird vor der Meilenstein-Basis committet.
- Tests, die das Testwerkzeug verändern (assert-Methoden überschreiben, `except AssertionError`, `sys.exit`/`os._exit`, `setattr` auf unittest/pytest), und geänderte Testeinstellungen in `pyproject.toml`/`package.json` durch Entwickler sind rot.
- Bei geändertem Manifest/Lockfile läuft die Abhängigkeits-Schranke automatisch. `overrides`/`resolutions` werden geprüft, Lockfile-Adressen außerhalb der offiziellen Registry sind rot.
- Warnung bei Basis = HEAD und bei Fachsoftware ohne Mutationstests.
- Fertig-Prüfung: Satzzeichen, Pfade in Backticks (mit Leerzeichen), `/c/…`, nur der eigene Worktree.

### Sonstiges
- Projektvorlage: `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` (Hintergrund-Agenten werden in unbeaufsichtigten Läufen nicht mehr abgebrochen).
- CI-Vorlage `vorlagen/ci-github.yml`: Schranken laufen bei GitHub, außerhalb der Reichweite der Agenten.
- Doku ehrlich: Sandbox nur unter Linux/macOS/WSL2; Schritt 7 mit `Monitor` und getarntem Heredoc.
- 176 automatische Tests.

## 3.3.0 – Restpunkte aus Audit 3.1.0

- Schranke erkennt Tests ohne echte Prüfung: nur Konstanten (`assert True`, `expect(true).toBe(true)`, `assert.equal(a, a)`) oder `return` vor der ersten Prüfung (Python per Syntaxbaum).
- Testkonfiguration (auch neue, z. B. `conftest.py` mit `collect_ignore`) legt nur der Tester an.
- Prüfer dürfen Git nur lesen (kein commit, merge, stash, tag, checkout -b, config).
- Skills mit eigenem Agenten (`context: fork`) aus anderen Quellen sind gesperrt (Wächter prüft jetzt auch das Skill-Werkzeug).
- Abhängigkeits-Schranke: Tippfehler-Namen bekannter Pakete (Typosquatting) sind rot.
- Windows: Testbefehle laufen über Git Bash statt cmd.exe.
- Cloud-Start: `plugin_stand` in `.claude/dev-team.json` nagelt den Dev-Team-Stand fest; ohne Angabe Warnung.
- Reviewer: Datenmodell/Typen (ungültige Zustände), Kommentare noch wahr, Verlauf der geänderten Stellen (Pflichtfrage 12).
- Vorlage: Mutationstests (mutmut/Stryker) als empfohlener Zusatzbefehl im Profil fachsoftware.
- 152 automatische Tests.

## 3.2.0 – Befunde der Nachprüfung 3.1.0 behoben

### Warum
Nachprüfung durch einen frischen Auditor (7/10, `docs/AUDIT-3.1.0.md`): zwei von mir in 3.1 neu verursachte Fehler (Merge-Schranke immer rot, Freigabe per Teilwort) und weitere Umgehungswege.

### Schranken
- Neue Rolle `merge` für die Prüfung nach jedem Zusammenführen: Entwickler-Regeln, aber die Prozessdateien des Projektleiters zählen nicht. Rücknahme mit `git reset --keep ORIG_HEAD`.
- Freigaben: Format `Datum | Stichwort | Geltung | Grund`, Stichwort muss genau passen, Freigabe gilt nur für die genannten Pfade bzw. Prüfungen (`testzahl`, `uebersprungen`). Vorlage auskommentiert.
- Testkonfiguration (conftest.py, pytest.ini, vitest/jest/playwright-Konfiguration …) ist ein eigener Bereich: bestehende ändert nur der Tester.
- Nachweise (Agenten-Log, Testnachweis, Schranken-Nachweise) kann kein Agent schreiben.
- Im Worktree muss die Basis der Abzweigpunkt sein (das ganze Paket wird geprüft, nicht nur der letzte Commit).
- Fertig-Prüfung: Worktree-Pfad muss im Bericht stehen, der Worktree sauber committet sein und der Nachweis zu dessen aktuellem Stand passen. Höchstens zwei Zurückweisungen, dann „NICHT belegt“ im Log.
- Abhängigkeits-Schranke: umgelenkte Paketquellen (`.npmrc`, `pip.conf`, `uv`-/`poetry`-Index in `pyproject.toml` …) sind rot; aufgeweichte feste Versionen eine Warnung.

### Wächter
- Hüllen werden geprüft oder gesperrt: `bash -c` (Inhalt wird mitgeprüft), `eval`, `source`, Befehl aus Variable, Pipe oder Heredoc in einen Interpreter, `find -delete`, `xargs rm`, `tar x`, `unzip`, `patch`, `awk -i inplace`, `cp -t`, `git checkout <ref> <pfad>`.
- Plugin-Skripte gelten nur als erlaubt, wenn sie der einzige Befehl sind. Der Projektleiter führt keine Skripte aus dem Projekt aus.
- `python -m pip install`, `npx`/`bunx`/`uvx`/`pnpm dlx`/`npm exec`/`pipx run` nur mit Paketen aus `package.json`.
- Gesperrt: `git clean`, `git reset --hard` (außer Entwickler im eigenen Worktree), `git branch -D`, Push auf main/master, `--force`, `+branch`, `:branch`.
- Windows-Pfade im Git-Bash-Format (`/c/…`) werden erkannt. Der Projektleiter schreibt außerhalb des Projekts nur `~/.claude/CLAUDE.md`, `~/.claude/dev-team/`, das Baukasten-Repo und das System-Temp.
- Im Plugin-Ordner sind nur `wissen/lessons.md` und `wissen/fachwissen/` beschreibbar.
- Entwickler-Lesesperre: auch Grep/Glob außerhalb des Worktrees, absolute Muster, `cd ..`, Platzhalter in versteckten Ordnern und das Home-Verzeichnis.

### Sonstiges
- Sitzungsstart nennt das feste Team wieder (liest `team.json` per Python).
- Reviewer prüft die Projektregeln aus `CLAUDE.md` (Pflichtfrage 11). Entwickler hat eine Liste „Ausreden, die nicht zählen“ (Idee Superpowers).
- ANLEITUNG ehrlich: Lesesperre „stark erschwert, nicht unmöglich“; Schritt 7 um `bash -c` und `/c/…`-Pfad ergänzt.
- 145 automatische Tests.

## 3.1.0 – Vorbilder übernommen, Audit-Befunde behoben

### Warum
Audit 3.0.0 (unabhängiger Auditor, 6/10) und Simons Wunsch: die Agententexte mit den besten Ideen aus öffentlichen Agenten-Projekten bauen, mehrere Entwickler für mehr Tempo, ein Architekt, der den Code vorher plant. Vergleich und Herkunft: `docs/VORBILDER.md`.

### Agenten
- **Architekt** plant jetzt konkret: Architektur-Rückgrat mit Festlegungen „bindet / verhindert / Regel“ (Idee BMAD), Bauplan je Paket mit exakten Schnittstellen „nutzt / liefert“ und Prüf-Schwerpunkt (Idee Superpowers), tragende Entscheidungen mit Alternativen für Simon, Websuche für aktuelle Versionen.
- **Entwickler**: fester Status FERTIG / FERTIG_MIT_BEDENKEN / BLOCKIERT / BRAUCHT_KONTEXT, ausdrückliche Abbruchgründe, strenges „erst roter Test“, Regeln für gute Tests, Ursache vor Behebung, keine KI-Notizen im Code, Schranke nach dem Commit.
- **Reviewer**: „Glaub dem Bericht nicht“, fehlt / zu viel / missverstanden, Prüffragen für verschluckte Fehler (Idee Anthropic), Kalibrierung der Schwere, Stärken zuerst, neuer Modus `nachpruefung` (behoben / nicht behoben), führt die Schranke mit `--rolle entwickler` selbst aus.
- **Tester**: Standardfälle in jedem Auftrag (Idee wshobson), Testlücken nach Wichtigkeit 1–10, Hinweis auf Sonderfall-Code beim Aufdecken.
- Kritiker prüft Baupläne und still getroffene Entscheidungen; Produktprüfer prüft Grundlagen der Barrierefreiheit.

### Ablauf
- Stufe Klein mit Reviewer und kurzer Bestätigung durch Simon; Abwägungsrunde bei Normal immer.
- Bis zu 4 parallele Entwickler (CAID-Studie), Fix-Schleife bis 5 Runden mit frischem Entwickler ab Runde 4, kleine Befunde gesammelt.
- „Entscheiden statt stehen bleiben“ mit `docs/ENTSCHEIDUNGEN.md`; im Bericht vollständige Liste „Entscheidungen, die ich für dich getroffen habe“.
- Nach jedem Merge Schranke mit `--rolle entwickler` gegen die Meilenstein-Basis (unabhängige Prüfung, dass kein Entwickler Tests geändert hat).

### Technik (Audit-Befunde)
- Wächter v2: UTF-8 erzwungen (Windows), interner Fehler oder unlesbare Eingabe blockiert, `onFailure: block`, PowerShell überwacht.
- Shell-Prüfung: Umleitungen, `tee`, `sed -i`, `cp`, `mv`, `rm`, `touch`, `git checkout/restore/rm/mv/apply`, Skript-Einzeiler mit Schreibzugriff, `claude`-Aufrufe, Paket-Installationen per Befehl, Schutzschalter.
- Identität: lokal nur `dev-team:`-Agenten; ohne Präfix nur mit Cloud-Kopie. Isolation des Entwicklers nicht abschaltbar.
- Entwickler liest nur in seinem eigenen Worktree; darf seine im Paket neuen Tests weiter bearbeiten.
- Einstellungsdateien nur über `settings_zusammenfuehren.py` (nur mit Plugin-Vorlagen), `.claude/dev-team.json` nicht löschbar, Freigaben nur aus `.claude/freigaben.md` (nur Simon).
- Test-Schranke: weitere Skip-Varianten, übersprungene Tests im Lauf, Tests ohne Prüfung, Änderung der Teamkonfiguration, Nachweis je Commit.
- SubagentStop-Hook `fertig_pruefung.py`: „FERTIG“ ohne Schranken-Nachweis wird zurückgewiesen.
- Abhängigkeits-Schranke: direkte Quellen (git, URL, github:, npm-Alias), pyproject mit `tomllib` inkl. Extras und optionaler Gruppen, NuGet, Warnung bei ungeprüften Paketsystemen.
- `.gitattributes` (LF für Skripte), `.pyc` entfernt.
- Plugin-Tests: 120+.

### Ehrliche Grenzen
- Shell-Umgehungen sind stark erschwert, nicht unmöglich (z. B. eigene Skripte). Erkannt werden veränderte Tests, Referenzwerte und Einstellungen nachträglich; Projektleiter-Code per Skript nicht.
- Windows ist nachgestellt getestet (Kodierung), nicht auf echtem Windows.
- Alle Agenten nutzen Claude-Modelle und teilen blinde Flecken.

## 3.0.0 – Festes Team, Teamzwang, Entwickler und Architekt

### Warum
Simons Vorgaben (26.10.2026): Es wird immer genau im festen Team gearbeitet – der Projektleiter erstellt keine Helfer. Aufgaben fester definieren, klar trennen, wer eigenständig ist und was zusammengelegt wird. Mehrere Entwickler bei mehreren Aufgaben, ein Architekt für sauberen Aufbau, alle Tests grün, eigener Test-Agent. KI-Schwachstellen in der Softwareentwicklung abdecken; gute Ideen aus fremden Agenten-Repos übernehmen.

### Neu
- **Teamzwang technisch:** `team.json` als einzige Teamliste; Wächter-Hook `scripts/waechter.py` blockiert eingebaute Helfer, Agenten ohne Namen, fremde und erfundene Agenten, Teammates, Agenten, die Agenten starten, und das Überschreiben des Modells. Zusätzlich Sperrregeln in `vorlagen/projekt-settings.json` (`Agent(Explore)` …, Verschachtelung aus).
- **Schreibrechte technisch:** Code nur Entwickler; Tests nur Tester und (neue) Entwickler; Architektur nur Architekt; Referenzfälle ändert niemand; Projektleiter schreibt nur Projektunterlagen. Agenten-, Skill- und Hook-Dateien kann niemand anlegen. Wartungsmodus nur über `DEV_TEAM_WARTUNG=1`, das Claude nicht setzen kann.
- **Agent `entwickler`:** ein Paket pro Aufruf, eigener Git-Worktree, testgetrieben, bis zu drei parallel bei überschneidungsfreien Paketen.
- **Agent `architekt`:** Struktur, Abhängigkeitsrichtung, Paketschnitt, `docs/ARCHITEKTUR.md`, Architekturtests; Strukturprüfung je Meilenstein.
- **Verdeckte Abnahmetests:** Tester schreibt sie vor dem Bauen; für den Entwickler gesperrt.
- **Paket-Review vor jedem Merge** in zwei Stufen (Plan-Treue, dann Qualität) – Idee aus obra/superpowers.
- **Test-Schranke** `scripts/pruefe-tests.sh`: alle Tests und Zusatzbefehle grün, keine skip/only, keine geänderten Referenzfälle, keine gelöschten Tests, Testzahl sinkt nicht, keine 0-Tests-Läufe, Entwickler ändert keine bestehenden Tests; Nachweis in `docs/TESTNACHWEIS.md`.
- **Abhängigkeits-Schranke** `scripts/pruefe-abhaengigkeiten.sh` gegen erfundene und frisch registrierte Pakete (npm, PyPI), Lockfile-Pflicht.
- **Steckbrief für jeden Agenten:** Wann · Bekommt / bekommt nicht · Darf / darf nicht · Pflichtfragen · Ausgabe · Fertig, wenn. Sicherheit 0–100 pro Befund, unter 80 nicht in der Befundliste – Idee aus Anthropics code-review-Plugin.
- **Profile** `fachsoftware` und `web` in `.claude/dev-team.json`, neue Vorlagen `dev-team.json`, `architektur.md`.
- Produktprüfer mit Screenshots Desktop + Handy; Betriebs-Checkliste in `uebergabe`; Abschnitt KI-Schwächen in der Sicherheits-Checkliste.
- `scripts/settings_zusammenfuehren.py` für bestehende Projekte; Teamnachweis im Abschlussbericht.
- Plugin-Tests in `tests/` (Wächter, Schranken, Vorlagen, Steckbriefe), in `pruefe-plugin.sh` eingebunden.

### Geändert
- `rechercheur` und `quellenpruefer` zusammengelegt (Modi `recherche` und `gegenpruefung`, immer getrennte Aufrufe).
- Projektleiter baut und prüft nicht mehr selbst, auch nicht bei Stufe Klein.
- Skill `architekt` heißt jetzt `loesungsweg` (Verwechslung mit dem Agenten vermeiden).
- Grundgesetz, Team-Protokoll, Anleitung, `auftrag` neu gefasst.

### Ehrliche Grenzen
- Über die Shell kann der Projektleiter Dateien trotz Sperre ändern; das ist verboten und wird von Test-Schranke, Reviewer und Teamnachweis erkannt, aber nicht technisch verhindert.
- Es gibt Fehlermeldungen (April 2026), dass Hook- und Berechtigungs-Sperren für Agenten-Aufrufe nicht immer griffen. Deshalb doppelte Sperre und Pflicht-Test auf Simons Rechner (Anleitung, Abschnitt 9, Schritt 7).
- Skills Dritter, die selbst einen Agenten mitbringen, laufen eventuell an der Agenten-Sperre vorbei; deshalb fremde Skills nur nach `/tool-scout:scout check`.
- Alle Agenten nutzen Claude-Modelle und teilen blinde Flecken. Mechanische Prüfungen und menschliche Abnahme bleiben nötig.


## 2.4.0 – Senior-Entwicklungsprozess

### Änderungen
- Agentenbeschreibungen für alle bestehenden Dev-Team-Rollen präzisiert: Auftrag, Grenzen, Evidenz, Ampel und Ausgabeformat.
- Neuen unabhängigen Agenten `sicherheitspruefer` ergänzt.
- `auftrag` als risikobasierte Projektleitungs-Pipeline überarbeitet: klare Stufen, Freigabegrenzen, Qualitätsgates, Umgang mit Befunden und Abschlussnachweise.
- Sicherheits-Checkliste erweitert für Desktop-Apps, Tauri, zentrale APIs, Datenbankmigrationen, Updates, Supply Chain und KI-gestützte Entwicklung.
- Reviewer und Tester klarer getrennt: Tester weist Verhalten nach; Reviewer beurteilt den tatsächlichen Diff und technische Qualität; Produktprüfer nimmt Anforderungen aus Nutzersicht ab; Sicherheitsprüfer prüft Angriffswege und Datenschutz.

### Wichtige Hinweise
- Diese Regeln verbessern den Prozess, garantieren aber keine Fehlerfreiheit oder vollständige Sicherheit.
- Agenten können ähnliche blinde Flecken haben; unabhängige Tests, fachlich belastbare Referenzwerte und menschliche Prüfung kritischer Entscheidungen bleiben erforderlich.
- `sicherheitspruefer` wird für größere sicherheitsrelevante Änderungen eingeplant; die Verfügbarkeit hängt von der korrekt installierten Plugin-Version ab.
- Vor dem Update den bestehenden Plugin-Ordner bzw. das Git-Repository sichern und nach dem Update Claude Code/VS Code neu starten, damit die aktualisierten Agenten geladen werden.

## 2.4.1 – Änderungen nach dem Audit (docs/AUDIT-2.4.0.md)
- `auftrag`: feste Stopps bei Anforderungen, Freigabe und Bericht wiederhergestellt; Sichtbarkeit, offene Fragen, Lektionsvorschläge, harte Stopps, „Fachregel erst rot“, Tester-Isolation und Baukasten-Prüfung wieder drin; Meilensteine, „nur analysieren“-Modus, Wiederaufnahme nach Kontextverlust neu.
- Grundgesetz: eine einzige Stufen-Definition mit Risiko-Auslösern; Abschnitte „Fertig heißt belegt“, „Grenzen der Autonomie“, „Große Aufträge und Kontextverlust“; Sicherheitsprüfer aufgenommen; falschen Satz „Fachprüfer holt Rechercheur“ korrigiert.
- Alle Agenten: Lessons und Fachwissen lesen, Ampel und einfache Sprache, „nicht geprüft“ ehrlich benennen, `maxTurns`. Tester: Fachregeln über erzeugte Fälle wieder genau beschrieben.
- Neu: Agent `auditor`, Skill `audit`, Selbstprüfskript `scripts/pruefe-plugin.sh`.
- Sicherheits-Checkliste: Abschnitt Mehrbenutzer, Datenintegrität und Migration.
- Cloud-Start: Variable `DEV_TEAM_REF` zum Festnageln auf einen geprüften Stand; Repo ist öffentlich, README und Anleitung angepasst.
- Tote Verweise auf ein nicht mitgeliefertes Firmen-Plugin entfernt; `TEAM-PROTOKOLL.md` enthält keine zweite Stufen-Definition mehr.
