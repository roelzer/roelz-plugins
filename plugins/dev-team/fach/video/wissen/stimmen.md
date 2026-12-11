# Stimmen (Sprachausgabe)

**Standard seit 10.12.2026 (Simon festgelegt): Sprecher über Gemini** mit `scripts/stimme.py` – schnell, gut auf Deutsch, braucht keinen starken Rechner und nichts auf Simons Laptop. Schlüssel: in der Cloud setzt ihn der Proxy ein (Umgebung „Default“), lokal `GEMINI_API_KEY`. Nur die kostenlose Stufe. Die lokalen Werkzeuge unten sind der **Rückfall**, wenn `stimme.py` Exit 3 meldet (kein Netz, kein Schlüssel, Kontingent leer) – das sagst du Simon in einem Satz.

- Aufruf: `python3 scripts/stimme.py --datei video/<name>/sprechertext.txt --ausgabe video/<name>/arbeit/stimme/` (je Zeile ein Satz → `001.wav`, `002.wav` …; einzelner Satz mit `--text … --ausgabe satz.wav`).
- Stimme: `--stimme Charon` (ruhig, männlich, Standard) oder `Kore` (klar, weiblich). Je Video eine Stimme beibehalten.
- **Ohne Regieanweisung** erzeugen (Standard): „Sprich warm: …“ wird teils mitgesprochen. `--stil` nur, wenn nötig, und dann prüfen.
- **Kontingent:** Die kostenlose Stufe gibt etwa 10 Aufnahmen pro Tag und Modell; das Skript nimmt dann das nächste Modell mit derselben Stimme. Ist ein Modell leer, nie bis morgen warten: mit `--modell` gezielt ein anderes, auch neueres Gemini-TTS-Modell nehmen (Liste: `GET /v1beta/models`). Darum Absätze statt Einzelsätze je Zeile, und nicht für jeden Satz drei Fassungen.
- Das bekannte Endrauschen von `gemini-3.8-flash-tts` (~170 ms) schneidet das Skript selbst ab, nur in genau diesem Muster.
- Jede Fassung wie unten (Regel 2) zurück in Text verwandeln und mit dem Skript vergleichen. Ist faster-whisper nicht installiert, die Abschrift über Gemini (kurzer Auftrag „Schreib wörtlich auf, was gesprochen wird“). Namen im Genitiv umformulieren (ein Vorname mit „s“ wurde als Firmenname verstanden).
- Beschriftungen an die Sprechzeit des Stichworts binden (Zeichenposition × Satzdauer), nicht an Bruchteile der Szene – sonst wirkt es „nicht im Takt“.
- In `LIZENZEN.md`: „Stimme: KI-erzeugt mit Google Gemini (Modell, Stimme)“.

Ab hier: lokaler Rückfall.

Stand: 18.11.2026, Recherche mit eigenen Messungen auf CPU ohne Grafikkarte (`docs/personal/video-editor/recherche.md`). Simon will Erzähler- und Charakterstimmen (z. B. für Trailer). Die Stimme „thorsten“ will er nicht. Es gibt **keinen unabhängigen Hörvergleich für Deutsch**. Deshalb entscheidet Simon am Probevideo (Stufe 2) nach Gehör.

## Werkzeuge
| Zweck | Werkzeug | Lizenz | Tempo ohne Grafikkarte |
|---|---|---|---|
| **Hauptweg:** Erzähler und Charaktere, Stimme aus Beschreibung, Klonen mit Einwilligung | **VoxCPM2** (OpenBMB) | Apache-2.0 für Code und Gewichte, kommerziell frei | langsam: etwa 5–6 min für 30 s Sprache (mit NVIDIA-Grafikkarte etwa 10 s) |
| **Rückfall**, schnell | **Pocket TTS** (Kyutai), Sprache `german`, für Endfassungen `german_24l` | Code MIT, Gewichte CC BY 4.0 → Nennung „Stimme: Kyutai Pocket TTS (CC BY 4.0)“ in der Beschreibung | etwa 2× Echtzeit (`german`) bzw. 0,5× (`german_24l`) |

**Nicht verwenden:**
- Mit nicht-kommerzieller oder Forschungslizenz: F5-TTS, MaskGCT, Spark-TTS, XTTS, Fish, Higgs Audio v3, VibeVoice.
- Kokoro und MeloTTS (kein Deutsch).
- Piper-Stimmen `thorsten_emotional`, `pavoque`, `karlsson` (Lizenzkette).
- Bezahlte Gemini-Stufen und jeder andere Cloud-Dienst (ElevenLabs, HeyGen usw.).

## Einrichtung (einmal)
- **VoxCPM2:** Python 3.10–3.12. Mit Grafikkarte zuerst PyTorch in der CUDA-Variante von pytorch.org installieren, dann `pip install voxcpm`. Ohne Grafikkarte: `pip install voxcpm --extra-index-url https://download.pytorch.org/whl/cpu`. Der erste Lauf lädt etwa 5 GB. Danach `HF_HUB_OFFLINE=1` setzen, damit nichts mehr nach außen geht.
- **Pocket TTS:** `pip install pocket-tts` (unter Windows alternativ die Einzeldatei aus den GitHub-Releases; braucht eine CPU mit AVX2). Für viele Sätze `pocket-tts serve`, dann bleibt das Modell geladen.

## Benutzung
- **Charakterstimme aus Beschreibung (VoxCPM2):**
  `voxcpm design --text "(Ein alter Wächter, tiefe raue Stimme, langsam, misstrauisch)Was führt dich hierher?" --output waechter.wav`
  - Beschreibung in Klammern vor dem Text: Alter, Klangfarbe, Tempo, Gefühl.
  - Je Charakter dieselbe Beschreibung beibehalten, damit die Stimme gleich bleibt.
- **Simons eigene Stimme (nur mit Einwilligung):**
  `voxcpm clone --text "…" --reference-audio simon_referenz.wav --output satz.wav`
  - Referenz: 10–30 s, ruhig aufgenommen, ohne Hintergrundgeräusch.
  - Einwilligung als `einwilligung.txt` (wer, wann, wofür) neben dem Clip.
- **Schneller Erzähler (Pocket TTS):** `pocket-tts generate --language german --text "…" --output-path satz.wav`.
  - Die Lizenz der eingebauten Stimmen ist nicht dokumentiert. Für veröffentlichte Videos lieber eine geklonte Stimme mit Einwilligung nehmen.

## Regeln
1. **Satzweise erzeugen**, je Satz 2–3 Fassungen. Modell, Beschreibung bzw. Referenz und Parameter in `LIZENZEN.md` festhalten.
2. **Jede Fassung prüfen:** mit `scripts/transkribieren.py` zurück in Text verwandeln und mit dem Skript vergleichen. Bei Abweichung neu erzeugen oder umformulieren.
3. **Aussprache-Lexikon** `video/<name>/aussprache.txt`: Zahlen und Einheiten ausschreiben („minus fünfzehn Grad“, „D N zwanzig“), Anglizismen und Firmennamen umschreiben, bis die Transkription stimmt.
4. **Einwilligung:** Stimmen echter Personen nur mit deren Einwilligung nachbilden. Nie Prominente, nie Dritte.
5. **Kennzeichnen:** Eine KI-Stimme wird in der Beschreibung bzw. im Abspann genannt („Stimme KI-erzeugt“). Wasserzeichen eines Modells nie entfernen.
6. **Zeit ehrlich planen:** Mit Gemini dauert ein Satz Sekunden. Im Rückfall ohne Grafikkarte dauert VoxCPM2 lange. Bei mehr als etwa 60 s Sprache vorher Simon fragen, oder für Entwürfe Pocket TTS nehmen und erst für die Endfassung VoxCPM2.
7. **Mischung:** Stimme vorne, Musik 6–10 dB darunter, Endmischung wie in `ton.md`.
