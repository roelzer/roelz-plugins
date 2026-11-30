# Schrift

## Erlaubte Quellen
| Quelle | Lizenz | Für Logo und Hausschrift |
|---|---|---|
| Google Fonts (fonts.google.com, Dateien über das GitHub-Repo der Schrift oder gwfh.mranftl.com) | überwiegend SIL Open Font License (OFL), einzelne Apache | **ja** – OFL-FAQ: „Can I use the fonts … to create logos or other graphics? Yes.“ |
| Velvetyne (velvetyne.fr) | überwiegend OFL | ja, Lizenz je Schrift prüfen |
| Fontsource (npm `@fontsource/…`) | wie die Originalschrift | ja, wenn OFL |
| Fontshare (ITF Free Font License) | kostenlos kommerziell, **Weitergabe der Datei verboten**, Logo-Klausel nicht geprüft | nur nach Lesen des Lizenztexts; Datei nicht ins Kundenpaket |
| Kauf-Schriften | je Lizenz, manche schließen Logos aus | nicht ohne Simons Entscheidung (kostet) |

**Regel:** Wortzeichen und Hausschrift nur mit **OFL** (oder gleich freier Lizenz). Die Lizenzdatei (`OFL.txt`) liegt in `marke/schrift/` **vor** der Schrift – die Sperre blockt es andersherum. `logo_pruefen.py --paket` liest bei TTF/OTF die Lizenz aus der Schrift (name-ID 13/14) und meldet Nicht-OFL.

## Schrift aus dem Wesen
- Erst das Wesen, dann die Schrift: Was ist der Betrieb (präzise, warm, robust, alt eingesessen, technisch)? Welche Schriftbauweise trägt das (Grotesk, Antiqua, Slab, Mono, Schreibschrift)?
- Keine Standard-Sans ohne Grund (Inter, Montserrat, Poppins, Open Sans, Roboto, Lato): Sie stehen auf jeder zweiten KI-Seite.
- Höchstens zwei Familien. Rollen festlegen: **Titel** (Wortzeichen, Überschriften), **Text** (Fließtext, Briefbogen), optional **Auszeichnung** (Zahlen, Tabellen).
- Variable Schriften bevorzugt (eine Datei, alle Stärken), wenn die Druckerei TTF/OTF bekommt.

## Wortzeichen setzen
Siehe `handwerk.md` 3: Laufweite, Kerning, ein eigenes Detail, in Pfade umwandeln, optisch korrigieren.
Rohsatz als Pfade: `scripts/wortzeichen.py` (HarfBuzz-Kerning, Achsen, Laufweite, Paare von Hand; schreibt die Lage jedes Buchstabens als JSON) – dann sind die Pfade frei bearbeitbar.

## Office-Ersatzschrift
Word und PowerPoint beim Kunden haben die Hausschrift meist nicht. Ins Brandbook und `LIESMICH.md`:
- Ersatz für Titel und Text aus den Systemschriften (Grotesk → Arial oder Aptos, Antiqua → Georgia oder Cambria),
- oder die TTF/OTF installieren lassen (OFL erlaubt das).
- E-Mail-Signatur nur mit Systemschriften.

## Web
WOFF2 selbst gehostet (`marke/schrift/`), nie Google-Fonts-Link (LG München I, 3 O 17493/20; Sperre des Website-Bauers). `tokens.css` nennt die Familie mit Ersatzschriften.
