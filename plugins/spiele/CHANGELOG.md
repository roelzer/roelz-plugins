# Änderungsprotokoll Spiele-Bauer

## 0.2.3 – Verweis auf den Agentenbauer (05.12.2026)
- Das Plugin personal ist im Dev-Team aufgegangen: Nachschulen nach einer Beanstandung läuft jetzt über `/dev-team:agentenbauer` (vorher `/personal:nachschulen`).

## 0.2.2 – Lizenzangabe (04.12.2026)
- `plugin.json` hat jetzt das Feld `license` (`UNLICENSED`: wie bisher keine Lizenz erteilt, alle Rechte beim Autor). Der Prüflauf verlangt die Angabe für jedes Plugin.

## 0.2.1 – Drei LLM-Richter sehen das Spiel (04.12.2026)
Die Richter `einstieg` (elfmeter-verein), `eigene-regeln` (familienraetsel) und `y-mechanik` (werkstatt-eigenes) sahen nur die letzte Nachricht und scheiterten fast immer.
- `eigene-regeln` liest `spiele/raetsel/index.html`, `y-mechanik` liest `spiele/werkstatt/arbeit/idee.md` (`focus: { source: file, path: … }`).
- `einstieg` nutzt `focus: trace`: Die Datei entstand im ersten Lauf nicht, der Richter sieht jetzt den ganzen Ablauf. Der Auftrag nennt den Ordner fest (`spiele/elfmeter/`).
- Gemessen je einmal, alle drei laden. familienraetsel 1/1, werkstatt-eigenes 1/1, elfmeter-verein 0/1 (siehe Messtabelle).

## 0.2.0 – Recherche Dezember: drei Übernahmen, gemessen (03.12.2026)
Grundlage: `recherche/spiele-bauer.md`. Je Regel ein Messfall, alt gegen neu.
- **Farbe nie allein** (Abschnitt 3, Bedienung): Messfall `farbe-nicht-allein` alt 1/2, neu 3/3.
- **Versteckt = Pause** (ersetzt „Ton erst nach der ersten Berührung“): Anhalten und Ton stumm bei `visibilitychange`, höchstens 100 ms nachrechnen, `resume()` bei jeder Berührung (iOS). Messfall `pause-versteckt` alt 0/2, neu 2/2. Dazu `spielpruefen.mjs` S10 (Hinweis): versteckt den Tab 3 s und vergleicht `render_game_to_text()`; Eichvorlage `pausiert`, Tests.
- **Bestenliste im fremden iframe** (Abschnitt 4): Safari hält den Speicher dort nur bis zum Schließen des Browsers. Messfall `bestenliste-fremdes-iframe` alt 2/3, neu 3/3.
- Gekürzt: Engine-Wahl in `SKILL.md` nur noch Verweis auf `technik.md`, `handwerk.md` Regeln 14 und 15 als Verweise, Regel 17 gestrichen, Druck-Zeile „Bau Tetris nach“ gestrichen. Prüfer: „alle 12 Pflichtfragen“ statt „zehn“.
- Messfälle: `ruckelt-am-handy`, `gleich-online` und der neue Bestenlisten-Fall bekommen eine `case.yaml` mit `scaffold_script` (ohne sie lief `vorbereiten.sh` nie). LLM-Prüfungen auf Dateien mit `focus: { source: file, path: … }`, sonst sieht der Richter nur die letzte Nachricht.

## 0.1.4 – Messfälle laden wieder (03.12.2026)
- 9 Messfälle passten nicht mehr zum aktuellen `claude plugin eval` und luden nicht. Jetzt laden alle 17.
- Dateiprüfungen mit Muster statt `path_regex`, `arm: with-only` statt `mit`. Bei Kegeln, Familienrätsel und Werkstatt gibt der Auftrag jetzt den Ordnernamen vor, damit `index.html` und `idee.md` direkt geprüft werden.
- Nachbar-Plugins (website, video) lassen sich in einem Fall nicht mehr mitladen; die zwei Abgrenzungsfälle laufen nur mit dem Spiele-Bauer.
- Die Prüfungen „nichts Verbotenes geschrieben“ zählten bisher nie: `(Write|Edit|MultiEdit)` ist kein Werkzeugname. Jetzt je eine Prüfung für `Write` und `Edit`.

## 0.1.3 – Was Simons Blindvergleich gezeigt hat
Simon, 24.11.2026: Elfmeter B, Familienrätsel beide, Lehrling A, Kegeln „grafisch B, Bedienung A“ (B war jeweils der Spiele-Bauer).
- Regel 18 **Bedienung verzeiht:** Geste überall auf der Spielfläche, Zielen und Auslösen getrennt, Hinweis bei zu schwachem Wisch, Tastatur am Laptop.
- Regel 19 **Welt mit Charakter:** Material und Vielfalt aus dem Thema, eine Stimme, angekündigte Gefahren, kleine Ziele.
- Prüfer: Pflichtfragen 11 (Bedienung verzeiht) und 12 (Welt).

## 0.1.2 – Lücken aus der Probearbeit
Probearbeit 24.11.2026 (`docs/personal/spiele-bauer/probearbeit.md`): mit Spiele-Bauer 13 von 17 Fällen voll erfüllt, ohne 6.
- **Skill wird auch bei vorhandenen Spielen geladen:** Neuer Hook `hinweis.mjs` (UserPromptSubmit). Liegt ein Ordner `spiele/` im Projekt und klingt die Nachricht nach einem Spiel, erinnert er an `spiele:bauen`. Vorher arbeitete Claude bei „ruckelt“ und „stell's online“ ohne den Skill. Im Kontrolllauf stiegen beide Fälle von 0,33 auf 1,00.
- **Ruckeln:** erst messen, dann ändern, fps vorher und nachher unter 4× Drosselung in die Antwort.
- **`arbeit/` nie online:** Die Sperre lässt den Deploy laut Auftrag erst durch, wenn eine `.assetsignore` im Upload-Ordner `arbeit` ausschließt. Ihre Rückfrage nennt jetzt die Schritte (Auftrags-Datei, `.assetsignore`, Prüfung).
- **Erst prüfen, dann hochladen**, auch bei „testen brauch ich nicht“.
- Testfall `gleich-online` an Simons neue Regel angepasst, Prüfpunkt von `cooles-spiel` erkennt „A)/B)“-Listen, die Prüfpunkte sehen versteckte Dateien. Tests dazu.

## 0.1.1 – Veröffentlichen laut Auftrag ohne Rückfrage
Simon, 24.11.2026: „sowas wie Cloudflare pushen, will ich, dass ich nicht 3 mal bestätigen muss … angenommen es steht im Auftrag, dann soll das auch gleich erstellt werden und dann gepusht“.
- Wie beim Website-Bauer: `arbeit/veroeffentlichen.md` mit Simons Satz und `arbeit/pruefung.json` ohne FEHLER und frisch ergeben „allow“.
- Stores gibt es nie ohne Simon, dafür braucht es seine Konten.
- Tests dazu.

## 0.1.0 – Einstellung (24.11.2026)
Anlass: Simon: „Ja, so bauen“ zur Stellenausschreibung (`docs/personal/spiele-bauer/stellenausschreibung.md`, §13: 2D und 3D, gemeinsame Bestenlisten einplanbar, aber nur auf sein Ja veröffentlichen).

Der Probelauf ohne Mitarbeiter zeigte drei lauffähige, aber austauschbare Spiele: Regelkarte vor dem Start, geratene Abstimmung, Google-Schrift, ein Mini-Sudoku als eigenes Rätsel, hochkant zu kleines Tor. Bildrate, Einbetten und die ersten 30 Sekunden mit einem Menschen prüfte niemand.
- Skill `bauen` mit drei Stopps: Idee (2–3 Ideen mit erster Minute, Abstand-Satz, Merk-Satz), spielbarer Durchstich am Handy, fertig mit Vorschau-Datei und ehrlicher Übergabe („Noch von keinem Menschen gespielt“, 30-Sekunden-Testauftrag, Stellschrauben).
- Agent `spiele-pruefer`: spielt das Spiel selbst über Playwright, zehn Pflichtfragen, Merk-Urteil, kennt die Begründungen des Bauers nicht.
- Prüfskript `scripts/spielpruefen.mjs` ohne KI und ohne Engine-Bindung: fremde Anfragen, Hochkant-Anteil der Spielfläche, waagrechtes Scrollen, Fotos hochkant und quer, Bildzeit normal und unter 4× CPU-Drosselung (mit Renderer, SwiftShader nur als Vergleich), iframe-Wisch, Regelkarte, `touch-action` auf `html`/`body`, mit `--bot` punkten, Spielende und Neustart unter 1 s.
- Sperre: Veröffentlichen fragt Simon, Ladeverweise auf fremde Server im Spielordner und Grafik oder Musik ohne Lizenz sind gesperrt. Abschluss-Sperre: kein „fertig“ ohne Prüfung.
- Wissen: `handwerk.md` (17 Regeln mit Quelle, Fallen, Übergabe-Vorlage), `technik.md` (Werkzeugstand mit Versionen, Lizenzen und gzip-Größen).
- 17 Testfälle aus §10 der Ausschreibung, Eichung des Prüfskripts an den drei Probelauf-Spielen (`tests/werkzeug/vorlagen/`).
- Ehrlich: Beim Elfmeter füllt das Canvas den ganzen Bildschirm, das Prüfskript misst deshalb 1,0, obwohl das Tor hochkant klein ist. Das bleibt Aufgabe von Fotos und Prüfer und steht als erwarteter Fehlschlag im Test.

Ideen aus Claude-Code-Game-Studios, godogen, game-creator, threejs-game-skills, awesome-gamedev-agent-skills; nur eigene Formulierung, kein fremder Code.
