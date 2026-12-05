# Klischees und KI-Merkmale

Laut den Quellen (Inkbot, DesignCrowd, crowdspring) liegt das Problem nicht im Gegenstand, sondern in fehlender markeneigener Bedeutung. Ein Symbol dieser Liste ist erlaubt, wenn es eine **unerwartete Wendung** hat und die Begründung in `arbeit/routen.md` steht (Zeile `Klischee: <Symbol> – Wendung: <was anders ist>`). Das Prüfskript meldet Stichworte in Dateinamen, Titeln, IDs und den Zeichen-Zeilen der Beschreibung (P8).

## Sperrliste Symbole
| Branche | Klischee | Warum schwach |
|---|---|---|
| alle | Glühbirne, Zahnrad, Weltkugel, Swoosh, Häkchen, Puzzleteil, Handschlag, Strichmännchen, Sprechblase, Pfeil nach oben, Balkendiagramm, Unendlich-Schleife, Initialen im Kreis | tausendfach vergeben, sagt nichts über den Betrieb |
| Handwerk, Bau | Haus mit Dach, Hammer und Schraubenschlüssel gekreuzt, Hobel plus Haus, Säge, Baum | jeder zweite Betrieb im Umkreis |
| Energie, Umwelt | Blatt, Sonne, Blitz, Welle, Tropfen, Windrad | Branchenuniform |
| Gesundheit, IT für Praxen | Kreuz, Herz, Puls-Linie, Schaltkreis, Schutzschild, Zahn | Kreuz ist zudem rechtlich heikel (Rotes Kreuz) |
| IT allgemein (Kritik c2) | Ordner/Datei-Icon, Karteireiter, Wolke, Schloss, Monitor, Cursor/Mauszeiger (auch Textcursor, I-Balken), geschweifte Klammern `{ }`, Binärzahlen, Netzwerk-Knoten, WLAN-Bogen | Betriebssystem-Ikonen: das IT-Pendant zum Zahnrad, passt zu jedem DMS-, Cloud- und Praxissoftware-Anbieter |
| Gastronomie, Hofladen | Kochmütze, Gabel und Messer, Ähre, Weizen, Huhn als Strichzeichnung | Kitsch-Gefahr |
| Verein | Wappen mit 12 Details, Ball mit Bewegungslinien | unlesbar klein |

## Verwechslungsfallen (Training Hofladen, 30.11.2026)
- **Oval mit Buchstaben oder kurzem Wort** = internationales Länderkennzeichen am Auto („L“ = Luxemburg). Ein Stempel-Oval mit Initiale fiel deshalb im Hofladen-Lauf raus.
- **Kreis mit waagrechtem Balken** = Verkehrszeichen „Verbot der Einfahrt“, an der Straße doppelt heikel. Ein Münzschlitz im O wurde darum senkrecht.
- **Drei Punkte im Rahmen** = „schreibt gerade“-Sprechblase. **Ring mit kurzem Strich** = Minus. Beim Rendern fragen: Was liest jemand, der den Betrieb nicht kennt?
- **Ei im O** (Omlet) und Biene mit Wabe: für Eier- und Honighöfe schon vergeben.

## Verwechslungsfallen und Allerweltstricks (Kritik c1/c2, 30.11.2026)
Ob ein Zeichen in eine dieser Fallen läuft, prüft der **Blindtest** (Agent `ci-blindtest`, `scripts/blindtest.py`): ein Fremder ohne Kontext sieht 32/64 px; nennt er ein Wort der Sperrliste oder der Tabelle „Blindtest-Wörter“ unten, ist das ein Treffer (P0, bei schwächeren Fallen P1). Der Blindtest läuft vor Mockups und Seite. Ein Skriptergebnis widerlegt nie eine Regel dieser Datei.
- **Dreieck im Quadrat** = Warndreieck/Gefahrstoff; Streifen + Dreieck = Sportmarken-Streifen. Das Schreinerdreieck braucht eine Form, die nicht auf der Spitze steht oder nicht im Quadrat sitzt. **Hart (Kritik Runde 2):** gilt auch mit Brettern, offenen Ecken oder Streifen; `logo_pruefen.py` meldet es als P8/P0, eine „Wendung“ in `routen.md` hebt es nicht auf. Auswege: Platte mit ungleichen Stirnseiten, liegendes Rechteck, Dreieck ohne Grund. Drei gestaffelte Balken als Pyramide = Sportmarke – vermeiden.
- **Buchstabe als Zeichen-Block im Wortzeichen** (l als Zinkenblock, z als massiver Treppenblock) = „ho▮zmann“, „Hol■mann“: das Wort ist nicht mehr lesbar oder hat einen Fleck. Detail im Strich der Schrift oder als Element neben dem Wort (P11 prüft per OCR).
- **Halb gefüllte Ziffer/Buchstabe** (8 mit vollem Unterbauch) = Schachbauer, Figur-Avatar, Schneemann.
- **Horizontal „geschnittene“ Versalien** (Linie durch alle Buchstaben, H mit Fuge) = Fitness, Tech, Möbelhandel; die Fuge stirbt bei 16 px.
- **Pill-Plakette mit Schraubpunkten** = Badge, Preisschild, Kennzeichen – Vorlagen-Look.
- **Uhrzeit oder Ziffernfolge als Zeichen** („7.30“) = Bäckerei, Buslinie, Parkuhr; bei 16 px Brei. Taugt als Typo-Element im System, nicht als Zeichen.
- **Punkt/Kreis als Trenner im Namen** („HALB·ACHT“ mit Schraubenkopf) liest sich als „=“ oder Minus.
- **Treppe aus Pixel-Klötzchen** = Tetris/Diagramm statt gebauter Treppe.
- **Dreieck über Block oder Rahmen** (Giebel über Brettern, gefülltes Dreieck mit Sockel) = Haus mit Dach, Glocke, Warndreieck (Kritik Runde 3, Route C). Ein anderes Seitenverhältnis oder ungleiche Bretter heben das nicht auf, nur eine andere Form: Dreieck ohne Grund, nur zwei Schenkel, liegende Platte. Ob es weg ist, entscheidet der Blindtest, nicht `logo_pruefen.py`.
- **Endmarken aus mehreren überlagerten Formen** (Balken + Hilfslinie + gedrehtes Quadrat) = Sternchen/Fußnote („✱holzmann“). Je Ende ein Schrägstrich in Linienstärke.
- **Monogramm-Initiale mit einem Eingriff** (H mit Treppe, H mit Fuge): zwei davon sind eine Route, nicht zwei.
- **Pfeil, Play-/Weiter-Symbol** (Winkel, der in eine Richtung zeigt, auch quer über Streifen) = Navigation, Medienspieler, Spedition (Kritik Runde 4, Route C „Anriss“). Gilt in jede Richtung, nicht nur „Pfeil nach oben“.
- **Drei waagrechte Striche oder Balken** = Menü-Symbol („Hamburger“), bei 16 px erst recht.
- **Treppe mit waagrechter Unterkante** (Zickzack-Band zwischen Pfosten) = Stufenfunktion, Pegel- oder Signaldiagramm (Kritik Runde 4, Route A). Gebaut ist eine Treppe mit schräger Wange, die Stufen sitzen darauf.
- **Schale, Bogen oder Sockel unter einem Buchstaben** = Hufeisen, Magnet, Ablage-/Download-Symbol (Kritik Runde 4, kleines Zeichen von B). Schwächere Falle (P1): das Zeichen wird nicht falsch, aber es erzählt nichts.
- **Schrank- oder Schubladen-Piktogramm** (Hochschrank + gestapelte Auszüge in Frontansicht) = Aktenschrank, Karteikasten, Server-Rack – Büro statt Küche, dazu Menü-Lesart der Auszüge und Möbel-Piktogramme der Wettbewerber (Kritik Runde 5, Route C „Front“). Schwächere Falle (P1), solange niemand „Ordner“ oder „Menü“ vorn nennt.
- **Senkrechter Strich mit Querstrichen neben einem Buchstaben** (Höhenmaß am h) = Textcursor/I-Balken (Sperrliste Cursor, Kritik Runde 5, kleines Zeichen B). Hilfslinien deutlich länger oder Maß waagrecht.
- **Diagonaler Steg im H** (von links unten nach rechts oben) = kyrillisches И („Иolzmann“, Kritik Runde 4). Wortmarken gehen darum mit in den Blindtest („Was steht da?“).

## Blindtest-Wörter
`scripts/blindtest.py auswerten` liest diese Tabelle: nennt der Blindtest-Agent ein Wort, das mit einem der Muster beginnt (klein, Regex, `|` trennt), ist das ein Treffer mit der Schwere der Zeile; die Regel ist das Suchwort für die wörtliche Zeile oben. Dazu kommen alle Begriffe der Sperrliste (P0). Verneinung direkt davor („kein Haus“) zählt nicht.
**Falschtreffer-Regel (0.5.1, Kritik Runde 5 – die Fassung 0.5.0 war an den Antworten geeicht, die sie bewerten sollte):**
- Ein Muster zählt als erstes Glied („Ordnerrücken“, „Hausnummer“), als Grundwort („Textcursor“, „Hochhaus“) und mitten im Wort ab 5 Buchstaben („Aktenordnerrücken“). Ausnahme nur die kurze Liste `HARMLOS` in `blindtest.py`: „Pfeilspitzen“, wenn im selben Satz Maß/Bemaßung steht; „Pfeiler“. Neue Einträge nur mit belegtem Fall.
- Gesenkt (P0 → P1) wird nur eine Falle in Assoziation 2/3 oder „Bei 64 px anders“/„Auffällig“, und nur wenn das `soll` in „Was ist das“ oder Assoziation 1 als ganzes Wort steht. **Eine Falle in „Was ist das“ oder Assoziation 1 bleibt immer P0, ein Sperrlisten-Wort (Cursor, I-Balken …) überall.**
- `soll` zählt als ganzes Wort oder als letztes Glied („Küchenschrank“), nicht als Bestimmungswort („Maßband“ ≠ Maß) und nicht, wenn das Kompositum selbst eine Falle ist oder in `SOLL_AUSSCHLUSS` steht („Aktenschrank“, „Schaltschrank“ = fremde Gattung).
- **Unlesbar klein:** „Sicher: niedrig“ oder „Gekritzel“, „kaum erkennbar“, „Klötze“, „Fleck“, „matschig“ … → P1; beides zusammen → P0.
- `ergebnis.json` hält `roh` (alle Treffer ohne Senkung, für den Kritiker) und `regelversion` (Hash von `blindtest.py` und den Abschnitten „Sperrliste Symbole“ und „Blindtest-Wörter“). **Änderungen an diesen Regeln während eines Auftrags gelten erst für die nächste Runde** – nie an den Antworten, die sie bewerten; `einbetten.py` warnt bei abweichender Regelversion.
**P0** = bekanntes Zeichen mit eigener Bedeutung, das Zeichen wird verwechselt (Route ändern oder verwerfen, vor dem Seitenbau). **P1** = schwächere Falle: eine Nebenlesart, die die Idee verdeckt, aber nichts Falsches sagt – in `routen.md` mit `Blindtest P1: <Wort> – <Entscheidung>` beantworten (Form ändern oder begründet behalten), sonst bricht `einbetten.py` ab.

| Muster | Regel | Schwere |
|---|---|---|
| haus\|häus\|dach\|giebel\|hütte\|huette\|scheune\|zelt | Haus mit Dach | P0 |
| warndreieck\|warnschild\|warnzeichen\|gefahr\|achtung\|vorfahrt\|verkehrszeichen\|verkehrsschild | Warndreieck | P0 |
| pyramide | Pyramide | P0 |
| sportmarke\|adidas\|drei streifen | Sportmarken | P0 |
| länderkennzeichen\|laenderkennzeichen\|nationalitätszeichen\|autokennzeichen\|kennzeichen | Länderkennzeichen | P0 |
| einfahrt\|durchfahrt verboten\|verbotsschild | Verbot der Einfahrt | P0 |
| sprechblase\|chat\|schreibt gerade | Sprechblase | P0 |
| minus\|gleichheitszeichen\|ist-gleich | Minus | P0 |
| ordner\|datei-?icon\|dateisymbol\|karteireiter\|karteikarte\|registerkarte | Ordner | P0 |
| avatar\|profilbild\|schachfigur\|schneemann\|männchen | Figur-Avatar | P0 |
| tetris\|balkendiagramm\|diagramm\|stufenfunktion\|treppenfunktion\|signal\|pegel\|wachstumskurve\|aktienkurs\|statistik\|zickzack | Stufenfunktion | P0 |
| pfeil\|play\|abspiel\|vorspul\|weiter-\|weitersymbol\|vorwärts\|navigation | Pfeil, Play | P0 |
| menü\|menu\|hamburger | Menü-Symbol | P0 |
| badge\|plakette\|preisschild | Pill-Plakette | P0 |
| aktenschrank\|aktenschränk\|büroschrank\|karteischrank\|registratur\|server-?rack\|serverschrank | Aktenschrank | P1 |
| hufeisen\|magnet | Hufeisen | P1 |
| download\|herunterlad\|upload\|ablage\|posteingang\|inbox | Ablage-/Download | P1 |
| glocke | Glocke | P1 |
| kyrillisch\|spiegelverkehrt\|verdreht | Diagonaler Steg | P1 |

## KI-Merkmale (F1–F12 aus der Recherche)
| Nr. | Merkmal | Gegenmittel |
|---|---|---|
| F1 | Einheitslook „modern minimalist geometric mark“, passt zu jedem Wettbewerber | Idee aus einem benannten Merkmal, Markentausch-Test |
| F2 | Klischee-Symbol ohne Wendung | Sperrliste oben, Begründung Pflicht |
| F3 | Zu viele Details, Haarlinien, Tagline im Zeichen | P1 (16 px), Tagline nur neben dem Logo |
| F4 | Verläufe, Schatten, Glanz als Ersatz für Form | P4: Hauptlogo flach |
| F5 | Funktioniert nur in Farbe | P2: einfarbig, negativ |
| F6 | Rasterbild statt Vektor | P4: kein `<image>` |
| F7 | Schrift aus dem Zufall, Wortzeichen getippt statt gesetzt | `handwerk.md` 3, `schrift.md` |
| F8 | KI-Paletten (Nachtblau + Neon, Creme + Terrakotta, Lila-Blau-Verlauf) | Farbe aus Material oder Ort, gegen Branchenstandard, `farbe.md` |
| F9 | Logo allein auf Weiß präsentiert | 4–6 Anwendungen je Route |
| F10 | Erfundenes: „seit 1987“, Siegel, Claims mit Versprechen | nichts erfinden, Platzhalter in eckigen Klammern |
| F11 | Ähnlichkeit zu bestehender Marke | Markenvorrecherche je Route (`recht.md`) |
| F12 | Unsaubere Geometrie: krumme Kurven, Knoten, Lücken, optische Mitte missachtet | Prüfbild 800 %, Kritiker |

## Mockup-Klischees (PowerPoint-Test)
- Gezeichnetes Auto als flache Silhouette mit Logo drauf: nur Notbehelf. Besser ein freies Foto (Unsplash, Pexels) mit perspektivisch gesetztem Logo (`mockups.mjs`, Feld `fotos`).
- Visitenkarten frontal, ohne Licht und Schatten, auf reinem Weiß.
- Dieselbe Szene in jedem Auftrag: Tisch, Farben und Anordnung je Marke anpassen.
- **Baukasten (Kritik c1/c2):** alle Routen in denselben Schablonen – gleiche Visitenkarten-Anordnung, gleiches Wandschild mit gleichen Schrauben, gleicher beiger Verlaufstisch, nur Logo und Farbe getauscht. Je Route mind. 2 Szenen aus ihrer Idee.
- **Farbbalken-„Feed“** im Social-Mockup: sieht unfertig aus. Raster aus Bildsprache-Flächen (freie Fotos oder beschriftete Bildflächen).
- **Website mit leerem dunklem Verlaufs-Hero** ohne Bild.
- **Fremdes Fahrzeug:** Linienbus, Pkw oder Wagen mit fremder Beschriftung; Logo flach ohne Folienglanz über die Türfuge geklebt. Lieber kein Fahrzeug.
- **Stempel als scharfe flache Grafik** auf Packpapier ohne Farbauftrag, Abriss, Drehung.
- **Vektor-Illustration statt Foto (Kritik Runde 2):** Holz als regelmäßiges Streifenraster, Äste als braune Ellipsen, Brandzeichen als schwebende Karte, Gravur, die neben der Wange an der Wand schwebt. Freies Foto + `szene_foto.mjs` (Gravur, Brand, Stempel, Prägung, Folie).
- **Beschriftete Farbflecken** („Bild: Hobelbank, Späne“) als Website-Hero oder Social-Raster: ehrlich, aber unfertig. Freie Fotos oder die Fläche weglassen.
- **Physik verletzt (Kritik Runde 3):** Brandzeichen als gleichmäßig dunkle Vollfläche scharf über Brettfugen, Stempel über die Papierkante aufs Packpapier, sichtbar gekachelte Parkett-Textur, Treppe im Aufmaß 1 : 1 statt 17 : 29, „Eiche“ in Mahagonirot. Checkliste Szenen-Physik im Skill, `szene_foto.mjs` Option `maske`.
- **Schablonen in jeder Route:** Website, Visitenkarte, Social nur einmal auf der Seite (Abschnitt „Grundanwendungen“).
