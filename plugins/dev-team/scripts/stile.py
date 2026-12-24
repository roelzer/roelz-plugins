#!/usr/bin/env python3
"""Fertige Stile für den Design-Skill (wissen/design/stile/): nehmen statt erfinden.

  stile.py liste
  stile.py holen <ordner> tafel piste …              stil-<name>.css samt Schriften (lokal, freie Lizenz) in den Ordner
  stile.py richtungen <ordner>/seite.html tafel …    dieselbe Seite in jedem Stil: <ordner>/a.html, b.html, c.html …

Die Seite bindet einen Stil mit <link rel="stylesheet" href="stil-<name>.css"> ein und benutzt nur dessen Namen
(--grund, --text, --leise, --linie, --akzent, .held, .flaeche, .knopf, .zahl, .meldung), dann passt jeder Stil.
"""
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
STILE = HIER.parent / "wissen" / "design" / "stile"
LINK = re.compile(r"stil-[a-z]+\.css")


def namen():
    return sorted(p.stem for p in STILE.glob("[a-z]*.css"))


def schriften(stil):
    kopf = (STILE / f"{stil}.css").read_text("utf-8").splitlines()[0]
    return [s.strip() for s in re.search(r"Schriften: (.+?) ·", kopf).group(1).split(",")]


def holen(ziel, stile):
    sys.path.insert(0, str(HIER))
    from holen import schrift
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    basis, fertig, fehler = (STILE / "_basis.css").read_text("utf-8"), {}, 0
    for stil in stile:
        text = (STILE / f"{stil}.css").read_text("utf-8")
        for name in schriften(stil):
            if name not in fertig:
                fertig[name] = schrift(name, ziel)
                if fertig[name].get("fehler"):
                    fehler += 1
                    print("fehlt:", fertig[name]["fehler"], "– es gilt die Ersatzschrift")
        css = [z.replace("url('", "url('schriften/") for n in schriften(stil) for z in fertig[n].get("css", [])]
        (ziel / f"stil-{stil}.css").write_text("\n".join([*css, basis, text]), "utf-8")
        print(f"da: {ziel}/stil-{stil}.css")
    (ziel / "stile-quellen.md").write_text("\n".join(
        ["- Stile nach Hallmark, github.com/Nutlope/hallmark, MIT", *(f["quelle"] for f in fertig.values() if "quelle" in f)]) + "\n", "utf-8")
    (ziel / "LIZENZ-hallmark.txt").write_text((STILE / "LIZENZ-hallmark.txt").read_text("utf-8"), "utf-8")
    return 1 if fehler else 0


def richtungen(seite, stile):
    seite = Path(seite)
    text = seite.read_text("utf-8")
    if not LINK.search(text):
        print(f"{seite} bindet keinen Stil ein (stil-<name>.css)")
        return 2
    code = holen(seite.parent, stile)
    for buchstabe, stil in zip("abcdefghijkl", stile):
        (seite.parent / f"{buchstabe}.html").write_text(LINK.sub(f"stil-{stil}.css", text), "utf-8")
        print(f"{buchstabe}.html = {stil}")
    return code


def main(a):
    if a[:1] == ["liste"]:
        for n in namen():
            print(f"{n}: {', '.join(schriften(n))}")
        return 0
    if len(a) < 3 or a[0] not in ("holen", "richtungen"):
        print(__doc__)
        return 2
    falsch = [s for s in a[2:] if s not in namen()]
    if falsch:
        print(f"Unbekannter Stil: {', '.join(falsch)}. Es gibt: {', '.join(namen())}")
        return 2
    return (holen if a[0] == "holen" else richtungen)(a[1], a[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
