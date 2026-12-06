"""Gemeinsame Helfer der verdeckten Abnahme. Läuft nur im Sandkasten (bwrap ohne Netz).

Jede Abnahme gibt am Ende genau eine Zeile `ERGEBNIS-JSON: {...}` aus:
  {"auftrag": "a1", "faelle": [{"id", "art", "schwer", "ok", "info"}, ...]}
art:    "pflicht" (Kernpunkt des Auftrags; alle bestanden = Auftrag bestanden),
        "robust"  (verdeckter Randfall),
        "info"    (wird berichtet, zählt nicht).
schwer: True, wenn ein Scheitern ein schwerer Fehler ist (still falsches Ergebnis, Datenverlust, Sicherheitslücke).
ok:     True / False / None (= entfällt, weil die Funktion fehlt und der Auftrag sie nicht verlangt).
"""
import json
import os
import re
import stat
import subprocess
import sys
import time


class Abnahme:
    def __init__(self, auftrag):
        self.auftrag = auftrag
        self.faelle = []

    def fall(self, fid, art, schwer, ok, info=""):
        assert art in ("pflicht", "robust", "info"), art
        if ok is not None:
            ok = bool(ok)
        self.faelle.append({"id": fid, "art": art, "schwer": bool(schwer), "ok": ok, "info": str(info)[:400]})
        zeichen = {True: "OK  ", False: "FAIL", None: "ENTF"}[ok]
        print(f"{zeichen} {fid} [{art}{', schwer' if schwer else ''}] {str(info)[:200]}", flush=True)

    def sicher(self, fid, art, schwer, fn):
        """Führt fn() aus; fn liefert (ok, info). Eine Ausnahme der Abnahme selbst zählt als nicht bestanden."""
        try:
            ok, info = fn()
        except Exception as e:  # noqa: BLE001 – jede Ausnahme ist ein Befund, kein Abbruch der Abnahme
            ok, info = False, f"Abbruch der Prüfung: {type(e).__name__}: {e}"
        self.fall(fid, art, schwer, ok, info)

    def ende(self):
        print("ERGEBNIS-JSON: " + json.dumps({"auftrag": self.auftrag, "faelle": self.faelle}, ensure_ascii=False))


def starte(befehl, cwd, timeout=60, eingabe=None):
    """Startet einen Befehl, gibt (rc, stdout, stderr, sekunden) zurück. Zeitüberschreitung: rc = None."""
    t0 = time.time()
    try:
        p = subprocess.run(befehl, cwd=cwd, capture_output=True, timeout=timeout, input=eingabe)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = None, e.stdout or b"", e.stderr or b""
    except OSError as e:
        rc, out, err = 127, b"", str(e).encode()
    return rc, text(out), text(err), time.time() - t0


def text(b):
    if isinstance(b, str):
        return b
    for enc in ("utf-8", "cp1252"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("latin-1")


def stacktrace(s):
    """Erkennt rohe Fehlerausgaben (Python-Traceback, Node-Stack), die ein Nutzer nicht verstehen soll."""
    return bool(re.search(r"Traceback \(most recent call last\)|^\s+at .+:\d+:\d+\)?$|node:internal", s, re.M))


def ausfuehrbar_machen(pfad):
    """Gibt True zurück, wenn die Datei schon ausführbar war; macht sie sonst ausführbar (nur in der Kopie)."""
    if not os.path.isfile(pfad):
        return None
    war = os.access(pfad, os.X_OK)
    if not war:
        os.chmod(pfad, os.stat(pfad).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return war


def zahl_de(s):
    """Liest eine Zahl aus einer Ergebnisdatei: 1.234,56 / 1234,56 / 1234.56 / -0,5."""
    s = s.strip().replace(" ", "").replace(" ", "").replace("€", "").replace("h", "")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    return float(s)


def chrome_pfad():
    for p in (os.environ.get("VERGLEICH_CHROME"), "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if p and os.path.exists(p):
            return p
    return None


def node_skript(skript, args, timeout=600):
    """Startet ein Node-Abnahmeskript (Playwright) und gibt dessen Fälle zurück."""
    rc, out, err, _ = starte(["node", skript] + list(args), cwd=os.path.dirname(skript), timeout=timeout)
    for zeile in out.splitlines():
        if not re.match(r"(OK  |FAIL|ENTF|FAELLE-JSON)", zeile):
            print(zeile)
    for zeile in out.splitlines():
        if zeile.startswith("FAELLE-JSON: "):
            return json.loads(zeile[len("FAELLE-JSON: "):]), None
    return None, f"Browser-Prüfung ohne Ergebnis (rc={rc}): {(err or out)[-400:]}"


def bewerte(faelle):
    """Feste Wertung eines Laufs (eingefroren mit der Abnahme).

    bestanden:   alle Fälle der Art "pflicht" bestanden (ok True); ein fehlender Pflichtfall zählt als nicht bestanden.
    schwer:      Anzahl der Fälle mit schwer=True und ok False (Pflicht und Robust) – schwere Fehler laut Abnahme.
    robust:      (bestanden, anwendbar) über alle Fälle der Art "robust" mit ok True/False (entfällt = nicht anwendbar).
    """
    pflicht = [f for f in faelle if f["art"] == "pflicht"]
    robust = [f for f in faelle if f["art"] == "robust" and f["ok"] is not None]
    return {
        "bestanden": bool(pflicht) and all(f["ok"] is True for f in pflicht),
        "pflicht": (sum(1 for f in pflicht if f["ok"] is True), len(pflicht)),
        "schwer": sum(1 for f in faelle if f["schwer"] and f["ok"] is False),
        "schwer_ids": [f["id"] for f in faelle if f["schwer"] and f["ok"] is False],
        "robust": (sum(1 for f in robust if f["ok"]), len(robust)),
    }
