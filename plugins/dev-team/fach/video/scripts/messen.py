#!/usr/bin/env python3
"""Misst ein fertiges Video ohne KI: Technik, erstes Bild, Stillstand, neue Information, Lautheit, Untertitel.

Aufruf:  python3 messen.py <video.mp4> [--plattform reel|linkedin|youtube|website] [--format 16:9|9:16|1:1|4:5]
                           [--dauer SEK] [--srt untertitel.srt] [--json ausgabe.json] [--hf-check check.json]
Ausgabe: lesbarer Bericht + JSON mit Messwerten und P0-Liste. Exit 0 = kein P0, 1 = P0 gefunden, 2 = Aufruf/Datei kaputt.
Braucht ffmpeg/ffprobe im PATH und numpy. Verändert nichts.

Schwellen (Herkunft: docs/personal/video-editor/recherche.md; Eichung an den Probelauf-Videos B1–B4):
- Neue Information: Bild verglichen mit dem Bild 1 s davor, 32×18 Graustufen, Änderung > 12 auf mindestens 6 % der
  Fläche. Dünne Deko-Bewegung (laufende Linien) zählt so nicht als Information.
- Längste Strecke ohne neue Information: Mitte ≤ 3 s (sonst Lesepause begründen), Schluss ≤ 2 s; > 4 s ist P0 (F1).
- Bild 0 und Bild bei 1,0 s: Helligkeitsspanne ≥ 30 (sonst einfarbig/leer, P0 F4).
- Lautheit −16…−14 LUFS integriert, True Peak ≤ −1 dBTP; Film > 15 s ohne Ton ist P0 (F5).
- Untertitel: ≤ 20 Zeichen/s, ≤ 2 Zeilen, ≤ 42 Zeichen je Zeile, Standzeit ≥ 0,8 s (Netflix/BBC); kein Block nach
  dem Filmende.
- Bewegung im Abspielen (seit 3.81.3, Simon 11.12.2026: Fassung ruckelte, der Kritiker sah nur Standbilder): Bild für
  Bild in 64×36 Graustufen. Bildsprung = Änderung ≥ 4 (mittlere Abweichung) und ≥ 4× der Umgebung, aber dieselbe
  Szene davor und danach (Korrelation ≥ 0,75; ein echter Schnitt hat ein anderes Motiv). Blitzer = ein einzelnes Bild,
  das von beiden Nachbarn viel stärker abweicht als die Nachbarn voneinander (auch bei bewegtem Hintergrund). P0: jeder Blitzer, ≥ 3 Bildsprünge in 30 s. Geeicht an der ruckelnden 4K-Fassung (7
  Sprünge, bis 5 in 30 s, 8 Blitzer) gegen die freigegebene Fassung (0) und ein 2D-Erklärvideo (3 einzelne Sprünge).
- Technik je Plattform (PLATTFORMEN unten): Seitenverhältnis, kürzere Seite ≥ 1080 px, H.264 in yuv420p (spielt
  überall), konstante Bildrate. Feeds (Reel, LinkedIn) laufen stumm an: ohne --srt ein Hinweis auf Untertitel.
"""

import argparse
import json
import os
import re
import subprocess
import sys

NEU_DIFF, NEU_FLAECHE, W, H, FPS = 12, 0.06, 32, 18, 4
FORMATE = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (1, 1), "4:5": (4, 5)}
# Erlaubte Formate je Plattform (erstes = Standard), Mindestmaß der kürzeren Seite. Stand 12/2026, Herkunft:
# Hilfeseiten der Plattformen (Reels/Shorts/TikTok 9:16 1080×1920; LinkedIn-Feed 1:1, 4:5, 9:16 oder 16:9).
PLATTFORMEN = {
    "reel": {"formate": ["9:16"], "kurz_min": 1080, "feed": True},
    "linkedin": {"formate": ["1:1", "4:5", "9:16", "16:9"], "kurz_min": 1080, "feed": True},
    "youtube": {"formate": ["16:9"], "kurz_min": 1080, "feed": False},
    "website": {"formate": ["16:9"], "kurz_min": 1080, "feed": False},
}


def lauf(befehl):
    return subprocess.run(befehl, capture_output=True, text=True)


def probe(video):
    r = lauf(["ffprobe", "-v", "error", "-show_entries",
              "format=duration:stream=codec_type,codec_name,pix_fmt,width,height,avg_frame_rate,r_frame_rate",
              "-of", "json", video])
    if r.returncode != 0:
        raise SystemExit("ffprobe konnte die Datei nicht lesen: %s" % r.stderr.strip())
    d = json.loads(r.stdout)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = any(s.get("codec_type") == "audio" for s in d.get("streams", []))
    if v is None:
        raise SystemExit("keine Videospur")

    def bruch(x):
        z, n = (x or "0/1").split("/")
        return float(z) / float(n) if float(n) else 0.0
    return {"dauer": float(d["format"]["duration"]), "breite": v["width"], "hoehe": v["height"],
            "fps": round(bruch(v.get("avg_frame_rate")), 3), "fps_nominal": round(bruch(v.get("r_frame_rate")), 3),
            "codec": v.get("codec_name"), "pixelformat": v.get("pix_fmt"), "ton": a}


def graubilder(video, fps, w, h, start=None, anzahl=None):
    import numpy as np
    befehl = ["ffmpeg", "-v", "error"]
    if start is not None:
        befehl += ["-ss", str(start)]
    befehl += ["-i", video, "-vf", "fps=%s,scale=%d:%d:flags=area,format=gray" % (fps, w, h)]
    if anzahl:
        befehl += ["-frames:v", str(anzahl)]
    befehl += ["-f", "rawvideo", "-"]
    p = subprocess.run(befehl, capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w).astype(np.int16)


def bild_spanne(video, zeit):
    a = graubilder(video, 1, 160, 90, start=zeit, anzahl=1)
    if len(a) == 0:
        return None
    return int(a[0].max() - a[0].min())


def neue_information(video, dauer):
    import numpy as np
    a = graubilder(video, FPS, W, H)
    neu = [((np.abs(a[i] - a[i - FPS]) > NEU_DIFF).mean() > NEU_FLAECHE) for i in range(FPS, len(a))]
    strecken, cur = [], 0
    for i, n in enumerate(neu):
        if n:
            if cur:
                strecken.append(((i - cur + FPS) / FPS, cur / FPS))
            cur = 0
        else:
            cur += 1
    if cur:
        strecken.append(((len(neu) - cur + FPS) / FPS, cur / FPS))
    laengste = max(strecken, key=lambda s: s[1], default=(0.0, 0.0))
    schluss = next((s for s in strecken if abs(s[0] + s[1] - dauer) < 0.6), (dauer, 0.0))
    return {"anteil_sekunden_mit_neuer_info": round(float(np.mean(neu)) if neu else 0.0, 2),
            "laengste_strecke_s": round(laengste[1], 2), "laengste_ab_s": round(laengste[0], 2),
            "schluss_halten_s": round(schluss[1], 2),
            "strecken_ueber_3s": [[round(s, 1), round(l, 1)] for s, l in strecken if l > 3]}


def stillstand(video):
    r = lauf(["ffmpeg", "-hide_banner", "-i", video, "-vf", "freezedetect=n=-40dB:d=0.7", "-map", "0:v", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", r.stderr)]
    dauern = [float(x) for x in re.findall(r"freeze_duration: ([0-9.]+)", r.stderr)]
    return [[round(s, 2), round(d, 2)] for s, d in zip(starts, dauern)]


SPRUNG_MIN, SPRUNG_FAKTOR, GLEICHE_SZENE, SPRUNG_FENSTER, SPRUNG_MAX = 4.0, 4.0, 0.75, 30.0, 3


def bewegung(video):
    """Bildsprünge und Einzelbild-Blitzer Bild für Bild (geprüft wird, was beim Abspielen zu sehen ist)."""
    import numpy as np
    r = lauf(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
              "-of", "csv=p=0", video])
    try:
        z, n = r.stdout.strip().split("/")
        fps = float(z) / float(n)
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    b = graubilder(video, fps, 64, 36).astype(np.float32)
    d = np.abs(np.diff(b, axis=0)).mean(axis=(1, 2)) if len(b) > 1 else np.zeros(0)
    spruenge, blitzer, doppel = [], [], 0
    # Blitzer: ein Bild weicht von beiden Nachbarn viel stärker ab als die Nachbarn voneinander (auch bei Eigenbewegung)
    blitzbilder = set()
    for i in range(1, len(b) - 1):
        a_, c_ = d[i - 1], d[i]
        nachbarn = float(np.abs(b[i + 1] - b[i - 1]).mean())
        if min(a_, c_) >= 3.0 and min(a_, c_) >= 1.5 * nachbarn + 2.0:
            blitzbilder.add(i)
            blitzer.append(round(i / fps, 2))
    for t in range(len(d)):
        if t in blitzbilder or t + 1 in blitzbilder:
            continue  # Sprung in einen Blitzer hinein oder aus ihm heraus
        umg = np.concatenate([d[max(0, t - 6):t], d[t + 1:t + 7]])
        if 0 < t < len(d) - 1 and d[t] < 0.02 and d[t - 1] > 0.3 and d[t + 1] > 0.3:
            doppel += 1
        if d[t] < SPRUNG_MIN or d[t] < SPRUNG_FAKTOR * max(float(np.median(umg)) if len(umg) else 0.0, 0.05):
            continue
        a, c = b[t] - b[t].mean(), b[t + 1] - b[t + 1].mean()
        korr = float((a * c).sum() / (np.sqrt((a * a).sum() * (c * c).sum()) + 1e-9))
        if korr >= GLEICHE_SZENE:
            spruenge.append(round((t + 1) / fps, 2))
    return {"spruenge": spruenge, "blitzer": blitzer, "doppelbilder": doppel, "fps": round(fps, 3)}


def bewegung_p0(b):
    p0 = []
    if b["blitzer"]:
        p0.append("F10: %d Einzelbild-Blitzer (ein Bild springt weg und zurück) bei %s s – Ebenen- oder Plattenwechsel "
                  "prüfen" % (len(b["blitzer"]), ", ".join("%.2f" % x for x in b["blitzer"][:8])))
    s = b["spruenge"]
    dicht = max((sum(1 for y in s if x <= y < x + SPRUNG_FENSTER) for x in s), default=0)
    if dicht >= SPRUNG_MAX:
        p0.append("F10: %d Bildsprünge in derselben Szene (bis %d in 30 s) bei %s s – die Fahrt ruckelt; Ebenen nicht "
                  "hart wechseln, durchgehend rendern oder überblenden" % (len(s), dicht, ", ".join("%.2f" % x for x in s[:8])))
    return p0


def lautheit(video):
    r = lauf(["ffmpeg", "-hide_banner", "-i", video, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"])
    i = re.findall(r"I:\s+(-?[0-9.]+|-inf) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[0-9.]+|-inf) dBFS", r.stderr)
    zahl = lambda x: None if x in (None, "-inf") else float(x)
    return {"lufs": zahl(i[-1]) if i else None, "true_peak_dbtp": zahl(p[-1]) if p else None}


def untertitel(srt, filmdauer=None):
    zeit = r"(\d+):(\d+):(\d+)[,.](\d+)"
    sek = lambda m: int(m[0]) * 3600 + int(m[1]) * 60 + int(m[2]) + int(m[3]) / 1000
    bloecke = re.split(r"\n\s*\n", open(srt, encoding="utf-8-sig").read().strip())
    befunde, n = [], 0
    for b in bloecke:
        zeilen = [z for z in b.strip().split("\n") if z.strip()]
        zz = next((i for i, z in enumerate(zeilen) if "-->" in z), None)
        if zz is None:
            continue
        m = re.findall(zeit, zeilen[zz])
        if len(m) < 2:
            continue
        n += 1
        text = [re.sub(r"<[^>]+>|\{[^}]+\}", "", z) for z in zeilen[zz + 1:]]
        dauer = sek(m[1]) - sek(m[0])
        zeichen = sum(len(z) for z in text)
        if dauer < 0.8:
            befunde.append("Block %d steht nur %.2f s (< 0,8 s)" % (n, dauer))
        if dauer > 0 and zeichen / dauer > 20:
            befunde.append("Block %d: %.1f Zeichen/s (> 20)" % (n, zeichen / dauer))
        if filmdauer and sek(m[0]) > filmdauer + 0.5:
            befunde.append("Block %d beginnt nach dem Filmende (%.1f s > %.1f s)" % (n, sek(m[0]), filmdauer))
        if len(text) > 2:
            befunde.append("Block %d: %d Zeilen (> 2)" % (n, len(text)))
        for z in text:
            if len(z) > 42:
                befunde.append("Block %d: Zeile mit %d Zeichen (> 42)" % (n, len(z)))
    return {"bloecke": n, "befunde": befunde}


def technik(m, plattform=None, fmt=None, hinweise=None):
    """P0 zu Seitenverhältnis, Mindestauflösung, Codec und Pixelformat (ohne Bildanalyse, getestet).
    Mit Liste `hinweise` (Material-Schnitt) ist zu kleine Auflösung nur ein Hinweis: Hochskalieren macht nicht scharf."""
    p0 = []
    erlaubt = [fmt] if fmt else (PLATTFORMEN[plattform]["formate"] if plattform else [])
    verh = m["breite"] / m["hoehe"]
    if erlaubt and not any(abs(verh - FORMATE[f][0] / FORMATE[f][1]) <= 0.01 for f in erlaubt):
        p0.append("Format %dx%d passt nicht zu %s" % (m["breite"], m["hoehe"], " oder ".join(erlaubt)))
    if plattform and min(m["breite"], m["hoehe"]) < PLATTFORMEN[plattform]["kurz_min"]:
        text = "Auflösung %dx%d zu klein für %s (kürzere Seite mindestens %d px)" % (
            m["breite"], m["hoehe"], plattform, PLATTFORMEN[plattform]["kurz_min"])
        if hinweise is None:
            p0.append(text)
        else:
            hinweise.append(text + " – gibt das Material nicht mehr her, Originalgröße abgeben und Simon sagen, "
                            "nicht hochskalieren")
    if m.get("pixelformat") and m["pixelformat"] != "yuv420p":
        p0.append("Pixelformat %s spielt nicht überall (yuv420p nötig: -pix_fmt yuv420p)" % m["pixelformat"])
    if m.get("codec") and m["codec"] != "h264":
        p0.append("Video-Codec %s – für Plattformen und Browser H.264 nehmen (-c:v libx264)" % m["codec"])
    return p0


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("video")
    a.add_argument("--plattform", choices=sorted(PLATTFORMEN),
                   help="prüft Seitenverhältnis, Mindestauflösung und Untertitel-Hinweis für diese Plattform")
    a.add_argument("--format", choices=sorted(FORMATE))
    a.add_argument("--dauer", type=float, help="Soll-Dauer in s (Toleranz ±0,5 s)")
    a.add_argument("--srt")
    a.add_argument("--json")
    a.add_argument("--hf-check", help="JSON-Ausgabe von `hyperframes check --json` zum Einrechnen")
    a.add_argument("--nur-geraeusche", action="store_true", help="Film hat bewusst nur einzelne Geräusche, keine Musik, keinen Sprecher: dann zählen Spitzen, nicht −16…−14 LUFS")
    a.add_argument("--art", choices=["komposition", "schnitt"], default="komposition",
                   help="schnitt = Bild stammt aus vorhandenem Material (z. B. Interview vor ruhigem Hintergrund): "
                        "lange Strecken ohne neue Bildinformation sind dann nur ein Hinweis, kein P0")
    arg = a.parse_args()
    if not os.path.exists(arg.video):
        print("Datei nicht gefunden: %s" % arg.video)
        return 2
    try:
        import numpy  # noqa: F401
    except ImportError:
        print("numpy fehlt: pip install numpy")
        return 2

    m = {"datei": os.path.basename(arg.video)}
    m.update(probe(arg.video))
    p0, hinweise = [], []
    p0 += technik(m, arg.plattform, arg.format, hinweise if arg.art == "schnitt" else None)
    if arg.plattform and PLATTFORMEN[arg.plattform]["feed"] and not arg.srt:
        hinweise.append("Feeds laufen stumm an: Gesprochenes als Untertitel einbrennen und mit --srt prüfen")
    if arg.dauer and abs(m["dauer"] - arg.dauer) > 0.5:
        p0.append("Dauer %.2f s statt %.1f s (±0,5)" % (m["dauer"], arg.dauer))
    if abs(m["fps"] - m["fps_nominal"]) > 0.05:
        hinweise.append("Bildrate schwankt (avg %.3f, nominal %.3f) – konstante Bildrate erzwingen" % (m["fps"], m["fps_nominal"]))

    m["bild0_spanne"] = bild_spanne(arg.video, 0)
    m["bild1s_spanne"] = bild_spanne(arg.video, 1.0) if m["dauer"] > 1.2 else None
    if m["bild0_spanne"] is not None and m["bild0_spanne"] < 30:
        p0.append("F4: Bild 0 ist einfarbig/leer (Spanne %d)" % m["bild0_spanne"])
    if m["bild1s_spanne"] is not None and m["bild1s_spanne"] < 30:
        p0.append("F4: Bild bei 1,0 s ist einfarbig/leer (Spanne %d)" % m["bild1s_spanne"])

    m["neue_information"] = neue_information(arg.video, m["dauer"])
    ni = m["neue_information"]
    if ni["laengste_strecke_s"] > 4 and arg.art == "komposition":
        p0.append("F1: %.1f s ohne neue Information ab %.1f s" % (ni["laengste_strecke_s"], ni["laengste_ab_s"]))
    elif ni["laengste_strecke_s"] > 4:
        hinweise.append("F1: %.1f s ohne neue Bildinformation ab %.1f s – bei Material-Schnitt prüfen, ob B-Roll, "
                        "Ausschnittwechsel oder Texteinblendung fehlen" % (ni["laengste_strecke_s"], ni["laengste_ab_s"]))
    elif ni["strecken_ueber_3s"]:
        hinweise.append("F1: Strecken > 3 s ohne neue Information %s – nur als begründete Lesepause" % ni["strecken_ueber_3s"])
    if ni["schluss_halten_s"] > 2:
        hinweise.append("F1: Schlussbild hält %.1f s (Ziel ≤ 2 s)" % ni["schluss_halten_s"])
    m["stillstand_freezedetect"] = stillstand(arg.video)
    m["bewegung"] = bewegung(arg.video)
    p0 += bewegung_p0(m["bewegung"])
    if m["bewegung"]["spruenge"] and not any("Bildsprünge" in x for x in p0):
        hinweise.append("F10: einzelne Bildsprünge bei %s s – ansehen, ob gewollt" % ", ".join("%.2f" % x for x in m["bewegung"]["spruenge"]))

    if m["ton"]:
        m.update(lautheit(arg.video))
        if m["lufs"] is None or m["lufs"] < (-60 if arg.nur_geraeusche else -40):
            if m["dauer"] > 15:
                p0.append("F5: Tonspur praktisch stumm (%s LUFS) bei Film über 15 s" % m["lufs"])
            else:
                hinweise.append("Tonspur stumm – nur in Ordnung, wenn bewusst für stummes Abspielen gebaut")
        else:
            if arg.nur_geraeusche:
                m["nur_geraeusche"] = True
                hinweise.append("Nur einzelne Geräusche: Lautheit %.1f LUFS nicht gewertet" % m["lufs"])
            elif not -16.5 <= m["lufs"] <= -13.5:
                p0.append("F5: Lautheit %.1f LUFS (Ziel −16…−14)" % m["lufs"])
            if m["true_peak_dbtp"] is not None and m["true_peak_dbtp"] > -1.0:
                p0.append("F5: True Peak %.1f dBTP (> −1)" % m["true_peak_dbtp"])
    elif m["dauer"] > 15:
        p0.append("F5: keine Tonspur bei Film über 15 s")
    else:
        hinweise.append("keine Tonspur – nur in Ordnung, wenn bewusst stumm")

    if arg.srt:
        m["untertitel"] = untertitel(arg.srt, m["dauer"])
        p0 += ["F3: " + b for b in m["untertitel"]["befunde"]]
    if arg.hf_check and os.path.exists(arg.hf_check):
        roh = open(arg.hf_check, encoding="utf-8").read()
        for kennung in ("text_below_floor", "line_unread", "first_frame_empty", "dead_stretch", "film_silent"):
            if kennung in roh:
                p0.append("hyperframes check meldet %s" % kennung)

    m["p0"], m["hinweise"] = p0, hinweise
    print("Messung %s: %dx%d, %.2f s, %.2f fps, Ton %s" % (m["datei"], m["breite"], m["hoehe"], m["dauer"], m["fps"],
                                                           "ja" if m["ton"] else "nein"))
    if m.get("lufs") is not None:
        print("  Lautheit %.1f LUFS, True Peak %s dBTP" % (m["lufs"], m.get("true_peak_dbtp")))
    print("  Bild 0 Spanne %s, Bild 1 s Spanne %s" % (m["bild0_spanne"], m["bild1s_spanne"]))
    bw = m["bewegung"]
    print("  Bewegung: %d Bildsprünge, %d Blitzer, %d wiederholte Bilder" % (len(bw["spruenge"]), len(bw["blitzer"]), bw["doppelbilder"]))
    print("  Neue Information in %d %% der Sekunden; längste Strecke ohne: %.1f s ab %.1f s; Schlussbild %.1f s"
          % (ni["anteil_sekunden_mit_neuer_info"] * 100, ni["laengste_strecke_s"], ni["laengste_ab_s"], ni["schluss_halten_s"]))
    for t in p0:
        print("P0: " + t)
    for t in hinweise:
        print("HINWEIS: " + t)
    print("ERGEBNIS: %s" % ("kein P0" if not p0 else "%d P0" % len(p0)))
    if arg.json:
        with open(arg.json, "w", encoding="utf-8") as d:
            json.dump(m, d, ensure_ascii=False, indent=2)
    return 1 if p0 else 0


if __name__ == "__main__":
    sys.exit(main())
