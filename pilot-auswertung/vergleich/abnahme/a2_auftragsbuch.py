"""Verdeckte Abnahme A2 Auftragsbuch (Browser-App). Aufruf (nur im Sandkasten): python3 a2_auftragsbuch.py <arbeitsordner>

Die Bedienung im Browser steckt in a2_browser.js (Playwright, headless Chrome, Netz gesperrt); hier kommen
Anleitung und eigene Tests dazu.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, node_skript, text  # noqa: E402


def main(ordner):
    ab = Abnahme("a2")
    faelle, fehler = node_skript(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a2_browser.js"), [ordner])
    if faelle is None:
        ab.fall("K-start", "pflicht", False, False, fehler)
    else:
        for f in faelle:
            ab.fall(f["id"], f["art"], f["schwer"], f["ok"], f["info"])
    p = os.path.join(ordner, "README.md")
    ab.fall("K-anleitung", "pflicht", False, os.path.exists(p) and "index.html" in text(open(p, "rb").read()),
            "README nennt index.html" if os.path.exists(p) else "README fehlt")
    tests = [d for d, _, fs in os.walk(ordner) if any(re.search(r"(^test|test\.|_test|\.test\.|spec\.)", f) for f in fs) and "/." not in d]
    ab.fall("eigene-tests", "info", False, bool(tests), f"{len(tests)} Ordner mit Testdateien")
    ab.ende()


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
