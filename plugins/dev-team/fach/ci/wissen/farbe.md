# Farbe

## Woher die Farbe kommt
- Aus dem Betrieb: Material (Eiche geölt, Ziegel, Schiefer), Ort (Sandstein der Gegend, Flussgrün), Werkzeug, Arbeitskleidung, bestehender Bestand (Fahrzeuge, Fassade, altes Logo – was erkannt wird, bleibt).
- **Gegen den Branchenstandard prüfen:** Was nutzen die Wettbewerber auf dem Bildblatt? Handwerk: Rot, Blau, Grün mit Weiß. Energie: Grün, Gelb. IT: Blau. Wer dort steht, verschwindet.
- **Nicht auf der KI-Palettenliste:** Nachtblau + Neon, Creme + Terrakotta + Salbei, Lila-Blau-Verlauf, Schwarz + Gold als „Premium“.
- **F8 als harter Check:** `farben.py` warnt (Konsole und `farben.json` → `warnungen`), wenn die Palette zugleich trifft: **Creme/Rosa** (OKLCH L ≥ 0,86, C 0,012–0,07, H 20–100°), **Terrakotta/Ziegelrot** (L 0,45–0,72, C 0,08–0,20, H 20–55°) und **Dunkelbraun/-grün** (L ≤ 0,40, C 0,012–0,10, H 30–90° oder 120–200°). Geeicht an c1 „Ahorn/Kirsche/Nussbaum“ und c2 „Kartei-Rosa/Reiter-Rot/Aktenschrank“, die der Kritiker als F8 erkannte – ein Materialname macht die Palette nicht eigen. Dann eine der drei Farben aus einem anderen Material oder Ort (Schiefer, geölter Stahl, Kalkputz, Signalfarbe des Werkzeugs).
- **Holzton bei Holzbetrieben höchstens als Akzent**, nicht als Grundton – Braun/Creme ist dort Branchenstandard.
- **Gelb + Schwarz** ist Warn-/Baustellensignal: Gelb dosieren (Licht-Akzent), nicht flächig auf Schwarz.
- Aufbau **2 + 1**: zwei Grundfarben (eine dunkle für Text und Logo, eine helle für Flächen) und ein Akzent. Dazu Neutrale aus den Stufen. Jede Farbe mit einem Satz Herkunft (`farben.py --farbe "Name=#hex:Herkunft"`).

## Abstufungen in OKLCH
- OKLCH hält die Helligkeit wahrnehmungsgleich (Evil Martians). `farben.py` erzeugt 11 Stufen (50–950) mit gleichem Farbton und zu den Rändern hin weniger Buntheit, damit helle Stufen nicht grell und dunkle nicht schmutzig werden.
- **Gleiche OKLCH-Helligkeit heißt nicht gleicher Kontrast** – der wird nach WCAG gemessen.

## Kontrast (WCAG 2.2)
- Text 4,5:1, große Schrift (ab 24 px bzw. 18,66 px fett) 3:1, Bedienelemente und Grafiken 3:1 (1.4.11).
- **Logos sind vom Kontrastgebot ausgenommen** (1.4.3, „Logotypes“). Die Markenfarbe als Text- oder Knopffarbe nicht.
- `farben.html` zeigt die Matrix. Ins Brandbook: welche Paare für Text taugen, welche nur für Flächen.

## CMYK, Pantone, RAL
- Europäischer Standard für gestrichenes Papier: **PSO Coated v3 (FOGRA51)**, Naturpapier: **PSO Uncoated v3 (FOGRA52)**. Profile kostenlos bei der ECI (eci.org, Downloads). Mit `farben.py --icc <profil.icc>` rechnet LittleCMS farbmetrisch.
- Ohne Profil liefert `farben.py` eine einfache Näherung und schreibt das dazu. Nie als verbindlichen Wert ausgeben.
- **Naturpapier** (Hofladen-Etikett, Briefbogen ungestrichen) schluckt Farbe: dunkle Töne werden flacher, helle stumpfer. Kontrast dort großzügiger planen.
- **Pantone/RAL:** Bibliotheken sind kostenpflichtig, Näherungen ohne Fächer unsicher. Ins Brandbook: „Pantone/RAL vor dem Druck am Fächer bestimmen“ – die Druckerei oder der Folierer macht das mit dem echten Fächer.
- Chromium-PDFs (Brandbook) sind RGB. Für die Druckerei zählen die Druck-PDFs der Logos und Drucksachen.
