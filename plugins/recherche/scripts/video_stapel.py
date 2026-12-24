#!/usr/bin/env python3
"""Viele Videos nacheinander ansehen: Links aus dem Chat oder die Export-Datei von Instagram ("Gespeichert").

Aufruf:
  python3 video_stapel.py <zielordner> <link-oder-datei> [...] [--max 25] [--pause 20] [--nur-liste] [--fehler-nochmal]
                          [--behalten] [weitere für video_ansehen.py: --bilder, --modell, --sprache, --ohne-ton]

- Quellen: Links, Textdateien, JSON/HTML oder die ZIP-Datei aus dem Export. Aus einer ZIP werden nur die Dateien
  mit gespeicherten Beiträgen gelesen, nie Nachrichten oder andere private Teile.
- Jedes Video bekommt einen Ordner mit bericht.md und blatt.jpg (Arbeit macht video_ansehen.py).
  Bilderbeiträge von Instagram bekommen bericht.md und blatt_1.jpg … (insta_bilder.py).
- Der Stand liegt in stapel.json. Derselbe Aufruf macht dort weiter und wiederholt nichts Fertiges.
- Zwischen zwei Videos liegt eine Pause. Bremst die Seite (429), wartet das Skript zweimal und stellt den
  Link ans Ende; beim zweiten gebremsten Link hintereinander hört es auf. Nach drei Läufen gilt er als nicht ladbar.
- Fehlt ein Werkzeug oder das Netz, bricht es ab und lässt alles offen.
- Ohne Anmeldung, ohne Cookies: private und gelöschte Videos werden übersprungen und in der Übersicht genannt.
Ergebnis: uebersicht.md. Rückgabe 0 = alles abgearbeitet, 3 = Werkzeug oder Netz fehlt, 4 = es ist noch etwas offen, 2 = falsche Eingabe.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import time
import zipfile

ANSEHEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_ansehen.py")
BILDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "insta_bilder.py")
MAX_DATEI = 50 * 1024 * 1024
LINK = re.compile(
    r"https?://(?:www\.|m\.)?instagram\.com/(?:(?!share/)[\w.]+/)?(?P<art>reels?|p|tv)/(?P<ig>[\w-]+)"
    r"|https?://(?:www\.|m\.)?instagram\.com/share/(?:(?:reel|p)/)?(?P<teilen>[\w-]+)"
    r"|https?://(?:www\.|m\.)?tiktok\.com/@(?P<tkname>[\w.-]+)/video/(?P<tk>\d+)"
    r"|https?://(?P<tkkurz>vm|vt)\.tiktok\.com/(?P<tkk>\w+)", re.I)
BREMSE = re.compile(r"\b429\b|too many requests|rate.?limit", re.I)
UMGEBUNG = re.compile(r"(ffmpeg|yt-dlp) fehlt|failed to resolve|name resolution|getaddrinfo|network is unreachable|"
                      r"unable to connect to proxy|connection refused", re.I)
KEIN_VIDEO = re.compile(r"no video in this post|there is no video|no video formats", re.I)


def links_aus_text(text):
    """[(kennung, link)] in Reihenfolge, ohne Doppelte und ohne Anhängsel wie ?igsh= (verrät, wer geteilt hat)."""
    text = html.unescape(text.replace("\\/", "/"))
    raus = {}
    for m in LINK.finditer(text):
        if m["ig"]:
            art = "p" if m["art"].lower() == "p" else "reel"
            raus.setdefault("ig-" + m["ig"], f"https://www.instagram.com/{art}/{m['ig']}/")
        elif m["teilen"]:
            raus.setdefault("igs-" + m["teilen"], m[0] + "/")
        elif m["tk"]:
            raus.setdefault("tt-" + m["tk"], f"https://www.tiktok.com/@{m['tkname']}/video/{m['tk']}")
        else:
            raus.setdefault("tt-" + m["tkk"], m[0] + "/")
    return list(raus.items())


def text_aus_quelle(quelle):
    if re.match(r"https?://", quelle):
        return quelle
    if not os.path.isfile(quelle):
        raise ValueError(f"Datei nicht gefunden: {quelle}")
    if zipfile.is_zipfile(quelle):
        teile = []
        with zipfile.ZipFile(quelle) as z:
            for i in z.infolist():
                if re.search(r"(^|/)saved_[^/]*\.(json|html)$", i.filename, re.I) and i.file_size <= MAX_DATEI:
                    teile.append(z.read(i).decode("utf-8", "replace"))
        if not teile:
            raise ValueError("In der ZIP sind keine gespeicherten Beiträge. Beim Export „Gespeichert“ auswählen.")
        return "\n".join(teile)
    if os.path.getsize(quelle) > MAX_DATEI:
        raise ValueError(f"Datei zu groß für eine Linkliste: {quelle}")
    with open(quelle, encoding="utf-8", errors="replace") as f:
        return f.read()


def ansehen(link, ordner, schalter):
    """Ein Video auswerten. Gibt (stand, hinweis) zurück; stand: fertig, bremse, umgebung, kein_video, fehler."""
    try:
        erg = subprocess.run([sys.executable, ANSEHEN, link, ordner, *schalter],
                             capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        return "fehler", "Zeit überschritten"
    if erg.returncode == 0:
        return "fertig", ""
    zeilen = [z for z in (erg.stdout + "\n" + erg.stderr).splitlines() if z.strip()]
    meldung = " ".join(zeilen)
    if UMGEBUNG.search(meldung):
        return "umgebung", meldung[:300]
    if BREMSE.search(meldung):
        return "bremse", "Seite bremst (429)"
    if KEIN_VIDEO.search(meldung):
        return bilder_ansehen(link, ordner)
    return "fehler", meldung[:300] or f"Abbruch mit Code {erg.returncode}"


def bilder_ansehen(link, ordner):
    """Beitrag ohne Video: bei Instagram die Bilder holen."""
    if "instagram.com" not in link:
        return "kein_video", "Beitrag ohne Video (Bild)"
    try:
        erg = subprocess.run([sys.executable, BILDER, link, ordner], capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return "kein_video", "Bilder: Zeit überschritten"
    if erg.returncode == 0:
        return "fertig", "Bilderbeitrag"
    meldung = (erg.stdout + erg.stderr).strip()
    if UMGEBUNG.search(meldung):
        return "umgebung", meldung[:300]
    return ("bremse", "Seite bremst (429)") if BREMSE.search(meldung) else ("kein_video", meldung[:300])


def videodatei_weg(ordner):
    """Nur die selbst geladene Videodatei löschen; Bilder, Bericht und Abschrift bleiben."""
    if os.path.isdir(ordner):
        for n in os.listdir(ordner):
            if n.startswith("video."):
                os.remove(os.path.join(ordner, n))


def speichern(pfad, stand):
    with open(pfad + ".neu", "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1)
    os.replace(pfad + ".neu", pfad)


def uebersicht(ziel, stand):
    zahl = lambda s: sum(e["stand"] == s for e in stand.values())
    z = ["# Stapel", "", f"{len(stand)} Links · {zahl('fertig')} fertig · {zahl('offen')} offen · "
         f"{zahl('kein_video')} ohne Video · {zahl('fehler')} nicht ladbar", ""]
    for k, e in stand.items():
        z.append(f"- {e['stand']}: {e['link']}" + (f" → `{k}/bericht.md`" if e["stand"] == "fertig" else "")
                 + (f" ({e['hinweis']})" if e.get("hinweis") else ""))
    with open(os.path.join(ziel, "uebersicht.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n")
    return z[2]


def main(argv=None, warten=time.sleep):
    ap = argparse.ArgumentParser(description="Viele Videos nacheinander ansehen.")
    ap.add_argument("ziel")
    ap.add_argument("quellen", nargs="*", help="Links oder Dateien; ohne Angabe geht der vorhandene Stapel weiter")
    ap.add_argument("--max", type=int, default=25, help="höchstens so viele Videos in diesem Lauf")
    ap.add_argument("--pause", type=int, default=20, help="ganze Sekunden zwischen zwei Videos")
    ap.add_argument("--nur-liste", action="store_true", help="nur Links zählen, nichts laden")
    ap.add_argument("--fehler-nochmal", action="store_true", help="nicht Ladbares noch einmal versuchen")
    ap.add_argument("--behalten", action="store_true", help="Videodateien nicht löschen")
    ap.add_argument("--bilder")
    ap.add_argument("--modell")
    ap.add_argument("--sprache")
    ap.add_argument("--ohne-ton", action="store_true")
    a = ap.parse_args(argv)
    schalter = [t for n in ("bilder", "modell", "sprache") if getattr(a, n) for t in (f"--{n}", getattr(a, n))]
    schalter += ["--ohne-ton"] if a.ohne_ton else []

    os.makedirs(a.ziel, exist_ok=True)
    pfad = os.path.join(a.ziel, "stapel.json")
    stand = {}
    if os.path.exists(pfad):
        with open(pfad, encoding="utf-8") as f:
            stand = json.load(f)
    try:
        for q in a.quellen:
            for k, link in links_aus_text(text_aus_quelle(q)):
                stand.setdefault(k, {"link": link, "stand": "offen"})
    except (ValueError, OSError, zipfile.BadZipFile, RuntimeError) as e:
        print(f"FEHLER: {e}")
        return 2
    if not stand:
        print("FEHLER: Keine Instagram- oder TikTok-Links gefunden.")
        return 2
    if a.fehler_nochmal:
        for e in stand.values():
            if e["stand"] in ("fehler", "kein_video"):
                e.update(stand="offen", hinweis="", bremsen=0)
    speichern(pfad, stand)

    gebremst = 0
    offen = [k for k, e in stand.items() if e["stand"] == "offen"]
    if not a.nur_liste:
        for nr, k in enumerate(offen[:max(0, a.max)]):
            if nr:
                warten(a.pause)
            ordner = os.path.join(a.ziel, k)
            for wartezeit in (60, 180, None):
                ergebnis, hinweis = ansehen(stand[k]["link"], ordner, schalter)
                if ergebnis != "bremse" or wartezeit is None:
                    break
                warten(wartezeit)
            if not a.behalten:
                videodatei_weg(ordner)
            if ergebnis == "umgebung":
                print(f"FEHLER: {hinweis}")
                uebersicht(a.ziel, stand)
                return 3
            if ergebnis == "bremse":
                gebremst += 1
                eintrag = stand.pop(k)          # ans Ende, damit ein einzelner Link nicht alle anderen aufhält
                eintrag["bremsen"] = eintrag.get("bremsen", 0) + 1
                if eintrag["bremsen"] >= 3:
                    eintrag.update(stand="fehler", hinweis="dreimal gebremst, vermutlich nur angemeldet sichtbar")
                stand[k] = eintrag
                speichern(pfad, stand)
                if gebremst >= 2:
                    print("Die Seite bremst. Später mit demselben Aufruf weitermachen.")
                    break
                continue
            gebremst = 0
            stand[k].update(stand=ergebnis, hinweis=hinweis)
            speichern(pfad, stand)
            print(f"{ergebnis}: {stand[k]['link']}", flush=True)
    print(uebersicht(a.ziel, stand))
    return 4 if any(e["stand"] == "offen" for e in stand.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
