# Designer – Treue-Prüfung „Auftragsbuch“

**Ampel: 🟡 GELB** – sauber gebaut, ruhig, im Kern gut bedienbar. Vor der Freigabe müssen aber noch Kontrastfehler (Pflichtboden WCAG AA) und ein paar Sprünge in der Bewegung behoben werden. Optik: ordentlich, aber noch nicht eigenständig. Ein „Wow“ gibt es noch nicht.

- Stand der Prüfung: Commit `e8d012a`, Dateien auf der Platte um 13:53 Uhr. **Die App wurde während der Prüfung parallel geändert** (app.js, index.html, logik.js nicht committet; neu ist z. B. ein Hinweis `speicher-warnung`). Diesen Hinweis habe ich nicht fotografiert. Die Befunde unten betreffen nur Gestaltung und gelten nach Diff-Durchsicht weiter.
- Vorlage: kein eigener Entwurf. Geprüft gegen den Oberflächen-Standard (`wissen/oberflaeche.md`) und E7 („Werkstatt“: Grau, Kupfer, Hell/Dunkel, Kennzahl „Fertig – X € abzurechnen“).
- Beispieldaten: 4 Kunden (darunter „Wohnungseigentümergemeinschaft Schwarzwaldstraße 118–124“), 8 Aufträge in allen Status, ein sehr langer Titel, ein Termin überschritten (20.11.2026 „In Arbeit“), einer ohne Betrag. Uhr fest auf 04.12.2026.

## Belege (alles in `docs/pruefberichte/design/`)
| Datei | Inhalt |
|---|---|
| `01-leer-{1440,390}-{hell,dunkel}.jpg` | Leeres Auftragsbuch (erste Nutzung) |
| `02-liste-…` | Auftragsliste mit Beispieldaten (ganze Seite) |
| `03-kunden-…` | Kundenliste |
| `04-formular-fehler-…` | „Neuer Auftrag“ ohne Eingaben abgeschickt |
| `05-loeschdialog-…` | Auftrag löschen – Nachfrage |
| `06-320-liste.jpg`, `06-zoom200-liste.jpg` | 320 px Breite und 200 % Zoom |
| `video-hauptablauf-desktop.webm`, `video-hauptablauf-handy.webm` | Kunde anlegen → 2 Aufträge → Status bis „Abgerechnet“ → Suche → Filter → Löschen |

**Getestet** (Playwright tatsächlich ausgeführt, Bilder angesehen): 20 Fotos, 2 Videos (Einzelbilder mit 4 pro Sekunde angesehen, Ausschnitte in voller Größe), axe-core 4.14 auf allen 5 Bildschirmen hell und dunkel, Bedienung nur mit Tastatur, 320 px, 200 % Zoom, Klickflächen bei 390 px, Graustufen-/Unschärfe-Probe, Konsole (0 Fehler in allen Läufen).
**Nicht geprüft:** Build/ESLint ohne Warnungen (nicht meine Rolle), echter Bildschirmleser, Ladezustand (gibt es nicht, weil alles lokal und sofort da ist – kein Mangel).

Hinweis: Im ersten Fotodurchgang lief die Auftragsliste bei 390 px auf 663 px Breite (waagrechtes Scrollen, Ursache: das Kundenfilter-Feld wurde so breit wie der längste Kundenname). Das hat Commit `3746767` während meiner Prüfung behoben. Nachgeprüft: 320, 390 und 640 px laufen jetzt ohne waagrechtes Scrollen. Die Fotos im Ordner zeigen den behobenen Stand.

## Screenshot-Test (ein Bild je Hauptbildschirm)
| Bildschirm | Produkt erkennbar? | Wichtigste Aktion? | Zustand? | Ergebnis |
|---|---|---|---|---|
| Auftragsliste | ja (Name + Zeichen oben links) | ja, „Neuer Auftrag“ in Kupfer (bleibt auch in Graustufen und unscharf als einziger dunkler Block erkennbar) | ja (Reiter, „8 Aufträge“, Status-Etiketten) | **bestanden** |
| Kunden | ja | ja, „Neuer Kunde“ | ja | **bestanden** (blaue Browser-Links stören, siehe M7) |
| Leer | ja | **unklar**: zwei Kupferknöpfe („Neuer Auftrag“ oben, „Ersten Kunden anlegen“ in der Mitte) | ja („Willkommen im Auftragsbuch“) | **teilweise** – am Handy rutscht der Willkommenstext halb unter den Bildschirmrand, weil vier „0“-Kacheln und Filter davor stehen |
| Formular mit Fehler | ja | ja, „Speichern“ | ja, Meldung „Bitte einen Kunden auswählen.“ | **bestanden**, aber das Feld selbst wird nicht markiert (M10) |
| Löschdialog | ja | ja, roter Knopf | ja | **bestanden** (Knopftexte M15, dunkler Modus M2) |

## Prüfliste aus dem Standard
| Nr | Punkt | Ergebnis |
|---|---|---|
| 1 | 1440 und 390 px fotografiert und angesehen | erfüllt – alle 5 Bildschirme, hell und dunkel |
| 2 | Abstände aus der Skala, Kanten fluchten, nichts überlappt oder abgeschnitten, kein waagrechtes Scrollen | **teilweise** – Abstände sauber (4/8/12/16/24), kein waagrechtes Scrollen mehr. Aber bei 320 px überlappt der Titel das Sichern-Symbol (M6), lange Namen werden am Handy hart abgeschnitten (M8), die Fehlermeldung im Formular ist am Handy 8 px weiter eingerückt als die Felder (kosmetisch) |
| 3 | Leer-, Lade-, Fehlerzustand | Leer: ja (Aufträge, Kunden, „Nichts gefunden“ mit „Filter zurücksetzen“). Fehler: Formular ja; Speicherfehler-Hinweis vorhanden, aber nicht fotografiert. Laden: entfällt (alles lokal) |
| 4 | Dunkelmodus angesehen | ja – stimmig, aber der rote Löschknopf ist unlesbar (M2) |
| 5 | Bewegung: Rückmeldung, keine harten Sprünge, Erfolgsmoment | **teilweise** – jede Aktion bekommt einen Toast, Dialoge gleiten weich herein, „reduzierte Bewegung“ wird beachtet. Aber die ganze Liste blendet bei jedem Tastendruck und jeder Statusänderung neu ein (M5), die Filterzeile springt beim Tippen (M5), der Erfolgsmoment „Abgerechnet“ ist nur ein Toast |
| 6 | Konsolen-Wächter, Build, Screenshot-Test | Konsole: 0 Fehler (getestet). Build: nicht geprüft. Screenshot-Test: 4 von 5 bestanden |
| 7 | Produkt, für das man zahlen würde? Video teilen? | **Noch nicht.** Ordentlich und vertrauenswürdig, aber austauschbar (Systemschrift, Tailwind-Orange, Pillen, kein eigenes Merkmal). Das Video würde man wegen des Flackerns nicht teilen |

## Barrierefreiheit (geprüft, nicht nur angesehen)
- **axe-core** (nach Ende der Einblendungen): heller Modus 21 Kontrastfehler in der Liste, 7 bei den Kunden, 6 im Leerzustand, 1 im Formular. Alle haben dieselbe Ursache: Grauton `--text-3` #8a8379 auf Weiß = **3,75:1** (nötig 4,5:1). Betroffen sind Untertitel, Beträge unter den Kennzahlen, Auftragsnummer, Beschreibung, „optional“ und der Zähler (dieser auf Seitengrund nur 3,44:1). Dunkler Modus: Löschknopf weiß auf #f97066 = **2,79:1**. Dazu ein Hinweis zur Überschriften-Reihenfolge (h3 im Leerzustand ohne h2).
- **Selbst nachgerechnet:** Feldrahmen `--linie-stark` #d3cfc8 auf Weiß = **1,55:1** (nötig 3:1 für Feldgrenzen) – axe prüft das nicht. Fokusring #ea580c auf Weiß 3,56:1 (in Ordnung).
- **Nur Tastatur:** Die Reihenfolge ist logisch (Sichern → Wiederherstellen → Hell/Dunkel → 4 Kennzahlen → Reiter → CSV → Neuer Auftrag → Suche → Filter → Zeilen). Der Fokusring ist sichtbar (2 px Kupfer, Ausschnitt angesehen). „/“ springt in die Suche. Ein Dialog öffnet mit Enter, der Fokus liegt im ersten Feld, Esc schließt und der Fokus kehrt zum Auslöser zurück (beim Formular und beim Löschdialog geprüft). Kunde nur per Tastatur anlegen funktioniert. **Mangel:** Nach bestätigtem Löschen landet der Fokus im Nichts (auf der Seite selbst, M11). Die Reiter haben role=tab, lassen sich aber nicht mit den Pfeiltasten bedienen und haben kein zugehöriges Panel (kosmetisch, M20).
- **320 px / 200 % Zoom:** kein waagrechtes Scrollen. Bei 320 px überlappt der Kopf (M6), und der Kernsatz „1.790,50 € abzurechnen“ wird zu „abzur…“ gekürzt.
- **Klickflächen 390 px:** Die Statusauswahl ist nur **32 px** hoch (8×, und das ist die Hauptbedienung aus A3). Reiter 40 px, Hell/Dunkel 40 px breit, Filter 42 px. Alles andere erreicht 44 px.

## Mängel (Schwere nach Nielsen 1–4; Sicherheit 0–100)
| Nr | Schwere | Sicherheit | Bildschirm | Was | Vorschlag (Token/Baustein) |
|---|---|---|---|---|---|
| M1 | 3 | 95 | alle, hell | Grautexte 3,75:1 (axe, 21 Stellen in der Liste), darunter die Auftragsnummer | `--text-3: #6f685f` (5,5:1 auf Weiß, 5,0:1 auf Seitengrund) |
| M2 | 3 | 95 | Löschdialog, dunkel | „Löschen“ weiß auf #f97066 = 2,79:1, praktisch unlesbar | im dunklen Modus Text auf Gefahrfläche dunkel: neues Token `--gefahr-text: #1a0d05` (6,8:1), im hellen Modus weiter #fff |
| M3 | 2 | 85 | Formular, Suche, Filter | Feldrahmen 1,55:1, im weißen Dialog sind die Felder kaum zu sehen | eigenes Token `--rahmen-feld` mit mindestens 3:1 (hell etwa #8f877c, dunkel etwa #6b655d), `--linie-stark` bleibt für Trennlinien |
| M4 | 2 | 90 | Liste (Video) | Bei jedem Tastendruck in der Suche, jeder Statusänderung und jedem Filter blendet **die ganze Liste** neu ein (Einzelbilder zeigen eine verblasste Liste) – wirkt wie Flackern | Einblendung `rein` nur für wirklich neue Zeilen (Klasse z. B. `neu`), beim Neuzeichnen keine Animation; geänderte Zeile behält ihren Platz |
| M5 | 2 | 90 | Liste (Video) | Filterzeile springt beim Tippen: Zähler wechselt von „2 Aufträge“ auf „1 von 2 Aufträge“, Statusfeld rückt etwa 38 px nach links. Grammatik: richtig wäre „1 von 2 Aufträgen“ | Zähler in eigene Zeile über die Liste (links, wie am Handy) oder feste Mindestbreite; Text „1 von 2 Aufträgen“ |
| M6 | 2 | 95 | Kopf, 320 px | „Auftragsbuch“ überlappt das Sichern-Symbol (Titel endet bei 176 px, Knöpfe beginnen bei 144 px) | `.marke` darf schrumpfen (flex 1, min-width 0, Titel mit „…“), Knopfgruppe flex none; alternativ „Wiederherstellen“ unter 360 px in ein Menü |
| M7 | 2 | 95 | Kunden | Telefon und E-Mail im Browser-Standardblau, unterstrichen – fremd im Bild | Links `color: var(--text-2)`, Unterstrich in `--linie-stark`, beim Überfahren `--akzent` |
| M8 | 2 | 90 | Liste/Kunden, Handy | Lange Namen werden hart abgeschnitten („…Schwarzwaldst“), ohne „…“ (die Auslassung greift nicht, weil der Text direkt im Flex-Element steht) | Text in eigenes `span` mit Auslassung oder zweizeilig umbrechen (line-clamp 2) |
| M9 | 2 | 90 | Liste, Handy | Statusauswahl 32 px hoch, A3 („mit einem Klick“) ist die häufigste Handlung | am Handy min-height 44 px (Radius 10 px statt Pille, siehe M16) |
| M10 | 2 | 85 | Formular | Fehler: Es erscheint nur eine Meldung, das Feld wird nicht rot markiert (die CSS-Regel für `aria-invalid` ist da, die App setzt das Attribut aber nie), und der Fokus springt nicht zum Feld. Beim leeren Formular fehlen Kunde **und** Titel, gemeldet wird nur der Kunde | `aria-invalid="true"` + `aria-describedby` am betroffenen Feld setzen, Fokus dorthin; Meldung nennt alle fehlenden Pflichtfelder („Bitte Kunde und Titel ausfüllen.“) |
| M11 | 2 | 85 | Liste | Nach bestätigtem Löschen geht der Tastatur-Fokus verloren | Fokus auf die nächste Zeile (deren Bearbeiten-Knopf) oder, wenn die Liste leer ist, auf „Neuer Auftrag“ |
| M12 | 2 | 85 | Liste | Ein überschrittener Termin ist nur rot gefärbt (Hinweis nur als Tooltip) – nur über Farbe, für Farbschwache unsichtbar | Symbol `i-alert` + Text „überfällig“ bzw. „seit 14 Tagen“ neben dem Datum (siehe Wow 3) |
| M13 | 2 | 85 | Leer | Vier „0“-Kacheln, Suche, Filter und CSV sind sichtbar, obwohl es nichts gibt; zwei Kupferknöpfe konkurrieren; am Handy liegt der Willkommenstext halb unter dem Rand | Bei leerem Buch Kennzahlen, Filter und CSV ausblenden; oben „Neuer Auftrag“ als Geist-Knopf, solange es keinen Kunden gibt |
| M14 | 2 | 80 | alle | Kein Erkennungsmerkmal: Systemschrift, Tailwind-Orange #c2410c auf warmem Off-White (nahe am KI-Muster „Creme mit Terrakotta“), Pillen, gleichförmige Karten. Bewertung Eigenständigkeit 4/10 | siehe „Richtungsvorschlag“ unten – Layout bleibt, Details bekommen Charakter |
| M15 | 1 | 85 | Löschdialog | Knöpfe „Abbrechen“ / „Löschen“ statt Antwort auf die Frage | „Auftrag behalten“ / „Auftrag löschen“, bei Kunden „Kunde behalten“ / „Kunde und 2 Aufträge löschen“; Satz „Das lässt sich nicht rückgängig machen.“ |
| M16 | 1 | 85 | Liste, Toasts | Pillen (Radius 999 px) brechen die Regel „Radien 8–12 px einheitlich“ | Statusauswahl und Toast `--radius` (10 px) |
| M17 | 1 | 80 | Handy, Leiste | Die Reiter stehen allein in einer Zeile, CSV-Symbol und „Neuer Auftrag“ darunter rechts – eine leere Fläche links | Reiter auf volle Breite (zwei gleich breite Segmente), darunter Suche; „Neuer Auftrag“ rechts neben die Reiter oder als fester Knopf unten (44 px, mit sicherem Abstand zum Rand) |
| M18 | 1 | 80 | Handy (Video) | Bis zu 3 Toasts stapeln sich und verdecken Betrag und Status der unteren Karte | höchstens 1 Toast am Handy (neuer ersetzt alten), Abstand unten 24 px + Safe-Area |
| M19 | 1 | 80 | Suche | Browser-Standard-Löschkreuz (blaues „x“) im Suchfeld | eigenes Löschen-Symbol `i-x` in `--text-3`, natives Kreuz ausblenden |
| M20 | 1 | 80 | Reiter | role=tab ohne Pfeiltasten und ohne Panel; h3 im Leerzustand ohne h2 (axe) | entweder echtes Tab-Muster (Pfeiltasten, `aria-controls`) oder schlicht zwei Knöpfe mit `aria-pressed`; Leerzustand-Überschrift als h2 |

Vor der Freigabe beheben: **M1, M2** (Pflichtboden Kontrast), dazu M3, M4, M5, M9 und M10.

### Unsichere Beobachtungen (unter 80)
- Das Terminfeld zeigt im Test „mm/dd/yyyy“. Das kommt wahrscheinlich vom Test-Browser (Chromium ohne deutsche Sprachdateien). Unter deutschem Windows/Edge steht dort normalerweise TT.MM.JJJJ. Sicherheit 40 – bitte einmal auf Simons Rechner ansehen.
- Das Hell/Dunkel-Symbol ist immer der Mond, auch im dunklen Modus. Es zeigt also nicht an, was ein Klick bewirkt. Sicherheit 60.
- Die Kennzahl-Knöpfe werden vorgelesen als „Offen349.360,00 €“ (die Teile ohne Trennung). Bildschirmleser fügen meist Pausen ein. Sicherheit 55.

## Video-Bewertung
| Ablauf | Rückmeldung je Aktion | Sprünge/Flackern | Bewegung nach Standard | Erfolgsmoment | Teilen? |
|---|---|---|---|---|---|
| Desktop: Kunde → Aufträge → Status → Suche → Filter → Löschen | ja, Toast nach jeder Aktion, Dialoge gleiten 250 ms herein, Status-Etikett pulsiert | **ja**: die ganze Liste blendet bei jedem Neuzeichnen ein (M4); die Filterzeile springt beim Tippen (M5); eine gelöschte Zeile verschwindet hart | Zeiten und Kurven passen (150–300 ms, ease-out), „reduzierte Bewegung“ beachtet | schwach: nur Toast „abgerechnet – erledigt!“ mit kleinem Häkchen; die Kennzahl „Abgerechnet“ springt ohne Hinweis | **nein** |
| Handy: derselbe Ablauf | ja | wie Desktop, dazu Toast-Stapel über den Karten (M18) | wie Desktop | wie Desktop | **nein** |

## Eigene Bewertung je Hauptbildschirm (streng, im Zweifel eine Stufe tiefer)
| Bildschirm | Gesamtwirkung | Eigenständigkeit | Handwerk |
|---|---|---|---|
| Auftragsliste | 6 | 4 | 7 |
| Kunden | 5 | 4 | 6 |
| Leer | 5 | 4 | 6 |
| Formular | 6 | 4 | 6 |
| Löschdialog | 6 | 4 | 6 |

Die Eigenständigkeit liegt unter 6. Das ist nach Regel ein Fall für einen **Richtungswechsel statt Flickwerk**. Weil es ein Arbeitswerkzeug ist und Aufbau und Bedienung stimmen, empfehle ich, **die Details zu wechseln, nicht das Layout**:

**Richtungsvorschlag „Auftragsblock“** (Leitbild: der Durchschreibe-Auftragsblock aus dem Handwerkerauto): Hintergrund #f4f4f2 (kühleres Papiergrau statt Creme), Akzent bleibt Kupfer, aber gedeckter #b4471b. Eine selbst gehostete Schrift mit guter Lesbarkeit für den Meister (z. B. „Atkinson Hyperlegible Next“ oder „Source Sans 3“ als woff2 im Projekt; nach E1 offline möglich, die CSP erlaubt `'self'`). Auftragsnummern und Beträge in gleich breiten Ziffern wie ein Stempelaufdruck. Der Status wird zusätzlich als 3 px breite farbige **Kante links an der Karte** gezeigt (wie die Reiter einer Karteikarte) – das ist das Erkennungsmerkmal. Alternativen, die ich verworfen habe: „Messwerkzeug“ (Fast-Schwarz mit Signalgelb – zu technisch für Büro und Meister), „Bauplan“ (Blaupausen-Blau mit Linienraster – blau ist die verworfene Büro-Optik aus E7).

## Die 3 Stellen mit dem größten Wow-Potenzial
1. **Abrechnen fühlt sich wie Geld an** (Liste, Aufwand **M**). Beim Wechsel auf „Abgerechnet“: Die Karte bekommt 600 ms lang einen kurzen Kupfer-Glanz (Verlauf über `transform`/`opacity`), die Kennzahl „Abgerechnet“ zählt von alt auf neu hoch (400 ms, ease-out, `tabular-nums`), und „Fertig – X € abzurechnen“ zählt herunter. Ohne Bibliothek per Web Animations API (die CSP verbietet fremde Server; canvas-confetti nur, wenn die Datei ins Projekt gelegt wird – hier nicht nötig). Bei „reduzierter Bewegung“ nur Überblenden. Das ist *der* Erfolgsmoment aus E7.
2. **Ruhige, lebendige Liste** (Liste, Aufwand **M**). Statt alles neu einzublenden: Eine neue Zeile gleitet oben ein und ist 1,5 s lang zart in `--akzent-weich` hinterlegt („hier ist er“). Eine gelöschte Zeile klappt in 200 ms zu. Bei einem Statuswechsel mit aktivem Filter gleitet die Zeile weich hinaus (FLIP, nur `transform`). Damit sind M4 und M5 erledigt, und das Video wird teilbar.
3. **Überfällig auf einen Blick** (Liste + Kennzahlen, Aufwand **S**). Neben dem Datum ein Etikett „seit 14 Tagen“ mit Symbol `i-alert` in `--gefahr`; in der Kennzahl „In Arbeit“ eine zweite Zeile „1 überfällig“, die per Klick filtert. Dazu die Status-Kante links an jeder Karte (Erkennungsmerkmal aus dem Richtungsvorschlag). Der Meister sieht morgens sofort, wo er anrufen muss – das löst M12 und gibt dem Produkt sein Gesicht.

## Pflichtfragen
1. **Eine klare Richtung mit Begründung?** Teilweise. E7 „Werkstatt“ ist eine Richtung und aus dem Handwerk begründet, aber ohne Erkennungsmerkmal und nahe an einem KI-Standardmuster. Ein Vorschlag zum Schärfen steht oben.
2. **Jede Anforderung ein Ablauf, jeder Bildschirm alle Zustände?** Leer, gefüllt, „nichts gefunden“, Fehler (Formular), Handy und Desktop sind vorhanden und gesehen. Laden entfällt. Der Speicherfehler-Hinweis ist vorhanden, aber nicht fotografiert. Den Leerzustand bitte verschlanken (M13).
3. **Farben/Schrift/Abstände nur aus der Vorgabe?** Es gibt keine `design/tokens.json`. Die CSS-Variablen in `app/styles.css` erfüllen diese Rolle und werden fast durchgängig genutzt. Ausnahmen mit festen Werten: Dialog-Radius 14 px, Pillen 999 px, Schatten mit fester Farbe am Hauptknopf, `#fff` am Gefahrknopf (die Ursache von M2).
4. **Kontrast, Tastatur, Fokus, Beschriftungen, Klickflächen?** Tastatur, Fokus und Beschriftungen sind gut. Kontrast **nicht erfüllt** (M1, M2, M3). Klickflächen bis auf die Statusauswahl erfüllt (M9).
5. **Echte Texte, hilfreiche Fehlermeldungen?** Ja, durchgehend echtes Deutsch, Beträge und Daten im deutschen Format, kein Platzhaltertext. Kleinigkeiten: „1 von 2 Aufträge“ (M5), Dialogknöpfe (M15), Formularfehler nennt nur ein Feld (M10).
6. **Abweichungen vom Entwurf (mit Screenshot)?** Einen Entwurf gab es nicht. Gegen E7: Kennzahl „Fertig – 1.790,50 € abzurechnen“ ist umgesetzt (`02-liste-1440-hell.jpg`), Kupfer-Akzent und Hell/Dunkel sind umgesetzt. Gegen den Standard: siehe Mängelliste.
7. **Video-Bewertung und Screenshot-Test?** Video: Rückmeldung ja, aber Flackern und Springen, schwacher Erfolgsmoment – „würde man teilen“: nein. Screenshot-Test: 4 von 5 bestanden, Leerzustand teilweise.
8. **Vorbilder/Bewegungssprache** (nur Entwurf): entfällt. Die vorhandene Bewegung passt zeitlich zum Standard (klein 100–150 ms, mittel 250–300 ms, ease-out).

## Übergabe-Hinweise an den Projektleiter (umsetzbar ohne Rückfrage)
- Token-Änderungen in `app/styles.css`: `--text-3` hell #6f685f; neues `--gefahr-text` (hell #fff, dunkel #1a0d05) für `.knopf.gefahr`; neues `--rahmen-feld` (≥ 3:1) für `select`, `.feld input/textarea`, `.suchfeld`.
- `rein` nur noch für neu eingefügte Zeilen; Zähler `#anzahl` aus der Filterzeile in eine eigene Zeile über der Liste.
- Am Handy: `.status-wahl` min-height 44 px; Kopf `.marke` schrumpfbar; Meta-Texte mit eigenem `span` und Auslassung.
- Formular: `aria-invalid`, `aria-describedby`, Fokus aufs erste fehlerhafte Feld.
- Nach dem Umbau bitte eine kurze zweite Treue-Runde (nur Liste und Löschdialog, hell und dunkel, plus Video), damit M1–M5 belegt erledigt sind.
- Die Sperrliste steht jetzt in `docs/DESIGN.md`.
