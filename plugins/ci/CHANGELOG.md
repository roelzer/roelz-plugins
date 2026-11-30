# Änderungsprotokoll CI-Bauer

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
