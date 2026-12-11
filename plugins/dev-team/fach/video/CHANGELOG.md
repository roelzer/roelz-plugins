# Änderungsprotokoll Video-Editor

## 0.7.0 – Bewegung und Szenentreue (Dev-Team 3.80.3, 11.12.2026)
- `messen.py` misst Bildsprünge und Einzelbild-Blitzer (P0), neues `scripts/treue.py` (Freigabe gegen neue Fassung), Sperre bei Aufwertung ohne Treue-Urteil.

## 0.6.2 – Dichte Szenen, Menschen über MakeHuman (Dev-Team 3.80.2, 11.12.2026)
- `scripts/mensch.py` (Person mit Kleidung und gesenkten Armen), `scripts/bewegung.py` (echte Bewegungsaufnahmen), `polyhaven.py textur`, Regel „Hintergrund dicht, Menschen realistisch“.

## 0.6.1 – Probe mit echten Stationsbildern (Dev-Team 3.80.1, 11.12.2026)
- Stufe 2 zeigt jede Station als Standbild in Stilbild-Qualität; die Sperre zählt die Bilder in `probe/stationen/`.

## 0.6.0 – Drei Stufen, Blender ohne Einzelabfrage (Dev-Team 3.80.0, 11.12.2026)
- Stil → Probevideo mit Stimme (niedrig aufgelöst, einfaches 3D) → voller Aufbau, mit Abschluss-Sperre für die Reihenfolge.
- `scripts/blender.sh`: gepinntes Blender (bpy 5.3.1), in den Projekt-Einstellungen erlaubt.

## 0.5.0 – 3D nur auf Maßstab-Niveau (Dev-Team 3.79.0, 11.12.2026)
- `wissen/3d-modelle.md`, `scripts/massstab.py` (Blindvergleich, Bauweise), Abschluss-Sperre für 3D ohne Maßstab und Film ohne Stilproben.

## 0.4.1 – Firmen-Look zuerst, Stimme ohne Regieanweisung (Dev-Team 3.76.1)
- Stilproben setzen den abgenommenen Look der Firma fort, wenn es ihn gibt.
- `stimme.py`: ohne Regieanweisung, Endrauschen von gemini-3.8-flash-tts wird abgeschnitten.

## 0.4.0 – Sprecher über Gemini, Entwürfe immer zuerst (Dev-Team 3.74.0, 10.12.2026)
- `scripts/stimme.py`: Sprecherstimme über Gemini (Simon hat das festgelegt), lokale Stimmen nur noch Rückfall.
- „mach einfach“ / „Claude entscheidet selbst“: Storylines und Stilbilder werden trotzdem gezeigt, nur nicht abgewartet.

## 0.3.0 – Praxistauglich (Dev-Team 3.66.0, 06.12.2026)
- Plattform-Tabelle im Skill: Format, Auflösung, Länge, Technik je Ziel (Reel, LinkedIn, YouTube, Website) – Simon muss sie nicht nennen.
- `scripts/ansehen.py`: zweiter Blick durch Gemini (sieht und hört), mit Datenschutz-Regel (kostenlose Stufe: Google darf die Daten nutzen; Vertrauliches nur mit Simons Ja; Bezahltes nie ohne sein Wort).
- `messen.py --plattform`, Format 4:5, Mindestauflösung, H.264/yuv420p, Untertitel nach Filmende.
- Sperre schützt vorhandene Video- und Tondateien auch ohne `ORIGINALE.txt`; Fach-Weiche erkennt Video-Dateien und Clips.

## 0.2.2 – Verweis auf den Agentenbauer (05.12.2026)
- Das Plugin personal ist im Dev-Team aufgegangen: Nachschulen nach einer Beanstandung läuft jetzt über `/dev-team:agentenbauer` (vorher `/personal:nachschulen`).

## 0.2.1 – Lizenzangabe (04.12.2026)
- `plugin.json` hat jetzt das Feld `license` (`UNLICENSED`: wie bisher keine Lizenz erteilt, alle Rechte beim Autor). Der Prüflauf verlangt die Angabe für jedes Plugin.

## 0.2.0 – Erklärvideo aus 3D-Szenen einer Website
- Neuer Weg `wissen/aus-website.md`: vorhandene three.js-Szenen einer Website ohne Echtzeit Bild für Bild rendern (ersetzte Uhr, volle Qualität auch ohne Grafikkarte), Texte als Bauchbinden/Untertitel, lokale Stimme, Schnitt mit ffmpeg.
- Grund: Simon, 30.11.2026, zur Firmenseite: „für eine normale Website zu viel animiert … super für ein kleines Erklärvideo … das hat mir extrem gut gefallen.“ Damit ist das „Wow“, das 0.1.1 fehlte, vorhanden (die animierten 3D-Szenen), und das Rendern braucht keine starke Hardware.

## 0.1.1 – Zurückgestellt bis bessere Hardware

Simon an Stopp 2 (18.11.2026): „ansich alles ned schlecht, aber is ja jetz auch nichts besonderes … die gut aufgelösten oder geil animierten dinger sind ja die mit wow effekt“, danach: „video geht nur mit besserer hardware … wir widmen uns dem website bauer“.
- Nicht eingestellt. Das Plugin bleibt im Repo, damit es mit Grafikkarte weitergehen kann. Ergebnisse und offene Punkte: `docs/personal/video-editor/probearbeit.md`. Wissen fürs Gehirn: Notiz „Video-Produktion mit Claude“.

## 0.1.0 – Erste Einstellung durch den Personaler

Anlass: Simon: „Ich will einen Agenten für Videoerstellung, der alle Tools kennt … ich hab noch gar keine Videos gemacht, weil alle Ergebnisse von Claude bis jetzt richtiger Müll waren. Ich will, dass das High-End wird.“ Gebaut vom Personaler nach Probelauf, Profi-Recherche und Stellenausschreibung (`docs/personal/video-editor/`).
- **Skill `/video:machen`:** Erklär- und Produktvideos aus Code, Vorführvideos eigener Software, Social-Reels, Trailer, Schnitte aus Material. Zwei Stopps: erst Annahmen, Storylines und Stilproben, dann die Vorschau. Gestaltung in Apple-Richtung, typische KI-Looks sind verboten.
- **Schicht über HyperFrames** (Apache-2.0, feste Version 0.9.65). Die Regeln für Story, Bewegung und Look kommen aus den HyperFrames-Skills, unsere Regeln haben Vorrang.
- **Agent `video-kritiker`:** unabhängig, urteilt je Fehlerbild F1–F8 anhand von Messwerten und Prüfbildern, bekommt die Begründungen des Erbauers nicht.
- **Sperre (Hook, Node):** blockt Bezahl-, Upload- und Telemetrie-Befehle, HyperFrames am Starter vorbei und jede Änderung an Original-Dateien.
- **Starter `scripts/hf.mjs`:** feste Version, Telemetrie aus, keine Schlüssel für fremde KI-Dienste, ersetzt die von HyperFrames erzeugte CLAUDE.md.
- **Messung ohne KI (`scripts/messen.py`):** erstes Bild, Strecken ohne neue Information (an den Probelauf-Videos geeicht), Stillstand, Lautheit, Untertitel-Lesbarkeit. Dazu kommen `scripts/boegen.py` (Kontaktbogen, Handy-Bogen, Bildstreifen über jeden Schnitt) und `scripts/transkribieren.py` (lokale Transkription mit Wortzeiten).
- **Wissen:** `handwerk.md` (Regeln mit Zahlen), `software.md` (echte App-Aufnahmen), `ton.md` (Musiksammlung, Geräusche, Mischung), `stimmen.md` (VoxCPM2 für Charakterstimmen, Pocket TTS als Rückfall).
- **15 Testfälle** in `evals/`, dazu eine Testumgebung und ein eigener Testläufer (`tests/werkzeug/`) für Fälle, die schreiben. Grund: `claude plugin eval` versiegelt das Dateisystem, wenn es als root läuft.
