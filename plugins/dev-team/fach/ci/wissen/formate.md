# Formate und Lieferpaket

## Ordner je Auftrag (im Projekt, nie im Plugin-Repo)
```
ci/<name>/
├── arbeit/   wesen.md, vorbilder.md (+ vorbilder/), routen.md, routen/<a|b|c>/ (logo/, route.json, mockups/),
│             routen/routen.html, markenrecherche/<a|b|c>.md, kritik/, pruefung/, auswahl.md,
│             entscheidungen.md, stand.md, werkzeug/
└── marke/    ← die Lieferung
    ├── logo/digital/   logo-<quer|gestapelt|zeichen>-<farbig|schwarz|weiss>.svg und -512/-1024/-2048.png
    ├── logo/druck/     dieselben als .pdf und .eps (Vektor, Text in Pfaden)
    ├── logo/office/    -2000.png für Word und PowerPoint
    ├── logo/favicon/   favicon.svg, favicon.ico (16/32/48), favicon-32.png, apple-touch-icon.png (180, deckend),
    │                   icon-192.png, icon-512.png, einbinden.html
    ├── farben/         farben.json, farben.html
    ├── schrift/        OFL.txt (zuerst!), WOFF2 für das Web, TTF/OTF für Office und Druckerei
    ├── geschaeftsausstattung/  visitenkarte.pdf, briefbogen.pdf, signatur.html (wenn beauftragt)
    ├── tokens/         tokens.json, tokens.css
    ├── brandbook.html, brandbook.pdf
    ├── marke.md        Kurzfassung für den Website-Bauer und Menschen
    └── LIESMICH.md     „welche Datei wofür“
```
Ordner nach **Verwendung** (druck, digital, office), nicht nach Format: Der Kunde findet die Datei ohne Fachwissen. `exportieren.py` legt `logo/` so an, `logo_pruefen.py --paket` prüft alles (P5, P7).

## LIESMICH.md (Muster)
| Wofür | Datei |
|---|---|
| Druckerei, Schilder, Fahrzeug, Stick | `logo/druck/*.pdf` (oder `.eps` bei alter Software) |
| Website, Weiterbearbeitung | `logo/digital/*.svg` |
| Word, PowerPoint, Social Media | `logo/office/*.png`, `logo/digital/*-1024.png` |
| Profilbild | `logo/digital/logo-zeichen-farbig-1024.png` |
| Auf dunklem Grund | Fassung `weiss` |
| Farben für Druckerei und Folierer | `farben/farben.html` (CMYK, Pantone/RAL am Fächer prüfen) |
| Website-Bauer | `tokens/tokens.css`, `schrift/`, `marke.md` |

## Maße
- **Visitenkarte:** 85 × 55 mm Endformat, Druck-PDF mit **3 mm Beschnitt** (91 × 61 mm), Sicherheitsabstand 3–4 mm nach innen.
- **Briefbogen DIN 5008:** Form A Briefkopf 27 mm, Form B 45 mm (üblich, mehr Platz für das Logo). Anschriftfeld 85 × 45 mm, 20 mm vom linken Rand; davon 5 mm Rücksendeangabe oben. Linker Textrand 25 mm, rechter mindestens 20 mm. Falzmarken bei 105 und 210 mm (Form B), Lochmarke bei 148,5 mm. Informationsblock rechts ab 125 mm. Folgeseite ohne großen Kopf.
- **Pflichtangaben** im Fuß (Brief und E-Mail): siehe `recht.md` 4.
- **E-Mail-Signatur:** HTML mit Tabellen, Logo als PNG@2x (zweifache Pixelgröße der Anzeige), Breite höchstens 600 px, keine Webfonts (Ersatzschrift Arial/Georgia), Text als Text, nicht als Bild.
- **Social:** Profilbild rund beschnitten → Zeichen braucht Luft (mind. 15 % Rand); Titelbild 1500 × 500 (X) bzw. 1584 × 396 (LinkedIn), wichtige Inhalte mittig.
- **Favicon:** SVG plus ICO (16/32/48), Apple 180 × 180 deckend, Android 192/512.
- **Straßenschild:** Lesbarkeit aus der Entfernung prüfen (`mockups.mjs` Szene `strassenschild`, Fernprobe 25/50/100 m, Näherung 1 px ≈ 1 Bogenminute bei Sehschärfe 1,0). Tafelmaß, Standort und Tempo vom Kunden bzw. Werbetechniker; danach die Schriftgröße festlegen.
- **Etikett auf Naturpapier:** keine Linien unter 0,3 mm, kein heller Text, Kraftpapier nur dunkel bedrucken; Mockup mit `"papierart": "ungestrichen"`.
- **Fahrzeug/Schild:** Vektor-PDF, Farben als Folien-/RAL-Näherung, Maße vom Werbetechniker; im Mockup nur Proportion zeigen.

## Routen-Seite (Stopp 1)
Eine HTML-Datei unter 3 MB (`einbetten.py`), am Handy lesbar, im `<iframe sandbox="allow-scripts">` und im iPhone-Profil einmal geöffnet. Aufbau: Wesen (Annahmen markiert) → je Route ein Kapitel im eigenen Look (Idee, Zeichen groß, schwarz-weiß, 16/32/64 px, Farben, Schrift, Mockups, Risiko, Vorrecherche) → alle drei nebeneinander → Empfehlung in einem Satz.
