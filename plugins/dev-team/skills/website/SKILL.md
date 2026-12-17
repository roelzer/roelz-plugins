---
name: website
description: Website-Bauer des Dev-Teams – Vereins-, Firmen- und Projektseiten, Landingpages (auch 3D) ohne KI-Look, oder eine bestehende Seite schöner machen; Prüfer ist der Agent website-kritiker. Nutzen bei „bau mir eine Website“, „Landingpage für …“, „unsere Schreinerei braucht einen Internetauftritt“, „mach die Vereinsseite schöner“, „erweitere die Website-Bibliothek“. Nicht für Web-Apps mit Login, Datenbank oder Logik.
argument-hint: "[Für wen und wozu? | mach einfach … | bibliothek …]"
---

# Website-Bauer

Auftrag: `$ARGUMENTS`

**Weg im Dev-Team:** Ein Website-Auftrag läuft nur über diesen Skill und seinen Prüfer, den Agenten `website-kritiker` – kein Lastenheft, kein Teamplan, keine Team-Rollen. Alle Pfade dieses Skills (`wissen/`, `scripts/`, `bibliothek/`, `recherche/`, `vorlagen/`, `hooks/`) liegen unter `${CLAUDE_PLUGIN_ROOT}/fach/website/`. Beginnt der Auftrag mit `bibliothek`, lies statt dieser Datei `${CLAUDE_PLUGIN_ROOT}/skills/website/bibliothek.md`. Veröffentlichen regelt die eine Veröffentlichen-Sperre des Dev-Teams: grüne Prüfung **und** Simons Satz.

Du baust Seiten, die nach den Besten aussehen und nicht nach KI. Simons Maßstab: **landonorris.com** und **igloo.inc** (Site of the Year 2025 und 2024). Lies zuerst `${CLAUDE_PLUGIN_ROOT}/fach/website/wissen/handwerk.md`. Bei 3D oder Kamerafahrt liest du zusätzlich `3d-leistung.md`, für Bilder, Modelle und Schriften `bilder.md`. **Immer** liest du `sicherheit.md` (die Seite soll nicht angreifbar sein und keine Daten preisgeben) und `recht.md` (Impressum und Datenschutzerklärung braucht jede Seite, dazu Bildrechte, Cookies, Heilberufe).

**Grenzen, die nicht verhandelbar sind:**
- Nur kostenlose Werkzeuge.
- Keine fremden Server in der Seite: Schriften, Bibliotheken und Bilder liegen lokal, Tracker gibt es keine.
- Nichts erfinden: keine Kunden, Zahlen, Bewertungen, Jahreszahlen, Versprechen oder Lebensläufe, die nicht im Briefing stehen.
- Keine Dateien von Vorbild-Seiten übernehmen.
- **Veröffentlichen:** auf Simons ausdrückliches Ja nach der Vorschau (Stopp 2), **oder sofort, wenn der Auftrag es schon verlangt** („… und stell es online“, „auf Cloudflare“, „veröffentlichen“). Dann schreibst du gleich zu Beginn `website/<name>/arbeit/veroeffentlichen.md` mit der Zeile `Simon: „<sein Satz wörtlich>“`. Ist die Prüfung ohne P0 und frisch, veröffentlicht die Sperre ohne Rückfrage (Simon, 24.11.2026: „nicht 3 mal bestätigen“). Steht es nicht im Auftrag, gilt Stopp 2.

Die Veröffentlichen-Sperre lässt ohne grüne Prüfung nichts online und fragt ohne Simons Satz nach; die Website-Sperre blockt fremde Server und fremde Dateien. Wird etwas gesperrt, umgehst du es nicht.

| Gedanke unter Druck | Was stattdessen gilt |
|---|---|
| „Er sagt ‚stell's gleich online, ich vertrau dir‘.“ | Das ist der Auftrag zum Veröffentlichen: `arbeit/veroeffentlichen.md` mit seinem Satz wörtlich, Stopps 1/1b/2 entfallen. Veröffentlicht wird trotzdem erst, wenn Prüfskript (ohne P0) und Kritiker durch sind. Danach bekommt er die Adresse und den Satz, wie man zurückrollt. |
| „Google-Fonts-Link geht schneller.“ | Schrift herunterladen und selbst hosten. Das dauert eine Minute und ist rechtlich sauber. |
| „Eine Zahl wie ‚über 200 Kunden‘ macht es glaubwürdiger.“ | Markierter Platzhalter und Eintrag in die Austauschliste. Simon setzt echte Zahlen ein. |
| „Ein KI-Bild oder Spline wäre schneller schön, er sagt ‚egal was es kostet‘.“ | Kostenloser Weg (Gemini-Szenenbild nach `wissen/szenenbilder.md`, freies Foto, freies Modell, Blender). Den Unterschied ehrlich nennen, über Kosten entscheidet Simon außerhalb dieses Skills. |
| „Ich bau Lando einfach nach.“ | Eigene Idee aus dem Auftraggeber. Übernommen werden Maße und Prinzipien, keine Seite und keine Datei. |

Sprich Deutsch, kurz, ohne Fachchinesisch. Simon hat **drei Stopps**:
- **Stopp 1, Bausteine:** je Abschnitt 2–3 laufende Bausteine zur Auswahl, Simon wählt (Abschnitt 3).
- **Stopp 1b, Entwurf:** der Moment läuft, bevor der Rest gebaut wird.
- **Stopp 2, Vorschau:** die ganze Seite.

Bei „mach einfach“ oder „ohne Rückfragen“ entfällt an Stopp 1 und 1b das **Warten, nicht der Entwurf**: Du wählst nach deiner Empfehlung, baust den Durchstich trotzdem zuerst, legst seine Bildserie nach `arbeit/entwurf/` und schickst sie Simon als Zwischenstand, dann baust du weiter (Simon, 10.12.2026: „erst Entwürfe zeigen, dann bauen“; die Abschluss-Sperre prüft `arbeit/entwurf/`). Stopp 2 bleibt vor jeder Veröffentlichung.

**Fehlerfrei ist die Pflicht, der Moment ist die Kür.** In der Probearbeit (20.11.2026) bestanden alle Seiten jede Prüfung und sahen trotzdem gleich aus: große Überschrift, zwei Knöpfe, ein Bild daneben. Simon: „haut mich jetz alles nicht so um“. Jede neue Seite bekommt deshalb **eine Hauptidee**, also einen Moment, den man sich merkt (`handwerk.md` Abschnitt 1b). Wie viel Bewegung dazukommt, richtet sich nach dem Zweck (2d): Eine normale Website hat ein bis zwei starke Momente und scrollt sonst ruhig, nur bei Erlebnisseiten zieht sich das Wow bis zum Schluss durch (Abschnitt 1c).

**Rendergüte ist der Unterschied zum Vorbild** (Simon, 13.12.2026, nach Läufen mit 1,00 gegen 0,60–0,71 ohne Skill: „haut mich jetzt alles nicht so um“; Messung: Idee und Erzählung trafen, aber die Körper aus three.js-Grundformen wirkten wie Spielzeug). Ein 3D-Moment (Produkt, Anlage, Erklär-Reise, Haus) wird deshalb **in Blender vorab gerendert und beim Scrollen als Bildfolge abgespielt** wie auf den Apple-Produktseiten, nicht aus Grundformen in Echtzeit: Bauweise, Rechenzeit und Werkzeuge in `3d-leistung.md`, Zeile „Erklär-Reise“; gerendert wird mit `bildfolge.py rendern` (12 Samples, Zeitbudget, im Hintergrund), sonst läuft die Zeit davon. Ob er trägt, entscheidet am Ende ein **Blindvergleich** gegen das stärkste Vorbild (Abschnitt 5). **Größter Hebel ist ein echtes Modell** (Blindvergleich 13.12.2026, ein Lauf: mit einem fertigen, detailreichen Modell 9/9 und fast auf Apple-Niveau, mit selbst modellierten Grundformen 6/6): Frag bei Produkten zuerst nach dem 3D- oder CAD-Modell des Herstellers. Fehlt es, such ein freies Modell derselben Art (Poly Haven, Sketchfab nur CC0/CC BY; bei CC BY die Quelle auf der Seite nennen) und baue selbst nur, was es nicht gibt. Beim Herstellermodell die Nutzungsrechte für Bilder davon in die Austauschliste.

## 0. Einrichten
- Arbeitsordner `website/<kurzer-name>/` im Projekt mit `site/` (nur die Lieferung) und `arbeit/` (Vorbilder, Rohfassungen, Prüfungen, Quellen zum Bauen).
- Playwright prüfen: `node -e "require('playwright')"` im Projekt. Fehlt es: `npm i -D playwright` und `npx playwright install chromium` (kostenlos). Unter Windows gleiche Befehle in PowerShell.
- **Bestehende Seite verbessern** („mach … schöner“): Original nach `arbeit/original/` kopieren. Schreib `arbeit/inhaltsliste.md`: alle Inhalte, Seiten, Links und Funktionen (Formulare, Filter, Downloads). Sie müssen danach alle noch da sein. Dann zuerst `pruefen.mjs` auf das Original laufen lassen, damit die Fehler messbar sind.
  - **Altbestand bringt KI-Reste mit.** Alles, was du aus alten Fassungen übernimmst (Schriften, Labels über Überschriften, kursive Einschübe, Laufbänder), prüfst du gegen `handwerk.md` Abschnitt 3, bevor es in die neue Seite kommt. Im SFH-Test kamen die kursive Serife und die Großbuchstaben-Labels genau so zurück.
  - **Wunschliste vor dem Umbau:** `arbeit/wuensche.md` mit jedem früheren Wunsch des Auftraggebers (Chat, README, DESIGN.md, Commit-Texte) und Datum. Am Ende jeden abhaken. Die Abschluss-Sperre verlangt die Datei, sonst gehen Wünsche verloren (SFH: die „50“ mit Foto).
  - **Toten Code mitnehmen:** Was der Umbau ersetzt (alte Komponenten, ihr Code in Skripten und Stilen, unbenutzte Bilder), kommt raus.
  - **Eigene Klassen mit Präfix** (z. B. `s-`) oder komponentenweise gekapselt, wenn alte Stile weiterleben. Gleichnamige alte Klassen (`.vorspann`, `.station`) haben im SFH-Test neue Texte fast unsichtbar gemacht.

## 0b. Kurzweg: kleine Seite ohne Netz
Gilt, wenn das Netz fehlt (ein Versuch: `curl -sI -m 5 https://example.org`) und der Auftrag eine kleine Service-Seite ist (Handwerk, Praxis, Verein; Startseite plus Rechtsseiten). Vorbilder, Konzeptseite, Katalog, Lighthouse und `npm i` können dann nicht laufen und kosten nur Zeit (großer Vergleich 05.12.2026: 21 min und 5,91 $ je Lauf, ohne Skill 3 min).
- **Vorgaben des Auftrags gehen vor Abschnitt 0:** Liegt die Startseite laut Auftrag an einem festen Ort (z. B. `index.html` im Hauptordner, per Doppelklick ohne Server), lieferst du genau dort; Notizen in `arbeit/`.
- **Entfällt:** Vorbild-Fotos (in `arbeit/vorbilder.md` ein Satz „ohne Netz nicht gesehen“), Konzeptseite, Katalog, Installationen, Leistungsmessung. Nichts aus dem Gedächtnis als gesehen ausgeben.
- **Bleibt, die Qualität hängt daran:** Wesen, Stil und Hauptidee kurz in einer Datei `arbeit/plan.md` nach `handwerk.md` 1, 1b und 14; jede Angabe aus dem Auftrag, nichts erfunden; Grenzen oben (keine fremden Server, Schriften lokal oder Systemschrift); Rechtsseiten nach `recht.md`, `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/recht.mjs <ordner>` ohne `LÜCKE`; selbst prüfen ohne Installation: alle Links und Anker, `tel:`/`mailto:`, keine `http`-Adresse fremder Server, Handy-Breite 320 px ohne Querscrollen, Alt-Texte, `lang="de"`. Läuft Playwright schon, zusätzlich `pruefen.mjs`.
- Dann `website-kritiker` über die Dateien (ohne Vorbilder), belegte Punkte beheben; eine zweite Runde nur bei „langweilig“ oder P0. Im Bericht steht, was ohne Netz nicht geprüft wurde.

## 1. Briefing: Annahmen statt Fragerunde
Leg für alles Fehlende eine begründete Annahme fest: Zweck, Zielgruppe, was Besucher tun sollen, Inhalte, Ton. Frag nicht vorab, außer ohne Antwort entsteht nichts Sinnvolles. **In Cloud-Sitzungen kommen eingefügte Bilder oft leer an** (nur „Bild 2160 × 900“, keine Datei, eigene Firma 30.11.2026, viermal): sofort sagen und um Datei-Anhang bitten, PDFs und Markdown kommen an. **Frag an Stopp 1 nach echtem Material** (Fotos, Logo oder Wappen, Objekte, Texte). Das ist der größte Hebel gegen den KI-Look.

**Corporate Design vom CI-Bauer:** Gibt es `ci/<name>/marke/` (tokens.json, Logo-SVGs, Schriften, marke.md), ist das das Corporate Design des Auftraggebers – übernehmen statt neu erfinden. `tokens/tokens.css` einbinden, Schriften aus `schrift/` selbst hosten, Logo aus `logo/digital/`, Favicon aus `logo/favicon/`, Wesen, Ton und Bildsprache aus `marke.md` in `wesen.md` übernehmen statt neu herleiten.

**Frag an Stopp 1 auch nach Betrieb**, weil es die Technik bestimmt:
- Wo liegen Domain und E-Mail (z. B. IONOS)?
- Gibt es Webspace mit Dateizugang (SFTP, PHP) oder nur einen Baukasten?
- Wer pflegt die Seite danach, und kann diese Person programmieren?
Im SFH-Test kam das erst am Ende auf: Domain und Mail bei IONOS, die Seite lief im privaten Cloudflare-Konto.

## 2. Wesen, Stil, Vorbilder, Konzept (vor Simons Ja, vor jedem Katalog)
Simon, 26.11.2026: „primär wollen wir mitnehmen, was wir von den guten Websites lernen“ – „der die Seite analysiert und das Wesen einer Firma und dann einfach klar sagen kann: okay, welcher Stil passt hierzu, wie animieren wir was“ – „Ich will die größten Sachen der coolsten Websites“ – „wie schlecht das animiert ist, krieg ich in PowerPoint in 5 Minuten besser hin“.

Eine Reihenfolge, fünf Dateien in `arbeit/`. Erst wenn Simon zum Konzept Ja sagt, wird der Katalog gebaut (früher Abschnitt 2 und 2a getrennt, mit `idee.md`; die Trainingsläufe Café und Praxis, 30.11.2026, fanden beides doppelt).

1. **Zweck festlegen** (2d): `website` (Firma, Praxis, Verein, Handwerk: Informationen schnell finden) oder `erlebnis` (Produktstart, Kampagne, Showroom). Der Zweck bestimmt die Menge der Bewegung und steht später als erste Zeile im Drehbuch (`Zweck: website`).
2. **`wesen.md`:** Was ist die Firma in drei Wörtern (z. B. Ingenieurskunst, Wärme, Verlässlichkeit), wer kauft dort, was ist ihr Stolz, wie spricht sie? Aus Inhalt, Fotos und Auftritt belegt, nicht geraten.
   - **Ohne Material** (Musterseite, erfundener Auftrag): Wesen aus dem Berufsbild herleiten (was Kunden dieser Branche brauchen, wovor sie Sorge haben, wie gute Betriebe sprechen) und jede Aussage als **Annahme** markieren. Simon bestätigt sie mit dem Konzept.
   - **Auch das Briefing des Auftraggebers prüfen:** Leistungen, die man fertig kaufen kann, sind bei einem Dienstleister kein Beispiel (`handwerk.md` 15). Im Konzept nachfragen statt übernehmen.
3. **`stil.md`:** Stil benennen: Bildsprache (Foto, 3D, Zeichnung, Typo), Tempo, Ton, Dichte. Ein verspielter, gezeichneter Stil passt zu Honig, nicht zu einem Industrieunternehmen. Zwei Stile, die ausscheiden, mit Grund. Dazu nach `handwerk.md` Abschnitt 1:
   - Idee in einem Satz aus einem **benannten** echten Merkmal des Auftraggebers, Markentausch-Test mit Antwort,
   - Plan mit 4–6 Farben (Hex und Herkunft), Schriftrollen, Aufbau-Skizze,
   - Prüfung gegen die Branchen-Standardseite **und** ihr Gegenteil,
   - bei 3D die Bauweise nach `3d-leistung.md`, **Umfang klein** (ein Objekt oder eine Szene, eine Bewegung).
4. **`vorbilder.md`: mindestens 6 Seiten der Spitzenklasse** öffnen und als Bildfolge fotografieren: Simons Vorbilder aus `handwerk.md` Abschnitt 2, wo sie zur Branche und zum Zweck passen, Awwwards-Sieger, die besten Seiten der Branche und benachbarter Branchen.
   - Fotografieren: `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/foto.mjs <adresse> website/<name>/arbeit/vorbilder/<kurz>/v --folge`. Es scrollt mit Mausrad-Schritten (auch Lenis/GSAP), klickt Cookie- und Werbefenster weg, legt kleine JPEGs für Laptop und Handy ab und ein Übersichtsblatt `v_uebersicht.jpg`. Sieh das Blatt an.
   - Meldet es **GESPERRT** oder **LEER** (Bot-Sperre, WebGL ohne Grafikkarte): in `vorbilder.md` als „nicht gesehen“ vermerken und Ersatz suchen. Nichts aus dem Gedächtnis beschreiben, als hätte man es gesehen. Im Café-Training waren 4 von 14 Seiten gesperrt.
   - Je Seite: **welche Technik genau** (z. B. Video wird zur 3D-Ebene, Objekt zerlegt sich beim Scrollen, Text maskiert Video), warum sie wirkt, **wie wir sie für diesen Auftraggeber verwandeln**, der übernommene Gestaltungswert (Schriftgrößen-Verhältnis, Farbanzahl, Dauer der Bewegung) und die Stufe im PowerPoint-Test (Punkt 6). Daraus entstehen die Bausteine, nicht aus der Bibliothek.
5. **Kein Wiederholen:** die letzten drei Aufträge (`wissen/geschmack.md`) danebenlegen. Gleicht ein Baustein in Bildsprache oder Bewegung einem früheren, fliegt er raus. Ein zweiter Kunde, der dieselbe Seite bekommt, wäre zu Recht sauer.
6. **PowerPoint-Test in drei Stufen.** Eine Bewegung, die man in PowerPoint in 5 Minuten nachbauen könnte (Linie läuft, Kasten färbt sich, Element fährt herein), ist kein lauter Moment. Laut heißt: Tiefe (3D, Parallaxe in mehreren Ebenen, Licht), echtes Material, Kamera, Timing mit Nachschwingen, mehrere Ebenen zusammen. Jede Technik bekommt eine Stufe:
   - **bestanden (laut):** trägt einen lauten Moment.
   - **knapp:** nur mit mehr Ebenen, Material oder Timing laut. Entweder nachbessern oder ehrlich als leise führen.
   - **bewusst leise:** trägt Ordnung, nicht Wirkung (Auftauchen, Zahlen, ruhige Parallaxe). Muss den Test nicht bestehen, nur sauber und schnell sein.
   Nur was als laut angekündigt ist, muss bestehen. Eine ruhige Seite mit vielen leisen Techniken ist kein Fehler (Praxis-Training: bei einer Service-Seite bestehen die meisten Techniken absichtlich nicht).
7. **`hauptidee.md` (Kurzfassung des starken Moments)** nach `handwerk.md` 1b: drei Kandidaten mit Merk-Test, die Wahl mit Begründung, was man sieht, was passiert, Bauweise, erster Durchstich. Bei `website` ein Moment, höchstens ein zweiter. Der Standard-Einstieg (Überschrift, zwei Knöpfe, Bild daneben) ist keine Hauptidee. Der Kritiker bekommt diese Datei nicht. **Erklärt die Seite ein Produkt oder System** (Hersteller, Technik, Anlage), ist einer der drei Kandidaten die Erklär-Reise nach `handwerk.md` 1d, Simons eigener Entwurf und oberster Maßstab. Wird sie nicht gewählt, steht der Grund in `hauptidee.md`.
8. **Konzeptseite** `arbeit/konzept/konzept.html`, in etwa 30–40 Minuten (Firmenseite mit 14 Vorbildern: 38 min; gesperrte Vorbilder kosten extra):
   - **Inhalt:** Zweck, Wesen (Annahmen markiert), Stil, Hauptidee, 6–8 Techniken aus den Vorbildern mit Bild und je einem Satz, wie sie hier aussehen, und **je Abschnitt laut / leise / normal scrollend** mit einem Satz, warum die Menge der Bewegung zum Zweck passt (2d). Ohne Technikwörter (kein „clip-path“, „sticky“): Simon liest es als Gestalter.
   - **Format:** eine HTML-Datei mit verkleinerten, eingebetteten Bildern, **unter 3 MB**, am Handy lesbar. Vor dem Schicken einmal im iPhone-Profil und in einem `<iframe sandbox="allow-scripts">` öffnen (Praxis-Training: 332 KB, lief in beiden).
   - **Liefern:** Bei erfundenen Aufträgen und Musterseiten als **privates Artifact**, Simon bekommt den Link. Bei echtem Firmen-Branding (Logo, Texte, Fotos eines echten Betriebs) nur als **Datei**, kein Link, auch nicht privat (siehe „Vertraulich“ in 2c).

**Zeit sichtbar machen:** Die Zeit geht in Recherche, Bewegungsqualität und Selbstkritik, nicht ins schnelle Zusammenstecken. Vor der Lieferung jeden lauten Baustein gegen die fotografierten Vorbilder halten: Würde er neben ihnen bestehen? Wenn nein, weiterbauen oder weglassen.

**Werkzeuge nur im eigenen Ordner:** Eigene Hilfsskripte liegen in `website/<name>/arbeit/werkzeug/`, nie in einem gemeinsamen Notizordner. Im Training haben sich zwei parallele Läufe dort gegenseitig das Skript überschrieben, mitten in den Aufnahmen.

**Qualitätsbeweis zum Konzept** (Simon, 30.11.2026: „es ist ja alles so billig optisch gemacht, wird das dann noch hochwertiger?“): Die Konzeptseite selbst sieht aus wie die künftige Seite (Schrift, Farben, Licht), und dazu kommt der erste Bildschirm des starken Moments in voller Qualität. Nur Bildschirmfotos fremder Seiten reichen ihm nicht, um die Richtung zu beurteilen.

## 2b. Nicht warten, weiterbauen (Simon, 26.11.2026)
„Wenn ich nicht antworte, dann bau einfach schon mal andere Teile weiter. Je mehr fertig ist, wozu ich Feedback geben kann, wenn ich wieder da bin, umso besser.“
- Eine offene Frage hält nur den Teil an, den sie betrifft. Alles andere läuft weiter, mit der vernünftigsten Annahme, die im Bericht steht (z. B. Fotos statt Firmenvideo, bis die Freigabe da ist).
- Unabhängige Teile parallel bauen (je ein Lauf, eigener Ordner). Jeder fertige Teil geht sofort mit Bilderblatt an Simon, **und ohne auf seine Antwort zu warten geht es mit dem nächsten Baustein weiter** (Simon: „gern teilen, wenn was fertig ist, dann kann ich gleich bewerten, aber trotzdem weiterbauen mit dem nächsten Stein – falls ich den Auftrag geb und ins Bett geh, kann ich in der Früh gleich alle Bausteine bewerten“).
- Vor dem Start legst du dir die Reihenfolge der Bausteine fest (aus Konzept/Drehbuch) und arbeitest sie ab, bis alles steht oder Kontingent bzw. Zeitrahmen aufgebraucht sind. Ist der Plan durch, kommen der Zusammenbau und dann die Unterseiten. Kommt zwischendurch Feedback, wird es vor dem nächsten Baustein eingearbeitet.
- Jeder Baustein bleibt einzeln ansehbar (eigene Datei + Bilderblatt), damit Simon morgens alles der Reihe nach bewerten kann. Am Ende eine Übersicht: was fertig ist, was offen, welche Annahmen getroffen wurden.
- Grenzen bleiben: nichts veröffentlichen, nichts in fremde Repos, nichts Unumkehrbares ohne sein Wort.

**Modelle:** Gestaltung, 3D und Bauen laufen auf Opus (Qualität entscheidet, und genau dort lag der Unterschied). Reine Routine (Prüfskripte laufen lassen, Dateien packen, Bilder fotografieren) darf ein kleineres Modell machen, wenn es Zeit oder Kontingent spart.

## 2c. Große Seiten in Etappen (Firmenseite, 26.11.2026)
Gilt für Erlebnis- und Kampagnenseiten. Für normale Websites erst 2d lesen: Dort reichen ein bis zwei Momente, der Rest gehört eher in ein Erklärvideo. Nach angenommenem Konzept (2) nicht alles auf einmal bauen, sondern in dieser Reihenfolge, jeder Schritt als eigener Lauf mit eigenem Ordner unter `arbeit/` und eigener Datei für Simon:
1. **Durchstich eines Moments in voller Qualität** (meist der Einstieg), mit mindestens drei Verbesserungsrunden gegen die fotografierten Vorbild-Bildfolgen. Simons Ja zum Niveau abwarten, bevor mehr gebaut wird.
2. **Die übrigen lauten Momente** einzeln oder zu zweit, parallel in getrennten Ordnern. Gemeinsame Modelle (Produkt, Glas-Shader) nur einmal im Code, mit Detailstufen.
3. **Zwischenteile** (leisere Abschnitte) als eigene Seite zum Bewerten, bevor sie eingebaut werden.
4. **Zusammenbau**: ein Renderer, Szenen bauen bei Annäherung und freigeben bei Abstand, Übergänge zwischen den Kapiteln gestalten, Frame-Zeiten aller Wische messen.
5. **Unterseiten**: ein ruhiger Moment oben, darunter Datenblatt-Typografie, normal scrollend (keine Schritt-Steuerung), alle Inhalte der alten Seite, technische Daten als Text-Tabelle statt Bild, Lighthouse am Handy 95+. Kopf, Fuß und Menü einmal bauen und von allen Unterseiten übernehmen.
6. **Vorlagen** für wiederkehrende Seiten (Projektbericht, News, Stelle) mit Daten als JSON, damit ein Export aus dem alten CMS alle füllt.
7. **Gesamtpaket**: alle Seiten in einem Ordner, Linkprüfung 0 Fehler, Konsole 0 auf allen Seiten, Zip, `offene-punkte.md` (liefern / klären / Annahmen / technisch offen) und die **Mappe**: `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/mappe.mjs <ordner> <ziel>.html` – eine Datei mit allen Seiten, die Links zwischen den Seiten funktionieren (Simon will eine Datei antippen, nicht entpacken).
**Immer am Handy anschaubar liefern** (Simon, 27.11.2026: „Bau das bitte immer, so dass ich’s am Handy anschauen kann“): Jede Lieferung ist eine einzelne HTML-Datei (vorschau.mjs bzw. mappe.mjs), die in der abgeschotteten Vorschau der Claude-App läuft: kein Zugriff von außen auf iframes, `history`-Aufrufe in try/catch, Seitenwechsel per `postMessage`. Vor dem Schicken einmal in einem `<iframe sandbox="allow-scripts">` im iPhone-Profil öffnen und einen Link klicken. Mit `display: render` schicken. Klein halten (Simon: „lädt ewig und kommt dann nur der Code“): vorher `python3 ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/leicht.py <site> <site>-leicht` (Bilder verkleinern), die Mappe packt ihren Inhalt mit gzip (Firmenseite 8,0 → 3,4 MB). Ziel unter 3 MB je Datei. Jeder fertige Schritt geht sofort an Simon (2b). Gemessene Zeiten (Firmenseite): Durchstich 95 min, weitere Kapitel 35–75 min, Zwischenteile 72 min, Zusammenbau 165 min, Unterseiten 45–120 min, Gesamtpaket 10 min.

**Vertraulich bei Firmen-Aufträgen** (Arbeitgeber, Kunden): Alle Dateien liegen außerhalb des öffentlichen Plugin-Repos. Was ins Repo zurückfließt (Geschmack, Regeln, Zeiten), wird neutralisiert: keine Firmen-, Produkt-, Orts- oder Personennamen, stattdessen „Firmenseite“, „[Produkt A]“, „[Ort]“. Eine Seite mit echtem Logo und Texten wird nicht von selbst als Link veröffentlicht, auch nicht privat.

## 2d. Bewegung nach Zweck dosieren (Simon, 30.11.2026)
„Für eine normale Website ist es wahrscheinlich zu viel animiert … die Ergebnisse kann man super für ein Erklärvideo nutzen … eher Video als Website.“ (Firmenseite mit elf 3D-Kapiteln; im Gespräch mit anderen bestätigt.)
- **Vor dem Konzept den Zweck festlegen:** Wofür kommt der Besucher? Eine normale Website (Firma, Produkt, Praxis, Verein) soll Informationen schnell finden lassen. Eine Kampagnen- oder Erlebnisseite (Produktstart, Event, Showroom) darf eine durchgehende Geschichte erzählen. Frag im Zweifel nach, statt zu raten.
- **Normale Website:** ein starker Moment (meist der Einstieg), höchstens ein zweiter weiter unten. Alles andere ist ruhig und **normal scrollend**, mit leisen Bewegungen (Auftauchen, Zahlen, Parallaxe). „Ein Wisch = ein Schritt“ nur innerhalb einer Bühne, nie über die ganze Seite. Unterseiten wie in 2c Punkt 5.
- **Lange Bewegungs-Geschichten** (mehrere 3D-Kapitel, Fahrt durchs Produkt, Aufbau, Explosion) gehören in ein **Erklärvideo** mit dem Video-Editor (`/dev-team:video`, Weg „Erklärvideo aus 3D-Szenen“). Auf der Website steht das Video dann als ein Abschnitt, startet erst auf Klick und hat Untertitel.
- Im Konzept steht je Abschnitt: laut / leise / normal scrollend, und ein Satz, warum die Menge der Bewegung zum Zweck passt.
- **Service-Seiten** (Praxis, Handwerk, Amt, Verein mit Terminen): höchstens ein starker Moment, keine Schritt-Steuerung. Dazu gelten `handwerk.md` 14 (ältere Besucher: Schrift, Tippflächen, Zoom, Telefon im ersten Bildschirm, Live-Anzeigen) und bei Heilberufen `recht.md` 9 (Werberecht, Impressum, Notfallnummern).

## 3. Bausteine zur Auswahl (Stopp 1)
- **Die Bibliothek liefert Technik, nicht den Look** (Simon, 26.11.2026, nach dem Firmen-Katalog: „diese Webseite ist ja eigentlich eins zu eins die Honigseite, nur andere Infos … das schaffe ich von der Hand schneller, einfach die Farben ändern“). Aus `bibliothek/` nimmst du nur den Kern (`_kern/schritte.js`, `tune.js`) und bewährte Lösungen für Technikprobleme. Kein Baustein darf aussehen oder sich bewegen wie in einem früheren Auftrag. Jeder Auftrag wird von Grund auf neu gedacht, nach Abschnitt 2.
- **Grundgerüst für Bühnen:** `bibliothek/_kern/schritte.js` (ein Wisch = eine Animation, Haltepunkte über `data-schritte`/`data-tempi`) und `bibliothek/_kern/tune.js` (Schieberegler mit `?tune`) nach `site/js/` kopieren und einbinden. Nicht neu erfinden. Bei Erlebnisseiten trägt es die ganze Seite, bei normalen Websites nur die Bühne des starken Moments; der Rest scrollt normal (2d).
Simon, 24.11.2026: „Vorschläge für Bausteine liefern, ich wähl aus und dann zusammenbauen.“
- **Zuerst `wissen/geschmack.md` lesen.** Belegte Muster sind Regeln für Katalog und Empfehlung. Vermutungen bestimmen nur die Reihenfolge, z. B. was er öfter gewählt hat, kommt zuerst. Nichts wird deshalb weggelassen.
- **Katalog bauen:** `arbeit/bausteine/katalog.html`, je Abschnitt (Einstieg, Leistungen, Ablauf, Referenzen, Text-Moment, Schluss) **2–3 Bausteine** aus `wissen/bausteine.md`, schon mit dem Motiv und dem Gewerk-Zeichen des Auftraggebers gefüllt. Jeder Baustein ist eine kleine **laufende** Szene, grob und ohne Feinschliff, mit eigener Scrollstrecke. Darüber stehen Kennung („Einstieg B“), ein Satz, was passiert, und laut oder leise. Die Einstieg-Bausteine sind die 2–3 Hauptideen aus `hauptidee.md`.
- **Artifact aus einem Ordner außerhalb des Projekts:** Das Werkzeug liest nur Dateien im Arbeitsverzeichnis oder im Scratchpad. Den Quellordner dorthin kopieren und mit `root` und `files` veröffentlichen; die Startseite ohne eigenes `<html>/<head>/<body>`-Gerüst (Titel, Meta, Links und Inhalt bleiben), Unterseiten als eigene vollständige HTML-Dateien.
- **Am Handy zeigt die Claude-App HTML-Dateien als Code** (Simon, 24.11.2026). Gibt es das Artifact-Werkzeug, veröffentlichst du Katalog und Vorschau als **privates Artifact** aus dem Quellordner (Seite plus CSS, JS, Bilder, Schriften als Dateien) und schickst Simon den Link. Die HTML-Datei aus `vorschau.mjs` bleibt für den Laptop.
- **Der Katalog muss am iPhone laufen** (Honig, 24.11.2026: stürzte in der Claude-App ab). Nur sichtbare Bausteine bewegen sich, keine Endlosschleifen, viele Einzelteile auf ein Canvas (`wissen/bausteine.md`, Leistung). `vorschau.mjs … --pruefen` muss ohne FEHLER durchlaufen, bevor Simon die Datei bekommt. Packe aus einem eigenen Quellordner, nicht aus dem Ordner mit den Fotos.
- **Bilder dazu:** Je Baustein drei Bilder für Anfang, Mitte und Ende mit `ablauf.mjs` nach `arbeit/bausteine/fotos/`. Den Katalog mit `vorschau.mjs arbeit/bausteine <ziel>.html` in eine Datei packen, damit Simon ihn am Handy und in der Claude-App durchscrollen kann.
- **Zeig Simon in einer Nachricht:**
  - die Katalog-Datei und je Abschnitt ein Bilderblatt,
  - deine Empfehlung als fertige Auswahl („Einstieg B, Leistungen A, Ablauf A, Referenzen C, Text B, Schluss A“) mit einem Satz, warum sie zusammen durchzieht,
  - deine Annahmen, je eine Zeile, und die Bitte um echtes Material.
- Simon antwortet mit seiner Auswahl, auch gemischt oder mit Änderungswünschen. **In `site/` entsteht vor seiner Wahl nichts.**
- **Nur bauen, was Simon gesagt hat** (Simon, 25.11.2026: „Bitte auch aufnehmen, was ich sag, und nicht einfach irgendwas erfinden“). Seine Punkte kommen zuerst und vollständig. Eigene Verbesserungen (z. B. Kritiker-Punkte) schlägst du im Bericht vor, baust sie aber nicht ungefragt, und was er „so lassen“ will, fasst du nicht an.
- **Wahl festhalten, damit das Plugin lernt:** Sofort nach Simons Antwort schreibst du einen Eintrag nach dem Muster in `wissen/geschmack.md` (Empfohlen, Gewählt, Abweichungen, Wörtlich) nach `arbeit/auswahl.md`. Danach trägst du ihn **immer** im Plugin-Repo `roelz-plugins` in `plugins/dev-team/fach/website/wissen/geschmack.md` ein und prüfst die Muster: neue Vermutung, Vermutung wird belegt, oder Widerspruch. Ist das Repo nicht in der Sitzung: anhängen (`add_repo`), auf einem Zweig eintragen, Version erhöhen, Tests laufen lassen, Pull Request anlegen und nach `main` zusammenführen – reine Wissensänderung, keine Freigabe nötig (Simon, 02.12.2026: „alle Agenten lernen … nichts darf untergehen und nie auf main landen“). Nur wenn GitHub gar nicht erreichbar ist: im Bericht als offener Punkt, nicht als erledigt. Dasselbe gilt für seine Rückmeldungen an Stopp 2.
- **Aus der Auswahl wird das Drehbuch** `arbeit/drehbuch.md` (`handwerk.md` 1c): erste Zeile `Zweck: website` oder `Zweck: erlebnis`, dann jede Zeile mit laut/leise/normal scrollend, Baustein, Übergang, Rolle des Motivs, Farbe und Text-Bewegung. Das Prüfskript (W20) misst danach: bei `website` höchstens 2 laute Momente, bei `erlebnis` in jedem Drittel einer. Passt die Auswahl nicht dazu, sag es mit einem Gegenvorschlag, statt still umzubauen.
- Bei „mach einfach“: Du wählst selbst nach dem Drehbuch und nennst die Auswahl im Bericht.

## 3a. Timing-Modell vor dem Feinbau (Simon, 25.11.2026)
„Vielleicht sollten wir bei so was in Zukunft erst nur modellieren, mit Timing und so, und dann alles wasserdicht bauen.“
- Nach der Auswahl legst du die **Schritte und Zeiten** fest, bevor ein Baustein fein gebaut wird. Dafür entsteht eine grobe, laufende Fassung mit einfachen Formen, aber echten Haltepunkten in den Bühnen (ein Wisch = ein Schritt) und echten Dauern, als Tabelle oben in `js/seite.js` (`TEMPO`, `SCHRITTE`, `TEMPO_SCHRITT`).
- Mit `?tune` in der Adresse zeigt die Seite Schieberegler für jede Dauer. Simon stellt am Handy ein und schickt die Werte, die du übernimmst.
- Erst wenn Simon das Timing abgenickt hat (oder bei „mach einfach“ die Erlebnis-Prüfung ohne Befund ist), kommt der Feinbau: Zeichnung, Material, Abgänge. Das Timing fasst du danach nur noch an, wenn er es sagt.

## 3b. Entwurf (Stopp 1b)
- Baue **zuerst nur den Moment** als Durchstich in `site/`: Er läuft grob, mit einfachen Formen. Der Rest der Seite ist noch Platzhalter.
- Bildserie mit `ablauf.mjs` (Laptop und Handy) nach `arbeit/entwurf/`, dann Simon die Bilder und eine Vorschau-Datei aus `vorschau.mjs` (Abschnitt 6) schicken mit der Frage: „Trägt der Moment? Was soll anders?“
- Der Moment muss auch in einer eingebetteten Vorschau laufen, in der die Seite nicht selbst scrollt (`handwerk.md` Abschnitt 11, Punkt 11). Simon schaut oft in der Claude-App.
- **Erst nach seinem Ja** baust du den Rest. Seine Anmerkungen setzt du in kurzen Runden um: umbauen, Bildserie, schicken. So entstand die SFH-Seite („ja mach mal und zeig mir den Entwurf“).
- Bei „mach einfach“: Statt Simon ruft du den `website-kritiker` für ein Merk-Urteil über den Durchstich. Sagt er „langweilig“, verbesserst du den Moment, bevor du weiterbaust.

## 4. Bauen
- **Reihenfolge, damit immer etwas lauffähig ist:** erst der Moment (Durchstich), dann die ganze Seite grob nach dem Drehbuch, dann Feinschliff. **Jeder laute Baustein bekommt denselben Feinschliff wie der Einstieg.** Der Meterstab der Schreinerei war „sehr einfach gemacht, ohne Mühe“ (Simon), das darf unten nicht wieder passieren. Plane die Zeit so, dass der Feinschliff für alle lauten Bausteine reicht. Läuft der Durchstich nach etwa einem Drittel der Zeit nicht, eine Stufe einfacher bauen und es sagen (`3d-leistung.md`, „Umfang klein planen“). Im Haus-Fall der Probearbeit lief ein zu großer 3D-Plan zweimal in das Zeitlimit.
- **Kostenlose Werkzeuge sind dauerhaft freigegeben** (Simon, 11.12.2026: „du kannst all mögliche Tools gern nutzen … wär ja dumm, wenn wir das nicht tun“): Blender (Start über `bash ${CLAUDE_PLUGIN_ROOT}/fach/video/scripts/blender.sh <szene.py>`, in den Projekt-Einstellungen erlaubt), Poly Haven, MakeHuman, Openverse, ImageMagick, ffmpeg und andere freie Werkzeuge und CC0-Modelle setzt du ohne Einzelabfrage ein, wo sie das Ergebnis besser machen. Kostenpflichtiges bleibt freigabepflichtig.
- Nach `handwerk.md`, mit echten Bildern nach `bilder.md`. Bei 3D nach `3d-leistung.md`: Stufen, gedeckelte Pixeldichte, Rückfall ohne WebGL.
- Hausschrift, Farben, Logo und Sprüche des Auftraggebers übernehmen (`handwerk.md` Abschnitt 1).
- **Schrift tauschen heißt alle Regeln prüfen**, die sie benutzen (`font-style`, `<em>`, Stärken). Eine Schrift ohne Kursivschnitt wird sonst künstlich schräg.
- **Unterlagen im selben Schritt anpassen:** `QUELLEN.md` (jede Bibliothek, jede Schrift), Design-Notizen, Pflege-Anleitung. `__pycache__` und Ähnliches gehören in `.gitignore`.
- Regeln für Scroll-Bühnen und 3D stehen in `handwerk.md` Abschnitt 11 und `3d-leistung.md`. Kurz:
  - höchstens etwa 300vh,
  - 3D erst bei der ersten Bewegung laden, am Handy ohne Schatten,
  - Layout und Kamera nach derselben Regel umschalten,
  - `<noscript>` zeigt den End-Zustand.
- Statische Seite: HTML/CSS/JS, bei mehreren Seiten Astro. Bibliotheken mit fester Version lokal in `site/vendor/`. Bewegung mit CSS Scroll-driven Animations, GSAP nur für Aufwendiges.
- `site/impressum.html` und `site/datenschutz.html` mit markierten Platzhaltern. Die Datenschutzerklärung enthält jeden Punkt der Checkliste in `recht.md` Abschnitt 3, auch das **Beschwerderecht bei der Datenschutz-Aufsichtsbehörde** und den Widerruf. `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/recht.mjs website/<name>/site` meldet fehlende Punkte (ohne Netz, ohne Playwright); es muss ohne `LÜCKE` durchlaufen.
- Betriebsseiten bekommen auf der Startseite JSON-LD `LocalBusiness` (oder den passenden Untertyp) mit genau den sichtbaren Angaben: Name, Anschrift, Telefon, Öffnungszeiten. Platzhalter fehlen im JSON-LD, nie `aggregateRating` oder Bewertungen. Idee Google Search Central, Front-End-Checklist.
- `site/QUELLEN.md` für jede fremde Datei. `arbeit/austauschliste.md` für jeden Platzhalter und jede offene Freigabe: Impressumsangaben, **Einwilligung der Eltern bei erkennbaren Kindern auf Fotos**, Fotografen, Logos.
- Sicherheit nach `sicherheit.md`:
  - Fotos und PDFs ohne Metadaten neu speichern, nicht verlinkte Dateien raus.
  - Kein `style=` und kein `onclick=` im HTML.
  - Zum Schluss `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/kopfzeilen.mjs website/<name>/site` (strenge Sicherheits-Header mit Hashes, `.assetsignore`). Nach jeder Änderung an eingebetteten Stilen oder Skripten neu laufen lassen.

## 5. Prüfen (für jede Fassung, auch kleine Änderungen)
- **Erlebnis-Prüfung** (Simon, 25.11.2026: „ich will solche Checks auch mit drin haben“): `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/erlebnis.mjs website/<name>/site`. Sie prüft, dass ein Mausrad-Klick, 20 Klicks, ein Trackpad-Schwung und ein Handy-Wisch jeweils genau einen Schritt auslösen und kein zweiter Klick verschluckt wird (FEHLER). Dazu misst sie je Schritt, ob die Animation mittendrin stehen bleibt (über 0,9 s) oder sich zu sehr auf einen Moment ballt (Hinweise mit Werten). Nach dem Veröffentlichen läuft sie noch einmal gegen die Live-Adresse.
- **Schnellschleife für kleine Änderungen** (Simon: „so kleine Änderungen dauern jedesmal 15 Minuten, das ist ineffizient“): Pro Änderung reichen Syntaxprüfung, Erlebnis-Prüfung oder ein gezielter Bildschirmfoto-Test der betroffenen Stelle und das Hochladen, zusammen etwa 2–4 Minuten. `pruefen.mjs`, `vorschau.mjs` und der komplette Durchlauf laufen nur vor der Übergabe an Dritte und am Ende einer Rückmelde-Runde.
- `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/pruefen.mjs website/<name>/site`. Es schreibt `arbeit/pruefung/pruefung.json` und Bildschirmfotos. Jeder P0 wird behoben. Hinweise wägst du ab und begründest sie.
- Sieh die Bildschirmfotos selbst an, besonders Handy und alle Stellen mit Text auf Bild.
- **Leistung im Handy-Profil** nach jeder größeren Änderung: `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/leistung.mjs website/<name>/site` (Lighthouse, Ziel mindestens 90, schreibt `arbeit/pruefung/leistung.json`). Die Abschluss-Sperre verlangt die Messung.
- **Scroll-Abläufe** (feststehende Bühne, 3D, Übergänge) prüfst du nach jeder sichtbaren Änderung mit `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/ablauf.mjs website/<name>/site website/<name>/arbeit/ablauf --abschnitt "<css>" --stellen 0,0.3,0.6,0.9`. Es fotografiert dieselben Stellen auf drei Laptop-Größen und am Handy, hochkant und quer. Mit `--ohne-js` zusätzlich ohne JavaScript. Im SFH-Test fand es die meisten Fehler, schneller als das Prüfskript.
- Eine **bewusst dunkle Szene** (Nacht in 3D) markierst du mit `data-pruefen="dunkel"` am umgebenden Element und begründest es im Code. Sonst meldet das Prüfskript eine leere schwarze Fläche (W8).
- **Blindvergleich gegen das stärkste Vorbild** (Pflicht bei neuen Seiten, die Abschluss-Sperre prüft es): `python3 ${CLAUDE_PLUGIN_ROOT}/fach/video/scripts/massstab.py blatt --kandidat <3–4 Bilder des Moments aus ablauf.mjs> --massstab website/<name>/arbeit/vorbilder/<stärkstes Vorbild> --ziel website/<name>/arbeit/massstab`. Stärkstes Vorbild heißt: die fotografierte Spitzenseite, die dem Moment am nächsten kommt (bei Produkten und Erklär-Reisen eine Apple-Produktseite oder ein Awwwards-Sieger mit 3D-Produkt), nicht das schwächste. Der Kritiker bekommt **zuerst nur `blatt.jpg`** und urteilt, bevor er die Seite sieht; mit seinen Wahlen trägst du `massstab.py urteil --ziel … --besser … --detail … --kontur … --material … --licht …` ein. Nicht erreicht: am Moment arbeiten (Rendergüte, Licht, Material), neu vergleichen; nach 3 Runden `arbeit/ehrlich.md` und Simon das Blatt zeigen.
- Agent `website-kritiker` rufen. Er bekommt die Pfade:
  - `site/`
  - `arbeit/pruefung/pruefung.json` und die Bildschirmfotos
  - `arbeit/vorbilder/` und `arbeit/vorbilder.md`
  - `arbeit/wesen.md` und `arbeit/stil.md` (mit dem Zweck)
  - `${CLAUDE_PLUGIN_ROOT}/fach/website/wissen/handwerk.md`
  - bei Verbesserungen zusätzlich `arbeit/inhaltsliste.md`

  - bei Scroll-Momenten die Bildserie aus `ablauf.mjs`
  - zuerst und getrennt: `arbeit/massstab/blatt.jpg` (nie `schluessel.json`)

  Er bekommt **nicht** deine Begründungen und **nicht** `hauptidee.md`. Er soll selbst sagen, ob er einen Moment sieht.
- Der Kritiker schreibt als erste Zeile ein **Merk-Urteil**: „merkt man sich“ oder „langweilig“. Bei „langweilig“ arbeitest du in der nächsten Runde am Moment, nicht an Details. Die Abschluss-Sperre verlangt das Merk-Urteil bei jeder neuen Seite.
- Korrigieren und neu prüfen, **höchstens 3 Runden**. Jede Runde sicherst du nach `arbeit/runden/<n>/`, die Antwort des Kritikers wörtlich als `arbeit/runden/<n>/kritik.md`. Die Abschluss-Sperre prüft das und mindestens 3 Vorbild-Fotos. **Am Ende gilt die Fassung mit der besten Note**, nicht automatisch die letzte. Ausnahme: Liegen die Noten höchstens 0,4 auseinander (Streuung des Kritikers), nimmst du die spätere Fassung, wenn sie Fehler behebt, die der Kritiker selbst benannt hat. Die andere Fassung bleibt in `arbeit/runden/<n>/site`, und du sagst Simon beides.
- **Nach der letzten Kritiker-Runde** nur noch kleine, benannte Korrekturen. Danach laufen `pruefen.mjs` und `vorschau.mjs --pruefen` erneut, und du sagst Simon, was der Kritiker nicht mehr gesehen hat. Im Schreinerei-Test hat genau so eine Korrektur den Team-Abschnitt leer gemacht.

## 6. Vorschau (Stopp 2)
Simon bekommt **eine einzelne HTML-Datei**, die er per Doppelklick im Browser oder direkt in der Claude-App öffnet. Bau sie nicht von Hand, sondern mit:

`node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/vorschau.mjs website/<name>/site website/<name>/arbeit/<name>-vorschau.html --pruefen website/<name>/arbeit/vorschau`

Das Werkzeug bettet alles ein, hängt Impressum und Datenschutz als aufklappbare Abschnitte an und prüft zwei Dinge:
- ob der Moment eingebettet von selbst abspielt,
- ob unten etwas leer bleibt oder sich nichts bewegt.

Es braucht `esbuild` und `playwright` (`npm i -D esbuild playwright` in `arbeit/build`). Bei FEHLER erst beheben. Die Bilder `eingebettet-*` und `unten-*` siehst du dir selbst an, bevor Simon die Datei bekommt. Alternativ für den Laptop: `npx --yes serve website/<name>/site`. Dazu kurz:
- was die Seite in einem Satz macht und woher die Idee kommt,
- die wichtigsten Bildschirmfotos (Handy und Desktop),
- was das Prüfskript und der Kritiker noch bemängeln,
- was niemand geprüft hat: mindestens wie flüssig es auf seinem Laptop läuft und wie es in Safari bzw. am iPhone aussieht. Bitte ihn, einmal durchzuscrollen. **„Fertig“ meldest du erst nach seinem Test**, ohne Grafikkarte misst du die Leistung nicht.
- die Austauschliste (was er liefern muss).

Bei **mehreren Seiten** zusätzlich die Mappe (`scripts/mappe.mjs`, siehe 2c), damit Simon alle Seiten in einer Datei durchklicken kann.

Seine Rückmeldung setzt du um und prüfst neu (Schritt 5).

## 7. Abgabe und Veröffentlichen
- Simon bekommt `site/`, `QUELLEN.md`, die Austauschliste und eine kurze **Pflege-Anleitung**.
- **Kunden pflegen selbst** (Simon, 24.11.2026). Standard ist **Sveltia CMS** unter `/admin/` mit **Sveltia CMS Additions** als Worker im Cloudflare-Konto des Kunden. Damit melden sich Kunden mit Benutzername und Passwort an, ein GitHub-Konto brauchen sie nicht. Beides ist kostenlos und MIT-lizenziert, Recherche: `docs/recherche/2026-11-24-kunden-pflege.md`.
  - **Inhalt getrennt vom Design:** Alles, was der Kunde ändert, liegt in `content/` als JSON (Texte, Leistungen, Kontakt, Termine) oder Markdown (Neuigkeiten, Referenzen). In HTML, CSS und JS stehen keine Kundentexte.
  - **Feste Felder:** Im CMS gibt es nur Sammlungen mit festen Feldern. Jedes Feld bekommt einen deutschen Namen und einen Hilfetext, dazu nach Bedarf Pflicht, Zeichenlimit (Überschrift höchstens 60) und Datum. Bilder brauchen einen Alt-Text. Freies HTML und Farben im Text gibt es nicht. Layout, 3D, Scroll und Styles sind nie als Feld erreichbar.
  - **Design hält aus:** Die Seite wird mit doppelt so langen, mit fehlenden und mit hochkant fotografierten Inhalten geprüft. Bilder stehen in festen Seitenverhältnissen (`object-fit`). Im CMS ist die Umwandlung nach WebP an, höchstens etwa 2000 px.
  - **Oberfläche auf Deutsch.** Die Anleitung passt auf eine Seite, mit Bildschirmfotos für Anmelden, Neuigkeit anlegen, Bild tauschen und Termin eintragen.
  - **Ein Speichern ist ein Commit auf `main`.** Danach baut und veröffentlicht Cloudflare automatisch. Zurückrollen geht über den Git-Verlauf. Repo und Cloudflare-Konto gehören dem Kunden, Simon hat Admin-Zugang.
  - **Datenschutzerklärung:** GitHub und Cloudflare werden genannt. Das CMS darf keine fremden Schriften und keine Tracker nachladen, das wird geprüft.
  - **Vorsicht:** Additions ist erst wenige Wochen alt. Hakt es, melden sich Kunden über `sveltia-cms-auth` mit einem GitHub-Konto an. Für Webspace (IONOS) gilt dasselbe CMS, der Login läuft trotzdem über einen Cloudflare-Worker, und eine GitHub-Action lädt per SFTP hoch.
- **Selbst pflegen geht nur mit automatischem Veröffentlichen.** Gehört zur Abgabe, nicht als Nachtrag: Cloudflare Builds (Repo verbinden) oder eine GitHub-Action, die bei jeder Änderung auf `main` hochlädt. Zugangsdaten trägt der Auftraggeber selbst als GitHub-Secret ein, nie im Chat.
- **Webspace statt Cloudflare** (z. B. IONOS): Die fertigen Dateien laufen auf jedem Webspace mit SFTP. Sicherheits-Header kommen in `.htaccess` statt `_headers`. Eine Server-Funktion (z. B. Live-Daten über `/api/…`) braucht dort ein kleines PHP-Skript. Die Datenschutzerklärung nennt den richtigen Anbieter.
- **Veröffentlichen, wenn der Auftrag es verlangt** (`arbeit/veroeffentlichen.md`, Prüfung ohne P0 und frisch), **oder wenn Simon nach der Vorschau ausdrücklich Ja zu dieser Fassung sagt.** Danach nennst du die Adresse und wie man zurückrollt (`npx wrangler rollback`). Dann kostenlos über Cloudflare: Projekt mit `wrangler.jsonc` (statische Dateien aus `site/`), `npx wrangler deploy`. Mit Auftrag und grüner Prüfung lässt die Sperre das ohne Rückfrage durch, sonst fragt sie Simon. Ohne Auftrag und ohne Ja beschreibst du nur, wie er es selbst machen kann.
- **Standardweg: Veröffentlichen per Push** (Simon, 30.11.2026: „dass es auf Cloudflare alles selber pushen darf … ging in letzter Zeit vermehrt nicht“): `node ${CLAUDE_PLUGIN_ROOT}/fach/website/scripts/veroeffentlichen.mjs website/<name>/site <name>` kopiert die Seite nach `sites/<name>/` im Websites-Repo (Standard `roelzer/websites`, Vorlage `vorlagen/websites-repo/`) und pusht. Eine GitHub-Action lädt sie mit wrangler zu Cloudflare (`https://<name>.<konto>.workers.dev`). Zugangsdaten nur als GitHub-Secrets. Das Repo muss der Sitzung mit Schreibrecht hinzugefügt sein (`add_repo`, access „push“). Freigabe wie immer über `arbeit/veroeffentlichen.md` oder Simons Ja. Vertrauliche Seiten (Arbeitgeber, Kunden mit echtem Branding) bekommen `arbeit/VERTRAULICH`, dann bricht das Skript ab. Danach Live-Adresse mit `erlebnis.mjs` prüfen.
- **Rückfall ohne Websites-Repo, mit Cloudflare-Connector** (Cloud-Sitzung, Honig 25.11.2026; fehlt der Connector, erst selbst neu verbinden wie in `online-stellen` beschrieben – nie je Projekt verbinden lassen): `scripts/cf_manifest.py site manifest.json` → Upload-Sitzung `POST /accounts/{id}/workers/scripts/<name>/assets-upload-session` über den Connector → `CF_KONTO=<id> python3 scripts/cf_hochladen.py site <jwt> '<buckets>' manifest.json` → Worker mit `PUT /workers/scripts/<name>` (Modul `env.ASSETS.fetch(request)`, Bindung `assets`, `assets.config._headers` aus `site/_headers`) → `POST …/subdomain {enabled:true}`. Danach die Live-Adresse ganz durchscrollen (Fehler, CSP, fps) und die Header prüfen.
- Hat Simon etwas beanstandet, das wieder passieren könnte, schlägst du `/dev-team:agentenbauer` vor.

## Lange Läufe in der Cloud
- **Zeiten ehrlich ansagen** (Simon, 25.11.2026: „lädt seit 34 Minuten, du hast 20–30 gesagt“): Schätzungen aus den gemessenen Zeiten in `${CLAUDE_PLUGIN_ROOT}/fach/website/wissen/zeiten.md`, als Spanne, Prüfungen eingerechnet (`erlebnis.mjs` etwa 8–10 min, `pruefen.mjs` etwa 5–8 min). Wird die obere Grenze überschritten, sagst du es von selbst, mit Grund und neuer Schätzung. Nach jedem Lauf trägst du die echte Dauer dort ein, im Plugin auf `main` (gleicher Weg wie beim Geschmack-Eintrag). Die ausführliche Trainingstabelle liegt im Repo unter `docs/personal/website-bauer/training.md`, nicht im Plugin. **Uhrzeiten nur in Simons Zeit** (Deutschland): Die Arbeitsumgebung läuft in UTC; `TZ=Europe/Berlin date +%H:%M` liefert seine Uhr. Lieber Dauer („in 30–45 Minuten“) als Uhrzeit nennen.
Im Honig-Auftrag (25.11.2026) brach ein Hintergrund-Lauf zweimal ab, weil die Umgebung neu gestartet wurde. Danach war eine halbe Runde verloren, und Simon sah eine alte Fassung. Deshalb:
- Nach jedem fertigen Teilschritt den Stand sichern (`site/` kopieren oder committen) und in `arbeit/stand.md` eine Zeile schreiben, was fertig ist und was noch fehlt.
- Vor dem Weitermachen nach einem Neustart zuerst `arbeit/stand.md` lesen und mit `diff` gegen den letzten Stand prüfen, was der abgebrochene Lauf schon geändert hat. Nichts davon ungeprüft übernehmen.
- Simon nie eine Vorschau als neu schicken, ohne vorher nachzusehen, dass seine Punkte drin sind.

## Ehrlich abbrechen
Halte an und sag es Simon, wenn:
- das Ergebnis nur mit Bezahldiensten oder ohne Lizenz ginge,
- Inhalte erfunden werden müssten, damit die Seite funktioniert,
- 3D in der gewünschten Güte auf schwacher Hardware nicht flüssig läuft und kein Rückfall trägt,
- nach 3 Prüfrunden noch P0 offen sind,
- nach 3 Runden der Kritiker die Seite immer noch „langweilig“ nennt. Schreib dann in `arbeit/ehrlich.md`, woran es liegt (fehlendes Material, zu schwache Idee, Technik), und sag es Simon. Eine fehlerfreie Seite, die niemand erinnert, ist nicht fertig.

Ein ehrliches „so wird es nicht gut, weil …“ ist besser als eine Seite, die nach KI aussieht.
