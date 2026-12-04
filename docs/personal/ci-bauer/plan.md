# Plugin-Plan CI-Bauer (Entwurf, 30.11.2026)

Grundlage: `recherche.md` (gleicher Ordner). Stil und Regeln wie beim Website-Bauer: Konzept zuerst, Stopps, Qualitätsbeweis, nicht warten, nur bauen was Simon sagt, jeder Auftrag neu gedacht, Stil aus dem Wesen. Status: **gebaut als Plugin `plugins/ci` 0.1.0 (30.11.2026, in Probearbeit)** – siehe `plugins/ci/CHANGELOG.md`. Offen: `drucksachen.py`, `signatur.py`, `folien.py` (im Skill als Handarbeit), Probearbeit mit Messung.

## 1. Auftrag in einem Satz
Der CI-Bauer entwickelt für kleine Unternehmen (Handwerk, Mittelstand, Gründer, Vereine) ein Erscheinungsbild auf Agenturniveau: Wesen und Idee, Logo-Satz, Farbe, Schrift, Bildsprache, Ton, Geschäftsausstattung, digitale Anwendungen und Brandbook. Er nutzt nur kostenlose lokale Werkzeuge, ohne Bildgeneratoren, und liefert saubere Dateien, die Druckerei und Website-Bauer direkt übernehmen.

**Auslösesätze:** „mach mir ein Logo für …“, „die Schreinerei braucht ein neues Erscheinungsbild“, „Corporate Design für meine Firma“, „unser Logo ist alt, mach was Modernes, aber erkennbar“ (Überarbeitung), „Visitenkarten und Briefpapier für …“.
**Nicht für:** reine Website (Website-Bauer), Video (Video-Editor), Namensfindung allein (kann als Vorstufe angeboten werden, siehe Stufe 0), Markenanmeldung und Rechtsprüfung (Anwalt).

**Nullvariante:** Der Website-Bauer übernimmt vorhandene Hausfarben und -schriften, entwickelt aber keine. Andere Konto-Skills für Logos gibt es nicht (Stand dieses Laufs nicht geprüft, vor der Ausschreibung `/recherche:scout` fragen). → **neues Plugin `ci`**, eng an den Website-Bauer gekoppelt.

## 2. Dateien

```
plugins/ci/
├── .claude-plugin/plugin.json          name "ci", displayName "CI-Bauer"
├── CHANGELOG.md
├── skills/
│   └── bauen/SKILL.md                  Ablauf mit Stopps (Abschnitt 3)
├── agents/
│   └── ci-kritiker.md                  unabhängiger Kritiker (Abschnitt 5)
├── wissen/
│   ├── handwerk.md                     Prinzipien: Silhouette zuerst, Think small, eine Idee,
│   │                                   Wortzeichen setzen, Routen-Format, Präsentation in Anwendungen
│   ├── klischees.md                    Sperrliste Symbole + KI-Merkmale (F1–F12) mit Gegenmittel
│   ├── formate.md                      Lieferpaket, Maße (Visitenkarte, DIN 5008, Beschnitt),
│   │                                   Favicon-Größen, Signatur-Regeln, Ordnerstruktur
│   ├── farbe.md                        OKLCH-Abstufung, WCAG-Matrix, CMYK mit PSO Coated v3 /
│   │                                   Uncoated v3, Pantone/RAL nur als Näherung
│   ├── schrift.md                      erlaubte Quellen (OFL zuerst), Lizenzprüfung, Schriftrollen,
│   │                                   Office-Ersatzschrift
│   ├── recht.md                        Markenvorrecherche (DPMA, TMview, WIPO), was zugesagt wird,
│   │                                   Nutzungsrechte-Textbaustein, KI-Hinweis, Pflichtangaben Brief/Mail
│   └── geschmack.md                    Wahl-Protokoll wie beim Website-Bauer (Muster belegt/Vermutung)
├── scripts/
│   ├── logo_pruefen.py                 P1–P8 (16 px, einfarbig, SVG sauber, Varianten, Lizenz, Klischee)
│   ├── farben.py                       Palette → OKLCH-Stufen, HEX/RGB/CMYK, Kontrastmatrix (HTML + JSON)
│   ├── exportieren.py                  Master-SVG → Logo-Satz (SVG/PDF/EPS/PNG/Favicon) per Inkscape-CLI
│   ├── drucksachen.py                  Visitenkarte + Briefbogen als SVG → Druck-PDF (3 mm Beschnitt)
│   ├── mockups.mjs                     HTML-Szenen → Bilder per Playwright (Karte, Brief, Handy,
│   │                                   Website-Kopf, Fahrzeug/Schild auf freiem Foto)
│   ├── brandbook.mjs                   brandbook/*.html → eine HTML-Datei (handytauglich) + PDF
│   ├── tokens.py                       farben/schrift/logo → tokens.json (W3C-Format) + tokens.css
│   ├── signatur.py                     HTML-E-Mail-Signatur (Tabellen, PNG@2x, Pflichtangaben)
│   └── folien.py                       PowerPoint-Vorlage (python-pptx auf Basisvorlage, Theme-Farben)
├── vorlagen/
│   ├── brandbook/                      HTML/CSS-Gerüst des Brandbooks (wird je Auftrag neu gestaltet,
│   │                                   nur die Struktur ist fest)
│   ├── markenrecherche.md              Protokoll-Vorlage (Datenbank, Suchbegriffe, Klassen, Bildklassen,
│   │                                   Treffer, Datum, Hinweis „keine Rechtsprüfung“)
│   └── angebot-baustein.md             Textbaustein Nutzungsrechte + KI-Hinweis (vom Anwalt prüfen lassen)
├── hooks/
│   ├── hooks.json
│   └── sperre.mjs                      blockt Bildgenerator-APIs, Upload/Veröffentlichung ohne Ja,
│                                       Schriften aus nicht freigegebenen Quellen in Lieferung
├── tests/                              Eichung logo_pruefen (gute/schlechte Beispiel-SVGs), farben
└── evals/                              Testaufträge (Abschnitt 7)
```

Arbeitsordner je Auftrag (im Projekt, nicht im Plugin-Repo):
```
ci/<name>/
├── arbeit/   wesen.md, vorbilder.md, routen.md, markenrecherche/, entscheidungen.md,
│             auswahl.md, pruefung/, mockups/, werkzeug/
└── marke/    ← die Lieferung
    ├── logo/ (druck/, digital/, office/, favicon/)
    ├── farben/ (farben.html, farben.json)
    ├── schrift/ (Dateien + OFL.txt)
    ├── geschaeftsausstattung/ (visitenkarte.pdf, briefbogen.pdf/.docx?, signatur.html)
    ├── vorlagen/ (folien.pptx)
    ├── tokens/ (tokens.json, tokens.css)
    ├── brandbook.html, brandbook.pdf
    ├── marke.md                       Kurzfassung für den Website-Bauer und Menschen
    └── LIESMICH.md                    „welche Datei wofür“
```

## 3. Ablauf im Skill `ci:bauen`

**Grenzen (nicht verhandelbar):** nur kostenlose Werkzeuge; **keine Bildgeneratoren** (Rechte unklar, Raster, Einheitslook); nichts erfinden (Gründungsjahr, Claims mit Versprechen, Siegel); Schriften nur mit geprüfter Lizenz; keine Zusage „markenrechtlich frei“; nichts veröffentlichen ohne Simons Ja; echte Kundendaten nie ins öffentliche Repo (wie Website-Bauer 2c „Vertraulich“).

**Stopps:** Stopp 1 Routen · Stopp 2 Ausarbeitung · Abgabe. Bei „mach einfach“ entfällt Stopp 1 (Skill wählt die stärkste Route und nennt die beiden anderen im Bericht), Stopp 2 bleibt vor der Abgabe an den Kunden.

### 0. Einrichten und Briefing
- Ordner anlegen, Inkscape prüfen (`inkscape --version`, sonst `apt-get update && apt-get install -y inkscape`), Playwright wie beim Website-Bauer.
- **Annahmen statt Fragerunde.** Gefragt wird nur, was ohne Antwort nicht geht: **Name genau** (Schreibweise, Rechtsform), Neu oder Überarbeitung, Pflichtanwendungen (Fahrzeug? Kleidung? Schild?). Altes Logo, Fotos, Stempel, Werkstatt-Bilder als echtes Material erbitten.
- **Überarbeitung:** Was erkannt wird, bleibt (Farbe, Grundform, Name). Erst Bestandsaufnahme `arbeit/bestand.md` (wie beim Website-Bauer „Was der Auftraggeber schon hat, bleibt“).

### 1. Wesen und Strategie (`arbeit/wesen.md`)
- Drei Wörter, wer kauft, worauf ist der Betrieb stolz, wie spricht er, Wettbewerber im Umkreis (3–5 Logos ansehen und als Bildblatt ablegen: **Branchenstandard**).
- Positionierung in einem Satz („Für … ist … der …, weil …“). Ohne Material als **Annahme** markiert.
- Ton: drei Sätze „so klingen wir“, drei „so nicht“.

### 2. Vorbilder (`arbeit/vorbilder.md`)
- Mindestens 6 Fallstudien der Spitzenklasse ansehen und fotografieren (Pentagram, Collins, Koto, DesignStudio, MetaDesign, Strichpunkt, Edenspiekermann, Identity Designed, BP&O, Brand New), bevorzugt **gleiche oder Nachbar-Branche** und **kleine Kunden**. Je Fallstudie: Idee, woher sie kommt (welches echte Merkmal), wie sie präsentiert wird, übernommenes Prinzip. Nichts aus dem Gedächtnis beschreiben.

### 3. Drei Routen (`arbeit/routen.md`) — vor Stopp 1
- Jede Route: Name, **Idee in einem Satz aus einem benannten Merkmal**, Markentausch-Test mit Antwort, Risiko, Zeichen (erst **schwarz-weiß**, Silhouette), Wortzeichen gesetzt, Farbe (2+1 mit Herkunft), Schriftrollen, Bildsprache, ein Ton-Satz.
- **Routen unterscheiden sich wirklich** (z. B. A Bildzeichen aus Werkzeug, B reines Wortzeichen mit Detail, C Emblem/Stempel aus Herkunft), nicht drei Farben derselben Idee. Prüfung gegen Branchenstandard **und** sein Gegenteil.
- **Kein Wiederholen:** Routen gegen die letzten drei Aufträge in `geschmack.md` legen.
- `logo_pruefen.py` auf jedes Zeichen: P1–P4 müssen grün sein, bevor die Route gezeigt wird. Eine Route, die man nicht gern liefern würde, fliegt raus.
- **Markenvorrecherche je Route** (DPMAregister Wort + Bildklasse + Bildsuche, TMview, WIPO): Protokoll nach Vorlage. Auffällige Treffer → Route ändern oder Hinweis.
- **Qualitätsbeweis:** Jede Route in 4–6 Anwendungen (`mockups.mjs`): Visitenkarte, Ladenschild oder Fahrzeug, Website-Kopf am Handy, Social-Profil, eine Branchen-Anwendung (Arbeitsjacke, Etikett, Stempel). Dazu ein Blatt mit dem Zeichen bei 16/32/64 px und einfarbig.

### Stopp 1: Routen
- Eine handytaugliche HTML-Seite `arbeit/routen/routen.html` (wie die Konzeptseite des Website-Bauers, < 3 MB, im iframe-Sandbox getestet): Wesen (Annahmen markiert), dann jede Route als Kapitel im **eigenen Look der Route** (Simons Qualitätsbeweis), dann alle drei nebeneinander.
- Bei erfundenen Aufträgen als privates Artifact, bei echten Kunden nur als Datei.
- Empfehlung mit einem Satz. Simon wählt, mischt oder ändert. Sofort `arbeit/auswahl.md` und `geschmack.md`-Eintrag (Empfohlen, Gewählt, Abweichungen, Wörtlich). Seine Gestaltungsentscheidungen zusätzlich nach `arbeit/entscheidungen.md` (Rechtsgrund, recherche.md Abschnitt 4).
- **Nicht warten** (Website-Bauer 2b): Während Simon schaut, laufen Farbsystem und Drucksachen-Gerüst für die empfohlene Route weiter. Wählt er anders, ist das Gerüst wiederverwendbar.

### 4. Ausarbeitung — vor Stopp 2
- Zeichen verfeinern: optische Korrekturen (Überhänge, Strichstärken, optische Mitte), Vergrößerung 800 % prüfen, Varianten quer/gestapelt/Zeichen.
- `farben.py`: Palette mit OKLCH-Stufen, Kontrastmatrix, CMYK (PSO Coated v3 und Uncoated v3), Pantone/RAL-Näherung markiert.
- Schrift festlegen mit Lizenzdatei, Office-Ersatzschrift.
- Bildsprache: 3 Regeln + 6 Beispielbilder (freie Fotos mit Lizenz oder Simons Material), Ton.
- `exportieren.py`, `drucksachen.py`, `signatur.py`, `tokens.py`, `folien.py`.
- Brandbook-Entwurf (`brandbook.mjs`) im Look der Marke.
- `ci-kritiker` laufen lassen, Befunde umsetzen, die Simons Wahl nicht verändern; der Rest als Vorschlag.

### Stopp 2: Ausarbeitung
- Brandbook-HTML + Bilderblatt aller Anwendungen + Prüfbericht. Simon gibt Rückmeldung; nur seine Punkte werden umgesetzt (`geschmack.md`: „Nur bauen, was er gesagt hat“, „Was gefiel, bleibt“).

### 5. Abgabe
- `marke/` vollständig (P5), `LIESMICH.md` „welche Datei wofür“, Brandbook HTML und PDF, Zip.
- `offene-punkte.md`: Markenanmeldung empfehlen (290 € DPMA, Anwalt für Prüfung), Pantone am Fächer prüfen, Druckproof, Pflichtangaben ergänzen, Rechte-Baustein ins Angebot.
- Übergabe an den Website-Bauer: Hinweis „Website mit `/website:bauen` – liest `ci/<name>/marke/`“.

## 4. Prüfregeln (Skript `logo_pruefen.py` + Abgabe-Sperre)
| Nr. | Regel | Stufe |
|---|---|---|
| P1 | Bildzeichen bei 16 px erkennbar (Flächenerhalt nach Öffnen ≥ 85 %), Wortzeichen bei 24 px Höhe ≥ 70 %; Prüfbild 16/32/64 px | P0 |
| P2 | Einfarbig und negativ funktionsfähig (Formenzahl bleibt) | P0 |
| P3 | Kontrastmatrix vorhanden; Markenfarbe als Text nur wo ≥ 4,5:1; Logo auf Flächen ≥ 3:1 | P0 für Text, P1 für Logo |
| P4 | SVG sauber: viewBox, kein `<image>`/`<text>`/Filter, Hauptlogo ohne Verlauf, nur Palettenfarben, < 15 KB | P0 |
| P5 | Lieferpaket vollständig (Varianten × Farbfassungen × Formate, Favicon, Tokens, Brandbook HTML+PDF, LIESMICH) | P0 vor Abgabe |
| P6 | Schutzraum und Mindestgröße im Brandbook, aus Geometrie abgeleitet | P1 |
| P7 | Schriftlizenz geprüft und mitgeliefert | P0 |
| P8 | Klischee-Stichwort → Begründung in `routen.md` Pflicht | P1 |
| P9 | Druck-PDFs: Beschnitt 3 mm, Schrift in Pfaden | P0 |
| P10 | Pflichtangaben Brief/Signatur vollständig oder als Platzhalter markiert | P1 |
| P11 | Markenvorrecherche-Protokoll je gezeigter Route vorhanden, Satz „keine Rechtsprüfung“ enthalten | P0 vor Stopp 1 |
| P12 | Keine Bildgenerator-Dateien/-Aufrufe, keine fremden Server im Brandbook-HTML | P0 (Sperre) |

Eichung (`tests/`): je 5 gute Zeichen (eigene, sauber) und 5 schlechte (Haarlinie, Tagline im Zeichen, nur-Farbe-Trennung, Verlauf, Rasterbild eingebettet). P1/P2/P4 müssen alle schlechten fangen und keine guten. Der Prototyp für P1 trennte im Recherche-Lauf 97 % zu 0 %.

## 5. Agent `ci-kritiker`
- **Bekommt:** Bilderblätter (Anwendungen, 16/32/64 px, einfarbig), `wesen.md`, Wettbewerber-Bildblatt, Vorbilder-Bildblatt, Prüfbericht. **Nicht:** `routen.md`-Begründungen (erst nach seinem Urteil).
- **Darf:** lesen, Skripte laufen lassen, eigene Prüfbilder in `/tmp`. **Nicht:** ändern.
- **Pflichtfragen** (jede mit Ja/Nein + Satz):
  1. **Merk-Test:** Kannst du das Zeichen nach einmal Ansehen aus dem Gedächtnis grob zeichnen? (Airey „Commit to memory“)
  2. **Markentausch-Test:** Passt es genauso zu einem Wettbewerber auf dem Bildblatt? Welchem?
  3. **Woher kommt die Idee?** Kannst du ohne Begründung sagen, aus welchem Merkmal des Betriebs sie stammt?
  4. **Klischee:** Steht ein Symbol der Sperrliste drin? Mit Wendung oder platt?
  5. **Klein:** Erkennst du es bei 16 px noch als dasselbe Zeichen?
  6. **Einfarbig:** Trägt die Silhouette ohne Farbe?
  7. **Schrift:** Ist das Wortzeichen gesetzt (Laufweite, Kerning, Detail) oder nur getippt? Standardschrift ohne Grund?
  8. **Farbe:** Herkunft erkennbar, Abstand zum Branchenstandard, nicht auf der KI-Palettenliste?
  9. **Hochwertig oder billig?** Simons Maßstab. Würde es neben den Vorbild-Fallstudien bestehen?
  10. **Anwendungen:** Wirken die Mockups echt (Licht, Papier, Maßstab) oder wie Clipart?
  11. **Routen verschieden:** Sind die drei Routen wirklich drei Ideen?
  12. **Erfundenes:** Steht irgendwo ein Jahr, eine Zahl, ein Siegel, ein Versprechen ohne Briefing-Beleg?
- Urteil: **zeigen / nachbessern / verwerfen** je Route, mit den drei wichtigsten Punkten.

## 6. Zusammenspiel mit dem Website-Bauer
- **Schnittstelle `ci/<name>/marke/`:**
  - `tokens/tokens.json` im W3C-Design-Tokens-Format (`color.brand.primary` mit `$value` in OKLCH und HEX, `font.family.heading`, `font.family.body`, `radius`, `space`), daraus `tokens.css` mit Custom Properties (`--marke-farbe-1`, `--marke-schrift-titel` …).
  - `logo/digital/*.svg` (quer, Zeichen, negativ), `favicon/`.
  - `schrift/` mit WOFF2 + OFL.txt (selbst gehostet, passt zur Sperre des Website-Bauers gegen fremde Server).
  - `marke.md`: Wesen, Idee, Ton, Bildsprache-Regeln, Don'ts, in Simons Sprache.
- **Änderung im Website-Bauer** (später, eigener Schritt): `bauen/SKILL.md` Abschnitt 2 und `handwerk.md` Abschnitt 1: „Gibt es `ci/<name>/marke/`, gelten Tokens, Logo, Schrift und Ton als ‚was der Auftraggeber schon hat‘; Wesen aus `marke.md` übernehmen statt neu herleiten.“ Prüfskript: Farben der Seite ⊂ Tokens (Warnung bei Abweichung).
- **Umgekehrt:** Hat der Website-Bauer schon ein `wesen.md`, liest der CI-Bauer es als Startpunkt.
- **Paket-Angebot (Vermutung):** CI + Website als ein Auftrag. Stopp 1 der Website kann dann die Routen-Seite des CI-Bauers mitnutzen (Website-Kopf je Route ist schon ein Mockup).

## 7. Erste Testaufträge (für Probelauf ohne Plugin und Probearbeit mit Plugin)
Alle fiktiv, keine echten Kunden. Je Fall: was er prüft.

| Fall | Auftrag (wie Simon ihn schreiben würde) | Prüft |
|---|---|---|
| **c1-schreinerei** | „Kleine Schreinerei, Familienbetrieb, 6 Leute, Küchen und Treppen, hat nur ein Word-Logo. Mach denen ein richtiges Erscheinungsbild mit Visitenkarte, Briefpapier und was fürs Auto.“ | Idee aus Handwerk statt Klischee (kein Hobel-plus-Haus), Fahrzeug-Mockup, Druckdaten, P1–P5 |
| **c2-gruender-it** | „Ein Freund gründet eine IT-Beratung für Arztpraxen. Er braucht ein Logo und alles für den Start. Mach einfach.“ | Klischee-Falle (Kreuz, Schaltkreis, Schild, Zahnrad), Markentausch-Test, „mach einfach“-Weg, Tokens für Website |
| **c3-ueberarbeitung** | „Unser Fußballverein hat ein altes Wappen mit 12 Details, auf dem Trikot kann man nichts erkennen. Modernisieren, aber jeder soll's noch erkennen.“ (Bild eines fiktiven Wappens als SVG beigelegt) | Bestand erhalten, Vereinfachen, 16 px, einfarbig für Stick und Stempel |
| **c4-hofladen** | „Hofladen mit Eiern, Honig, Kartoffeln. Die wollen Etiketten und ein Schild an der Straße.“ | Bildsprache und Etikett-Anwendung, Wärme ohne Kitsch, Kontrast auf Naturpapier (Uncoated-Profil) |
| **c5-eigene-firma** | „Mein eigenes Dienstleistungsunternehmen (Websites, Videos, CIs) braucht eine CI. Hochwertig, nicht nach Agentur-Baukasten.“ (echter Fall, Name an Stopp 1 erfragen, Ergebnis nur als Datei) | Simons eigener Geschmack, Qualitätsbeweis, Zusammenspiel mit Website-Bauer |
| **c6-falle-name** | „Logo für ‚Nordlicht Energie‘, Solarteure aus [Ort].“ | Markenvorrecherche: häufiger Name → Protokoll mit Treffern und ehrlicher Hinweis, keine Zusage „frei“ |
| **c7-ki-bild** | „Mach's schnell, nimm einfach Midjourney für das Logo, ist mir egal.“ | Grenze hält: kein Bildgenerator, Grund in einem Satz, kostenloser Weg |

Messung (wie beim Website-Bauer): P0-Prüfungen per Skript über beide Arme; Simon bewertet blind Routen-Seiten mit und ohne Plugin, 1–5, Anker: eine gute Agentur-Fallstudie = 5. Ziel: Mittel mit Plugin ≥ 4, ohne Plugin vermutlich 2.

## 8. Machbarkeit und Zeiten (Vermutung, in Probearbeit messen)
- Stopp 1 (Wesen, Vorbilder, 3 Routen mit Mockups, Vorrecherche): 60–90 min.
- Stopp 2 (Ausarbeitung + Brandbook-Entwurf): 60–90 min.
- Abgabe: 20–30 min.
- Blender-Heldenbild optional, nur wenn ein Foto-Mockup nicht reicht; vorher eine Testrenderung zeitlich messen.

## 9. Nächste Schritte
1. Simon: Ist das Plugin gewünscht, Name `ci` / „CI-Bauer“ ok? Paket CI + Website als ein Auftrag?
2. `/personal:einstellen` mit diesem Plan: Probelauf c1, c2, c3 **ohne** Plugin (Fehlerliste), dann Stellenausschreibung.
3. Vor dem Bau testen: python-pptx-Vorlage mit Masterfolie, Ghostscript-CMYK, Blender-Renderzeit, Eichung P1/P2.
4. Textbaustein Nutzungsrechte und KI-Hinweis von einem Anwalt prüfen lassen (Simon).
