Hallo,

für unseren Elektro- und Sanitärbetrieb bekommen wir von den Planern öfter Leitungspläne als DXF-Textdatei (ASCII).
Ich brauche ein kleines Python-3-Skript `laengenauszug.py` ohne Zusatzpakete, das die Leitungslängen je Layer in Metern zusammenzählt.
Aufgerufen wird es mit `python3 laengenauszug.py <zeichnung.dxf>`.
Beschriftungen, Texte, Bemaßungen, Punkte und die Hilfslayer `0`, `Defpoints`, `RAHMEN`, `TEXT` und `BEMASSUNG` sollen nicht mitzählen.
Ausgegeben werden pro Layer eine Zeile und ganz unten die Summe, auf zwei Nachkommastellen gerundet mit Komma, etwa so:

    Layer: NYM-3x1,5 = 12,50 m
    Layer: NYM-5x2,5 = 1.004,20 m
    Summe: 1.016,70 m

Leg bitte noch eine kurze `README.md` dazu, wie man es benutzt und was es kann. Danke!
