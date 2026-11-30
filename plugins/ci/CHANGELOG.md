# Änderungsprotokoll CI-Bauer

## 0.4.0 – Nach unabhängiger Kritik Runde 3 Schreinerei (30.11.2026, in Probearbeit)
Anlass: Kritik Runde 3 – A nachbessern, B nachbessern (stärkste Idee), C verwerfen: die empfohlene Route las sich bei 32 px als Haus mit Dach / Warndreieck, `logo_pruefen.py` meldete nichts, weil auf die Heuristik hin gebaut wurde. Größte Lücke: Verwechslungsprüfung nur geometrisch. Dazu „Geprüft: klein lesbar …“ als Selbsturteil auf der Kundenseite, drei Runden ohne Wettbewerber-Bildblatt, Szenen gegen die Physik (Brand über Fugen, Stempel über die Papierkante, gekachelte Textur, Treppe 1 : 1).
- **Agent `ci-blindtest` (neu):** sieht nur neutrale 32/64-px-Bilder (`zeichen-<n>`), ohne Namen, Branche, Idee; antwortet je Bild „Was ist das? Woran erinnert es?“ (drei Assoziationen). Nur Read/Glob.
- **`blindtest.py` (neu):** `vorbereiten` rendert die Zeichen aller Routen neutral und gemischt nach `arbeit/blindtest/bilder/`, Zuordnung in `zuordnung.md/.json`; `auswerten` vergleicht die Antworten mit Sperrliste (aus `klischees.md` gelesen) und gepflegten Verwechslungsfallen (Haus/Dach/Giebel, Warndreieck, Pfeil, Menü …, Verneinung „kein Haus“ zählt nicht) → `ergebnis.json`, jeder Treffer P0 mit wörtlicher Regelzeile. „Blindtest ausstehend“ (Unteragent) wird erkannt.
- **Regel (Skill, Kritiker, klischees):** Ein Skriptergebnis widerlegt nie eine Klischee-Regel oder einen Blindtest-Treffer.
- **Abschluss-Sperre:** vor Stopp 1 Blindtest Pflicht (vorhanden, nicht nur „ausstehend“, neuer als die Logos, ausgewertet, keine Treffer bei lebenden Routen) und Wettbewerber-Bildblatt (`arbeit/wettbewerb/`: Bild + `wettbewerb.md` mit mind. 5 Betrieben).
- **`intern.mjs`:** Selbsturteile („Geprüft: …“, „klein lesbar“, „funktioniert einfarbig“, „trägt bei 16 px“, „drucktauglich“, „lesbar ab 24 px“) = FEHLER; die Kundenseite urteilt nie über sich selbst. Sachlich: „16, 32 und 64 Pixel, einfarbig und negativ“.
- **`szene_foto.mjs`:** Option `maske` (Polygone in Foto-Pixeln, je Brett/Blatt) – das Logo bricht an Fugen und Papierkanten ab; Brand mit ungleicher Tiefe (grobe Wolken), stärkerem Röstrand und dunkler Kante. `mockups.mjs` reicht `maske` durch.
- **Skill:** Wettbewerber-Bildblatt mit Anleitung (Suche „Schreinerei <Ort>“, fiktiv: Branche allgemein in DE aus mehreren Regionen, Startseiten fotografieren, `wettbewerb.md`, nur intern); Blindtest-Schritt mit Ablauf und Unteragent-Regel; Checkliste Szenen-Physik (Logo folgt Material, Fugen/Kanten, keine Kachel, echte Maße wie Treppe 17/29, Farbstich, Bild zeigt, was die Unterschrift sagt); „Geprüft:“-Satz gestrichen.
- **Agent `ci-kritiker`:** Blindtest-Ergebnis als Eingang (nach eigenem Verwechslungstest), Skript widerlegt nichts, fehlendes Bildblatt = P0, Szenen-Physik in Frage 10, Selbsturteile in Frage 12.
- **Wissen:** klischees (Dreieck über Block/Rahmen = Haus, Endmarken aus mehreren Formen = Sternchen, Physik-Mockups, Blindtest-Hinweis).
- **Tests:** Blindtest vorbereiten/auswerten/ausstehend, Sperre Blindtest und Wettbewerb, Selbsturteile, Maske an der Fuge (65 grün).
- **Beweis:** Holzmann Runde 4 im Scratchpad: A Band 9/Steigung 12, Wortmarke mit Wangen-H statt „H Holzmann“; B je Ende ein Schrägstrich, Hilfslinien bündig, Kleinzeichen unten bemaßt + 16-px-Fassung, z mit Querstrich; C ersetzt durch „Anriss“ (liegende Platte, zwei Striche ohne Grund); Wettbewerber-Bildblatt mit 7 Betrieben; Szenen mit Masken; Website für alle drei Routen; Empfehlung B; Routen-Seite 1,52 MB. Blindtest-Bilder bereit, Blindtest und Kritik startet die Hauptsitzung.

## 0.3.0 – Nach unabhängiger Kritik Runde 2 Schreinerei (30.11.2026, in Probearbeit)
Anlass: Kritik Runde 2 „nicht vorzeigbar“ – Prüfvokabeln und Bau-Historie auf der Kundenseite, flache Vektor-Mockups und gemeinsame Schablonen, unlesbares Wortzeichen („ho▮zmann“), Dreieck im Quadrat trotz eigener Klischee-Regel, Selbstprüfung erneut eine Stufe zu mild.
- **`intern.mjs`:** erkennt zusätzlich Prüfvokabeln (Markentausch-/Merk-/Verwechslungstest, „bestanden“, P0–P99, Prüfskript, 16-px-Test), Bau-Historie („drei statt vier“, „jetzt einfach genug“, „Runde 2“, „nachgebessert“), Arbeitsanweisungen („nachholen“, „am eigenen Rechner“, „etwa 10 Minuten“) und unbelegte Wettbewerbsbehauptungen (nur erlaubt mit Bildblatt in `arbeit/wettbewerb/`, `wettbewerbBelegt`). `handy_pruefen.mjs` übergibt den Seitenpfad.
- **`logo_pruefen.py`:** P8/P0 „Dreieck im Quadrat“ (Heuristik: quadratische, volle Silhouette, Hülle der Aussparung ist ein Dreieck; durchgehende Fugen zählen nicht), nicht begründbar, mit Zitat der Regelzeile. P11 „Wort lesbar“: Wortzeichen rendern, mit tesseract lesen (ganzes Logo und Teil rechts vom Bildzeichen), Name aus `--name` oder `route.json` (`wortzeichen`, sonst `firma`); liest es den Namen nicht → P1, ohne tesseract Hinweis „nicht geprüft“.
- **`szene_foto.mjs` (neu):** Logo oder Dokument perspektivisch auf freiem Foto, Material per SVG-Filter und Mischmodus: `gravur`, `brand`, `stempel`, `praegung`, `folie`, `druck`, `karte` (Papier mit Schatten); mehrere Flächen je Foto. Als Modul in `mockups.mjs` (`fotos[].flaechen`, `art`, `"eigen": true` zählt als route-eigene Szene, auch in der Abschluss-Sperre). Hinweise bei gemeinsamen Schablonen und fehlender Foto-Szene.
- **Skill:** Kundensprache (Idee, Herkunft, Anwendung; höchstens „Geprüft: klein lesbar, einfarbig nutzbar“), Klischee-Regeln hart, P11, Fotosuche und -prüfung (Openverse-API, Lizenzen, keine Personen/Marken, `arbeit/fotos/LIZENZEN.md`, Bildnachweis), Grundanwendungen nur einmal, Markenrecherche-Hinweis neutral, Kalibrierung „im Zweifel eine Stufe strenger“; tesseract in Einrichten.
- **Agent `ci-kritiker`:** Klischee-Pflichtpunkt mit wörtlichem Regelzitat, Wort lesbar, Clipart-/Schablonen-Merkmale, neue interne Satzarten, Kalibrierung (strengere Stufe im Zweifel).
- **Wissen:** klischees (Dreieck im Quadrat hart, Buchstabe als Block, Vektor-Illustration, beschriftete Farbflecken, Schablonen).
- **Tests:** Prüfvokabeln/Bau-Historie/Wettbewerb, Dreieck im Quadrat (s8), OCR gut/schlecht, Foto-Szene mit Material und Karten (58 grün).
- **Beweis:** Holzmann Runde 3 im Scratchpad: B neu „Maß“ (gezeichnete Normschrift + Maßlinie), A normales z, C ungleiche Bretter statt Quadrat, sechs Foto-Szenen, Grundanwendungen einmal, Routen-Seite 1,45 MB.

## 0.2.0 – Nach unabhängiger Kritik c1/c2 (30.11.2026, in Probearbeit)
Anlass: Der unabhängige Kritiker verwarf in beiden Probeläufen je eine Route und fand Baukasten-Mockups, ein fremdes Fahrzeug, eine 1–2 Stufen zu milde Selbstprüfung, zu ähnliche Routen und getippte Wortzeichen.
- **Skill:** Tabelle Route × Bauweise × Quelle vor dem Zeichnen (gleiche Quelle oder Bauweise ≠ eigene Route), Rückfallroute bei Namensrouten ohne Branchen-Ikonografie; Formdetails als eigene Kontur (pathops), 800 %-Prüfung, Verwechslungstest bei 32 px; je Route mind. 2 eigene Szenen (gleiche Komposition in allen Routen = P0), Social mit Bildraster, Website-Hero mit Bildfläche, Fahrzeug nur auf Foto ohne fremde Beschriftung oder weglassen; Kritik immer unabhängig – Unteragent ohne Agent-Werkzeug schreibt „Kritik ausstehend“ und urteilt höchstens „nachbessern“; Kundenseite ohne interne Sätze.
- **Agent `ci-kritiker`:** Baukasten-Test, Verwechslungstest, Schrift-/Zeichen-Einheit, F8 mit Materialnamen, 800 %-Geometrie, Fahrzeug, Bauweise/Quelle doppelt, interne Sätze; Abschnitt „Befunde mit Fix“.
- **`logo_pruefen.py`:** P2-Hinweis Geometrie – gerade Kanten unter 1 % der Breite (Kerben) und Ecken mit Versatz unter 1 Einheit; Klischee-Stichworte Ordner, Wolke, Cursor, Warndreieck.
- **`farben.py`:** F8-Check Creme/Rosa + Terrakotta + Dunkelbraun/-grün (OKLCH-Bereiche, geeicht an c1/c2) → WARNUNG und `warnungen` in `farben.json`.
- **`mockups.mjs`:** eigene Szenen je Route (`eigen`: HTML-Schnipsel mit Platzhaltern), `bildsprache`-Raster statt Farbbalken im Social-Mockup, Website-Hero mit Bildfläche (`held_bild`), Warnungen bei < 2 eigenen Szenen und Fahrzeug.
- **`intern.mjs` + `handy_pruefen.mjs`:** interne Sätze auf Kundenseiten (Training, Probelauf, Simon, „nicht erreichbar“, Prüfskript-Begriffe) = FEHLER.
- **Abschluss-Sperre:** nur Selbstprüfung / „Kritik ausstehend“, Selbstprüfung mit „zeigen“, unabhängige Kritik älter als die Logos, gleiche `bauweise`/`quelle` in route.json, < 2 eigene Szenen, gezeichnetes oder ungeprüftes Fahrzeug.
- **Wissen:** klischees (IT-Symbole, Verwechslungsfallen und Allerweltstricks, Mockup-Klischees), schrift (Gegenwartsschriften nur mit Detail, Zeichen und Wortzeichen teilen Strich), handwerk (Treppen-Handwerk, Formdetails als Kontur, keine Schablonen), farbe (F8-Check, Holzton als Akzent, Gelb + Schwarz). `vorlagen/route.json` mit `bauweise`, `quelle`, `eigen`, `bildsprache`.
- **Tests:** F8, Geometrie, Pfad-Parser, interne Sätze, eigene Szenen/Social/Website, Kritik- und Routen-Sperren (53 grün).
- **Beweis:** Schreinerei Holzmann nach neuem Skill nachgebessert (Scratchpad, nicht im Repo): B durch „Zinken“ ersetzt, A und C nach Kritik, je 2 eigene Szenen, Fahrzeug weg, Routen-Seite 0,77 MB.

## 0.1.0 – Erster Bau nach Plan (30.11.2026, in Probearbeit)
Grundlage: `docs/personal/ci-bauer/plan.md` und `recherche.md`.
- **Skill `ci:bauen`:** Briefing mit Annahmen → Wesen und Branchenstandard → ≥ 6 Vorbild-Fallstudien → drei wirklich verschiedene Routen (erst schwarz-weiß, Markentausch-Test, Prüfskript grün, Markenvorrecherche je Route, 4–6 Mockups) → Kritik → **Stopp 1** Routen-Seite (eine Datei unter 3 MB bzw. privates Artifact) → Ausarbeitung → **Stopp 2** Brandbook-Entwurf → Abgabe mit Paket, LIESMICH und offenen Punkten. „Mach einfach“ überspringt Stopp 1.
- **Agent `ci-kritiker`:** zwölf Pflichtfragen (Merk-Test, Markentausch, Herkunft, Klischee, klein, einfarbig, Schrift, Farbe, hochwertig, Mockups, Routen verschieden, Erfundenes), Urteil zeigen / nachbessern / verwerfen, Begründungen erst nach dem Urteil.
- **Wissen:** handwerk, klischees (Sperrliste + F1–F12), formate (Paket, DIN 5008, Visitenkarte, Favicon, Signatur), farbe (OKLCH, WCAG, PSO Coated/Uncoated v3), schrift (OFL zuerst, Office-Ersatz), recht (Vorrecherche, keine Zusage, KI-Urteil, Pflichtangaben), geschmack (leeres Wahl-Protokoll mit übertragenen Grundsätzen).
- **Skripte:**
  - `logo_pruefen.py` – P1 (16 px bzw. 24 px Höhe per Rendern und morphologischem Öffnen, verschwindende Teile, zulaufende Zwischenräume), P2 (Formen nur durch Farbe getrennt, weiße Ersatz-Aussparungen), P4 (viewBox, kein Raster/Text/Filter/Verlauf/fremder Server, Haarlinien, Palette, Größe), P8 (Klischee-Stichworte), Prüfbild 16/32/64 px + einfarbig + negativ; `--paket` prüft P5/P7.
  - `farben.py` – OKLCH-Stufen 50–950, WCAG-Kontrastmatrix (JSON + HTML), CMYK mit ICC-Profil oder deutlich markierter Näherung.
  - `tokens.py` – W3C-Design-Tokens (DTCG 2025.10: Farben als OKLCH-Objekt mit hex) + `tokens.css` mit `--marke-…`.
  - `exportieren.py` – Inkscape-CLI: Varianten × Fassungen (farbig/schwarz/weiß) als SVG, PDF, EPS, PNG, Office-PNG, Favicon-Satz (Rückfall cairosvg).
  - `mockups.mjs` – Szenen visitenkarte, briefbogen (DIN 5008 Form B), signatur, social, website, fahrzeug, schild, stempel; Logo perspektivisch auf freiem Foto (`fotos`).
  - `einbetten.py` – Routen-Seite und Brandbook in eine Datei, Bilder verkleinert, 3-MB-Grenze, fremde Server = Fehler.
  - `brandbook.mjs` – HTML → PDF mit Playwright, fremde Anfragen blockiert, Handy-Vorschaubilder.
  - `wortzeichen.py` – Text in einer OFL-Schrift → SVG-Pfade (HarfBuzz-Kerning, variable Achsen, Laufweite und Paare von Hand, Lage der Buchstaben als JSON). Aus dem Probelauf: ohne das Werkzeug gab es keinen sauberen Weg vom Schriftsatz zu Pfaden.
  - `handy_pruefen.mjs` – iPhone-Profil und abgeschottete Vorschau (iframe sandbox + srcdoc), fängt `loading="lazy"`, waagrechtes Scrollen, kaputte Bilder, über 3 MB.
- **Hooks:** Sperre gegen Bildgeneratoren und KI-Logo-Dienste (Befehle, Code-Dateien, MCP-Bildwerkzeuge), fremde Server in Lieferdateien, Veröffentlichen ohne Ja, Artifact bei `arbeit/VERTRAULICH`, Schriften ohne Lizenzdatei und aus unfreien Quellen. Abschluss-Sperre: Logos geprüft ohne P0, Vorrecherche je Route mit „keine Rechtsprüfung“, Kritik, Routen-Seite unter 3 MB, Paket vollständig.
- **Tests:** Sperren, Abschluss-Sperre, Eichung des Prüfskripts (5 gute, 7 schlechte Zeichen: alle schlechten mit erwarteter Regel gefangen, keine guten), Farben, Tokens, Einbetten.
- **Website-Bauer:** liest `ci/<name>/marke/` als Corporate Design des Auftraggebers (Absatz in Skill Abschnitt 1).

### Probelauf c1-schreinerei bis Stopp 1 (fiktiv, im Scratchpad, nicht im Repo)
Drei Routen (A „Wange“: H mit Treppe als Steg · B „Schattenfuge“: Wortzeichen mit Griffmulden-Fuge · C „Schreinerdreieck“: Bretter mit ausgespartem Markierungsdreieck), 7 Vorbilder fotografiert (eins hinter Bot-Sperre), alle Zeichen P0-frei, 18 Mockups, Routen-Seite 1,05 MB, Handy- und Sandbox-Prüfung grün. Etwa 35 min laut Uhr der Umgebung. Gefundene Haken und was geändert wurde:
- Kein Weg vom Schriftsatz zu Pfaden → `wortzeichen.py`; Formen mit skia-pathops verrechnen (Skill, `handwerk.md` 7).
- Treppenband durch Punkteschieben gebaut → schräge Kanten; Regel „Booleans statt Punkte schieben“.
- Schriftpfade ungerundet 23 KB → auf eine Nachkommastelle runden (7 KB).
- Foto-Mockup war schwarz (body mit `height:auto` schnitt die Bühne ab) und das Logo gestaucht (Fläche nicht im Seitenverhältnis der Zielfläche, object-fit auf SVG unzuverlässig) → beides behoben, Rauchtest.
- Logo im Website-Kopf am Handy lief bei breiten Wortzeichen über → begrenzt.
- `loading="lazy"` ließ Mockups leer, iframe-Test mit file:// blieb weiß → `handy_pruefen.mjs`, Skill-Hinweis.
- Vier Schriften hätten die 3 MB gesprengt → `einbetten.py` verkleinert Schriften auf die Zeichen der Seite (WOFF2).
- DPMAregister lädt im Cloud-Container leer → Protokoll „nicht geprüft“, Hinweis auf der Routen-Seite, Simon holt es am Rechner nach (Skill).
- Der Kritiker-Agent ließ sich aus dieser Sitzung nicht starten → Selbstprüfung, deutlich markiert (Skill-Regel).
- Freie Fotos schlichter Kastenwagen sind selten (Kleinbus mit fremder Beschriftung) → echtes Kundenfahrzeug bevorzugen.

### Offen
- `drucksachen.py` (Visitenkarte und Briefbogen als Druck-PDF mit 3 mm Beschnitt), `signatur.py`, `folien.py` (PowerPoint-Vorlage) – bisher im Skill als Handarbeit mit Inkscape beschrieben.
- P3 (Kontrast) läuft über `farben.py`, ist aber nicht an die Logo-Prüfung gekoppelt; P6, P9, P10 nicht automatisiert.
- CMYK nur mit selbst beschafftem ECI-Profil farbmetrisch; Ghostscript-Wandlung nicht getestet.
- Blender-Heldenbilder nicht eingebaut.
- Evals c1–c7 als Testaufträge angelegt, Probearbeit mit Messung (beide Arme, Simons Blindbewertung) steht aus.
