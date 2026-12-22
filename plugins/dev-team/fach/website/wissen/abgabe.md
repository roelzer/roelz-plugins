# Bauen im Detail, prüfen, abgeben, veröffentlichen

Nachschlagewerk zum Skill `website`; lies den passenden Abschnitt, wenn du an der Stelle bist.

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

