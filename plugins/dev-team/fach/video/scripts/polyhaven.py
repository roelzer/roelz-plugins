#!/usr/bin/env python3
"""Freie 3D-Modelle und HDRIs von Poly Haven (CC0) holen – für Blender-Szenen im Video-, Website- und Design-Skill.

Seit Dev-Team 3.80 ohne Einzelabfrage freigegeben (Simon, 11.12.2026: kostenlose Werkzeuge nutzen). Es wird nur
heruntergeladen, nie hochgeladen. Jede Datei wird gegen die MD5-Summe von Poly Haven geprüft, die Quelle kommt in
LIZENZEN.md (CC0, Nennung freiwillig, aber üblich).

  python3 polyhaven.py suche <wort> [--art models|hdris|textures]
  python3 polyhaven.py modell <id> --ziel <ordner> [--aufloesung 2k] [--lizenzen video/<name>/LIZENZEN.md]
  python3 polyhaven.py hdri <id> --ziel <ordner> [--aufloesung 2k] [--lizenzen …]
  python3 polyhaven.py textur <id> --ziel <ordner> [--aufloesung 2k] [--lizenzen …]   (Farbe, Rauheit, Normalen)
Ergebnis von `modell`: <ziel>/<id>/<id>_<aufl>.gltf samt Texturen (in Blender: bpy.ops.import_scene.gltf(filepath=…)).
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request

API = "https://api.polyhaven.com"
KENNUNG = {"User-Agent": "dev-team-video/1.0"}


def hole_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=KENNUNG), timeout=60) as r:
        return json.load(r)


def sicher(ordner, rel):
    """Pfad aus der Antwort von Poly Haven nur innerhalb des Zielordners zulassen (kein ../, kein absoluter Pfad)."""
    basis = os.path.realpath(ordner)
    ziel = os.path.realpath(os.path.join(basis, rel))
    if os.path.isabs(rel) or not ziel.startswith(basis + os.sep):
        raise SystemExit("Unsicherer Dateipfad in der Antwort von Poly Haven: %r" % rel)
    return ziel


def lade(url, pfad, md5=None):
    if not md5:
        raise SystemExit("Keine Prüfsumme für %s – nicht geladen." % url)
    if not url.startswith("https://dl.polyhaven.org/"):
        raise SystemExit("Fremde Download-Adresse: %s" % url)
    if os.path.exists(pfad) and md5 and hashlib.md5(open(pfad, "rb").read()).hexdigest() == md5:
        return pfad
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=KENNUNG), timeout=300) as r:
        daten = r.read()
    if md5 and hashlib.md5(daten).hexdigest() != md5:
        raise SystemExit("Prüfsumme falsch: %s" % url)
    with open(pfad, "wb") as d:
        d.write(daten)
    return pfad


def dateien_textur(info, wunsch):
    """Farbe, Rauheit und Normalen (OpenGL) als [(url, md5)]; leer, wenn die Kennung keine Textur ist."""
    liste = []
    for karte in ("Diffuse", "Rough", "nor_gl"):
        stufen = info.get(karte) or {}
        if not stufen:
            continue
        aufl = wunsch if wunsch in stufen else sorted(stufen, key=lambda k: int(k.rstrip("k")))[0]
        f = stufen[aufl].get("jpg") or stufen[aufl].get("png")
        if f:
            liste.append((f["url"], f.get("md5")))
    return liste


def dateien_modell(info, aufl):
    """Aus der Antwort von /files/<id> die glTF-Datei und ihre Texturen für eine Auflösung (Liste von (rel, url, md5))."""
    stufen = info.get("gltf") or {}
    if aufl not in stufen:
        aufl = sorted(stufen, key=lambda k: int(k.rstrip("k")))[0] if stufen else None
    if not aufl:
        return None, []
    g = stufen[aufl]["gltf"]
    liste = [(os.path.basename(g["url"]), g["url"], g.get("md5"))]
    for rel, f in (g.get("include") or {}).items():
        liste.append((rel, f["url"], f.get("md5")))
    return aufl, liste


def lizenzzeile(lizenzen, art, ident):
    if not lizenzen:
        return
    zeile = "- %s „%s“ von Poly Haven (polyhaven.com/a/%s), Lizenz CC0\n" % (art, ident, ident)
    alt = open(lizenzen, encoding="utf-8").read() if os.path.exists(lizenzen) else ""
    if zeile not in alt:
        with open(lizenzen, "a", encoding="utf-8") as d:
            d.write(zeile)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("befehl", choices=["suche", "modell", "hdri", "textur"])
    a.add_argument("name")
    a.add_argument("--art", default="models")
    a.add_argument("--ziel", default=".")
    a.add_argument("--aufloesung", default="2k")
    a.add_argument("--lizenzen")
    arg = a.parse_args(argv)
    if arg.befehl == "suche":
        alle = hole_json("%s/assets?type=%s" % (API, arg.art))
        wort = arg.name.lower()
        for ident, d in sorted(alle.items()):
            text = " ".join([ident, d.get("name", "")] + d.get("tags", []) + d.get("categories", [])).lower()
            if wort in text:
                print(ident, "–", d.get("name", ""))
        return 0
    info = hole_json("%s/files/%s" % (API, arg.name))
    if arg.befehl == "modell":
        aufl, liste = dateien_modell(info, arg.aufloesung)
        if not liste:
            raise SystemExit("Kein glTF für %s" % arg.name)
        ordner = os.path.join(arg.ziel, arg.name)
        for rel, url, md5 in liste:
            lade(url, sicher(ordner, rel), md5)
        print(os.path.join(ordner, liste[0][0]))
        lizenzzeile(arg.lizenzen, "3D-Modell", arg.name)
    elif arg.befehl == "textur":
        # Farbe, Rauheit und Normalen (OpenGL) als JPG: <ziel>/<id>/<id>_<karte>_<aufl>.jpg
        liste = dateien_textur(info, arg.aufloesung)
        if not liste:
            raise SystemExit("Keine Texturkarten für %s (ist das eine Textur-Kennung?)" % arg.name)
        for url, md5 in liste:
            print(lade(url, sicher(os.path.join(arg.ziel, arg.name), os.path.basename(url)), md5))
        lizenzzeile(arg.lizenzen, "Textur", arg.name)
    else:
        stufen = info.get("hdri") or {}
        aufl = arg.aufloesung if arg.aufloesung in stufen else sorted(stufen)[0]
        f = stufen[aufl].get("exr") or stufen[aufl].get("hdr")
        print(lade(f["url"], sicher(arg.ziel, os.path.basename(f["url"])), f.get("md5")))
        lizenzzeile(arg.lizenzen, "HDRI", arg.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
