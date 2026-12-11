#!/usr/bin/env python3
"""Blindvergleich gegen den Maßstab (wissen/3d-modelle.md, Abschnitt 5) und Bauweise-Prüfung für 3D im Video.

Anlass (Simon, 11.12.2026): selbst gebaute, ganz schlichte 3D-Modelle gingen als fertiges Firmenvideo raus, weit unter
der früheren Produktvorstellung. Text-Regeln allein greifen nicht, darum diese Prüfung mit Datei-Nachweis.

  massstab.py blatt --kandidat <bild|video> [...] --massstab <ordner> --ziel <ordner> [--anzahl 3]
      Vergleichsblatt blatt.jpg: je Zeile links A, rechts B; welche Seite der Kandidat ist, entscheidet der Zufall.
      Die Zuordnung steht nur als Prüfsumme in schluessel.json. Der Kritiker bekommt nur blatt.jpg.
  massstab.py urteil --ziel <ordner> --besser A|B|gleich --detail A|B|gleich --kontur … --material … --licht …
      Trägt das Urteil des Kritikers ein, löst A/B auf und schreibt massstab.json (erreicht: true/false).
  massstab.py bauweise <ordner> [--json datei]
      Liest die Quellen eines Films (html/js/mjs/py) und meldet P0, wenn 3D nur aus nackten Grundformen besteht
      (kein geladenes Modell, keine Fasen, kein physikalisches Material, keine Umgebung). Exit 1 bei P0.
Braucht ffmpeg. Verändert keine Eingabedatei.
"""

import argparse
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time

BILD = re.compile(r"\.(png|jpe?g|webp)$", re.I)
VIDEO = re.compile(r"\.(mp4|mov|m4v|mkv|webm)$", re.I)
PUNKTE = ("detail", "kontur", "material", "licht")
WAHL = ("A", "B", "gleich")


def _ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + list(args), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ffmpeg-Fehler: " + r.stderr.strip()[:300])


def _dauer(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def _bilder(pfade, anzahl, arbeit, praefix):
    """Bilder sammeln: Ordner → enthaltene Bilder, Video → gleichmäßig verteilte Standbilder."""
    liste = []
    for p in pfade:
        if os.path.isdir(p):
            liste += sorted(os.path.join(p, n) for n in os.listdir(p) if BILD.search(n))
        elif BILD.search(p) and os.path.isfile(p):
            liste.append(p)
        elif VIDEO.search(p) and os.path.isfile(p):
            d = _dauer(p)
            for i in range(anzahl):
                t = d * (i + 1) / (anzahl + 1)
                ziel = os.path.join(arbeit, "%s_%s_%d.png" % (praefix, os.path.basename(p), i))
                _ff("-ss", "%.3f" % t, "-i", p, "-frames:v", "1", ziel)
                liste.append(ziel)
    if not liste:
        raise SystemExit("Keine Bilder gefunden in: %s" % ", ".join(pfade))
    if len(liste) > anzahl:  # gleichmäßig ausdünnen
        schritt = len(liste) / anzahl
        liste = [liste[int(i * schritt)] for i in range(anzahl)]
    return liste


def _pruefsumme(salz, seite):
    return hashlib.sha256((salz + ":kandidat=" + seite).encode()).hexdigest()


def blatt(args):
    os.makedirs(args.ziel, exist_ok=True)
    arbeit = os.path.join(args.ziel, "_einzel")
    os.makedirs(arbeit, exist_ok=True)
    kand = _bilder(args.kandidat, args.anzahl, arbeit, "k")
    mass = _bilder([args.massstab], args.anzahl, arbeit, "m")
    n = min(len(kand), len(mass))
    seite = "A" if secrets.randbelow(2) == 0 else "B"
    links, rechts = (kand, mass) if seite == "A" else (mass, kand)
    # Gleiche Schärfe für beide Seiten: alles erst auf die kleinste Breite bringen, sonst verrät die Auflösung die Seite.
    breiten = []
    for b in links[:n] + rechts[:n]:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                            "-of", "csv=p=0", b], capture_output=True, text=True)
        try:
            breiten.append(int(r.stdout.strip().split(",")[0]))
        except ValueError:
            pass
    klein = min(breiten + [960])
    eingaben, filter_, zeilen = [], [], []
    for i in range(n):
        for j, b in enumerate((links[i], rechts[i])):
            eingaben += ["-i", b]
            k = 2 * i + j
            filter_.append("[%d:v]scale=%d:-2,scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:"
                           "color=0x202020[v%d]" % (k, klein, k))
        filter_.append("[v%d][v%d]hstack=inputs=2[z%d]" % (2 * i, 2 * i + 1, i))
        zeilen.append("[z%d]" % i)
    if n > 1:
        filter_.append("%svstack=inputs=%d[aus]" % ("".join(zeilen), n))
    else:
        filter_.append("[z0]copy[aus]")
    ziel = os.path.join(args.ziel, "blatt.jpg")
    _ff(*eingaben, "-filter_complex", ";".join(filter_), "-map", "[aus]", "-frames:v", "1", "-q:v", "3", ziel)
    salz = secrets.token_hex(16)
    with open(os.path.join(args.ziel, "schluessel.json"), "w", encoding="utf-8") as f:
        json.dump({"salz": salz, "pruefsumme": _pruefsumme(salz, seite), "zeilen": n,
                   "hinweis": "Links ist A, rechts ist B. Dem Kritiker nur blatt.jpg geben, diese Datei nicht."}, f)
    print("Vergleichsblatt: %s (%d Zeilen, links A, rechts B). Nur dieses Bild an den video-kritiker geben." % (ziel, n))
    return 0


def urteil(args):
    with open(os.path.join(args.ziel, "schluessel.json"), encoding="utf-8") as f:
        s = json.load(f)
    seite = next((x for x in "AB" if _pruefsumme(s["salz"], x) == s["pruefsumme"]), None)
    if not seite:
        raise SystemExit("schluessel.json ist beschädigt – Blatt neu bauen.")

    def wer(w):
        return "gleich" if w == "gleich" else ("kandidat" if w == seite else "massstab")

    punkte = {p: wer(getattr(args, p)) for p in PUNKTE}
    gesamt = wer(args.besser)
    erreicht = gesamt != "massstab" and punkte["detail"] != "massstab" and punkte["kontur"] != "massstab"
    ergebnis = {"erreicht": erreicht, "gesamt": gesamt, "punkte": punkte, "kandidat_seite": seite,
                "zeit": time.strftime("%Y-%m-%dT%H:%M:%S"), "notiz": args.notiz or ""}
    with open(os.path.join(args.ziel, "massstab.json"), "w", encoding="utf-8") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1)
    verloren = [p for p, w in punkte.items() if w == "massstab"]
    print("Maßstab %s. Kandidat war Seite %s. Gesamt: %s.%s" % (
        "ERREICHT" if erreicht else "NICHT ERREICHT", seite, gesamt,
        (" Schwächer bei: " + ", ".join(verloren)) if verloren else ""))
    return 0 if erreicht else 1


# ---- Bauweise: nackte Grundformen erkennen -------------------------------------------------------------------------
GRUNDFORM = re.compile(r"\b(BoxGeometry|CylinderGeometry|SphereGeometry|ConeGeometry|PlaneGeometry|TorusGeometry"
                       r"|primitive_(cube|cylinder|uv_sphere|cone|plane|torus)_add)\b")
MODELL = re.compile(r"GLTFLoader|OBJLoader|FBXLoader|STLLoader|import_scene\.gltf|wm\.(stl|obj)_import|\.glb\b|\.gltf\b"
                    r"|\.blend\b|\.step\b|\.stp\b")
FASE = re.compile(r"bevelEnabled\s*:\s*true|RoundedBoxGeometry|LatheGeometry|ExtrudeGeometry|modifiers\.new\([^)]*BEVEL"
                  r"|bevel_?(width|segments)|BevelModifier", re.I)
MATERIAL = re.compile(r"MeshPhysicalMaterial|MeshStandardMaterial|Principled BSDF|ShaderNodeBsdfPrincipled", re.I)
UMGEBUNG = re.compile(r"RoomEnvironment|PMREMGenerator|RGBELoader|HDRLoader|\.hdr\b|\.exr\b|ShaderNodeTexEnvironment",
                      re.I)
LICHT = re.compile(r"\b(DirectionalLight|SpotLight|PointLight|RectAreaLight)\b|light_add|bpy\.data\.lights\.new")
QUELLE = re.compile(r"\.(html?|m?js|ts|py)$", re.I)
NIE = {"node_modules", ".git", ".hyperframes", "frames", "_einzel"}


def bauweise_pruefen(ordner):
    text = []
    for wurzel, dirs, dateien in os.walk(ordner):
        dirs[:] = [d for d in dirs if d not in NIE]
        for n in dateien:
            if QUELLE.search(n) and not n.endswith(".min.js"):
                try:
                    with open(os.path.join(wurzel, n), encoding="utf-8", errors="ignore") as f:
                        text.append(f.read(400_000))
                except OSError:
                    pass
            elif re.search(r"\.(glb|gltf|blend)$", n, re.I):
                text.append(n)
    t = "\n".join(text)
    ist_3d = bool(GRUNDFORM.search(t) or MODELL.search(t) or re.search(r"from ['\"]three['\"]|THREE\.|import bpy", t))
    werte = {
        "ist_3d": ist_3d,
        "grundformen": len(GRUNDFORM.findall(t)),
        "modell_geladen": bool(MODELL.search(t)),
        "fasen": bool(FASE.search(t)),
        "physikalisches_material": bool(MATERIAL.search(t)),
        "umgebungslicht": bool(UMGEBUNG.search(t)),
        "lichter": len(LICHT.findall(t)),
    }
    p0, p1 = [], []
    if ist_3d and not werte["modell_geladen"]:
        if not werte["fasen"]:
            p0.append("3D nur aus nackten Grundformen ohne Fasen – keine Kontur möglich (3d-modelle.md, 2 und 3).")
        if werte["grundformen"] < 12:
            p1.append("Weniger als 12 Teile im selbst gebauten Modell (gefunden: %d) – zu schlicht (3d-modelle.md, 3)."
                      % werte["grundformen"])
    if ist_3d and not werte["physikalisches_material"]:
        p0.append("Kein physikalisches Material (MeshPhysical/Standard bzw. Principled BSDF).")
    if ist_3d and not werte["umgebungslicht"]:
        p1.append("Keine Studio-Umgebung (HDRI/RoomEnvironment) – Metall und Glas wirken stumpf.")
    if ist_3d and werte["lichter"] < 2:
        p1.append("Weniger als zwei gerichtete Lichter – Führungs- und Kantenlicht fehlen.")
    return {"werte": werte, "p0": p0, "p1": p1}


def bauweise(args):
    erg = bauweise_pruefen(args.ordner)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(erg, f, ensure_ascii=False, indent=1)
    if not erg["werte"]["ist_3d"]:
        print("Kein 3D in den Quellen gefunden.")
        return 0
    for z in erg["p0"]:
        print("P0 " + z)
    for z in erg["p1"]:
        print("P1 " + z)
    if not erg["p0"] and not erg["p1"]:
        print("Bauweise ohne Befund (ersetzt nicht den Blindvergleich).")
    return 1 if erg["p0"] else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="befehl", required=True)
    b = sub.add_parser("blatt")
    b.add_argument("--kandidat", nargs="+", required=True)
    b.add_argument("--massstab", required=True)
    b.add_argument("--ziel", required=True)
    b.add_argument("--anzahl", type=int, default=3)
    u = sub.add_parser("urteil")
    u.add_argument("--ziel", required=True)
    u.add_argument("--besser", choices=WAHL, required=True)
    for p in PUNKTE:
        u.add_argument("--" + p, choices=WAHL, required=True)
    u.add_argument("--notiz")
    w = sub.add_parser("bauweise")
    w.add_argument("ordner")
    w.add_argument("--json")
    a = ap.parse_args(argv)
    return {"blatt": blatt, "urteil": urteil, "bauweise": bauweise}[a.befehl](a)


if __name__ == "__main__":
    sys.exit(main())
