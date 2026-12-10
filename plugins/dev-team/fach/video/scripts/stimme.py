#!/usr/bin/env python3
"""Sprecherstimme über Gemini (Simon, 10.12.2026: „dafür hatten wir Gemini festgelegt“) – Standard im Video-Skill.

Aufruf:  python3 stimme.py --text "Ein Satz." --ausgabe arbeit/stimme/satz01.wav
         python3 stimme.py --datei sprechertext.txt --ausgabe arbeit/stimme/  (je nicht-leere Zeile eine Datei)
         [--stimme Charon] [--stil "Sprich ruhig"]  (Stil nur sparsam: wird teils mitgesprochen) [--modell gemini-3.8-flash-tts]
Ergebnis: WAV-Dateien (24 kHz, mono, 16 bit). Eine Zeile ist ein Satz bzw. Absatz; je Zeile eine nummerierte Datei
(001.wav, 002.wav …), damit ein misslungener Satz einzeln neu erzeugt werden kann.
Exit 0 = alle Dateien erzeugt, 2 = Aufruf/Datei kaputt, 3 = Gemini nicht erreichbar oder Kontingent leer (dann
Rückfall auf die lokale Stimme aus stimmen.md und das Simon in einem Satz sagen).

Kosten: nur die kostenlose Stufe von Gemini. Bezahlte Stufen nie ohne Simons ausdrückliches Wort.
Datenschutz: Der Sprechertext geht an Google (kostenlose Stufe, Google darf die Daten nutzen). Kundennamen und
Personendaten im Sprechertext vorher neutral umschreiben.
Schlüssel: nie im Code. Der Proxy der Cloud-Umgebung setzt ihn ein (Network secret für
generativelanguage.googleapis.com); lokal kommt er aus der Umgebungsvariable GEMINI_API_KEY. Nur Standardbibliothek.
"""

import argparse
import array
import base64
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import wave

BASIS = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
# Je Modell eigenes kostenloses Kontingent; bei 404/429/5xx kommt das nächste. Stand: 10.12.2026 (GET /v1beta/models).
MODELLE = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview",
           "gemini-2.5-flash-preview-tts"]
WEITER = (404, 429, 500, 502, 503)
# Ohne Regieanweisung: Anweisungen wie „Sprich warm: …“ werden teils mitgesprochen (Erfahrung Erklärfilm 12/2026).
STIL = ""
RATE = 24000


class KeinGemini(Exception):
    pass


class FalscherAufruf(Exception):
    pass


def anfrage(text, stimme, stil, modell):
    rumpf = {"contents": [{"parts": [{"text": f"{stil}: {text}" if stil else text}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": stimme}}}}}
    kopf = {"Content-Type": "application/json",
            "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "").strip() or "platzhalter"}
    return urllib.request.Request(BASIS.format(modell), data=json.dumps(rumpf).encode("utf-8"), headers=kopf)


def ton_aus_antwort(daten):
    """Liefert (bytes, mime) aus der Gemini-Antwort; ValueError, wenn kein Ton darin ist."""
    try:
        teil = next(t["inlineData"] for t in daten["candidates"][0]["content"]["parts"] if "inlineData" in t)
    except (KeyError, IndexError, StopIteration, TypeError):
        raise ValueError("Antwort enthält keinen Ton")
    return base64.b64decode(teil["data"]), teil.get("mimeType", "")


def als_wav(roh, mime):
    """Gemini liefert je nach Modell fertiges WAV oder rohes PCM (audio/L16;rate=24000) – immer WAV zurückgeben."""
    if roh[:4] == b"RIFF":
        return roh
    m = re.search(r"rate=(\d+)", mime or "")
    puffer = io.BytesIO()
    with wave.open(puffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(m.group(1)) if m else RATE)
        w.writeframes(roh)
    return puffer.getvalue()


def putzen(wav):
    """Schneidet nur das bekannte Endrauschen ab, das gemini-3.8-flash-tts anhängt: ~170 ms lauter Block (RMS > 3000)
    mit mindestens zwei aufeinanderfolgenden stillen 10-ms-Fenstern darin. Ohne dieses Muster bleibt alles, damit echte
    End-Konsonanten (t, n) nicht verloren gehen. Liefert (wav, geschnitten?)."""
    with wave.open(io.BytesIO(wav)) as w:
        kanaele, breite, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        daten = w.readframes(w.getnframes())
    if kanaele != 1 or breite != 2:
        return wav, False
    werte = array.array("h", daten)
    if sys.byteorder == "big":
        werte.byteswap()
    fenster = rate // 100
    rms = [(sum(x * x for x in werte[i:i + fenster]) / fenster) ** 0.5 for i in range(0, len(werte) - fenster + 1, fenster)]
    schwanz = rms[-20:]
    stille = any(schwanz[i] == 0 and schwanz[i + 1] == 0 for i in range(len(schwanz) - 1))
    if len(rms) < 40 or not stille or sum(1 for x in schwanz if x > 3000) < 10:
        return wav, False
    # Der Block ist ~170 ms lang: von seinem Ende 17 Fenster zurück schneiden, damit lautes Sprachende davor bleibt.
    ende = max(i for i, x in enumerate(rms) if x > 3000) + 1
    j = len(rms) - 20
    while rms[j] < 3000:
        j += 1
    j = max(j, ende - 17)
    puffer = io.BytesIO()
    with wave.open(puffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(daten[:j * fenster * 2])
    return puffer.getvalue(), True


def sprechen(text, stimme, stil, modelle, oeffnen=urllib.request.urlopen):
    letzter = None
    for modell in modelle:
        try:
            with oeffnen(anfrage(text, stimme, stil, modell), timeout=180) as r:
                roh, mime = ton_aus_antwort(json.loads(r.read().decode("utf-8")))
                return putzen(als_wav(roh, mime))[0], modell
        except urllib.error.HTTPError as e:
            letzter = f"{modell}: HTTP {e.code}"
            if e.code in WEITER:
                continue
            if e.code == 400:
                raise FalscherAufruf(f"{letzter} – Stimme, Stil oder Text prüfen")
            raise KeinGemini(letzter)
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            letzter = f"{modell}: {e}"
            continue
    raise KeinGemini(letzter or "kein Modell")


def zeilen(args):
    if args.text:
        return [args.text.strip()]
    with open(args.datei, encoding="utf-8-sig") as f:  # -sig: Windows-Editor setzt eine BOM
        return [z.strip() for z in f if z.strip()]


def main(argv=None, oeffnen=urllib.request.urlopen):
    p = argparse.ArgumentParser(description="Sprecherstimme über Gemini (kostenlose Stufe)")
    q = p.add_mutually_exclusive_group(required=True)
    q.add_argument("--text")
    q.add_argument("--datei")
    p.add_argument("--ausgabe", required=True, help="WAV-Datei (bei --text) oder Ordner (bei --datei)")
    p.add_argument("--stimme", default="Charon", help="Gemini-Stimme, z. B. Charon (ruhig, männlich), Kore (klar, weiblich)")
    p.add_argument("--stil", default=STIL, help="Regieanweisung vor dem Text (Vorsicht: wird teils mitgesprochen)")
    p.add_argument("--modell", help="nur dieses Modell versuchen")
    try:
        args = p.parse_args(argv)
        saetze = zeilen(args)
    except (SystemExit, OSError) as e:
        print(f"Aufruf oder Datei kaputt: {e}", file=sys.stderr)
        return 2
    if not saetze or not all(saetze):
        print("Kein Text.", file=sys.stderr)
        return 2
    modelle = [args.modell] if args.modell else MODELLE
    if args.text:
        ziele = [args.ausgabe]
    else:
        os.makedirs(args.ausgabe, exist_ok=True)
        ziele = [os.path.join(args.ausgabe, f"{i:03d}.wav") for i in range(1, len(saetze) + 1)]
    fertig = []
    for satz, ziel in zip(saetze, ziele):
        try:
            wav, modell = sprechen(satz, args.stimme, args.stil, modelle, oeffnen)
        except FalscherAufruf as e:
            print(f"Aufruf kaputt: {e}", file=sys.stderr)
            return 2
        except KeinGemini as e:
            schon = f" Schon erzeugt: {', '.join(fertig)} – im Rückfall ALLE Sätze neu erzeugen, sonst mischen sich die Stimmen." if fertig else ""
            print(f"KEINE GEMINI-STIMME ({e}) – Rückfall: lokale Stimme nach stimmen.md, Simon kurz Bescheid sagen.{schon}",
                  file=sys.stderr)
            return 3
        os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
        with open(ziel, "wb") as f:
            f.write(wav)
        fertig.append(os.path.basename(ziel))
        print(f"{ziel}  ({modell}, Stimme {args.stimme})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
