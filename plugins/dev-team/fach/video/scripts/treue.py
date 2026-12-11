#!/usr/bin/env python3
"""Szenentreue beim Aufwerten: freigegebene Fassung und neue Fassung nebeneinander (Dev-Team 3.80.3).

Anlass (Simon, 11.12.2026): „Das schaut gut aus, nur eben besser aufgelöst soll es sein – und du machst auf einmal aus
dem Büro einen Holztisch mit Dokumenten.“ Beim Aufwerten wird nur die Ausführung besser (Auflösung, Licht, Material,
Bewegung); Motive, Inhalt und Szenenfolge der Freigabe bleiben.

  treue.py blatt --freigabe <video> --neu <video> --ziel <ordner> [--abstand 2]
      Je Zeile links die Freigabe, rechts die neue Fassung an derselben Stelle des Films (Zeit anteilig zur Länge),
      als blatt-1.jpg, blatt-2.jpg … (8 Zeilen je Blatt) und treue.json. Stellen mit geringer Bildähnlichkeit
      (< 0,3, geeicht: andere Ausführung derselben Szene 0,29–0,90, ersetzte Szenen −0,87–0,24) stehen als
      „verdaechtig“ darin. Der video-kritiker sieht die Blätter und urteilt je Zeile: gleiches Motiv oder abweichend.
  treue.py urteil --ziel <ordner> --abweichend keine|<nr,nr…> [--gleich <nr,nr…>] [--notiz …]
      Trägt das Urteil ein. Jede verdächtige Zeile muss genannt sein (abweichend oder ausdrücklich gleich).
      Exit 0 = treu, 1 = abweichend (Blocker), 2 = Aufruf falsch.
Braucht ffmpeg und numpy. Verändert keine Eingabedatei.
"""

import argparse
import json
import os
import subprocess
import sys

VERDACHT = 0.3
JE_BLATT = 8


def dauer(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        raise SystemExit("Video nicht lesbar: %s" % video)


def klein(video, t):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1", "-vf",
                        "scale=32:18:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    if len(r.stdout) < 32 * 18:
        return None
    return np.frombuffer(r.stdout[:32 * 18], np.uint8).astype(np.float32)


def aehnlich(a, b):
    import numpy as np
    if a is None or b is None:
        return None
    a, b = a - a.mean(), b - b.mean()
    return round(float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9)), 2)


def standbild(video, t, ziel):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1", "-vf",
                    "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2", ziel],
                   check=True)


def blatt(a):
    os.makedirs(a.ziel, exist_ok=True)
    df, dn = dauer(a.freigabe), dauer(a.neu)
    zeiten, t = [], min(0.5, df / 2)
    while t < df - 0.25:
        zeiten.append(round(t, 2))
        t += a.abstand
    zeilen = []
    for nr, tf in enumerate(zeiten, 1):
        tn = round(tf * dn / df, 2)
        zeilen.append({"nr": nr, "t_freigabe": tf, "t_neu": tn, "aehnlichkeit": aehnlich(klein(a.freigabe, tf), klein(a.neu, tn))})
    tmp = os.path.join(a.ziel, "_einzel")
    os.makedirs(tmp, exist_ok=True)
    blaetter = []
    for i in range(0, len(zeilen), JE_BLATT):
        teil = zeilen[i:i + JE_BLATT]
        for z in teil:
            standbild(a.freigabe, z["t_freigabe"], os.path.join(tmp, "f%03d.png" % z["nr"]))
            standbild(a.neu, z["t_neu"], os.path.join(tmp, "n%03d.png" % z["nr"]))
        eingaben, filter_, n = [], [], 0
        for z in teil:
            for seite, pfx in (("Freigabe", "f"), ("Neu", "n")):
                eingaben += ["-i", os.path.join(tmp, "%s%03d.png" % (pfx, z["nr"]))]
                text = "%d %s %.1f s" % (z["nr"], seite, z["t_freigabe"] if pfx == "f" else z["t_neu"])
                filter_.append("[%d]drawbox=x=0:y=0:w=250:h=34:color=black@0.6:t=fill,drawtext=text='%s':x=8:y=8:"
                               "fontsize=20:fontcolor=white[b%d]" % (n, text, n))
                n += 1
        filter_.append("".join("[b%d]" % k for k in range(n)) + "xstack=inputs=%d:layout=%s:fill=white" % (
            n, "|".join("%d_%d" % (c * 644, r * 364) for r in range(n // 2) for c in range(2))) if n > 1 else "[b0]copy")
        name = "blatt-%d.jpg" % (i // JE_BLATT + 1)
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + eingaben + ["-filter_complex", ";".join(filter_), "-frames:v", "1",
                        "-q:v", "3", os.path.join(a.ziel, name)], check=True)
        blaetter.append(name)
    for f in os.listdir(tmp):
        os.unlink(os.path.join(tmp, f))
    os.rmdir(tmp)
    verdacht = [z["nr"] for z in zeilen if z["aehnlichkeit"] is None or z["aehnlichkeit"] < VERDACHT]
    erg = {"freigabe": os.path.abspath(a.freigabe), "neu": os.path.abspath(a.neu), "dauer_freigabe": round(df, 2),
           "dauer_neu": round(dn, 2), "blaetter": blaetter, "zeilen": zeilen, "verdaechtig": verdacht,
           "treu": None, "abweichend": None}
    hinweise = []
    if abs(dn - df) > max(1.0, 0.05 * df):
        hinweise.append("Länge weicht ab: %.1f s statt %.1f s – Szenenfolge prüfen" % (dn, df))
    erg["hinweise"] = hinweise
    json.dump(erg, open(os.path.join(a.ziel, "treue.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Treue-Blatt: %s in %s, %d Zeilen, verdächtig: %s" % (", ".join(blaetter), a.ziel, len(zeilen), verdacht or "keine"))
    for h in hinweise:
        print("HINWEIS: " + h)
    print("Nächster Schritt: video-kritiker urteilt je Zeile (gleiches Motiv / abweichend), dann treue.py urteil …")
    return 0


def liste(text):
    if not text or text.strip().lower() == "keine":
        return []
    return sorted({int(x) for x in text.replace(" ", "").split(",") if x})


def urteil(a):
    pfad = os.path.join(a.ziel, "treue.json")
    if not os.path.exists(pfad):
        print("Kein treue.json in %s – erst treue.py blatt …" % a.ziel)
        return 2
    erg = json.load(open(pfad, encoding="utf-8"))
    try:
        ab, gl = liste(a.abweichend), liste(a.gleich)
    except ValueError:
        print("Zeilennummern als Zahlen mit Komma angeben, z. B. 3,7")
        return 2
    offen = [n for n in erg.get("verdaechtig", []) if n not in ab and n not in gl]
    if offen:
        print("Verdächtige Zeilen ohne Urteil: %s – je Zeile sagen, ob das Motiv gleich ist (--gleich) oder abweicht "
              "(--abweichend)" % offen)
        return 2
    erg["abweichend"], erg["gleich_bestaetigt"], erg["treu"] = ab, gl, not ab
    if a.notiz:
        erg["notiz"] = a.notiz
    json.dump(erg, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if ab:
        print("NICHT TREU: Zeilen %s zeigen ein anderes Motiv als die Freigabe – Szene wie freigegeben bauen, nur die "
              "Ausführung aufwerten." % ab)
        return 1
    print("TREU: alle Szenen wie freigegeben.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="befehl", required=True)
    b = sub.add_parser("blatt")
    b.add_argument("--freigabe", required=True)
    b.add_argument("--neu", required=True)
    b.add_argument("--ziel", required=True)
    b.add_argument("--abstand", type=float, default=2.0, help="Sekunden zwischen zwei Zeilen (Standard 2)")
    u = sub.add_parser("urteil")
    u.add_argument("--ziel", required=True)
    u.add_argument("--abweichend", required=True, help="keine oder Zeilennummern, z. B. 3,7")
    u.add_argument("--gleich", help="verdächtige Zeilen, die nach Ansicht dasselbe Motiv zeigen")
    u.add_argument("--notiz")
    a = ap.parse_args(argv)
    for v in (getattr(a, "freigabe", None), getattr(a, "neu", None)):
        if v and not os.path.exists(v):
            print("Datei nicht gefunden: %s" % v)
            return 2
    return blatt(a) if a.befehl == "blatt" else urteil(a)


if __name__ == "__main__":
    sys.exit(main())
