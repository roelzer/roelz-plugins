#!/usr/bin/env python3
"""Aus den Stationsbildern von szene_kern.py wird der ganze Film: Aufdecken entlang des Wegs, Fließen, langsame Fahrt, Text, Messwert.

  python3 schnitt.py film video/<name>/arbeit/drehbuch.json                 halbe Größe aus den groben Bildern (Sekunden)
  python3 schnitt.py film video/<name>/arbeit/drehbuch.json --fein          volle Größe aus arbeit/bilder/fein, einmal am Ende
  python3 schnitt.py blatt <ordner mit Stationsbildern>                     Vorher und Nachher je Station nebeneinander → blatt.jpg
Film: nach video/<name>/ausgabe/<name>.mp4 (grob: arbeit/<name>-grob.mp4), dazu arbeit/film-blatt.jpg mit drei Bildern je Station.

drehbuch.json (Pfade relativ zur Datei; Schriften holt scripts/holen.py --schrift, ttf nehmen):
{ "name": "kaffee", "fps": 30, "seite": "links",                      // Textplatz wie textseite in der Szene: links | rechts | unten
  "schrift": "material/schriften/bricolage-grotesque-700.ttf", "schrift_text": "material/schriften/….ttf",
  "farben": {"text": "#22261f", "leise": "#5d6358", "akzent": "#b5532a"},     // Abend- und Nachtbilder: "text" je Station hell setzen
  "stationen": [
    { "bild": "1-wasser", "dauer": 5, "nr": "1", "titel": "Wasser läuft ein", "zeile": "Genau so viel, wie die Kanne fasst.",
      "ablauf": [0.8, 3.6],            // Sekunden, in denen aus → an aufgedeckt wird; ["an"] = steht schon, "zurueck": [4,4.8] = geht wieder aus
      "fliesst": 1.0,                  // laufender Glanz auf allem, was aufgedeckt wurde (0 = aus, Tempo)
      "fahrt": [1.0, 1.05],            // Zoom von … bis …, Mitte des Motivs
      "wert": {"name": "Temperatur", "von": 20, "bis": 92, "einheit": "°C", "stellen": 0, "zeiger": [0.71, 0.44]},  // läuft mit dem Ablauf mit
      "karte": false,                  // aus → an weich blenden statt entlang des Wegs aufdecken (Licht geht an, es wird Abend)
      "wechsel": "wisch",              // Übergang in dieses Bild: "blende" bei gleicher Kamera, sonst "wisch" (kommt von selbst)
      "farben": {"text": "#f4efe4"} } ],
  "satt": 1.18,                                                         // Farbkraft des ganzen Films
  "ton": [{"datei": "ton/plaetschern.wav", "ab": 0.8, "laut": 0.6}, {"geraeusch": "klick", "ab": 2.1, "laut": 0.4}] }   // optional; Sprecher genauso
Mitgelieferte Geräusche (frei, CC0): wisch, zisch, blatt, klick, schalter, kamera, kamera-alt. Nur auf Schlüsselmomente, "ab" = Bild plus 0,03 s.
"""
import json, math, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def weich(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def karte_fuellen(pfad, groesse):
    """Zeitkarte: Kanten säubern und die Umgebung (Schatten, Spiegelung) mit dem nächsten Zeitpunkt füllen."""
    from scipy import ndimage as nd
    k = np.asarray(Image.open(pfad)).astype("f4"); k = k / (65535 if k.max() > 255 else 255)
    da = nd.minimum_filter((k > .06).astype("u1"), 3).astype(bool)
    if da.sum() < 20:
        da = k > .06
    if da.sum() < 5:
        return None, None
    idx = nd.distance_transform_edt(~da, return_distances=False, return_indices=True); voll = k[tuple(idx)]
    voll = np.where(da, voll, nd.gaussian_filter(voll, max(k.shape) / 90))
    voll = np.clip((voll - .1) / .9, 0, 1)
    nah = nd.gaussian_filter(nd.maximum_filter((k > .06).astype("f4"), 3), .7)
    zu = lambda a: np.asarray(Image.fromarray(a.astype("f4")).resize(groesse, Image.BILINEAR))
    return zu(voll), zu(nah)


def einsetzen(bild, grund):
    """Ist nur ein Ausschnitt gerechnet (Rest schwarz), kommt er mit weichem Rand in die andere Aufnahme."""
    if bild is None or grund is None:
        return bild
    voll = bild.max(2) >= 3; y, x = np.flatnonzero(voll.mean(1) > .02), np.flatnonzero(voll.mean(0) > .02); H, W = voll.shape
    if not len(x) or not len(y) or (x[0] < 4 and y[0] < 4 and x[-1] > W - 5 and y[-1] > H - 5):
        return bild
    s = max(4, W // 60); gx = np.minimum(np.arange(W) - x[0] - 2, x[-1] - 2 - np.arange(W)); gy = np.minimum(np.arange(H) - y[0] - 2, y[-1] - 2 - np.arange(H))
    # Am Bildrand kein weicher Übergang
    gx = np.where((x[0] < 4) & (np.arange(W) < W / 2) | (x[-1] > W - 5) & (np.arange(W) >= W / 2), np.where((np.arange(W) >= x[0]) & (np.arange(W) <= x[-1]), s, -1), gx)
    gy = np.where((y[0] < 4) & (np.arange(H) < H / 2) | (y[-1] > H - 5) & (np.arange(H) >= H / 2), np.where((np.arange(H) >= y[0]) & (np.arange(H) <= y[-1]), s, -1), gy)
    w = weich(np.minimum(gx[None, :], gy[:, None]) / s)[..., None]
    return grund + (bild - grund) * w


GERAEUSCHE = Path(__file__).resolve().parent.parent / "geraeusche"


def tondatei(basis, x):
    """Eigene Datei neben dem Drehbuch oder ein mitgeliefertes Geräusch ({"geraeusch": "klick"})."""
    if "geraeusch" not in x:
        return basis / x["datei"]
    da = sorted(p.stem for p in GERAEUSCHE.glob("*.wav"))
    if x["geraeusch"] not in da:
        sys.exit(f"Geräusch „{x['geraeusch']}“ gibt es nicht. Mitgeliefert: {', '.join(da)}")
    return GERAEUSCHE / f"{x['geraeusch']}.wav"


def tonende(ton):
    """Letzter Schritt der Mischung: nur einzelne Geräusche bleiben, wie angegeben; sonst Sprecher-Lautheit."""
    return "alimiter=limit=0.7:level=0" if all("geraeusch" in x for x in ton) else "loudnorm=I=-15:TP=-1.5:LRA=9"


def schrift(pfad, px):
    return ImageFont.truetype(str(pfad), int(px))


def umbrechen(text, f, breite):
    zeilen, z = [], ""
    for w in text.split():
        n = (z + " " + w).strip()
        if f.getlength(n) <= breite or not z:
            z = n
        else:
            zeilen.append(z); z = w
    return zeilen + [z] if z else zeilen


def farbe(b, satt):
    """AgX nimmt kräftigen Farben (Glut, Strom, Laub) die Kraft; ein wenig Sättigung zurück."""
    x = b / 255; g = (x @ np.array([.2126, .7152, .0722], "f4"))[..., None]
    return (np.clip(g + (x - g) * satt, 0, 1) * 255).astype("f4")


class Station:
    def __init__(self, d, st, basis, fein, W, H):
        self.d, self.st, self.W, self.H = d, st, W, H; o = basis / "bilder" / ("fein" if fein else "grob"); n = st["bild"]
        g = o / "grund.json"; self.ordner, self.alle = o, json.loads(g.read_text()) if g.exists() else {}; self.grund = self.alle.get(n)      # nur Häuser: Farbe des Grundes, Farben kommen dort schon kräftig an
        lade = lambda z: farbe(np.asarray(Image.open(o / f"{n}-{z}.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype("f4"), d.get("satt", 1.0 if self.grund else 1.18))
        if not (o / f"{n}-aus.png").exists():
            sys.exit(f"Bild fehlt: {o / (n + '-aus.png')} – erst szene.py {'fein' if fein else 'grob'} rendern.")
        self.aus = lade("aus"); self.an = lade("an") if (o / f"{n}-an.png").exists() else None; self.an2 = lade("an2") if (o / f"{n}-an2.png").exists() else None
        self.an = einsetzen(self.an, self.aus); self.an2 = einsetzen(self.an2, self.an)
        self.karte = self.nah = None
        if self.an is not None and st.get("karte", True) and (o / f"{n}-karte.png").exists():
            self.karte, self.nah = karte_fuellen(o / f"{n}-karte.png", (W, H))
        self.farben = {**{"text": "#22261f", "leise": "#5d6358", "akzent": "#b5532a"}, **d.get("farben", {}), **st.get("farben", {})}
        self.f1 = basis / d["schrift"]; self.f2 = basis / d.get("schrift_text", d["schrift"])

    spaeter, sicht = 0.0, 1.0   # Text wartet die Überblendung ab, geht vor der nächsten

    def schleier(self, p=0.0):
        """Ragt das Modell in den Textplatz, liegt darunter ein weicher Verlauf in der Farbe des Grundes: Text bleibt auf ruhiger Fläche."""
        if not hasattr(self, "_sl"):
            self._sl = None; seite = self.d.get("seite", "links"); W, H = self.W, self.H
            if seite != "unten":
                unruhig = False
                for b in (self.aus, self.an):
                    if b is not None:
                        br = .32 if self.grund else .37; f = b[int(H * .28):int(H * .74), int(W * .05):int(W * br)] if seite == "links" else b[int(H * .28):int(H * .74), int(W * (1 - br)):int(W * .95)]
                        g = f.mean(2); unruhig |= bool(np.abs(np.diff(g, axis=1)).max(1).mean() > 9 or (g.std(1).max() if self.grund else g.std()) > 22)      # der Himmel über dem Haus verläuft von oben nach unten und ist trotzdem ruhig
                if unruhig:
                    ecke = np.median(self.aus[int(H * .55):int(H * .75), :max(4, int(W * .03))] if seite == "links" else self.aus[int(H * .55):int(H * .75), -max(4, int(W * .03)):], axis=(0, 1))
                    x = np.linspace(0, 1, W) if seite == "links" else np.linspace(1, 0, W); a = (1 - weich((x - .33) / .13)) * .96
                    v = np.zeros((H, W, 4), "u1"); v[..., :3] = ecke; a = np.broadcast_to(a[None, :] / .96 if self.grund else a[None, :], (H, W)); v[..., 3] = (a * 255).astype("u1"); self._sl = Image.fromarray(v, "RGBA")
        if self._sl is not None and self.grund:      # Tag und Nacht: Der Verlauf geht mit
            a, b = (self.himmel(self.grund.get(z, self.grund["aus"])) for z in ("aus", "an"))
            ton = Image.fromarray(np.broadcast_to((a + (b - a) * p)[:, None], (self.H, self.W, 3)).astype("u1").copy(), "RGB").convert("RGBA"); ton.putalpha(self._sl.getchannel("A")); return ton
        return self._sl

    def himmel(self, farbe_):
        merk = self.__dict__.setdefault("_himmel", {}); k = tuple(farbe_)
        if k not in merk:
            merk[k] = self._himmel_suchen(farbe_)
        return merk[k]

    def _himmel_suchen(self, farbe_):
        """Farbverlauf des Himmels bei diesem Licht, abgenommen am ruhigen Rand einer Hausansicht: Nahaufnahmen laufen in denselben Himmel aus. Gibt es keine, gilt die Grundfarbe."""
        for name, stand in self.alle.items():
            for z in ("aus", "an"):
                pfad = self.ordner / f"{name}-{z}.png"
                if stand.get(z) != farbe_ or (z == "an" and stand.get("aus") == farbe_) or not pfad.exists():      # „an“ bei gleichem Licht ist fein nur ein Ausschnitt, der Rest schwarz
                    continue
                b = np.asarray(Image.open(pfad).convert("RGB").resize((self.W, self.H), Image.LANCZOS)).astype("f4")
                rand = b[:, :int(self.W * .1)] if self.d.get("seite", "links") == "links" else b[:, -int(self.W * .1):]
                if np.percentile(rand.mean(2).std(1), 95) < 5:
                    n = max(3, self.H // 14); s = np.median(rand, axis=1); s = np.pad(s, ((n, n), (0, 0)), "edge"); k = np.hanning(2 * n + 1); k /= k.sum()
                    return np.stack([np.convolve(s[:, c], k, "valid") for c in range(3)], 1)
        return np.repeat(np.array(farbe_, "f4")[None], self.H, 0)

    def grundton(self, p):
        a = np.array(self.grund["aus"], "f4"); return a + (np.array(self.grund.get("an", self.grund["aus"]), "f4") - a) * p

    def stand(self, t):
        a = self.st.get("ablauf") or [0.8, max(1.6, self.st["dauer"] - 1.4)]
        if a == ["an"]:
            p = 1.0
        else:
            p = float(np.clip((t - a[0]) / max(.01, a[1] - a[0]), 0, 1)); p = p if self.karte is not None else float(weich(p))
        z = self.st.get("zurueck")
        return p * (1 - float(weich((t - z[0]) / max(.01, z[1] - z[0])))) if z else p

    def bild(self, t):
        st = self.st; p = self.stand(t); W, H = self.W, self.H
        if self.an is None or p <= 0:
            b = self.aus
        else:
            an = self.an; tempo = st.get("fliesst", 1.0 if self.karte is not None else 0)
            if self.karte is not None and tempo and self.an2 is not None:      # Tropfen: zwei Aufnahmen lösen sich wandernd ab
                w2 = weich(.5 + 1.6 * np.sin(self.karte * 42 - t * 17 * tempo)) * np.minimum(1, self.nah * 1.5)
                an = an + (self.an2 - an) * w2[..., None]
            if self.karte is None:
                b = self.aus + (an - self.aus) * p
            else:
                rand = .05; w = weich((p * (1 + rand) - self.karte) / rand)
                if self.grund and self.grund.get("an", self.grund["aus"]) != self.grund["aus"]:      # Tag wird Nacht: weit weg von dem, was sich ändert, blendet das Licht gleichmäßig
                    w = w * self.nah + float(weich(p)) * (1 - self.nah)
                b = self.aus + (an - self.aus) * w[..., None]
                if tempo:
                    welle = np.maximum(0, np.sin(self.karte * 20 - t * 5 * tempo)) ** 6 * self.nah * w
                    b = b + (255 - b) * (.26 * welle)[..., None]
        im = Image.fromarray(np.clip(b, 0, 255).astype("u1"))
        z0, z1 = st.get("fahrt", [1.0, 1.05]); z = z0 + (z1 - z0) * float(weich(t / st["dauer"]) * .5 + t / st["dauer"] * .5)
        fx, fy = st.get("mitte") or {"links": (.68, .5), "rechts": (.32, .5)}.get(self.d.get("seite", "links"), (.5, .42))
        self._ab = lambda x, y: ((x * W - fx * W) * z + fx * W, (y * H - fy * H) * z + fy * H)
        if abs(z - 1) > 1e-4:
            im = im.transform((W, H), Image.AFFINE, (1 / z, 0, fx * W * (1 - 1 / z), 0, 1 / z, fy * H * (1 - 1 / z)), Image.BICUBIC)
        return self.text(im, t, p)

    def text(self, im, t, p):
        st, W, H, F = self.st, self.W, self.H, self.farben
        rgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        if self.grund:      # Schrift, die auf dem Grund nicht zu lesen wäre, wird hell oder dunkel
            hell = lambda c: float(((np.array(c) / 255) ** 2.2) @ np.array([.2126, .7152, .0722])); g = hell(self.grundton(p))
            for k, (h_, d_) in {"text": ("#ffffff", "#1d2524"), "leise": ("#d5dcec", "#46514f"), "akzent": ("#ffcf6b", "#a8480f")}.items():
                x = hell(rgb(F[k]))
                if (max(x, g) + .05) / (min(x, g) + .05) < (4.5 if k != "akzent" else 2.6):
                    F = {**F, k: h_ if g < .18 else d_}
        seite = self.d.get("seite", "links")
        ebene = Image.new("RGBA", (W, H), (0, 0, 0, 0)); z = ImageDraw.Draw(ebene)
        breite = W * (.29 if seite != "unten" else .8); x0 = {"links": .055, "rechts": .66, "unten": .1}[seite] * W
        f_t, f_z, f_n = schrift(self.f1, H * .066), schrift(self.f2, H * .046), schrift(self.f1, H * .036)
        titel, zeile = umbrechen(st.get("titel", ""), f_t, breite), umbrechen(st.get("zeile", ""), f_z, breite)
        ht, hz = H * .076, H * .06; w = st.get("wert"); hw = H * .2 if w else 0
        hoch = (H * .065 if st.get("nr") else 0) + ht * len(titel) + (H * .022 + hz * len(zeile) if zeile else 0) + hw
        y = (H - hoch) / 2 if seite != "unten" else H * .8

        def ein(ab):
            a = float(weich((t - ab - self.spaeter * .7) / .5)); return a * self.sicht, (1 - a) * H * .018
        if st.get("nr"):
            a, dy = ein(.15); z.text((x0, y + dy), str(st["nr"]), font=f_n, fill=(*rgb(F["akzent"]), int(255 * a)))
            z.line([(x0 + f_n.getlength(str(st["nr"])) + H * .018, y + dy + H * .021), (x0 + f_n.getlength(str(st["nr"])) + H * .018 + a * W * .045, y + dy + H * .021)], fill=(*rgb(F["akzent"]), int(255 * a)), width=max(2, int(H / 360)))
            y += H * .065
        a, dy = ein(.25)
        for s in titel:
            z.text((x0, y + dy), s, font=f_t, fill=(*rgb(F["text"]), int(255 * a))); y += ht
        y += H * .022; a, dy = ein(.55)
        for s in zeile:
            z.text((x0, y + dy), s, font=f_z, fill=(*rgb(F["leise"]), int(255 * a))); y += hz
        if w:
            a, dy = ein(.7); zahl = f"{w['von'] + (w['bis'] - w['von']) * p:.{w.get('stellen', 0)}f}".replace(".", ","); f_w = schrift(self.f1, H * .1)
            y += H * .035; l = f_w.getlength(zahl)
            if w.get("zeiger"):
                zx, zy = self._ab(*w["zeiger"]); q = (x0 + l + H * .02 + f_z.getlength(w.get("einheit", "")) + H * .025, y + H * .062)
                m = (q[0] + (zx - q[0]) * a, q[1] + (zy - q[1]) * a)
                z.line([q, m], fill=(*rgb(F["akzent"]), int(230 * a)), width=max(2, int(H / 400))); r = H * .008
                z.ellipse([m[0] - r, m[1] - r, m[0] + r, m[1] + r], fill=(*rgb(F["akzent"]), int(255 * a)))
            z.text((x0, y + dy), zahl, font=f_w, fill=(*rgb(F["akzent"]), int(255 * a)))
            z.text((x0 + l + H * .02, y + dy + H * .048), w.get("einheit", ""), font=f_z, fill=(*rgb(F["akzent"]), int(255 * a)))
            z.text((x0, y + dy + H * .112), w.get("name", ""), font=schrift(self.f2, H * .034), fill=(*rgb(F["leise"]), int(255 * a)))
        im = im.convert("RGBA")
        sl = self.schleier(p)
        if sl:
            im.alpha_composite(sl)
        im.alpha_composite(ebene)
        return im.convert("RGB")


def gleicher_blick(a, b):
    """Vergleicht die Kanten zweier Bilder: gleiche Kamera (auch Tag gegen Nacht) → weich blenden, sonst wischen, sonst stünde alles doppelt."""
    def kanten(im):
        g = np.asarray(im.convert("L").resize((160, 90), Image.LANCZOS)).astype("f4"); gy, gx = np.gradient(g); k = np.sqrt(np.hypot(gx, gy)); return k - k.mean()
    x, y = kanten(a), kanten(b)
    return float((x * y).sum() / max(1e-6, np.sqrt((x * x).sum() * (y * y).sum()))) > .5


def wischen(a, b, p, rand=.16):
    """Weiche Kante wandert von links nach rechts und bringt das neue Bild mit."""
    x = np.linspace(0, 1, a.width); w = weich((p * (1 + rand) - x) / rand)
    return Image.composite(b, a, Image.fromarray(np.broadcast_to((w * 255).astype("u1"), (a.height, a.width)).copy(), "L"))


_s = {}


def _vor(d, basis, fein, W, H):
    _s.update(d=d, basis=basis, fein=fein, W=W, H=H, st={}, art={})


def _hole(i):
    if i not in _s["st"]:
        if len(_s["st"]) > 1:
            _s["st"].pop(min(_s["st"]))
        _s["st"][i] = Station(_s["d"], _s["d"]["stationen"][i], _s["basis"], _s["fein"], _s["W"], _s["H"])
    return _s["st"][i]


def _stueck(a):
    """Ein Abschnitt des Films als eigene Datei; alle Kerne rechnen zugleich."""
    von, bis, fps, plan, ziel, fein = a; W, H = _s["W"], _s["H"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium" if fein else "veryfast",
                          "-crf", "16" if fein else "22", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", str(ziel)], stdin=subprocess.PIPE)
    for f in range(von, bis):
        t = f / fps; teile = [(i, t - s, u) for i, s, e, u in plan if s <= t < e]; im = None
        for k, (i, tt, u) in enumerate(teile):
            st = _hole(i); st.spaeter = u; st.sicht = 1.0
            if k + 1 < len(teile) and teile[k + 1][2]:   # alter Text ist weg, bevor der neue kommt: nie zwei Texte übereinander
                st.sicht = max(0.0, 1 - teile[k + 1][1] / (teile[k + 1][2] * .45))
            n = st.bild(tt); p_ = float(weich(tt / u)) if u else 1.0
            if im is None or not u:
                im = n; continue
            if i not in _s["art"]:
                _s["art"][i] = st.st.get("wechsel") or ("blende" if gleicher_blick(im, n) else "wisch")
            im = wischen(im, n, p_, .4 if st.grund else .16) if _s["art"][i] == "wisch" else Image.blend(im, n, p_)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    return p.wait()


def film(pfad, fein):
    t0 = time.time(); pfad = Path(pfad).resolve(); basis = pfad.parent; d = json.loads(pfad.read_text(encoding="utf-8")); W, H = d.get("groesse", [1920, 1080]); fps = d.get("fps", 30)
    if not fein:
        W, H = W // 2, H // 2
    fehlt = [x["datei"] for x in d.get("ton", []) if not tondatei(basis, x).exists()]
    if fehlt:
        sys.exit(f"Tondatei fehlt: {', '.join(fehlt)} (Pfade im Drehbuch relativ zu {basis})")
    u = d.get("ueberblendung", .5); plan, s = [], 0.0
    for i, st in enumerate(d["stationen"]):
        a = max(0, s - (u if i else 0)); plan.append((i, a, a + st["dauer"], u if i else 0)); s = a + st["dauer"]
    st_gesamt = s; n = int(round(s * fps)); tmp = basis / "stuecke"; tmp.mkdir(exist_ok=True); kerne = 4
    schnitte = [round(n * k / (kerne * 2)) for k in range(kerne * 2 + 1)]
    arbeit = [(a, b, fps, plan, tmp / f"{k:02d}.mp4", fein) for k, (a, b) in enumerate(zip(schnitte, schnitte[1:]))]
    for st in d["stationen"]:   # früh und verständlich scheitern
        if not (basis / "bilder" / ("fein" if fein else "grob") / f"{st['bild']}-aus.png").exists():
            sys.exit(f"Bild für Station {st['bild']} fehlt in arbeit/bilder/{'fein' if fein else 'grob'}.")
    with ProcessPoolExecutor(kerne, initializer=_vor, initargs=(d, basis, fein, W, H)) as ex:
        if any(ex.map(_stueck, arbeit)):
            sys.exit("ffmpeg konnte einen Abschnitt nicht schreiben.")
    liste = tmp / "liste.txt"; liste.write_text("".join(f"file '{a[4].name}'\n" for a in arbeit)); name = d.get("name") or basis.parent.name
    aus = basis.parent / "ausgabe" / f"{name}.mp4" if fein else basis / f"{name}-grob.mp4"; aus.parent.mkdir(exist_ok=True)
    k = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(liste)]; ton = d.get("ton", [])
    for x in ton:
        k += ["-i", str(tondatei(basis, x))]
    if ton:
        # Einzelne Klicks auf −15 LUFS hochgezogen knallen (gemessen: Spitze −0,7 dBTP); „laut“ soll dann gelten
        ende = tonende(ton)
        fl = "".join(f"[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={x.get('laut', 1)},adelay={int(x.get('ab', 0) * 1000)}:all=1[a{i}];" for i, x in enumerate(ton))
        k += ["-filter_complex", fl + "".join(f"[a{i}]" for i in range(len(ton))) + f"amix={len(ton)}:normalize=0,apad,atrim=0:{st_gesamt:.3f},afade=t=out:st={max(0, st_gesamt - .6):.3f}:d=0.6,{ende}[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    r = subprocess.run(k + ["-c:v", "copy", "-movflags", "+faststart", str(aus)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-600:])
    for a in arbeit:
        a[4].unlink()
    # Blatt: Anfang, Mitte des Ablaufs, Ende je Station
    ts = [a + x for i, a, e, _ in plan for x in (.9, (e - a) * .5, e - a - .55)]; b = 480; h = round(b * H / W); blatt = Image.new("RGB", (3 * b + 16, len(plan) * (h + 8)), "#777")
    for j, t in enumerate(ts):
        roh = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(aus), "-frames:v", "1", "-vf", f"scale={b}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(roh) == b * h * 3:
            blatt.paste(Image.frombytes("RGB", (b, h), roh), ((j % 3) * (b + 8), (j // 3) * (h + 8)))
    blatt.save(basis / "film-blatt.jpg", quality=86)
    print(f"{aus}\n{st_gesamt:.1f} s Film, {W}×{H}, {'mit' if ton else 'OHNE'} Ton, gerechnet in {time.time() - t0:.0f} s. Ansehen: {basis / 'film-blatt.jpg'}")


def blatt(ordner):
    ordner = Path(ordner); namen = sorted(p.name[:-8] for p in ordner.glob("*-aus.png")); b = 620
    if not namen:
        sys.exit("Keine Stationsbilder gefunden.")
    aus = None
    for i, n in enumerate(namen):
        vorher = None
        for j, z in enumerate(("aus", "an")):
            p = ordner / f"{n}-{z}.png"
            if p.exists():
                im = Image.open(p).convert("RGB")
                if vorher is not None and vorher.size == im.size:
                    im = Image.fromarray(np.clip(einsetzen(np.asarray(im).astype("f4"), np.asarray(vorher).astype("f4")), 0, 255).astype("u1"))
                    if ordner.name == "fein":
                        im.save(p)       # ganzes Bild ablegen, damit es auch allein taugt
                vorher = im; h = round(b * im.height / im.width)
                aus = aus or Image.new("RGB", (2 * b + 6, len(namen) * (h + 6)), "#777"); aus.paste(im.resize((b, h), Image.LANCZOS), (j * (b + 6), i * (h + 6)))
    aus.save(ordner / "blatt.jpg", quality=86); print("Ansehen:", ordner / "blatt.jpg", "(links vorher, rechts nachher; Reihen:", ", ".join(namen) + ")")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("film", "blatt"):
        sys.exit(__doc__)
    film(sys.argv[2], "--fein" in sys.argv) if sys.argv[1] == "film" else blatt(sys.argv[2])
