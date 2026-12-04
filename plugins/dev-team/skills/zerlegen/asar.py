#!/usr/bin/env python3
"""Electron-Archiv (app.asar) ohne npm auflisten oder entpacken. Nur Standardbibliothek, führt nichts aus.

  python3 -I asar.py list    APP.asar
  python3 -I asar.py grep    APP.asar REGEX [BREITE]   # Ausschnitte um jeden Treffer, ohne zu entpacken
  python3 -I asar.py dump    APP.asar [MAX_BYTES]     # alle Textdateien (je höchstens MAX_BYTES, Standard 4000)
  python3 -I asar.py extract APP.asar ZIELORDNER

Dateien mit "unpacked": true liegen daneben in APP.asar.unpacked/. Pfade mit ".." oder absolute Pfade
im Archiv werden abgelehnt (Schutz vor Schreiben außerhalb des Zielordners).
"""
import json
import os
import re
import struct
import sys


def kopf(f):
    """Liest den JSON-Kopf; liefert (baum, beginn_der_daten)."""
    groesse_pickle = f.read(8)
    if len(groesse_pickle) < 8:
        raise SystemExit("keine asar-Datei (zu kurz)")
    _, kopf_groesse = struct.unpack("<II", groesse_pickle)
    roh = f.read(kopf_groesse)
    laenge = struct.unpack("<I", roh[4:8])[0]
    return json.loads(roh[8:8 + laenge].decode("utf-8")), 8 + kopf_groesse


def eintraege(knoten, pfad=""):
    for name, kind in knoten.get("files", {}).items():
        teil = pfad + "/" + name if pfad else name
        if "files" in kind:
            yield from eintraege(kind, teil)
        else:
            yield teil, kind


def sicher(ziel, teil):
    voll = os.path.realpath(os.path.join(ziel, teil))
    if os.path.isabs(teil) or not voll.startswith(os.path.realpath(ziel) + os.sep):
        raise SystemExit("unsicherer Pfad im Archiv abgelehnt: %r" % teil)
    return voll


def lesen(f, beginn, info):
    f.seek(beginn + int(info["offset"]))
    return f.read(int(info["size"]))


def main(argv):
    modi = {"list": 3, "grep": 4, "dump": 3, "extract": 4}
    if len(argv) < 3 or argv[1] not in modi or len(argv) < modi[argv[1]]:
        raise SystemExit(__doc__)
    with open(argv[2], "rb") as f:
        baum, beginn = kopf(f)
        for teil, info in eintraege(baum):
            if argv[1] in ("grep", "dump"):
                if info.get("unpacked") or "link" in info or "/node_modules/" in "/" + teil:
                    continue
                roh = lesen(f, beginn, info)
                if b"\0" in roh[:2000]:
                    continue  # binär: über die native Zeile im Skill
                text = roh.decode("utf-8", "replace")
                if argv[1] == "dump":
                    grenze = int(argv[3]) if len(argv) > 3 else 4000
                    print("===== %s (%d Bytes)%s" % (teil, len(roh), " – gekürzt" if len(text) > grenze else ""))
                    print(text[:grenze])
                    continue
                breite = int(argv[4]) if len(argv) > 4 else 160
                for treffer in re.finditer(argv[3], text):
                    a, b = max(0, treffer.start() - breite), treffer.end() + breite
                    zeile = text.count("\n", 0, treffer.start()) + 1
                    print("%s:%d:%d: %s" % (teil, zeile, treffer.start(), text[a:b].replace("\n", " ")))
                continue
            merk = " (unpacked)" if info.get("unpacked") else (" -> " + info["link"] if "link" in info else "")
            if argv[1] == "list":
                print("%8s  %s%s" % (info.get("size", ""), teil, merk))
                continue
            if info.get("unpacked") or "link" in info:
                print("übersprungen%s: %s" % (merk, teil))
                continue
            voll = sicher(argv[3], teil)
            os.makedirs(os.path.dirname(voll), exist_ok=True)
            with open(voll, "wb") as aus:
                aus.write(lesen(f, beginn, info))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
