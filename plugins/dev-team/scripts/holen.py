#!/usr/bin/env python3
"""Alles für einen Entwurf in EINEM Befehl holen: Schriften, freie Fotos, echte Orte, Vorbilder. Gleichzeitig, mit
Lizenzvermerk und einem Übersichtsblatt zum Ansehen. Für Website, Logo, Spiel und Video.

  holen.py <ziel> --schrift "Fraunces" "Work Sans"  --foto "honeycomb frame" "beekeeper smoke"  --ort "barn" "workshop"
           --material "oak planks"  --ding "wooden barrel" "coffee cup@30,60"
           --vorbild https://a.example https://b.example
  holen.py <ziel> --ausschnitt <ort-id> --blick 120 --neigung -5 --weite 70 [--groesse 1920x1080] [--als held.jpg]

Schriften: Fontsource (OFL u. a.), als woff2 und ttf mit schriften.css. Fotos: Openverse, Wikimedia Commons, iNaturalist (Tiere,
Pflanzen); Suchbegriffe englisch, zwei Wörter. Orte: Poly Haven, echte 360-Grad-Aufnahmen (CC0) von Werkstätten, Höfen, Wäldern,
Hallen; daraus schneidet --ausschnitt ein normales Foto in jeder Blickrichtung. Dinge: echte, fotografisch erfasste Gegenstände (CC0, etwa 400: Möbel, Werkzeug,
Essen, Pflanzen, Geschirr, Lampen …) freigestellt mit durchsichtigem Grund, @azimut,höhe wählt den Blick; etwa 15 s je Stück.
Orte, Dinge und Material gehen auch, wenn die Fotosuche gesperrt ist.
Schreibt <ziel>/blatt.jpg, <ziel>/quellen.md. Exit 0, wenn etwas da ist; sagt je Quelle ehrlich, was fehlt.
"""
import argparse, json, re, subprocess, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "dev-team-holen/1.0 (freies Werkzeug)"}
FREI = {"cc0", "pdm", "by"}   # by-sa zwingt zur Weitergabe unter gleicher Lizenz: nicht automatisch
FOTO_MIN = 1200
HIER = Path(__file__).resolve().parent


def lade(url, frist=25):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=frist) as a:
        return a.read()


def daten(url, frist=20):
    return json.loads(lade(url, frist))


def kurz(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "bild"


def ohne_html(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text or "")).strip()[:120]


# ---------- Schriften
def schrift(name, ziel):
    kennung = kurz(name)
    try:
        info = daten(f"https://api.fontsource.org/v1/fonts/{kennung}")
    except Exception as e:
        return {"fehler": f"Schrift „{name}“ nicht bei Fontsource ({e})"}
    ordner = ziel / "schriften"
    ordner.mkdir(parents=True, exist_ok=True)
    css, basis = [], "https://cdn.jsdelivr.net/fontsource/fonts"
    if info.get("variable"):
        try:
            (ordner / f"{kennung}.woff2").write_bytes(lade(f"{basis}/{kennung}:vf@latest/latin-wght-normal.woff2"))
            g = info["weights"]
            css.append(f"@font-face{{font-family:'{info['family']}';src:url('{kennung}.woff2') format('woff2');font-weight:{min(g)} {max(g)};font-display:swap}}")
        except Exception:
            pass
    gewichte = [g for g in (400, 700) if g in info["weights"]] or info["weights"][:1]
    if max(info["weights"]) > 700:
        gewichte.append(max(info["weights"]))
    for g in gewichte:
        try:
            (ordner / f"{kennung}-{g}.ttf").write_bytes(lade(f"{basis}/{kennung}@latest/latin-{g}-normal.ttf"))   # für Pfade (Logo) und ffmpeg
            if not info.get("variable") or not css:
                (ordner / f"{kennung}-{g}.woff2").write_bytes(lade(f"{basis}/{kennung}@latest/latin-{g}-normal.woff2"))
                css.append(f"@font-face{{font-family:'{info['family']}';src:url('{kennung}-{g}.woff2') format('woff2');font-weight:{g};font-display:swap}}")
        except Exception:
            pass
    if not css:
        return {"fehler": f"Schrift „{name}“: Dateien nicht ladbar"}
    if "latin-ext" in info.get("subsets", []):   # Namen wie Kovač, Petrović, Yıldız
        for g in ([None] if info.get("variable") and (ordner / f"{kennung}.woff2").exists() else gewichte):
            datei = f"{kennung}-ext{'' if g is None else f'-{g}'}.woff2"
            quelle = f"{kennung}:vf@latest/latin-ext-wght-normal" if g is None else f"{kennung}@latest/latin-ext-{g}-normal"
            try:
                (ordner / datei).write_bytes(lade(f"{basis}/{quelle}.woff2"))
                dicke = f"{min(info['weights'])} {max(info['weights'])}" if g is None else g
                css.append(f"@font-face{{font-family:'{info['family']}';src:url('{datei}') format('woff2');font-weight:{dicke};font-display:swap;unicode-range:U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF,U+2C60-2C7F}}")
            except Exception as e:
                print(f"Hinweis: {name}: Zeichen wie č oder ğ fehlen ({e})", file=sys.stderr)
    lizenz = info.get("license", "?")
    try:
        (ordner / f"{kennung}-LIZENZ.txt").write_bytes(lade(f"https://cdn.jsdelivr.net/npm/@fontsource/{kennung}/LICENSE"))
    except Exception:
        pass
    return {"css": css, "quelle": f"- Schrift {info['family']} · {lizenz} · fontsource.org/fonts/{kennung}"}


# ---------- Fotos
def suche_openverse(begriff):
    q = urllib.parse.urlencode({"q": begriff, "license": "cc0,pdm,by", "page_size": 12, "size": "large", "category": "photograph"})
    return [dict(url=r["url"], titel=r.get("title"), wer=r.get("creator"), lizenz=f"{r['license'].upper()} {r.get('license_version') or ''}".strip(),
                 seite=r.get("foreign_landing_url")) for r in daten(f"https://api.openverse.org/v1/images/?{q}")["results"]
            if r["license"] in FREI and (r.get("width") or 9999) >= FOTO_MIN]


def suche_commons(begriff):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {begriff}", "gsrnamespace": 6,
                                "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920})
    treffer = []
    for s in daten(f"https://commons.wikimedia.org/w/api.php?{q}").get("query", {}).get("pages", {}).values():
        i = s["imageinfo"][0]
        m = {k: v.get("value", "") for k, v in i.get("extmetadata", {}).items()}
        liz = m.get("LicenseShortName", "")
        if i["width"] < FOTO_MIN or not re.match(r"(CC0|Public domain|CC BY \d)", liz):
            continue
        treffer.append(dict(url=i.get("thumburl") or i["url"], titel=s["title"][5:], wer=ohne_html(m.get("Artist")), lizenz=liz, seite=i["descriptionurl"]))
    return treffer


def suche_inaturalist(begriff):
    q = urllib.parse.urlencode({"taxon_name": begriff, "photo_license": "cc0,cc-by", "quality_grade": "research", "order_by": "votes", "per_page": 8})
    t = []
    for o in daten(f"https://api.inaturalist.org/v1/observations?{q}")["results"]:
        for f in o.get("photos", [])[:1]:
            if f.get("license_code") in ("cc0", "cc-by"):
                t.append(dict(url=f["url"].replace("square", "original"), titel=o.get("species_guess"), wer=f.get("attribution"), lizenz=f["license_code"].upper(), seite=o["uri"]))
    return t


def speichere(url, pfad, frist=25):
    """Neu gespeichert heißt: ohne Metadaten (Ort, Kamera), höchstens 2400 px."""
    from PIL import Image, ImageOps
    import io
    b = ImageOps.exif_transpose(Image.open(io.BytesIO(lade(url, frist)))).convert("RGB")
    b.thumbnail((2400, 2400))
    b.save(pfad, quality=86)
    return b.size


def fotos(begriff, ziel, je=4):
    ordner = ziel / "fotos"
    ordner.mkdir(parents=True, exist_ok=True)
    gefunden, pannen = [], []
    for name, such in (("Openverse", suche_openverse), ("Commons", suche_commons), ("iNaturalist", suche_inaturalist)):
        if len(gefunden) >= je:
            break
        try:
            gefunden += such(begriff)
        except urllib.error.HTTPError as e:
            pannen.append(f"{name} {e.code}{' (Anfragen gedrosselt)' if e.code == 429 else ''}")
        except Exception as e:
            pannen.append(f"{name} {type(e).__name__}")
    fertig = []

    def eins(paar):
        n, t = paar
        pfad = ordner / f"{kurz(begriff)}-{n}.jpg"
        try:
            t["mass"] = speichere(t["url"], pfad)
            return dict(t, pfad=pfad)
        except Exception:
            return None
    with ThreadPoolExecutor(4) as p:
        fertig = [f for f in p.map(eins, enumerate(gefunden[:je + 2], 1)) if f]
    for zuviel in fertig[je:]:
        zuviel["pfad"].unlink()
    fertig = fertig[:je]
    if not fertig:
        return {"fehler": f"Foto „{begriff}“: nichts ({', '.join(pannen) or 'kein Treffer mit freier Lizenz'})"}
    return {"bilder": [(f["pfad"], f["pfad"].name) for f in fertig],
            "quelle": "\n".join(f"- {f['pfad'].name} · {ohne_html(f['titel'] or '')} · {ohne_html(f['wer'] or 'unbekannt')} · {f['lizenz']} · {f['seite']}" for f in fertig)}


# ---------- Orte: Ausschnitt aus einer 360-Grad-Aufnahme
def panorama(kennung, ziel):
    datei = ziel / "orte" / f"{kennung}-360.jpg"
    datei.parent.mkdir(parents=True, exist_ok=True)
    if not datei.exists():
        datei.write_bytes(lade(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{kennung}.jpg", 60))
    return datei


def ausschnitt(pano, blick, neigung, weite, breite, hoehe):
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    p = np.asarray(pano if not isinstance(pano, (str, Path)) else Image.open(pano).convert("RGB"), dtype=np.float32)
    H, B = p.shape[:2]
    f = breite / 2 / np.tan(np.radians(weite) / 2)
    x, y = np.meshgrid(np.arange(breite) - breite / 2 + .5, np.arange(hoehe) - hoehe / 2 + .5)
    n = np.radians(neigung)
    y2, z2 = y * np.cos(n) - f * np.sin(n), y * np.sin(n) + f * np.cos(n)
    lon = np.arctan2(x, z2) + np.radians(blick)
    lat = np.arctan2(y2, np.hypot(x, z2))
    u, v = (lon / (2 * np.pi) + .5) % 1 * B - .5, np.clip((lat / np.pi + .5) * H - .5, 0, H - 1.001)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = (u - u0)[..., None], (v - v0)[..., None]
    u1, v1 = (u0 + 1) % B, np.minimum(v0 + 1, H - 1)
    u0 %= B
    bild = (p[v0, u0] * (1 - a) + p[v0, u1] * a) * (1 - b) + (p[v1, u0] * (1 - a) + p[v1, u1] * a) * b
    return Image.fromarray(np.clip(bild, 0, 255).astype("uint8"))


_LISTE = None


def finde(liste, begriff):
    """Passende Einträge bei Poly Haven, beste zuerst: ganze Wörter, Treffer im Namen zählen doppelt."""
    worte = [w for w in re.split(r"\W+", begriff.lower()) if w]
    wertung = []
    for k, d in liste.items():
        felder = " ".join([k.replace("_", " "), d.get("name", ""), *d.get("tags", []), *d.get("categories", [])]).lower()
        n = sum(2 if re.search(rf"\b{re.escape(w)}s?\b", k.replace("_", " ")) else 1 if re.search(rf"\b{re.escape(w)}s?\b", felder) else 0 for w in worte)
        if n:
            wertung.append((n, d.get("download_count", 0), k))
    return sorted(wertung, reverse=True)


def orte(begriff, ziel, je=2):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    wertung = finde(_LISTE, begriff)
    if not wertung:
        return {"fehler": f"Ort „{begriff}“: keiner bei Poly Haven (andere Wörter: barn, workshop, garage, forest, field, hall, street, kitchen, courtyard)"}
    bilder, quelle = [], []
    for _, _, k in wertung[:je]:
        try:
            klein = Image.open(panorama(k, ziel)).convert("RGB")
        except Exception as e:
            quelle.append(f"- Ort {k}: nicht ladbar ({e})")
            continue
        klein.thumbnail((2400, 1200))
        for blick in (0, 90, 180, 270):
            pfad = ziel / "orte" / f"{k}-blick{blick}.jpg"
            ausschnitt(klein, blick, 0, 80, 640, 400).save(pfad, quality=80)
            bilder.append((pfad, f"{k} blick {blick}"))
        quelle.append(f"- Ort {k} · {_LISTE[k].get('name')} · {', '.join(_LISTE[k].get('authors', {}))} · CC0 · polyhaven.com/a/{k}")
    return {"bilder": bilder, "quelle": "\n".join(quelle)} if bilder else {"fehler": f"Ort „{begriff}“: nicht ladbar"}


_STOFFE = None


def material(begriff, ziel):
    """Echte Oberfläche von oben (Holz, Stein, Leinen …), CC0: Unterlage für Karten und Etiketten, Textur für Seiten."""
    treffer = finde(_STOFFE, begriff)
    if not treffer:
        return {"fehler": f"Material „{begriff}“: keins (andere Wörter: wood, planks, concrete, linen, leather, slate, plaster, brick)"}
    bilder, quelle = [], []
    ordner = ziel / "material"
    ordner.mkdir(parents=True, exist_ok=True)
    for _, _, k in treffer[:3]:
        for name in ("diff", "col", "col_1", "color"):
            try:
                speichere(f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{k}/{k}_{name}_2k.jpg", ordner / f"{k}.jpg")
            except Exception:
                continue
            bilder.append((ordner / f"{k}.jpg", k))
            quelle.append(f"- Material {k} · {', '.join(_STOFFE[k].get('authors', {}))} · CC0 · polyhaven.com/a/{k}")
            break
    return {"bilder": bilder, "quelle": "\n".join(quelle)} if bilder else {"fehler": f"Material „{begriff}“: nicht ladbar"}


# ---------- Gegenstände
_DINGE = None


def ding(begriff, ziel):
    """Echter fotografierter Gegenstand (3D-Modell, CC0) als freigestelltes PNG; begriff darf „name@azimut,höhe“ tragen."""
    from PIL import Image
    begriff, _, blick = begriff.partition("@")
    treffer = finde(_DINGE, begriff)
    if not treffer:
        return {"fehler": f"Ding „{begriff}“: kein Modell bei Poly Haven (einfaches englisches Hauptwort versuchen)"}
    k = begriff if begriff in _DINGE else treffer[0][2]
    video = HIER.parent / "fach/video/scripts"
    modelle = ziel / "modelle"
    p = subprocess.run([sys.executable, str(video / "polyhaven.py"), "modell", k, "--ziel", str(modelle), "--aufloesung", "1k"], capture_output=True, text=True, timeout=120)
    gltf = next((modelle / k).rglob("*.gltf"), None)
    if p.returncode or not gltf:
        return {"fehler": f"Ding „{k}“: nicht ladbar"}
    aus = ziel / "dinge" / f"{k}{'-' + re.sub(r'[^0-9-]+', '_', blick) if blick else ''}.png"
    aus.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(["bash", str(video / "blender.sh"), "ding", str(gltf), str(aus), *(blick.split(",") if re.fullmatch(r"-?\d+,-?\d+", blick) else [])], capture_output=True, text=True, timeout=240)
    if p.returncode or not aus.exists():
        return {"fehler": f"Ding „{k}“: nicht gerendert ({p.stderr.strip()[-160:]})"}
    im = Image.open(aus).convert("RGBA")
    im = im.crop(im.getbbox())
    im.save(aus)
    bilder = [(aus, k)]
    try:   # Besteht das Modell aus mehreren Stücken (Geschirr, Fässer), gibt es die größten auch einzeln
        import numpy as np
        from scipy import ndimage
        marken, n = ndimage.label(np.asarray(im)[..., 3] > 30)
        stuecke = sorted((((s[0].stop - s[0].start) * (s[1].stop - s[1].start), i + 1, s) for i, s in enumerate(ndimage.find_objects(marken))), reverse=True) if n > 1 else []
        for nr, (_, i, s) in enumerate([q for q in stuecke if q[0] > .02 * im.width * im.height][:4]):
            roh = np.asarray(im)[s].copy()
            roh[..., 3] = np.where(marken[s] == i, roh[..., 3], 0)
            teil = aus.with_name(f"{aus.stem}-teil{nr + 1}.png")
            Image.fromarray(roh).save(teil)
            bilder.append((teil, teil.stem))
    except ImportError:
        pass
    andere = ", ".join(x for _, _, x in treffer[1:5] if x != k)
    return {"bilder": bilder, "quelle": f"- Ding {k} · {', '.join(_DINGE[k].get('authors', {}))} · CC0 · polyhaven.com/a/{k}" + (f" (ähnlich: {andere})" if andere else "")}


# ---------- Vorbilder
def vorbild(adresse, ziel):
    name = kurz(urllib.parse.urlparse(adresse).netloc.replace("www.", "") + urllib.parse.urlparse(adresse).path)
    ordner = ziel / "vorbilder" / name
    ordner.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run(["node", str(HIER.parent / "fach/website/scripts/foto.mjs"), adresse, str(ordner / "v")], capture_output=True, text=True, timeout=75)
    except subprocess.TimeoutExpired:
        return {"fehler": f"Vorbild {adresse}: nach 75 s nicht geladen"}
    b = sorted(p for p in ordner.glob("*.*") if p.suffix in (".png", ".jpg"))
    return {"bilder": [(b[0], name)]} if b else {"fehler": f"Vorbild {adresse}: nicht gesehen ({(r.stderr or r.stdout).strip()[-120:]})"}


def blatt(bilder, pfad, breite=480, spalten=4):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    hoehe, rand = 300, 26
    zeilen = -(-len(bilder) // spalten)
    b = Image.new("RGB", (spalten * breite, zeilen * (hoehe + rand)), "white")
    z = ImageDraw.Draw(b)
    schrift_ = ImageFont.load_default(17)
    for n, (p, text) in enumerate(bilder):
        x, y = n % spalten * breite, n // spalten * (hoehe + rand)
        try:
            im = ImageOps.contain(Image.open(p).convert("RGBA"), (breite - 8, hoehe - 4))
            grund = Image.new("RGBA", im.size, "#dfe3e1")
            grund.alpha_composite(im)
            b.paste(grund.convert("RGB"), (x + 4, y + rand))
        except Exception:
            pass
        z.text((x + 6, y + 3), text[:52], fill="black", font=schrift_)
    b.save(pfad, quality=82)


def main():
    global _LISTE, _STOFFE, _DINGE
    for k in (sys.stdout, sys.stderr):   # Windows-Konsole kann sonst Pfeile und Umlaute nicht
        if hasattr(k, "reconfigure"):
            k.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ziel")
    for f in ("schrift", "foto", "ding", "ort", "material", "vorbild"):
        a.add_argument(f"--{f}", nargs="+", action="extend", default=[])
    a.add_argument("--ausschnitt")
    a.add_argument("--blick", type=float, default=0)
    a.add_argument("--neigung", type=float, default=0, help="minus = nach unten")
    a.add_argument("--weite", type=float, default=70)
    a.add_argument("--groesse", default="1920x1080")
    a.add_argument("--als")
    o = a.parse_args()
    ziel = Path(o.ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    if o.ausschnitt:
        b, h = map(int, o.groesse.lower().split("x"))
        pfad = ziel / (o.als or f"orte/{o.ausschnitt}-{int(o.blick)}.jpg")
        ausschnitt(panorama(o.ausschnitt, ziel), o.blick, o.neigung, o.weite, b, h).save(pfad, quality=88)
        with open(ziel / "quellen.md", "a", encoding="utf-8") as d:
            d.write(f"- Ausschnitt {pfad.name} aus Ort {o.ausschnitt} · CC0 · polyhaven.com/a/{o.ausschnitt}\n")
        print(pfad)
        return 0
    if o.ort:
        try:
            _LISTE = daten("https://api.polyhaven.com/assets?t=hdris")
        except Exception as e:
            print(f"Orte nicht erreichbar: {e}")
            o.ort = []
    if o.material:
        try:
            _STOFFE = daten("https://api.polyhaven.com/assets?t=textures")
        except Exception as e:
            print(f"Material nicht erreichbar: {e}")
            o.material = []
    if o.ding:
        try:
            _DINGE = daten("https://api.polyhaven.com/assets?t=models")
        except Exception as e:
            print(f"Gegenstände nicht erreichbar: {e}")
            o.ding = []
    with ThreadPoolExecutor(8) as p, ThreadPoolExecutor(2) as wenig:   # höchstens zwei Renderläufe zugleich
        lauf = [("ding", wenig.submit(ding, w, ziel)) for w in o.ding] + [(art, p.submit(fn, w, ziel)) for art, fn, liste in (("schrift", schrift, o.schrift), ("vorbild", vorbild, o.vorbild), ("foto", fotos, o.foto), ("ort", orte, o.ort), ("material", material, o.material)) for w in liste]
        erg = []
        for art, l in lauf:
            try:
                erg.append((art, l.result()))
            except Exception as e:
                erg.append((art, {"fehler": f"{art}: {type(e).__name__} {e}"}))
    css = [z for _, e in erg for z in e.get("css", [])]
    if css:
        (ziel / "schriften/schriften.css").write_text("\n".join(css) + "\n", encoding="utf-8")
    bilder = [b for _, e in erg for b in e.get("bilder", [])]
    if bilder:
        blatt(bilder, ziel / "blatt.jpg")
    quellen = [e["quelle"] for _, e in erg if e.get("quelle")]
    if quellen:
        with open(ziel / "quellen.md", "a", encoding="utf-8") as d:
            d.write("\n".join(quellen) + "\n")
    for _, e in erg:
        if e.get("fehler"):
            print("fehlt:", e["fehler"])
    print(f"da: {len(css)} Schriftschnitte, {len(bilder)} Bilder → {ziel / 'blatt.jpg' if bilder else '(kein Blatt)'}; Quellen in {ziel / 'quellen.md'}")
    return 0 if css or bilder else 1


if __name__ == "__main__":
    sys.exit(main())
