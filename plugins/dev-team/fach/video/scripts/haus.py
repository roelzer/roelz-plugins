"""Fertiges Schnitthaus für szene_kern.py: Wände mit Schichten, Ziegeldach, eingerichtete Zimmer, Fenster, Lampen, Garten.
Licht, Himmel und Lampen nach Nyxera0x/blueprint, MIT, Lizenztext in LIZENZEN.md.
Du schreibst nur, was dein Film erklärt (Anlage, Leitungen, Stationen). Beispiel: fach/video/vorlagen/start/haus.py (Regenwasser fürs WC).

ANFANG   from haus import *      (bringt szene_kern mit)
         S = Szene(__file__, grund="#dfe6ea")
         h = Haus(breite=8.6, tiefe=4.2, neigung=38, keller=False, putz="#f1ece2", seite="holz"|"putz"|"klinker", ziegel="#3b4147",
                  eg=[("technik", .36), ("wohnen", .64)], og=[("schlafen", .5), ("buero", .5)], ug=[("technik", .4), ("lager", .6)])
         Oben ist alles ein offener Raum, damit man die Möbel sieht; trennwand=True zieht Wände ein. schichten=True zeigt Dämmung und Mauerwerk im Schnitt.
         Kommt eine Einrichtung zweimal vor, heißt die zweite technik2, schlafen2 … (gezählt wird EG, OG, Keller).
         Zimmer von links nach rechts mit Anteil an der Breite. Einrichtung: wohnen kueche essen schlafen kinder buero bad flur technik lager leer
         (technik ist leer bis auf Licht und ein Regal rechts: an die Rückwand kommt deine Anlage). garten=True: Rasenblock mit Erde, Weg, Hecke, Bäume, Terrasse.
MASSE    Vorn (y klein) ist aufgeschnitten, First läuft von vorn nach hinten, Erdgeschoss-Boden z = 0, Garten rechts und links.
         r = h.raum["technik"]   r.x0 r.x1 r.xm (Mitte) · r.vorn r.hinten (y) · r.boden r.decke (z)   Anlage an die Rückwand: y = r.hinten - .3
         r.frei  ab diesem x sieht die Kamera die Rückwand (links davon verdeckt sie die Wand): Geräte zwischen r.frei und r.x1 stellen
         h.dach(u, v, seite=-1)  Punkt knapp über der Dachfläche: u 0 Traufe … 1 First, v 0 vorn … 1 hinten; seite -1 links, 1 rechts
         h.links, h.rechts       x der Außenwände außen; h.first (z), h.vorn, h.hinten (y)
TEILE    h.solar(spalten=4, reihen=3, seite=-1)       Module auf dem Dach (bleiben immer dunkel)
         h.licht["wohnen"]                            Lampe AN mit echtem Licht: in station(an=[…]) geben; das Gehäuse steht immer da, dunkel, bis eine Station die Lampe nennt
         h.lampen_an()                                alle auf einmal
         h.zur_lampe(x, z, "schlafen")                Punkte einer Leitung vom Gerät (x, z an der Rückwand der Technik) bis zur Lampe des Zimmers
         h.vom_dach(x, z)                             Punkte vom Solarfeld an der Rückwand hinunter bis zum Gerät
                                                      je einmal grau und dünn, einmal leuchtend: h.leitung(p, grau) und weg(h.leitung(p, leuchten("#ffc400", 1.5), .02), "laenge", 0, .6)
         h.leitung([…Punkte…], mat)                   dünne Leitung (1,2 cm Radius) mit engen Bögen; an der Rückwand führen, damit man sie sieht
         aussengeraet(ort, drehung=0)                 Wärmepumpe oder Klimagerät mit Lüftergitter (dreht nach vorn)
         schrank(ort, (b,t,h), farbe, anzeige="#…")   Wandgerät oder Standgerät mit Fuge, Griff, Anzeige: Wechselrichter, Verteiler, Speicherturm
         batterie(ort, faecher=8)                     → (gehaeuse, [Fach unten … oben] leuchtend); die Fächer in an=, mit weg(f, "sofort", i/8)
         speicher(ort, radius=.33, hoehe=1.7)         Warmwasserspeicher aufgeschnitten → (huelle, inhalt)
         heizkoerper(ort, breite=1)                   an die Rückwand
         h.bodenschlange("wohnen", mat)               Fußbodenheizung: Rohrschlange auf offenem Boden
FILM     Mindestens drei verschiedene Ausschnitte: ganzes Haus, Gerät, und ein bewohnter Raum, in dem ankommt, worum es geht (Lampe geht an, Boden wird warm).
         Der Weg bleibt zusammenhängend: Mindestens eine Station zeigt Quelle und Ziel im selben Bild und die Leitung dazwischen leuchtet durch; jede Nahaufnahme zeigt, wo es weitergeht.
         Strom immer mit h.leitung (dünn), nie mit rohr() und nicht in einem dickeren grauen Rohr (dort verschwindet sie): dicke Leuchtrohre fielen in jedem Blindurteil durch. Die Rückwand der Technik gehört dem Gerät; Himmel, Mond und Sterne kommen von selbst.
         Schnitt mit schnitt.py, wie es ist. Keine eigene Textspalte mit harter Kante statt des weichen Verlaufs: „wirkt wie eine Folie“ (zwei von zwei Blindurteilen).
         Der Verlauf nimmt die Himmelsfarbe einer Hausansicht mit gleichem Licht: zu jedem Licht eine Station zeigt=[h.alles].
         Es wird Nacht aus dem Tag: licht_aus="tag", licht_an="nacht". Geräte, die laufen (Herd, Bildschirm), zeigen das klein: Kochfeldring oder Anzeige, keine ganze Fläche in Rot.
STATION  Vorgabe blick=(-106, 16): linke Dachfläche, linke Wand und Schnitt sind zu sehen, Sonne scheint in die Zimmer. zeigt=[h.alles] für das ganze Haus,
         zeigt=[Gerät, Gerät, …] für die Nahaufnahme (nicht das ganze Zimmer, sonst ist das halbe Bild leerer Boden). Abends licht_aus/licht_an="nacht" mit an=h.lampen_an().
         Spielt eine Nahaufnahme nachts, steht dort auch licht_aus="nacht" und da=h.lampen_an(), sonst ist es im Technikraum plötzlich Tag. Um 22 Uhr brennt Licht in jedem Zimmer.
         Ein Kellerraum ist ohne Lampe dunkel: da=[h.licht["technik"]]. Die Stationen „ganz“ füllen das Bild erst, wenn das Haus niedrig bleibt: Keller nur, wenn der Film ihn braucht.
"""
from types import SimpleNamespace

import szene_kern as K
from szene_kern import *
from szene_kern import _bsdf, _fase, _laub, _laubfarbe, _lin, _netz, _richten


def _teil(name, *teile):
    w = gruppe(*[t for t in teile if t is not None]); w.name = name
    return w


def _prisma(punkte, y0, y1, mat, fase=0.0):
    """Vieleck in der x-z-Ebene, von y0 bis y1 gezogen."""
    n = len(punkte); e = [(x, y, z) for y in (y0, y1) for x, z in punkte]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return _fase(_richten(_netz("prisma", e, f, mat, glatt=False)), fase)


def _wand_farbe(farbe):
    return stoff(farbe, rau=.85)


def lichtpunkt(ort, watt=60, farbe="#ffd9a0", radius=.12):
    l = bpy.data.lights.new("lampe", "POINT"); l.energy = watt; l.color = (1, .78, .52); l.shadow_soft_size = radius
    o = bpy.data.objects.new("lampe", l); o.location = ort; bpy.context.collection.objects.link(o)
    return o


# ---------- Geräte
def aussengeraet(ort, drehung=0, farbe="#eceae4"):
    x, y, z = ort; b, t, hh = 1.05, .42, .95; g = lack(farbe, rau=.5); d = lack("#2b2f33", rau=.5)
    k = kasten((x, y, z + .12 + hh / 2), (b, t, hh), g, .03); vorn = y - t / 2
    ring = drehkoerper([(.36, 0), (.40, 0), (.40, .03), (.36, .03), (.36, 0)], d, (0, 0, 0)); loch_ = zylinder((0, 0, 0), .36, .012, lack("#15181a", rau=.7), 0)
    gitter = [drehkoerper([(r, 0), (r + .007, 0), (r + .007, .012), (r, .012), (r, 0)], d, (0, 0, .02)) for r in (.05, .1, .15, .2, .25, .3)]
    fluegel = []
    for i in range(3):
        w = i * 2.094; q = kasten((.17 * math.cos(w), .17 * math.sin(w), .012), (.28, .12, .012), lack("#4a5157", rau=.5), .004); fluegel.append(drehe(q, z=math.degrees(w)))
    luefter = _teil("luefter", ring, loch_, *gitter, *fluegel); luefter.matrix_basis = Matrix.Translation((x - .14, vorn - .001, z + .12 + hh * .5)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    schlitze = [kasten((x + .4, vorn - .002, z + .4 + i * .055), (.16, .01, .018), d, .002) for i in range(9)]
    fuss = [kasten((x + s * .38, y, z + .06), (.12, t + .06, .12), d, .01) for s in (-1, 1)]
    platte = kasten((x, y, z - .02), (b + .25, t + .25, .08), stoff("#a9a69e", rau=.9), .01)
    w = _teil("aussengeraet", k, luefter, *schlitze, *fuss, platte)
    return drehe_um(w, (x, y, z), drehung)


def drehe_um(o, ort, grad):
    o.matrix_basis = Matrix.Translation(Vector(ort)) @ Matrix.Rotation(math.radians(grad), 4, "Z") @ Matrix.Translation(-Vector(ort)) @ o.matrix_basis
    return o


def schrank(ort, mass, farbe="#eeece6", anzeige=None):
    x, y, z = ort; b, t, hh = mass; v = y - t / 2; d = lack("#33393d", rau=.45)
    teile = [kasten((x, y, z + hh / 2), mass, lack(farbe, rau=.38), min(.025, b * .06)), kasten((x, v - .001, z + hh * .18), (b * .96, .006, .008), d, 0)]
    if anzeige:
        teile += [kasten((x, v - .003, z + hh * .72), (b * .42, .01, min(.12, hh * .16)), d, .004), kasten((x, v - .009, z + hh * .72), (b * .34, .004, min(.07, hh * .09)), leuchten(anzeige, 1.2), 0)]
    return _teil("geraet", *teile)


def batterie(ort, faecher=8, farbe="#f0eee9", an="#54d08a", mass=(.62, .26, 1.25)):
    x, y, z = ort; b, t, hh = mass; v = y - t / 2; dunkel = lack("#1d2326", rau=.4); f = []
    teile = [kasten((x, y, z + hh / 2 + .06), mass, lack(farbe, rau=.35), .04), kasten((x, v - .002, z + .06 + hh * .5), (b * .74, .012, hh * .82), dunkel, .012)]
    s = hh * .76 / faecher
    for i in range(faecher):
        zz = z + .06 + hh * .12 + s * (i + .5); teile.append(kasten((x, v - .009, zz), (b * .62, .008, s * .66), lack("#343d41", rau=.4), .003))
        f.append(kasten((x, v - .014, zz), (b * .62, .008, s * .66), leuchten(an, 1.5), .003))
    return _teil("batterie", *teile), f


def speicher(ort, radius=.33, hoehe=1.7, wasser_farbe="#d9683c", mantel="#e9e7e1"):
    x, y, z = ort; s = (200, 330)
    aussen = behaelter((x, y, z + .08), radius, hoehe, lack(mantel, rau=.4), wand=.015, schnitt=s)
    daemm = drehkoerper([(radius - .075, .02), (radius - .016, .02), (radius - .016, hoehe - .02), (radius - .075, hoehe - .02), (radius - .075, .02)], stoff("#e3c46a", rau=.95), (x, y, z + .08), s)
    kessel = drehkoerper([(radius - .09, .06), (radius - .076, .06), (radius - .076, hoehe - .08), (radius - .09, hoehe - .08), (radius - .09, .06)], metall("#b9bcbe", rau=.25), (x, y, z + .08), s)
    deckel = drehkoerper([(.0001, 0), (radius, 0), (radius, .04), (radius * .8, .07), (.0001, .08), (.0001, 0)], lack("#3a4146", rau=.4), (x, y, z + .08 + hoehe))
    fuss = [zylinder((x + math.cos(a) * radius * .7, y + math.sin(a) * radius * .7, z), .03, .09, lack("#3a4146"), .004) for a in (.8, 2.4, 4, 5.5)]
    inhalt = fuellung((x, y, z + .08), radius - .078, hoehe - .12, wasser(wasser_farbe), wand=.014, schnitt=(s[0] + 1, s[1] - 1))
    return _teil("speicher", aussen, daemm, kessel, deckel, *fuss), inhalt


def heizkoerper(ort, breite=1.0, hoehe=.55):
    x, y, z = ort; m = lack("#f4f3ef", rau=.35); n = int(breite / .055)
    teile = [kasten((x - breite / 2 + (i + .5) * breite / n, y - .05, z + .12 + hoehe / 2), (breite / n * .62, .05, hoehe), m, .012) for i in range(n)]
    teile += [kasten((x, y - .045, z + .12 + hoehe * q), (breite, .035, .035), m, .01) for q in (.06, .94)]
    return _teil("heizkoerper", *teile)


# ---------- Möbel, die es frei nicht modern gibt
def _polster(ort, mass, mat, rund=.05):
    o = kasten(ort, mass, mat, min(rund, min(mass) * .45)); o.modifiers["fase"].segments = 6
    return o


def _sofa(x, y, z, b, farbe, drehung=0):
    m = stoff(farbe, rau=.95); holz = stoff("#7a5638", rau=.6); n = max(2, round(b / .8)); s = (b - .36) / n
    t = [_polster((x, y, z + .24), (b, .88, .2), m), _polster((x, y + .36, z + .52), (b, .18, .5), m)]
    t += [_polster((x + q * (b / 2 - .09), y, z + .4), (.18, .88, .36), m, .06) for q in (-1, 1)]
    for i in range(n):
        xx = x - b / 2 + .18 + s * (i + .5); t += [_polster((xx, y - .06, z + .41), (s - .015, .72, .17), m, .06), drehe(_polster((xx, y + .22, z + .64), (s - .03, .16, .42), m, .07), x=-10)]
    t.append(drehe(_polster((x - b * .28, y + .05, z + .62), (.42, .13, .4), stoff("#d79a3f", rau=.95), .06), x=-18, z=12))
    t += [zylinder((x + q * (b / 2 - .12), y + p * .34, z), .02, .15, holz, .002) for q in (-1, 1) for p in (-1, 1)]
    return drehe_um(_teil("sofa", *t), (x, y, z), drehung)


def _bett(x, y, z, b, decke):
    holz = textur("oak_veneer_01", 1.2, hell=1.35); weiss = stoff("#f2eee6", rau=.95); d = stoff(decke, rau=.95)
    t = [_polster((x, y, z + .2), (b + .08, 2.06, .2), holz, .02), _polster((x, y, z + .39), (b, 2, .2), weiss), kasten((x, y + 1.02, z + .55), (b + .1, .06, .95), holz, .015)]
    t += [drehe(_polster((x + q * b * .25, y + .7, z + .58), (b * .44, .5, .16), weiss, .07), x=14) for q in (-1, 1)]
    n = 40; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij")
    hoch = .11 * (1 - np.abs(u) ** 8) * (1 - np.abs(v) ** 10) + .012 * np.sin(u * 7 + v * 3) + .009 * np.sin(v * 11 - u * 4)
    fall = np.where(np.abs(u) > .9, -(np.abs(u) - .9) * 2.4, 0)
    e = np.stack([x + u * (b / 2 + .06), y - .32 + v * .72, z + .5 + hoch + fall], -1).reshape(-1, 3)
    t.append(_netz("decke", e, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], d))
    return _teil("bett", *t)


def _bild(x, y, z, b, hh, farben):
    t = [kasten((x, y, z), (b, .03, hh), stoff("#5b4330", rau=.5), .004), kasten((x, y - .016, z), (b - .06, .006, hh - .06), stoff("#f3efe6", rau=.9), 0)]
    a, c, d = farben; t += [kasten((x, y - .02, z - hh * .13), (b * .62, .003, hh * .34), stoff(a, rau=.9), 0), kasten((x + b * .06, y - .023, z + hh * .1), (b * .3, .003, hh * .3), stoff(c, rau=.9), 0), kasten((x - b * .12, y - .026, z - hh * .02), (b * .2, .003, hh * .2), stoff(d, rau=.9), 0)]
    return _teil("bild", *t)


def _teppich(x, y, z, b, t, farbe):
    return _polster((x, y, z + .012), (b, t, .022), _bsdf(f"teppich{farbe}", Base_Color=_lin(farbe), Roughness=1, Sheen_Weight=.4), .01)


def _buecher(x, y, z, b, saat=1):
    rnd = np.random.default_rng(saat); t = []; p = 0
    while p < b - .03:
        d = rnd.uniform(.02, .045); hh = rnd.uniform(.18, .27); f = ("#b5523a", "#2f5d62", "#d9a441", "#e6dfd0", "#46536b", "#7d8f69")[rnd.integers(6)]
        t.append(kasten((x - b / 2 + p + d / 2, y, z + hh / 2), (d * .94, .17, hh), stoff(f, rau=.8), .002)); p += d
        if rnd.random() < .12:
            p += .12
    return t


def _regal(x, y, z, b, hh, saat=1, inhalt="buecher"):
    holz = textur("oak_veneer_01", 1.2, hell=1.35); n = max(2, round(hh / .36)); t = [kasten((x + q * b / 2, y, z + hh / 2), (.025, .28, hh), holz, .003) for q in (-1, 1)]
    for i in range(n + 1):
        t.append(kasten((x, y, z + .02 + (hh - .04) * i / n), (b, .28, .025), holz, .003))
        if i < n and inhalt == "kisten":
            q = b / 3; t += [_polster((x - b / 2 + q * (k + .5), y, z + .035 + (hh - .04) * i / n + h_ / 2), (q * .84, .24, h_), stoff(("#c9a878", "#e3ded2", "#6f8791", "#a9b3a0")[(i * 2 + k + saat) % 4], rau=.8), .012) for k, h_ in enumerate(((.24, .2, .26), (.2, .26, .16))[i % 2])]
        elif i < n:
            t += _buecher(x + (.06 if i % 2 else -.05), y, z + .035 + (hh - .04) * i / n, b * (.86 if i % 2 else .7), saat * 10 + i)
    return _teil("regal", *t)


def _fernseher(x, y, z, b=1.25):
    return _teil("fernseher", kasten((x, y, z), (b, .04, b * .57), lack("#101214", rau=.25), .006), kasten((x, y - .021, z), (b - .03, .003, b * .57 - .03), lack("#1a2126", rau=.12), 0))


def _kuechenzeile(x, y, z, b, front="#4d6a62"):
    f, pl, gr = lack(front, rau=.5), textur("oak_veneer_01", 1.2, hell=1.35), metall("#c9b58a", rau=.3); n = max(2, round(b / .6)); s = b / n; t = []
    t += [kasten((x, y + .02, z + .05), (b, .5, .1), lack("#23282a"), .003), kasten((x, y, z + .885), (b + .02, .64, .04), pl, .004), kasten((x, y + .3, z + 1.15), (b, .015, .5), stoff("#e9e4d8", rau=.3), .001)]
    for i in range(n):
        xx = x - b / 2 + s * (i + .5); t += [kasten((xx, y, z + .48), (s - .006, .6, .75), f, .004), kasten((xx, y - .31, z + .8), (s * .4, .014, .012), gr, .003)]
        if i != 1:
            t.append(kasten((xx, y + .14, z + 1.78), (s - .006, .34, .62), f, .004))
    xx = x - b / 2 + s * 1.5
    t += [kasten((xx, y, z + .909), (s * .9, .5, .008), lack("#121416", rau=.1), .002), kasten((xx, y - .302, z + .5), (s * .82, .01, .45), lack("#15181a", rau=.12), .004), kasten((xx, y + .14, z + 1.66), (s * .9, .3, .12), metall("#c8cacb", rau=.3), .01), kasten((xx, y + .2, z + 2.0), (.22, .2, .6), metall("#c8cacb", rau=.3), .01)]
    t += [rohr([(x + b / 2 - .4, y + .2, z + .9), (x + b / 2 - .4, y + .2, z + 1.2), (x + b / 2 - .4, y, z + 1.2), (x + b / 2 - .4, y, z + 1.12)], .012, metall("#d5d7d8", rau=.15), .06)]
    return _teil("kueche", *t)


def _bad(x0, x1, y, z):
    w = lack("#f7f6f2", rau=.12); c = metall("#d8dadb", rau=.12); xw = x0 + .55; xb = x1 - .75
    becken = [_polster((xw, y - .24, z + .8), (.75, .46, .14), w, .05), _polster((xw, y - .24, z + .5), (.7, .42, .42), textur("oak_veneer_01", 1.2, hell=1.35), .01), rohr([(xw, y - .08, z + .87), (xw, y - .08, z + 1.05), (xw, y - .24, z + 1.05), (xw, y - .24, z + 1.0)], .012, c, .05),
              kasten((xw, y - .012, z + 1.55), (.7, .02, .85), metall("#dfe6e8", rau=.03), .003)]
    bw = max(.9, min(1.6, x1 - x0 - 2.0)); xk = x0 + 1.45
    if x1 - x0 > 2.7:      # WC mit Spülkasten: r.wc in der Zimmerbeschreibung
        becken += [_polster((xk, y - .09, z + .8), (.42, .16, .4), w, .03), _polster((xk, y - .42, z + .3), (.37, .52, .28), w, .13), _polster((xk, y - .42, z + .455), (.39, .5, .035), lack("#ffffff", rau=.2), .017), kasten((xk, y - .172, z + .9), (.14, .006, .07), c, .002)]
    wanne = kasten((xb, y - .42, z + .29), (bw, .78, .58), w, .1); innen = kasten((xb, y - .42, z + .4), (bw - .14, .64, .5), None, 0); K._bool(wanne, innen)
    return _teil("bad", *becken, wanne)


EINRICHTUNG = ("wohnen", "kueche", "essen", "schlafen", "kinder", "buero", "bad", "flur", "technik", "lager", "leer")


class Haus:
    def __init__(self, breite=8.6, tiefe=4.2, neigung=38, keller=False, putz="#f1ece2", seite="holz", ziegel="#3b4147", eg=(("technik", .36), ("wohnen", .64)),
                 og=(("schlafen", .5), ("buero", .5)), ug=(("technik", .4), ("lager", .6)), garten=True, hoehe=2.55, drempel=1.15, terrasse=True, trennwand=False, schichten=False):
        if K._szene is None:
            raise SystemExit("Erst S = Szene(__file__, …) anlegen, dann h = Haus(…).")
        K._szene.haus = True
        self.b, self.t = breite, tiefe; b2, t2 = breite / 2, tiefe / 2; self.wd = .36; self.decke = .26
        self.links, self.rechts, self.vorn, self.hinten = -b2, b2, -t2, t2; self.tan = math.tan(math.radians(neigung)); self.neig = math.radians(neigung)
        self.raum, self.licht, self.zimmer, self._klein = {}, {}, {}, {}; K._szene.lampen_haus = self.licht.values()
        self.zeg, self.zog = 0.0, hoehe + self.decke; self.zug = -(2.3 + self.decke); self.drempel = drempel
        self.keller = keller; zt = self.zog + drempel; self.first = zt + b2 * self.tan; self.traufe = zt
        weiss, innen = _wand_farbe("#f4f0e7"), .012
        aussen = {"holz": _wand_farbe(putz), "klinker": textur("brick_wall_006", 1.6), "putz": _wand_farbe(putz)}[seite]
        stein, daemm, beton = textur("red_brick", .9, farbe="#e8b9a0"), stoff("#e6cf86", rau=.95), textur("concrete_floor_01", 1.4, farbe="#d8d6cf")
        rohbau = []; unten = self.zug if keller else -self.decke
        # Seitenwände in Schichten: außen Verkleidung, Dämmung, Mauerwerk, innen Putz. Vorn sieht man den Aufbau.
        for s in (-1, 1):
            hoch = lambda x: zt + (b2 - abs(x)) * self.tan - .06
            for d0, d1, m in ((0, .035, aussen), (.035, .14, daemm), (.14, .345, stein), (.345, .36, weiss)) if schichten else ((0, .035, aussen), (.035, .36, weiss)):
                x0, x1 = s * (b2 - d0), s * (b2 - d1); w = _prisma([(x0, self.zeg - self.decke), (x1, self.zeg - self.decke), (x1, hoch(x1)), (x0, hoch(x0))], -t2, t2, m)
                rohbau.append(w)
            lagen = rohbau[-4 if schichten else -2:]; fenster = ((tiefe * .22, 1.4, 1.2, 1.5),) if s < 0 else ((-tiefe * .2, 1.2, 1.25, 2.1), (tiefe * .22, 1.2, 1.1, 2.1))
            for (yy, zz, bb, hh) in fenster:
                for w in lagen:
                    loch(w, (s * (b2 - .18), yy, zz), (.8, bb, hh))
                rohbau.append(self._fenster(s * (b2 - .1), yy, zz, bb, hh, s))
            if seite == "holz":      # senkrechte Latten, jede mit eigenem Ton
                toene = [stoff(f, rau=.65) for f in ("#d3a066", "#c79358", "#dcae78")]; n = int(tiefe / .085)
                for i in range(n):
                    y = -t2 + (i + .5) * tiefe / n; ganz = [(self.zeg - .1, zt - .02)]
                    for yy, zz, bb, hh in fenster:
                        if abs(y - yy) < bb / 2 + .06:
                            ganz = [(ganz[0][0], zz - hh / 2 - .05), (zz + hh / 2 + .02, ganz[0][1])]
                    rohbau += [kasten((s * (b2 + .018), y, (u + o) / 2), (.036, .058, o - u), toene[i * 7 % 5 % 3], .004) for u, o in ganz if o - u > .05]
        # Rückwand, innen hell
        giebel = lambda r, u: [(-b2 + r, u), (b2 - r, u), (b2 - r, zt + r * self.tan - .08), (0, self.first - .08), (-b2 + r, zt + r * self.tan - .08)]
        rueck = _prisma(giebel(.02, -self.decke), t2 - .3, t2 - .02, _wand_farbe(putz)); hell = _prisma(giebel(.3, -self.decke), t2 - .315, t2 - .3, weiss)
        self.yh = t2 - .315
        # Decken und Böden
        platte = lambda z, m: kasten((0, 0, z - self.decke / 2 - .01), (breite - .28, tiefe - .04, self.decke - .02), m, .004)
        rohbau += [platte(self.zog, weiss), platte(self.zeg, weiss)]
        if keller:
            ke = textur("concrete_wall_006", 1.6, farbe="#d9d7d0")
            for s in (-1, 1):
                rohbau.append(kasten((s * (b2 - .16), 0, (self.zug - .25 - self.decke) / 2), (.32, tiefe - .02, -self.zug + .25 - self.decke), ke, .006))
            rohbau += [kasten((0, t2 - .15, (self.zug - self.decke) / 2), (breite - .02, .28, -self.zug - self.decke), _wand_farbe("#e9e6de"), 0), platte(self.zug, beton)]
        geschosse = [("eg", self.zeg, hoehe, eg), ("og", self.zog, None, og)] + ([("ug", self.zug, 2.3, ug)] if keller else [])
        for g, z, hh, liste in geschosse:
            innenb = breite - 2 * self.wd; x = -b2 + self.wd; summe = sum(a for _, a in liste)
            wand_da = lambda i: g != "og" or trennwand or "bad" in (liste[i][0], liste[i + 1][0])
            for i, (art, anteil) in enumerate(liste):
                bb = innenb * anteil / summe; name = next(n for n in (art, *(f"{art}{k}" for k in range(2, 20))) if n not in self.raum)
                r = SimpleNamespace(art=art, x0=x + (.05 if i and wand_da(i - 1) else 0), x1=x + bb - (.05 if i < len(liste) - 1 and wand_da(i) else 0), boden=z + .02, vorn=-t2, hinten=self.yh if g != "ug" else t2 - .3, geschoss=g)
                r.xm = (r.x0 + r.x1) / 2; r.decke = z + hh if hh else min(self._dachinnen(r.x0 + .3), self._dachinnen(r.x1 - .3)); r.hoch = self._dachinnen(r.xm) if not hh else r.decke
                r.frei = r.x0 + .3 * (tiefe * (1 if not i else .6 if g == "og" else .8) if not i or wand_da(i - 1) else 0)
                self.raum[name] = r; x += bb
                if i < len(liste) - 1 and wand_da(i):      # Zwischenwand mit Tür, vorn zurückgesetzt
                    wx = x; oben = self._dachinnen(wx) if g == "og" else z + hh
                    vorn = -t2 + tiefe * (.2 if g != "og" else .4); wand = kasten((wx, (self.yh + vorn) / 2, z + (oben - z) / 2), (.1, self.yh - vorn, oben - z), weiss, .003)
                    loch(wand, (wx, .35, z + 1.0), (.3, .85, 2.04)); rohbau.append(wand)
                self._einrichten(name, r)
        self._dachstuhl(ziegel, putz)
        self.alles = _teil("haus", rueck, hell, *rohbau, self._dachteile)
        self.garten = self._garten(garten, terrasse) if garten else None

    # Innenkante der Dachschräge
    def _dachinnen(self, x):
        return self.traufe + (self.b / 2 - abs(x)) * self.tan - .1

    def _fenster(self, x, y, z, b, h, s):
        r = lack("#3b4245", rau=.45); g = glas("#dfeaec"); t = [kasten((x, y + q * (b / 2 - .03), z), (.09, .06, h), r, .006) for q in (-1, 1)]
        t += [kasten((x, y, z + q * (h / 2 - .03)), (.09, b, .06), r, .006) for q in (-1, 1)] + [kasten((x, y, z), (.06, .045, h), r, .004), kasten((x, y, z), (.012, b - .08, h - .08), g, 0)]
        t.append(kasten((x + s * .11, y, z - h / 2 - .015), (.22, b + .1, .03), stoff("#d8d2c6", rau=.7), .004))
        return _teil("fenster", *t)

    def dach(self, u, v, seite=-1, ueber=.05):
        ueb = .42; l = (self.b / 2 + ueb) / math.cos(self.neig); s = u * l; nx, nz = math.sin(self.neig), math.cos(self.neig)
        x = -(self.b / 2 + ueb) + s * math.cos(self.neig); z = self.traufe - ueb * self.tan + s * math.sin(self.neig); d = .2 + ueber
        return Vector((-seite * (x - nx * d), self.vorn - .12 + v * (self.t + .3), z + nz * d))

    def _dachstuhl(self, ziegel, putz):
        b2 = self.b / 2; ueb = .42; y0, y1 = self.vorn - .12, self.hinten + .18; c, s = math.cos(self.neig), math.sin(self.neig); l = (b2 + ueb) / c; t = []
        holz, daemm = stoff("#d3a066", rau=.65), stoff("#e6cf86", rau=.95); weiss = _wand_farbe("#f4f0e7")
        m = _ziegelfarbe(ziegel)
        for q in (-1, 1):
            def P(u, d):      # u Meter ab Traufe, d Höhe senkrecht zur Fläche
                x = -(b2 + ueb) + u * c - s * d; return (x if q < 0 else -x, self.traufe - ueb * self.tan + u * s + c * d)
            schicht = lambda u0, u1, d0, d1, mat, a=y0, e=y1: _prisma([P(u0, d0), P(u1, d0), P(u1 + d1 * self.tan * (u1 > l - .3) * 0, d1), P(u0, d1)], a, e, mat)
            t += [schicht((ueb + .3) / c, l, -.1, -.08, weiss, self.vorn, self.yh), schicht(ueb / c * .9, l, -.08, .1, daemm, self.vorn + .01, self.yh + .2), schicht(0, l, .1, .13, holz)]
            t += [schicht(ueb / c * .3, l - .02, -.08, .1, holz, y, y + .08) for y in (self.vorn - .02, self.hinten - .1)]      # sichtbarer Sparren im Schnitt
            t += [schicht(-.02, l, -.06, .17, holz, y0 - .03, y0)]                                               # Ortgang
            # Ziegel als echte Wellenfläche: Reihen greifen übereinander
            reihen = int(l / .34); sp = int((y1 - y0) / .22); nu, nv = 4, 8; pts = []
            us = [(r + k) * l / reihen for r in range(reihen) for k in (0, .06, .5, .999)]; vs = np.linspace(y0 - .04, y1, sp * nv + 1); ph = (vs - vs[0]) / (vs[-1] - vs[0]) * sp * 2 * math.pi
            welle = .03 * np.clip(np.cos(ph), -.35, 1)
            for i, u in enumerate(us):
                k = i % 4; d = .165 + (0 if k == 0 else .045 - .033 * (0, .06, .5, 1)[k])
                for y, w in zip(vs, welle):
                    x, z = P(u, d + w); pts.append((x, y, z))
            n = len(vs); fl = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(us) - 1) for j in range(n - 1)]
            z_ = _netz("ziegel", pts, fl if q < 0 else [f[::-1] for f in fl], m); z_.data.polygons.foreach_set("use_smooth", [bool(i // (n - 1) % 4 in (1, 2)) for i in range(len(fl))]); t.append(z_)
            x, z = P(-.02, .1); zink = metall("#9ea4a6", rau=.35)                                                  # Rinne und Fallrohr
            r = [(.07 * math.cos(a), .07 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)] + [(.06 * math.cos(a), .06 * math.sin(a)) for a in np.linspace(2 * math.pi, math.pi, 14)]
            t.append(_prisma([(x + (-.05 if q < 0 else .05) + p, z + w) for p, w in r], y0 - .02, y1, zink)); xr = x + (-.05 if q < 0 else .05); xw = q * (b2 + .06)
            t.append(rohr([(xr, self.hinten - .1, z - .06), (xr, self.hinten - .1, z - .16), (xw, self.hinten - .1, z - .5), (xw, self.hinten - .1, .02)], .04, zink, .08))
            if q < 0:
                self.rinne = Vector((xr, self.vorn, z - .06)); self.fallrohr = Vector((xw, self.hinten - .1, .02))
        zf = self.traufe - ueb * self.tan + l * s + c * .17
        for i in range(int((y1 - y0) / .36) + 1):
            f = rohr([(0, y0 - .04 + i * .36, zf - .03), (0, min(y1, y0 + .37 + i * .36), zf - .015)], .1, m, 0, 16); t.append(f)
        ka = textur("brick_wall_006", 1.2); kx, ky = .9, self.hinten - 1.0; kz = self._dachinnen(kx)
        t += [kasten((kx, ky, kz + .75), (.5, .5, 1.9), ka, .006), kasten((kx, ky, kz + 1.72), (.62, .62, .07), stoff("#b9b4aa", rau=.8), .008)]
        self._dachteile = _teil("dach", *t)

    def solar(self, spalten=4, reihen=3, seite=-1, v0=.06, v1=.97, u0=.16, u1=.9):
        zelle = _bsdf("solarzelle", Base_Color=_lin("#12305f"), Roughness=.4, Coat_Weight=.35, Coat_Roughness=.12); rahmen, rueck = metall("#23272b", rau=.35), lack("#070a10", rau=.35); silber = metall("#8d97a3", rau=.4)
        o, eu, ev = self.dach(0, 0, seite, .10), None, None; eu = self.dach(1, 0, seite, .10) - o; ev = self.dach(0, 1, seite, .10) - o; lu, lv = eu.length, ev.length; eu.normalize(); ev.normalize(); n = eu.cross(ev) if seite == 1 else ev.cross(eu)
        if n.z < 0:
            n = -n
        t = []; hu, hv = lu * (u1 - u0) / reihen, lv * (v1 - v0) / spalten

        def brett(mu, mv, d, a, b_, dick, mat, fase=0):
            k = kasten((0, 0, 0), (a, b_, dick), mat, fase); k.matrix_basis = Matrix((( eu.x, ev.x, n.x, 0), (eu.y, ev.y, n.y, 0), (eu.z, ev.z, n.z, 0), (0, 0, 0, 1))); k.matrix_basis.translation = o + eu * mu + ev * mv + n * d; return k
        for i in range(reihen):
            for j in range(spalten):
                mu, mv = lu * u0 + hu * (i + .5), lv * v0 + hv * (j + .5); a, b_ = hu - .03, hv - .03
                t += [brett(mu, mv, 0, a, b_, .04, rahmen, .004), brett(mu, mv, .0205, a - .03, b_ - .03, .002, rueck)]
                nu, nv = max(3, round(a / .18)), max(3, round(b_ / .18)); qu, qv = (a - .04) / nu, (b_ - .04) / nv; e, f = [], []
                for x in range(nu):
                    for y in range(nv):
                        x0, y0 = -a / 2 + .02 + x * qu + .004, -b_ / 2 + .02 + y * qv + .004; k = len(e); e += [(x0, y0, 0), (x0 + qu - .008, y0, 0), (x0 + qu - .008, y0 + qv - .008, 0), (x0, y0 + qv - .008, 0)]; f.append((k, k + 1, k + 2, k + 3))
                z = _netz("zellen", e, f, zelle, glatt=False); basis = brett(mu, mv, .0225, .01, .01, .001, rahmen); z.matrix_basis = basis.matrix_basis.copy(); bpy.data.objects.remove(basis); t.append(z)
                t += [brett(mu, mv + b_ * w, .0232, a - .05, .003, .0006, silber) for w in (-.25, 0, .25)]
        self.module = _teil("module", *t)
        return self.module

    def leitung(self, punkte, mat, radius=.012):
        radius = min(radius, .03 if "wasser" in mat.name or "metall" in mat.name else .016)
        return rohr(punkte, radius, mat, .05, 12)

    def zur_lampe(self, x, z, name):
        r = self.raum[name]; y = self.yh - .05; lx, ly = r.xm, (r.vorn + r.hinten) / 2 + .2; hoch = min(r.hoch - .12, r.boden + 2.75) if r.geschoss == "og" else r.decke - .06
        t = next((q for q in self.raum.values() if q.x0 - .1 <= x <= q.x1 + .1 and q.boden - .1 <= z <= q.decke + .1), None)
        if t is None:
            raise SystemExit(f"zur_lampe({x:.2f}, {z:.2f}): Der Punkt liegt in keinem Zimmer. x und z aus dem Zimmer des Geräts nehmen (r.frei … r.x1, r.boden … r.decke).")
        if t.geschoss == r.geschoss:
            return [(x, y, z), (x, y, hoch), (lx, y, hoch), (lx, ly, hoch), (lx, ly, hoch - .2)]
        return [(x, y, z), (x, y, self.zog + .3 if r.geschoss == "og" else r.boden + .3)] + ([(x, y, hoch)] if hoch < self._dachinnen(x) - .1 else [(lx, y, self.zog + .3)]) + [(lx, y, hoch), (lx, ly, hoch), (lx, ly, r.hoch - .3)]

    def vom_dach(self, x, z, seite=-1, u=.42):
        o = self.dach(u, .985, seite, .14); y = self.yh - .05; sx = o.x - seite * .1; sz = self._dachinnen(sx) - .15
        return [tuple(self.dach(u, .06, seite, .14)), tuple(o), (sx, y, sz), (sx, y, self.zog + .16), (x, y, self.zog + .16), (x, y, z)]

    def lampen_an(self):
        return list(self.licht.values())

    def bodenschlange(self, name, mat, abstand=.22, radius=.02, rand=.3):
        r = self.raum[name]; p, y, hin = [], r.vorn + rand * .6, True; z = r.boden + .045
        while y < r.hinten - rand:
            p += [(r.x0 + rand, y, z), (r.x1 - rand, y, z)] if hin else [(r.x1 - rand, y, z), (r.x0 + rand, y, z)]; hin = not hin; y += abstand
        return rohr(p, radius, mat, abstand * .5, 12)

    def _lampe(self, name, r, haengt=True, watt=70):
        x, y = r.xm, (r.vorn + r.hinten) / 2 + .2; oben = r.hoch; z = min(oben - .45, r.boden + 2.0) if haengt else oben - .06; schirm = lack("#e9e2d2", rau=.6)
        if haengt:
            z = max(z, r.boden + 1.75); t = [rohr([(x, y, oben), (x, y, z + .16)], .005, gummi(), 0, 8), drehkoerper([(.03, .17), (.17, .02), (.18, 0), (.165, .0), (.025, .155), (.03, .17)], schirm, (x, y, z))]; birne = kugel((x, y, z + .045), .05, stoff("#d8d2c4", rau=.4)); an = kugel((x, y, z + .045), .052, leuchten("#ffd48a", 14)); pl = lichtpunkt((x, y, z - .08), watt)
        else:
            t = [zylinder((x, y, z), .16, .05, schirm, .01)]; birne = zylinder((x, y, z - .012), .14, .012, stoff("#e8e2d4", rau=.4), .002); an = zylinder((x, y, z - .014), .142, .012, leuchten("#ffd48a", 10), .002); pl = lichtpunkt((x, y, z - .16), watt)
        _teil("lampe", *t, birne); self.licht[name] = _teil("licht_" + name, an, pl, *self._klein.get(name, []))

    def _kleinlicht(self, name, ort, hoehe):
        """Steh- oder Tischlampe mit Stoffschirm: Gehäuse immer da, Schein gehört zu h.licht[name]."""
        x, y, z = ort; r = .17 if hoehe > 1 else .12; u = z + hoehe - r * 1.5; fuss = lack("#2d3336", rau=.5); schirm = [(r, 0), (r * .8, r * 1.5), (r * .78, r * 1.5), (r * .97, 0), (r, 0)]
        self._klein.setdefault(name, []).extend([drehkoerper([(a + .002, b) for a, b in schirm], leuchten("#ffdca6", 2.2), (x, y, u)), lichtpunkt((x, y, u + r * .6), 9 if hoehe > 1 else 5)])
        return _teil("lampe", zylinder((x, y, z), r * .7, .02, fuss, .004), zylinder((x, y, z), .009, hoehe - r, fuss, 0), drehkoerper(schirm, stoff("#efe6d3", rau=.9), (x, y, u)))

    def _einrichten(self, name, r):
        a, x0, x1, xm, yb, yv, z = r.art, r.x0, r.x1, r.xm, r.hinten, r.vorn, r.boden; w = x1 - x0; t = []; vor = set(bpy.data.objects); nass = a in ("bad", "technik", "lager")
        if a not in EINRICHTUNG:
            sys.exit(f"Einrichtung „{a}“ gibt es nicht: {' '.join(EINRICHTUNG)}")
        belag = stoff("#c6c9c6", rau=.4) if a in ("technik", "lager") else stoff("#cfd6d3", rau=.25) if a == "bad" else textur("herringbone_parquet", 1.3, farbe="#d3dde8", hell=2.3) if a in ("wohnen", "essen", "kueche", "flur") else textur("wood_floor", 1.6, farbe="#d6dee6", hell=2.4)
        t.append(kasten((xm, (yv + yb) / 2, z - .012), (w, yb - yv, .024), belag, .002))
        farbe = {"wohnen": "#a9bbae", "schlafen": "#a9b6c0", "kinder": "#e0b56a", "buero": "#dcbfa3", "bad": "#8fb3b0", "essen": "#d8c7a4", "kueche": "#e7dcc6", "technik": "#dfe2df", "lager": "#dcd9d1"}.get(a)
        oben = lambda x: (self._dachinnen(x) if r.geschoss == "og" else r.decke)
        if farbe:      # farbige Rückwand
            t.append(_prisma([(x0, z), (x1, z), (x1, oben(x1))] + ([(0, self._dachinnen(0))] if x0 < 0 < x1 and r.geschoss == "og" else []) + [(x0, oben(x0))], yb - .008, yb - .001, _wand_farbe(farbe)))
        if not nass:
            t.append(kasten((xm, yb - .015, z + .05), (w, .014, .09), lack("#f7f4ec"), .002))
        yb -= .01
        if a == "wohnen":
            t += [_teppich(xm + .1, yb - 1.75, z, min(2.6, w * .62), 1.7, "#dcd2bd"), _sofa(xm + .1, yb - .55, z, min(2.3, w * .55), "#3f5f63"), modell("coffee_table_round_01", (xm + .1, yb - 1.75, z + .02), hoehe=.4), modell("mid_century_lounge_chair", (x1 - .75, yb - 1.9, z), hoehe=1.0, drehung=-65),
                  _bild(xm - .25, yb, z + 1.65, .75, .55, ("#d79a3f", "#b5523a", "#2f4f55")), _bild(xm + .5, yb, z + 1.7, .42, .55, ("#2f5d62", "#d9a441", "#e0c9a6")), modell("potted_plant_01", (x0 + .4, yb - .9, z), hoehe=1.25), modell("modern_wooden_cabinet", (x1 - .3, yb - 3.2, z), breite=1.5, drehung=-90) if yb - yv > 4.4 else None]
            t.append(self._kleinlicht(name, (xm + .1 - min(2.3, w * .55) / 2 - .3, yb - .35, z), 1.5))
            if w > 3.8:
                t.append(_regal(x1 - .5, yb - .16, z, .85, 1.9, 3))
        elif a in ("kueche", "essen"):
            if a == "kueche":
                t.append(_kuechenzeile(xm - w * .06, yb - .33, z, min(3.0, w * .84)))
            else:
                t += [_bild(xm, yb, z + 1.6, .95, .6, ("#b5523a", "#d9a441", "#2f5d62")), modell("potted_plant_02", (x1 - .4, yb - .4, z), hoehe=.95)]
            tx, ty = xm, yb - 2.1; holz = textur("oak_veneer_01", 1.2, hell=1.35); tb = min(1.7, w * .55)
            t += [_polster((tx, ty, z + .74), (tb, .85, .04), holz, .01)] + [zylinder((tx + p * (tb / 2 - .1), ty + q * .33, z), .025, .72, holz, .003) for p in (-1, 1) for q in (-1, 1)]
            t += [modell("dining_chair_02", (tx + p * tb * .23, ty + q * .62, z), hoehe=.92, drehung=0 if q > 0 else 180) for p in (-1, 1) for q in (-1, 1)] + [modell("potted_plant_04", (tx, ty, z + .76), hoehe=.24)]
        elif a in ("schlafen", "kinder"):
            bb = 1.6 if a == "schlafen" and w > 2.7 else .95; xb = xm if a == "schlafen" else xm - w * .12
            t += [_teppich(xb, yb - 1.5, z, bb + 1.0, 1.7, "#e3d6c0"), _bett(xb, yb - 1.1, z, bb, "#5d7a8c" if a == "schlafen" else "#c9573d"), _bild(xb, yb, z + 1.5, .8, .5, ("#5d7a8c", "#d9a441", "#b5523a"))]
            t += [modell("side_table_01", (xb + q * (bb / 2 + .35), yb - .3, z), hoehe=.48) for q in ((-1, 1) if a == "schlafen" and w > 3 else (1,))] + [modell("potted_plant_04", (xb + bb / 2 + .35, yb - .3, z + .48), hoehe=.26)]
            t.append(self._kleinlicht(name, (xb + (bb / 2 + .35) * (-1 if a == "schlafen" and w > 3 else 1), yb - .3 - (0 if a == "schlafen" and w > 3 else .1), z + .48), .42))
            if a == "kinder":
                t.append(_regal(xb + bb / 2 + 1.05, yb - .16, z, .7, 1.1, 5) if w > 3 else None)
        elif a == "buero":
            holz = textur("oak_veneer_01", 1.2, hell=1.35); tx = xm - .1; tb = min(1.6, w * .55)
            t += [_polster((tx, yb - .42, z + .73), (tb, .75, .035), holz, .008)] + [kasten((tx + q * (tb / 2 - .05), yb - .42, z + .36), (.04, .65, .71), lack("#2d3336"), .004) for q in (-1, 1)]
            t += [_fernseher(tx - .1, yb - .2, z + 1.08, .72), kasten((tx - .1, yb - .22, z + .8), (.05, .05, .16), lack("#2d3336"), .004), kasten((tx - .1, yb - .58, z + .757), (.42, .13, .016), lack("#e8e6e0"), .004), modell("mid_century_lounge_chair", (tx + .05, yb - 1.25, z), hoehe=1.05, drehung=165), modell("potted_plant_02", (x0 + .45, yb - .5, z), hoehe=.95),
                  _teppich(tx, yb - 1.3, z, 1.9, 1.5, "#d9cbb2"), _bild(tx + tb * .32, yb, z + 1.6, .45, .55, ("#2f5d62", "#d9a441", "#b5523a"))]
        elif a == "bad":
            t.append(_bad(x0, x1, yb, z)); t.append(modell("potted_plant_04", (x0 + .28, yb - .2, z + .88), hoehe=.24))
        elif a == "flur":
            t += [modell("side_table_01", (xm, yb - .3, z), hoehe=.7), _bild(xm, yb, z + 1.55, .6, .8, ("#d79a3f", "#2f5d62", "#b5523a"))]
        elif a == "technik" and w > 1.8:      # Regal an der rechten Wand, damit der Raum benutzt aussieht; die Rückwand bleibt frei
            t.append(drehe_um(_regal(x1 - .16, yb - .95, z, 1.2, 1.9, 6, "kisten"), (x1 - .16, yb - .95, z), -90))
        elif a == "lager":
            t.append(_regal(xm, yb - .16, z, min(1.8, w * .6), 1.7, 8))
        self._lampe(name, r, haengt=not nass and r.geschoss != "ug", watt=max(34, 19 * w))
        # Mitte hinten im Zimmer: worauf die Nahaufnahme zielt
        self.zimmer[name] = _teil("zimmer_" + name, *[o for o in t if o is not None])

    def _garten(self, art, terrasse):
        b, t = self.b + 4.6, self.t + 3.4; tief = (-self.zug + .55) if self.keller else .38; y = .55; b, t, y = (self.b + 3.4, self.t + 2.2, 1.1) if self.keller else (b, t, y); erde = textur("brown_mud_dry", 1.6, farbe="#c9b096", hell=1.7); gras = _bsdf("grund-gras", Base_Color=_lin("#6d7f48"), Roughness=.95)
        erde = erde if self.keller else stoff("#dcd8cf", rau=.8)      # ohne Keller eine schlichte helle Platte wie im Architekturmodell
        q = []; b2 = self.b / 2; o = -.12
        if self.keller:      # Erde rings um den Keller, vorn bündig mit dem Schnitt
            q = [block((s * (b / 4 + b2 / 2 + .0), y, o - tief), (b / 2 - b2, t, tief), erde, gras, .012) for s in (-1, 1)]
            q += [block((0, (self.t / 2 + y + t / 2) / 2, o - tief), (self.b, y + t / 2 - self.t / 2, tief), erde, gras, .012), block((0, 0, o - tief), (self.b, self.t, tief + self.zug - self.decke - o), erde)]
        else:
            q = [block((0, y, o - tief), (b, t, tief), erde, gras, .012)]
        q = [x for x in q if x is not None]; rnd = np.random.default_rng(4)
        steine = [kugel((rnd.uniform(-b / 2 + .3, b / 2 - .3), y - t / 2 + rnd.uniform(-.02, .05), o - rnd.uniform(.25, max(.3, tief - .15))), rnd.uniform(.04, .13), stoff(f, rau=.9)) for f in ("#a39a8c", "#8b8377", "#b9afa0") for _ in range(0 if not self.keller else 6)]
        if self.keller:
            for k in [k for k in steine if abs(k.location.x) < b2 + .15]:
                steine.remove(k); bpy.data.objects.remove(k)
        flaeche = [(-(b2 + b / 2) / 2, y, b / 2 - b2, t), ((b2 + b / 2) / 2, y, b / 2 - b2, t), (0, (self.t / 2 + y + t / 2) / 2, self.b, y + t / 2 - self.t / 2)] + ([] if self.keller else [(0, (y - t / 2 - self.t / 2) / 2, self.b, self.t / 2 + y - t / 2 if self.t / 2 + y - t / 2 > 0 else t / 2 - y - self.t / 2)])
        for fx, fy, fb, ft in flaeche:
            if fb > .1 and ft > .1:
                q.append(rasen((fx, fy, o + .01), (fb - .03, ft - .03), .075, min(2600, 60000 / (fb * ft)), "#8ba35c"))
        if terrasse and not self.keller:
            pl = stoff("#cfc8bb", rau=.85); dv = t / 2 - y - self.t / 2
            q += [kasten((self.b * .1 + i * .82 - 1.6, -self.t / 2 - dv / 2 + .03, o + .06), (.79, dv - .12, .06), pl, .012) for i in range(6)]
        hx = b2 + (b / 2 - b2) * .82; hinten = y + t / 2
        if K._szene.textseite != "links":      # sonst steht der Baum im Text
            q.append(baum((-hx * .98, hinten - .5, o), 6.2, 3.0, saat=3, farbe="#8aa35c"))
        q += [baum((hx * .98, hinten - .5, o), 5.6, 2.7, saat=5, farbe="#98ae66"), baum((-b2 * .3, hinten - .1, o), 7.4, 3.4, saat=8, farbe="#90a862"), busch((0, hinten - .32, o), 1.15, self.b * .95, .55, saat=2, farbe="#557f3a"), busch((-b2 - .55, -.2, o), .6, .75, saat=4), busch((-b2 - .5, 1.9, o), .8, .85, saat=7, farbe="#7b8f3f"), busch((hx, .3, o), .7, .8, saat=9), busch((hx * .96, -1.2, o), .5, .65, saat=11, farbe="#8aa04a")]
        return _teil("garten", *q, *steine)


def _ziegelfarbe(farbe):
    """Dachziegel mit Farbunterschied von Ziegel zu Ziegel."""
    m = stoff(farbe, rau=.62); m = m.copy(); t = m.node_tree; b = next(k for k in t.nodes if k.type == "BSDF_PRINCIPLED")
    k = t.nodes.new("ShaderNodeTexCoord"); s = t.nodes.new("ShaderNodeMapping"); w = t.nodes.new("ShaderNodeTexWhiteNoise"); sn = t.nodes.new("ShaderNodeVectorMath"); h = t.nodes.new("ShaderNodeHueSaturation"); r = t.nodes.new("ShaderNodeMapRange")
    sn.operation = "SNAP"; sn.inputs[1].default_value = (.26, .22, 10); t.links.new(k.outputs["Object"], sn.inputs[0]); t.links.new(sn.outputs[0], w.inputs["Vector"]); t.links.new(w.outputs["Value"], r.inputs["Value"])
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .72, 1.25; t.links.new(r.outputs[0], h.inputs["Value"]); h.inputs["Color"].default_value = _lin(farbe); t.links.new(h.outputs[0], b.inputs["Base Color"])
    t.nodes.remove(s)
    return m
