# Klischees und KI-Merkmale

Laut den Quellen (Inkbot, DesignCrowd, crowdspring) liegt das Problem nicht im Gegenstand, sondern in fehlender markeneigener Bedeutung. Ein Symbol dieser Liste ist erlaubt, wenn es eine **unerwartete Wendung** hat und die Begründung in `arbeit/routen.md` steht (Zeile `Klischee: <Symbol> – Wendung: <was anders ist>`). Das Prüfskript meldet Stichworte in Dateinamen, Titeln, IDs und den Zeichen-Zeilen der Beschreibung (P8).

## Sperrliste Symbole
| Branche | Klischee | Warum schwach |
|---|---|---|
| alle | Glühbirne, Zahnrad, Weltkugel, Swoosh, Häkchen, Puzzleteil, Handschlag, Strichmännchen, Sprechblase, Pfeil nach oben, Balkendiagramm, Unendlich-Schleife, Initialen im Kreis | tausendfach vergeben, sagt nichts über den Betrieb |
| Handwerk, Bau | Haus mit Dach, Hammer und Schraubenschlüssel gekreuzt, Hobel plus Haus, Säge, Baum | jeder zweite Betrieb im Umkreis |
| Energie, Umwelt | Blatt, Sonne, Blitz, Welle, Tropfen, Windrad | Branchenuniform |
| Gesundheit, IT für Praxen | Kreuz, Herz, Puls-Linie, Schaltkreis, Schutzschild, Zahn | Kreuz ist zudem rechtlich heikel (Rotes Kreuz) |
| Gastronomie, Hofladen | Kochmütze, Gabel und Messer, Ähre, Weizen, Huhn als Strichzeichnung | Kitsch-Gefahr |
| Verein | Wappen mit 12 Details, Ball mit Bewegungslinien | unlesbar klein |

## Verwechslungsfallen (Training Hofladen, 30.11.2026)
- **Oval mit Buchstaben oder kurzem Wort** = internationales Länderkennzeichen am Auto („L“ = Luxemburg). Ein Stempel-Oval mit Initiale fiel deshalb im Hofladen-Lauf raus.
- **Kreis mit waagrechtem Balken** = Verkehrszeichen „Verbot der Einfahrt“, an der Straße doppelt heikel. Ein Münzschlitz im O wurde darum senkrecht.
- **Drei Punkte im Rahmen** = „schreibt gerade“-Sprechblase. **Ring mit kurzem Strich** = Minus. Beim Rendern fragen: Was liest jemand, der den Betrieb nicht kennt?
- **Ei im O** (Omlet) und Biene mit Wabe: für Eier- und Honighöfe schon vergeben.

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
