# Änderungsprotokoll Recherche

## 0.12.0 – Auch Bilderbeiträge von Instagram (24.12.2026)
- Neues Skript `scripts/insta_bilder.py`: lädt alle Bilder eines öffentlichen Beitrags ohne Anmeldung, nur von Instagrams Bildservern, und legt sie auf lesbare Blätter. `video_stapel.py` ruft es bei Beiträgen ohne Video selbst auf; `--fehler-nochmal` holt auch früher übersprungene nach.
- Skill `video`: Hinweise aus 49 echten Links (Werkzeugname steht oft im Bild, Dauer, Warten im Vordergrund). Tests: `tests/test_insta_bilder.py`.

## 0.11.0 – Viele Videos auf einmal teilen (24.12.2026)
Simon: „Können wir uns nicht einen Weg bauen, wie ich dir das so teilen kann, dass du sie vollumfänglich sehen kannst“
- Neues Skript `scripts/video_stapel.py`: nimmt mehrere Links oder die Export-Datei von Instagram („Gespeichert“), arbeitet sie mit Pausen ab, merkt sich den Stand und macht nach einer Bremse (429) dort weiter. Aus der ZIP werden nur gespeicherte Beiträge gelesen, keine Nachrichten. Ohne Anmeldung; Videodateien werden nach dem Auswerten gelöscht.
- Skill `video`: Stapel-Ablauf ergänzt; öffentliche Reels laden auch in der Cloud. Tests: `tests/test_video_stapel.py`.

## 0.10.1 – YouTube auswerten geht wieder (09.12.2026)
- `yt.py auswerten` nutzt jetzt die native Gemini-Schnittstelle (`generateContent`, YouTube-Link als `fileData`, Schlüssel im Kopf `x-goog-api-key`). Vorher lief es über die OpenAI-kompatible Schnittstelle, die `Authorization: Bearer` verlangt – mit dem üblichen Network secret (x-goog-api-key) scheiterte jeder Aufruf mit HTTP 400. 502 zählt jetzt wie 503 als „nächstes Modell“. Live geprüft mit einem öffentlichen Video; Tests ohne Netz angepasst.

## 0.10.0 – Name des Auftraggebers einstellbar (06.12.2026)
- Neuer Sitzungsstart-Hook `scripts/auftraggeber.sh`: Ist `DEV_TEAM_AUFTRAGGEBER` gesetzt (wie im Dev-Team), sagt er in einem Satz, dass „Simon“ in den Skills diesen Namen meint. Ohne Einstellung keine Ausgabe, alles wie bisher. Test: `tests/test_auftraggeber.py`.

## 0.9.2 – MIT-Lizenz (05.12.2026)
- `license` jetzt `MIT` (Datei `LICENSE` im Repo): jeder darf nutzen, ändern und weitergeben, solange der Urheberhinweis bleibt; keine Haftung. Entscheidung Simon, 05.12.2026.

## 0.9.1 – Lizenzangabe (04.12.2026)
- `plugin.json` hat jetzt das Feld `license` (`UNLICENSED`: wie bisher keine Lizenz erteilt, alle Rechte beim Autor). Der Prüflauf verlangt die Angabe für jedes Plugin.

## 0.9.0 – Tool-Scout zieht ein: `recherche:scout` (04.12.2026)
Simon: weniger Komplexität, Zielbild 3 Plugins statt 10.
- **tool-scout ist jetzt `recherche:scout`; tool-scout deinstallieren, recherche aktualisieren** (`claude plugin uninstall tool-scout@roelz-plugins`, dann `claude plugin install recherche@roelz-plugins` bzw. Marktplatz aktualisieren).
- Skill `scout` unverändert übernommen (Grundregel bleibt: installiert nie selbst, führt keinen fremden Code aus); `gh_suche.py` liegt im selben Plugin und wird direkt über `${CLAUDE_PLUGIN_ROOT}/scripts/gh_suche.py` aufgerufen.
- Prüfliste `wissen/gepruefte-tools.md` und `wissen/reverse-engineering.md` mit umgezogen; `profi`, `trends` und die Verweise im Repo zeigen auf die neuen Pfade.
- Neuer Messfall `evals/gibt-es-schon` (PDF-Suche: mindestens zwei geprüfte Kandidaten mit Repo-Link, nichts installiert).
- Letzter Stand des alten Plugins: tool-scout 1.3.0 in der Git-Historie (vor diesem Umzug).

## 0.8.1 – YouTube-Mitschrift weicht auf andere Modelle aus (04.12.2026)
- `yt.py auswerten`: Jedes Gemini-Modell hat ein eigenes kostenloses Tageskontingent (großes Flash nur etwa 20 Anfragen). Ist eines erschöpft (429), überlastet (503) oder abgeschaltet (404), nimmt das Skript das nächste aus einer festen Reihe und schreibt dazu, welches Modell die Mitschrift gemacht hat. Echt geprüft: nach fünf erschöpften oder überlasteten Modellen lieferte das sechste die Mitschrift.

## 0.8.0 – GitHub gründlich durchforsten (04.12.2026)
Simon: „GitHub muss viel besser durchforstet werden, z. B. das Repo REA (Reverse Engineer Anything) ist komplett viral gegangen … wenn da schon Dinge gebaut wurden, müssen wir die finden und nutzen können.“
- Neues Skript `scripts/gh_suche.py "<Thema>" [--max 15] [--tage 90]`: sucht viermal (meiste Sterne · viral = neu und nach Sternen pro Tag · Topic und awesome-Listen · Skills/Plugins/MCP für Claude Code) und zeigt eine Tabelle mit Sternen, Sternen/Tag, Alter, letzter Aktivität, Lizenz, geschätzter Art (Skill/Plugin/MCP/CLI/App/Liste) und dem Hinweis „mögliche Kopie von …“ (gleiche Beschreibung wie ein Repo mit deutlich mehr Sternen). `--readme owner/repo` zeigt die README gekürzt. Nur Standardbibliothek, nur lesen, Inhalte gelten als Daten. Echt geprüft: findet morluto/rea, leanrea, Kopien und awesome-Listen.
- Skill `profi`: GitHub ist bei Fragen nach Werkzeugen und Lösungen Pflichtquelle über `gh_suche.py`. Skill `trends`, Abschnitt B: `gh_suche.py --tage 30`.

## 0.7.0 – Ein Nachtlauf: Rechercheur → Trend-Scout → Agentenbauer (04.12.2026)
Simon: „kann man die Stelle vereinen? … der Rechercheur gibt Trends raus an den Trend-Scout, und der schaut, ist es für uns relevant, und falls ja, lässt er es einbauen. Sowas soll immer nachts laufen.“
- Skill `trends` in drei Stationen: 1. Rechercheur sammelt, 2. Trend-Scout prüft die Relevanz, 3. Agentenbauer baut mit Messung ein. Der Rechercheur bleibt jederzeit direkt nutzbar (`profi`, `youtube`).
- Geplante Aufgabe „Nachtlauf Recherche“: wöchentlich nachts (Montag 3:17 Uhr Berlin) statt montags früh.

## 0.6.1 – YouTube-Auswertung läuft, wörtliche Mitschrift (04.12.2026)
Simon: „nur 1:1 das Transkript … das musst du so formulieren, dass es auf keinen Fall was erfindet“.
- `yt.py auswerten` über die OpenAI-kompatible Gemini-Schnittstelle mit Bearer-Schlüssel (die Hauptschnittstelle nimmt Schlüssel nur in einem eigenen Header, den das Formular für Zugangsdaten nicht speichern kann); Modell `gemini-3.5-flash`, Temperatur 0.
- Standard ist jetzt die wörtliche Mitschrift mit Zeitmarken: nur Gesprochenes, nichts zusammenfassen, ergänzen oder glätten, Unverständliches als [unverständlich], ohne Sprache [kein gesprochener Text]. Echt geprüft.

## 0.6.0 – YouTube selbst auswerten, Archiv, Übergabe an den Agentenbauer (03.12.2026)
Simon: „ich schick dir sicher keine YouTube-Transkripte mehr, weil ich will, dass du das machst. Und wenn du nicht weißt wie, dann recherchierst du so lange, bis du es weißt.“
- `yt.py auswerten <Video> [--art kern|transkript]`: gesprochener Inhalt über die Gemini API, der Google offiziell einen YouTube-Link gibt (Google liest das Video selbst, wir laden nichts herunter). Schlüssel einmalig: Network secret für `generativelanguage.googleapis.com`, Header `x-goog-api-key`. Tests ohne Netz.
- Skills `youtube`, `trends`, `profi`: Simon wird nie mehr um Transkripte gebeten; zuerst die schriftliche Fassung des Kanals, sonst `auswerten`.
- `trends`: Modus `archiv` (ältere Videos der Kanäle nach und nach, Liste `wissen/youtube-archiv.md`) und Übergabe belastbarer Funde an `dev-team:agentenbauer`.

## 0.5.0 – Trend-Scout mit internem Auditor (03.12.2026)
Simon: „ich bräuchte da wen, der die neuesten Trends auf YouTube und alles rauszieht und dann wie so ein interner Auditor alles anschaut und Verbesserungen vorschlägt“.
- Neuer Skill `trends`: Hersteller, GitHub, YouTube (offizielle Schnittstelle; Transkripte nur von Simon), Communities und Forschung parallel lesen; ein Trend zählt erst mit zwei unabhängigen Quellen oder einer Messung. Danach prüft er wie ein Auditor: haben wir das schon (Fundstelle), nützt es Simon, lässt es sich messen; frische Gegenprobe; höchstens drei Vorschläge zum Anklicken, jeweils mit Messfall. Bericht in `docs/trends/<datum>.md`.
- `wissen/trend-quellen.md`: gepflegte Quellenliste (YouTube-Kanäle trägt der erste Lauf bzw. Simon ein).

## 0.4.0 – Vollständig bis zur Sättigung (02.12.2026)
Simon: „wenn ich sag, schau dir mal die besten Mods an, soll er recherchieren, bis ich wirklich die besten hab. Es kann nicht sein, dass man dann noch was findet, das er nicht gefunden hat.“
- Skill `profi`, Abschnitt „Vollständig“: Suchraum vorher aufschreiben (mindestens acht Quellenarten, Deutsch und Englisch), Schneeball über Alternativen, Sättigung statt Obergrenze (zwei volle Runden ohne Neues, Spitzengruppe in drei unabhängigen Listen), frische Gegenprobe „Finde, was fehlt“, im Ergebnis „So habe ich gesucht“ und „Bewusst ausgeschlossen“.

## 0.3.0 – Videos ansehen (02.12.2026)
Simon, 01.12.2026: „das Teilen von Insta Videos mit dir wird ein Muss“ – „ich seh doch immer Videos, wo Leute das schaffen mit Watch-Skill“.
- Neuer Skill `video`: Datei oder einzelner Link (Instagram, TikTok, X) → Einzelbilder an Bildwechseln plus gleichmäßigem Raster, Übersichtsblatt mit Zeitstempeln, Abschrift mit faster-whisper (lokal, kostenlos), Sätze auf einer gemeinsamen Zeitachse (Satzmitte entscheidet), Bericht mit Beschreibung.
- `scripts/video_ansehen.py`: Ton wird selbst mit ffmpeg dekodiert (umgeht einen Versionskonflikt mit PyAV), YouTube-Links werden abgelehnt (dafür `youtube`), klare Meldung und Ausweg, wenn ein Video nur angemeldet sichtbar ist (Datei anhängen, Cookies am eigenen Laptop, Claude in Chrome).
- Ideen aus kleinen MIT-Watch-Skills (gemeinsame Zeitachse, Übersichtsblatt), Code eigen. Getestet mit erzeugtem Video und deutscher Sprachprobe; ein echter Instagram-Abruf ist noch ungetestet.

## 0.2.1 – Abgrenzung und Abbruch (24.11.2026)
- **profi:** „Nicht für“ gegenüber tool-scout:scout, wegen gleicher Auslösesätze.
- **profi:** Abbruchkriterien (zwei Quellen je Kernpraktik, zwei Runden ohne Neues, etwa 15 Quellen).

## 0.2.0 – Profi-Recherche (24.11.2026)
Simon: „auch der Recherche-Skill soll das alles beinhalten: recherchieren, wie die Fachleute in den Gebieten das machen und was es schon im Internet, vor allem auf GitHub, gibt und was wir davon nutzen können“.
- Neuer Skill `profi` mit drei Fragen:
  1. Wie machen es die Besten? (Fachleute, Standardwerke, Checklisten, Videos über den Skill `youtube`)
  2. Was gibt es schon? (GitHub-Suche über `gh api` oder Websuche, Plugins, Skills, Agenten, Werkzeuge)
  3. Was nutzen wir? (installieren, Idee übernehmen oder ablehnen, verglichen mit unseren Plugins)
- Prüfung je Fund: lebt es, Lizenz, taugt es, Sicherheit, Nutzen für uns. Dazu der Hype-Filter.
- Nur lesen, nie fremden Code ausführen. Ergebnisse kommen auch in die Prüfliste des Tool-Scouts.

## 0.1.0 – YouTube-Recherche (24.11.2026)
Anlass: Bei der Recherche zu Promptgeflüster waren YouTube-Inhalte nicht erreichbar, weil die Watch-Seiten aus der Cloud eine Captcha-Sperre zeigen. Simon: „machen wirs über 1“, also über die offizielle Schnittstelle.
- Skill `youtube` mit Ablauf: Kanal finden → Überblick → Details und Kommentare → Begleit-Blogs und Repos → höchstens drei Transkripte gezielt bei Simon erbitten → Ergebnis mit Quellen und Kennzeichnung (Beschreibung / Transkript / Blog / Schluss).
- `scripts/yt.py` (nur Python-Standardbibliothek): `kanal`, `video`, `suche` (kostet 100 Einheiten), `kommentare`. Schlüssel kommt aus `YOUTUBE_API_KEY` oder als Network secret (Header `X-Goog-Api-Key`).
- Kein Herunterladen von Videos oder Untertiteln, das verbieten die YouTube-Nutzungsbedingungen.
- Tests für die Hilfsfunktionen.
