Hallo,

für unseren kleinen Elektro- und Sanitärbetrieb bekommen wir von Planern Leitungspläne als DXF-Textdatei (ASCII). Wir brauchen ein kleines Hilfsprogramm, das die gesamte Leitungslänge je Leitungsart (Layer) in Metern zusammenzählt, damit wir unsere Materialmengen prüfen können.

Bitte erstellen Sie das Programm **`laengenauszug.py`** (nur mit dem, was bei Python 3 ohnehin dabei ist, ohne zusätzliche Pakete). Es wird so aufgerufen:

    python3 laengenauszug.py <zeichnung.dxf>

**Was gezählt werden soll:**
- Nur die Zeichnung im **Modellbereich**, nicht Elemente aus dem Druck-Layout (Papierbereich).
- Alle üblichen Leitungsformen: einfache Linien (auch mit Höhenunterschied, z. B. senkrechte Steigleitungen), Polylinien (neue und klassische Bauart; offen oder geschlossen, auch mit Rundungen/Bögen), Kreisbögen und Kreise (z. B. Ringleitungen).
- Achten Sie auf die in der Zeichnung hinterlegte **Einheit** (Millimeter, Zentimeter oder Meter) – ausgegeben wird immer in **Metern**. Fehlt die Einheit, sollen Meter gelten.
- Vorlagen in der Blockliste zählen **nicht** von selbst. Wenn ein Block tatsächlich im Plan eingefügt wurde (auch verschoben, gedreht oder skaliert), zählt sein Inhalt entsprechend – Elemente auf Layer `0` innerhalb des Blocks übernehmen dabei die Leitungsart des eingefügten Blocks. Falls eine Datei eingefügte Blöcke, ungewohnte Einheiten (z. B. Zoll) oder komplexe Kurven enthält, die Ihr Programm nicht berechnen kann, soll es **keine still falschen Meterwerte** ausgeben, sondern mit einer verständlichen Meldung und einem Rückgabewert ungleich 0 abbrechen.

**Was nicht gezählt werden soll:**
- Die Hilfs- und Beschriftungslayer `0`, `Defpoints`, `RAHMEN`, `TEXT` und `BEMASSUNG` (egal ob groß- oder kleingeschrieben).
- Layer, die in der Zeichnung **ausgeschaltet** oder **gefroren** sind.
- Beschriftungen, Texte, Bemaßungen, Punkte und Schraffuren.
- Kommt derselbe Layer-Name einmal groß- und einmal kleingeschrieben vor, sollen die Längen unter einer Art zusammengefasst werden. Layer ohne gültige Länge (0,00 m) erscheinen nicht in der Liste.

**Ausgabe:**
Bitte geben Sie für jeden gezählten Layer genau eine Zeile aus (alphabetisch sortiert, Beträge auf zwei Nachkommastellen gerundet mit deutschem Komma) und am Ende eine Summenzeile:

    Layer: NYM-3x1,5 = 12,50 m
    Layer: NYM-5x2,5 = 1.004,20 m
    Summe: 1.016,70 m

Wenn die Datei fehlt, beschädigt/unvollständig ist oder nicht unterstützte Inhalte vorkommen, geben Sie bitte eine verständliche deutsche Meldung aus (ohne rohe Programm-Fehlermeldung) und beenden Sie das Programm mit einem Rückgabewert ungleich 0.

Bitte legen Sie zusätzlich eine kurze Anleitung **`README.md`** in den Ordner (Aufruf, unterstützte Elemente und Grenzen des Programms).

Vielen Dank!
