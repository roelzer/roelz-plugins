#!/usr/bin/env python3
"""Beispiel für einen Kinofilm aus Code: ein Dampfer aus Klemmbausteinen, drei Einstellungen (24.12.2026).

  A  Nahaufnahme, Steine klicken zusammen   B  Fahrt am Rumpf entlang, er baut sich auf   C  Nacht, Meer aus Steinen, Bugwelle
Kopieren nach video/<name>/arbeit/szene.py und das Motiv austauschen: Bauplan (schiff), Umgebung (meer), Licht, Fahrt.
  bash <P>/fach/video/scripts/blender.sh video/<name>/arbeit/szene.py probe C 640 16 10,60      einzelne Bilder
  RENDER_MINUTEN=600 bash … szene.py film C 1280 16                                             ganze Einstellung, setzt fort
Einstellung A braucht die Textur: polyhaven.py textur dark_wood --ziel video/<name>/arbeit/tex
"""
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["<P>/fach/video/scripts", os.path.join(HIER, "../../scripts")]     # <P> = Plugin-Ordner eintragen
import bpy
import numpy as np
from mathutils import Vector
import kino_kern as K

DAUER = dict(A=3.0, B=3.25, C=4.0)
rng = np.random.default_rng(7)
ROT, SCHWARZ, WEISS, GELB, SAND, OCKER = (K.linear(x) for x in ("b3000c", "0d0e10", "f1eee4", "f2b705", "c9a873", "a8622c"))
WARM = np.array([1, .43, .11])
DUNST = ((.0035, .007, .017), 150, 330)      # Farbe, ab Entfernung, Weite

# ---------- Rumpf
L_, B_ = 176, 10.0
def umriss(n=1500):
    t = np.linspace(0, 1, n); y = np.ones(n)
    v = t > .66; u = (t[v] - .66) / .34; y[v] = 1 - u ** 2.1
    h = t < .16; u = (.16 - t[h]) / .16; y[h] = np.sqrt(np.clip(1 - u ** 2.4, 0, 1))
    return t * L_, y * B_
UX, UY = umriss(); _d = np.r_[0, np.cumsum(np.hypot(np.diff(UX), np.diff(UY)))]
def hb(x): return np.where((x < 0) | (x > L_), -1, np.interp(x, UX, UY))
def heben(x):  # Deckslinie steigt zu Bug und Heck
    t = x / L_; return np.where(t > .7, ((t - .7) / .3) ** 2 * 4.4, 0) + np.where(t < .2, ((.2 - t) / .2) ** 2 * 2.4, 0)

def schiff():
    """Teileliste je Bausteinart: [ort, drehung_z, farbe, leucht]."""
    T = {k: [] for k in ("4", "2", "p24", "r1", "f4", "l1", "m1", "w2")}
    def ab(art, x, y, z, r=0, f=WEISS, l=0): T[art].append((x, y, z, r, *f, l))
    ges = _d[-1]
    for k in range(-3, 15):
        z = k * 1.2
        for sgn in (1, -1):
            s = (k % 2) * 2 + .2
            while s < ges - .3:
                x, y = np.interp(s, _d, UX), np.interp(s, _d, UY)
                x2 = np.interp(s + 4, _d, UX)
                st = (s > ges - 14) or (abs(x - x2) < 3.6)
                art, len_ = ("2", 2) if st else ("4", 4)
                m = min(s + len_ / 2, ges); xm, ym = np.interp(m, _d, UX), np.interp(m, _d, UY)
                e = .4; r = math.atan2(np.interp(m + e, _d, UY) - np.interp(m - e, _d, UY), np.interp(m + e, _d, UX) - np.interp(m - e, _d, UX))
                gz = 9.6 + round(float(heben(xm)) * 1.5 * 2.5) / 2.5; yy = sgn * max(ym - .5, .05)   # Gelb steigt in flachen Platten
                if k == 14:
                    ab(art, xm, yy, gz, sgn * r, GELB, 0); ab(art, xm, yy, gz + 1.2, sgn * r, WEISS); ab(art, xm, yy, gz - 1.2, sgn * r, SCHWARZ)
                elif z + 1.2 <= gz + .01:
                    f = ROT if k <= 1 else SCHWARZ
                    ab(art, xm, yy, z, sgn * r, f)
                    if k in (4, 6) and 8 < xm < L_ - 16 and not st and rng.random() < .93:
                        n = np.array([-math.sin(sgn * r), math.cos(sgn * r)]) * sgn
                        ab("l1", xm + n[0] * .04, sgn * (ym - .5) + n[1] * .53, z + .6, sgn * r + (0 if sgn > 0 else math.pi), WARM, 16 if rng.random() < .8 else 0)
                s += len_
    for x in np.arange(3, L_ - 3, 4):  # Deck
        for y in np.arange(-9, 10, 2):
            if abs(y) + 1.2 < hb(x + 2) and abs(y) + 1.2 < hb(x - 2):
                ab("p24", x, y, 10.8 + round(float(heben(x)) * 3.75) / 2.5 - .3, 0, SAND)
    z0 = 12.0
    for d, (x0, x1, b) in enumerate(((34, 128, 8.5), (38, 122, 8.0), (44, 116, 7.0), (92, 112, 7.0))):
        z = z0 + d * 2.8
        for sgn in (1, -1):
            for i, x in enumerate(np.arange(x0 + 1, x1, 2)):
                if i % 2: ab("2", x, sgn * b, z, 0, WEISS); ab("2", x, sgn * b, z + 1.2, 0, WEISS)
                else: ab("w2", x, sgn * (b - .25), z, 0, WARM * (1 if rng.random() < .87 else .05), rng.uniform(2, 6.5))
        for xx in (x0 + .5, x1 - .5):
            for i, y in enumerate(np.arange(-b + 1.5, b - 1, 2)):
                if i % 2 and xx > 90: ab("w2", xx - .25, y, z, math.pi / 2, WARM, 3)
                else: ab("2", xx, y, z, math.pi / 2, WEISS); ab("2", xx, y, z + 1.2, math.pi / 2, WEISS)
        for x in np.arange(x0 + 1.5, x1 + .5, 4):
            for y in np.arange(-b, b + .1, 2): ab("p24", x, y, z + 2.4, 0, WEISS if abs(y) > b - 1.5 else SAND)
    z = z0 + 3 * 2.8
    for x in np.arange(48, 90, 7.0):  # Rettungsboote
        for sgn in (1, -1):
            for q, ar in ((-1, "2"), (1, "2")): ab(ar, x + q, sgn * 6.6, z + .5, 0, WEISS)
            ab("4", x, sgn * 6.6, z + 1.6, 0, WEISS)
    for x in (52, 70, 88, 104):  # Schornsteine, leicht geneigt
        zz = z + (2.8 if x > 92 else 0)
        for k in range(12): ab("f4", x - k * .09, 0, zz + k * 1.2, 0, SCHWARZ if k > 8 else OCKER)
    for x, h in ((22, 20), (146, 23)):
        zz = 10.8 + 1.5 * float(heben(np.array(x)))
        for k in range(h): ab("m1", x - k * .05, 0, zz + k * 1.2, 0, K.linear("5a3a22"))
        ab("l1", x + .5, 0, zz + h * 1.2 - 3, math.pi / 2, np.array([1, .8, .5]), 30)
    return {k: np.array(v) for k, v in T.items() if v}

def vorlagen(mat, seg=16):
    v = {"4": K.stein(4, 1, seg=seg, material=mat), "2": K.stein(2, 1, seg=seg, material=mat), "p24": K.stein(4, 2, .4, seg=10, material=mat),
         "r1": K.stein(1, 1, seg=12, material=mat, rund=True), "f4": K.stein(5, 5, seg=24, material=mat, rund=True, noppen=False, fase=.06),
         "m1": K.stein(1, 1, seg=12, material=mat, rund=True), "w2": K.stein(2, 1, 2.4, material=mat, noppen=False)}
    v['m1'].data.transform(__import__('mathutils').Matrix.Diagonal((.55, .55, 1, 1)))
    bl = K.stein(1, 1, .3, seg=12, material=mat, rund=True, noppen=False)  # Bullauge: Scheibe, liegt an der Wand
    from mathutils import Matrix
    bl.data.transform(Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(.8, 4)); v["l1"] = bl
    return v

def setze_schiff(mat, bau=None):
    for art, a in schiff().items():
        v = vorlagen_cache[art]
        n = len(a); ort = a[:, :3]; r = np.c_[rng.normal(0, .003, n), rng.normal(0, .003, n), a[:, 3] + rng.normal(0, .004, n)]
        f = np.clip(a[:, 4:7] * rng.uniform(.9, 1.08, (n, 1)), 0, 1)
        if bau:
            t0 = bau(ort) + rng.uniform(-.16, .16, n); weg = rng.normal(0, 1, (n, 3)) * [16, 5, 9]
            weg[:, 1] += np.where(ort[:, 1] >= 0, 1, -1) * rng.uniform(8, 34, n); weg[:, 2] += rng.uniform(4, 22, n); weg[:, 0] += 14
            dr = rng.normal(0, 2.4, (n, 3)); eins = np.ones((n, 3))
            def bw(t, ort=ort, r=r, t0=t0, weg=weg, dr=dr, eins=eins):
                u = np.clip((t0 - t) / .62, 0, 1)[:, None]; k = u ** 1.7
                g = eins * np.clip((1 - u) * 9, 0, 1)
                return ort + weg * k, r + dr * k, np.maximum(g, 1e-4)
        else:
            def bw(t, ort=ort, r=r):  # sanftes Stampfen
                w = .011 * math.sin(t * 1.25 - .4); o = ort.copy(); dx = ort[:, 0] - 80
                o[:, 2] += dx * w + .3 * math.sin(t * 1.1); rr = r.copy(); c, s_ = np.cos(r[:, 2]), np.sin(r[:, 2]); rr[:, 1] -= w * c; rr[:, 0] += -w * s_
                return o, rr, np.ones_like(o)
        K.Schwarm("schiff_" + art, v, ort, r, farbe=f, leucht=a[:, 7], bewege=bw)

def meer(mat, x0, x1, y0, y1, bugwelle=True, sicht=None):
    v = K.stein(2, 2, 1.2, seg=12, material=mat)
    X, Y = np.meshgrid(np.arange(x0, x1, 2.0), np.arange(y0, y1, 2.0)); X, Y = X.ravel(), Y.ravel()
    ok = np.abs(Y) + .4 > hb(X)
    if sicht is not None: ok &= sicht(X, Y)
    X, Y = X[ok], Y[ok]; n = len(X)
    ph = rng.uniform(0, 6.28, 9); ri = rng.normal(math.pi, .75, 9); wl = np.array([92, 61, 47, 33, 25, 19, 14, 11, 8.5]); am = np.array([1.5, 1.1, .85, .6, .42, .3, .2, .15, .1]) * 1.35
    kx, ky = np.cos(ri) * 6.283 / wl, np.sin(ri) * 6.283 / wl; om = np.sqrt(9.81 * 6.283 / wl) * 1.1
    s = L_ - X; hbx = np.maximum(hb(X), 0); linie = hbx + 1.5 + .30 * np.clip(s, 0, None); ab = np.abs(Y) - linie
    kamm = np.where(s > -5, np.exp(-np.clip(s, 0, None) / 30) * np.exp(-(ab / (3.4 + .06 * np.clip(s, 0, None))) ** 2) * K.weich((s + 5) / 9), 0) if bugwelle else np.zeros(n)
    saum = np.where((s > 0) & (s < L_ + 30), np.exp(-np.clip(np.abs(Y) - hbx, 0, None) / 2.6), 0) if bugwelle else np.zeros(n)
    kipp = rng.normal(0, .035, (n, 2)); zuf = rng.uniform(0, 1, n)
    def hoehe(t):
        p = X[:, None] * kx + Y[:, None] * ky - om * t + ph
        z = (np.sin(p) * am).sum(1); gx = (np.cos(p) * am * kx).sum(1); gy = (np.cos(p) * am * ky).sum(1)
        zit = 1 + .07 * np.sin(t * 7 + zuf * 40)
        return z * (1 - .5 * kamm) + kamm * 8.6 * zit + saum * .8 * np.sin(t * 3 + X * .3), gx, gy
    def bw(t):
        z, gx, gy = hoehe(t)
        return np.c_[X, Y, z - 1.3], np.c_[gy * .55 + kipp[:, 0], -gx * .55 + kipp[:, 1], np.zeros(n)], np.ones((n, 3))
    tief, blau, azur = K.linear("06203f"), K.linear("0a356b"), K.linear("1b86ad")
    a = np.clip((zuf - .55) * 1.5, 0, 1)[:, None]; f = tief * (1 - a) + blau * a
    k = np.clip(kamm * 1.5 + (zuf - .5) * .4 * (kamm > .08), 0, 1)[:, None]; f = f * (1 - k) + azur * k
    w = ((kamm > .12) & (ab > -1) & (ab < 3) & (zuf > 1.0 - .4 * kamm)) | ((kamm > .1) & (ab > 4) & (ab < 7) & (zuf > .6)) | ((saum > .45) & (zuf > .72)); f[w] = WEISS
    K.Schwarm("meer", v, np.c_[X, Y, X * 0], farbe=f, leucht=k[:, 0] * .035 * ~w, bewege=bw)
    st = np.where(kamm > .05)[0]                      # Bugwelle ist steil: Steine darunter, sonst klaffen Lücken
    if len(st):
        q, tief_ = np.repeat(st, 7), np.tile(np.arange(1, 8) * 1.2, len(st))
        def bw2(t):
            o, d, g = bw(t); o = o[q].copy(); o[:, 2] -= tief_; return o, d[q] * .4, g[q]
        f2 = azur * rng.uniform(.7, 1.15, (len(q), 1)); f2[rng.random(len(q)) < .12] = K.linear("9ad6e8")
        K.Schwarm("bugwelle", v, np.zeros((len(q), 3)), farbe=f2, leucht=np.full(len(q), .03), bewege=bw2)
    print("Meer:", n)

def gischt(mat, n=2600):
    v = K.stein(1, 1, .9, seg=10, material=mat, rund=True)
    s0 = rng.exponential(13, n) - 3; sg = np.where(rng.random(n) < .5, -1, 1); per = rng.uniform(1.0, 1.9, n); p0 = rng.random(n)
    y0 = np.maximum(hb(np.clip(L_ - s0, 0, L_)), 0) + 1.5 + .3 * np.clip(s0, 0, None) + rng.normal(0, 1.0, n)
    vz = rng.gamma(3.0, 2.0, n) * np.exp(-np.clip(s0, 0, None) / 30) + 1.2; vy = rng.uniform(1.5, 8, n); vx = -rng.uniform(1, 11, n); dr = rng.normal(0, 4, (n, 3)); gr = rng.uniform(.24, .62, n)
    def bw(t):
        u = (t / per + p0) % 1 * per
        z = 3.6 * np.exp(-np.clip(s0, 0, None) / 30) + vz * u - 6.5 * u * u
        return np.c_[L_ - s0 + vx * u, sg * (y0 + vy * u), z], dr * u[:, None], np.ones((n, 3)) * gr[:, None]
    f = np.where((rng.random(n) < .25)[:, None], K.linear("8fd4ec"), WEISS)
    K.Schwarm("gischt", v, np.zeros((n, 3)), farbe=f, bewege=bw)

def seil(a, b, mat, d=.05, durch=1.5):
    c = bpy.data.curves.new("seil", "CURVE"); c.dimensions = "3D"; c.bevel_depth = d; sp = c.splines.new("POLY"); sp.points.add(16)
    for i in range(17):
        u = i / 16; p = Vector(a).lerp(Vector(b), u); p.z -= durch * 4 * u * (1 - u); sp.points[i].co = (*p, 1)
    c.materials.append(mat); bpy.context.scene.collection.objects.link(bpy.data.objects.new("seil", c))

def mond():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=34, segments=48, ring_count=24, location=(-2300, -900, 1010)); o = bpy.context.object
    m = bpy.data.materials.new("mond"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    e, n, c = N.new("ShaderNodeEmission"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMapRange"); k = N.new("ShaderNodeTexCoord")
    n.inputs["Scale"].default_value = .04; n.inputs["Detail"].default_value = 5; c.inputs["To Min"].default_value = .8; c.inputs["To Max"].default_value = 2.2
    L.new(k.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], c.inputs[0]); L.new(c.outputs[0], e.inputs[1]); e.inputs[0].default_value = (.95, .97, 1, 1)
    L.new(e.outputs[0], N["Material Output"].inputs[0]); o.data.materials.append(m); o.visible_diffuse = False; o.visible_glossy = False

def nachtlicht():
    mond()
    K.licht((262, 120, 34), (150, 6, 8), (90, 10), 1.5e5, (.5, .7, 1), 1.6)     # Streiflicht: zeichnet die Fugen im schwarzen Rumpf
    K.licht((300, -40, 170), (120, 0, 5), (120, 80), 0.42e6, (.6, .75, 1))       # Mond von schräg vorn oben
    K.licht((-90, -170, 120), (100, 0, 10), (190, 60), 1.15e6, (.36, .58, 1), .5)        # Kante von hinten
    K.licht((230, 160, 14), (150, 0, 8), (50, 20), 1.7e5, (1, .82, .64), .35)         # ein Hauch Warmes auf den Bug

vorlagen_cache = {}
def szene(E):
    global vorlagen_cache
    s = K.neu(); d = DAUER[E]
    if E == "A":
        s.world.node_tree.nodes["Background"].inputs[0].default_value = (.012, .007, .005, 1)
        mat = K.teile_material(nah=True); holz = bpy.data.materials.new("holz"); holz.use_nodes = True; N, L = holz.node_tree.nodes, holz.node_tree.links; b = N["Principled BSDF"]
        ko, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"); L.new(ko.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (.045, .045, .045)
        def bild(n, farb):
            i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{HIER}/tex/dark_wood/dark_wood_{n}_2k.jpg"); L.new(mp.outputs[0], i.inputs[0])
            if not farb: i.image.colorspace_settings.name = "Non-Color"
            return i
        hs = N.new("ShaderNodeMixRGB"); hs.blend_type = "MULTIPLY"; hs.inputs[0].default_value = 1; hs.inputs[2].default_value = (1.0, .5, .32, 1)
        L.new(bild("diff", 1).outputs[0], hs.inputs[1]); L.new(hs.outputs[0], b.inputs["Base Color"])
        ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY"; ma.inputs[1].default_value = .62; L.new(bild("rough", 0).outputs[0], ma.inputs[0]); L.new(ma.outputs[0], b.inputs["Roughness"])
        nm = N.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = .8; L.new(bild("nor_gl", 0).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
        bpy.ops.mesh.primitive_plane_add(size=140); bpy.context.object.data.materials.append(holz)
        v = K.stein(4, 2, seg=40, material=mat, fase=.03)
        ort = np.array([[0, 0, 0], [1, 0, 1.2], [-2, 0, 2.4], [3, 0, 2.4]], float); t0 = np.array([-9, 1.0, 1.75, 2.2]); f = np.array([WEISS, ROT, SCHWARZ, WEISS])
        kd = np.array([[0, 0, .02], [.10, -.16, .10], [.05, .2, -.18], [-.08, -.14, .16]])
        def bw(t):
            u = np.clip((t0 - t) / .95, 0, 1); u[2:] = np.clip((t0[2:] - t) / .42, 0, 1); k = u ** 1.6
            o = ort.copy(); o[:, 2] += k * [0, 3.0, 5.5, 5.5]; o[:, 0] += k * [0, .5, -1.5, 1.2]; r = kd * (k > 0)[:, None] * np.minimum(k * 1.6, 1)[:, None]; r[0] = kd[0]
            return o, r, np.ones((4, 3))
        K.Schwarm("steine", v, ort, farbe=f, bewege=bw)
        n = 2600; st = K.stein(1, 1, .5, seg=4, material=mat, noppen=False, fase=.1); p = np.c_[rng.uniform(-16, 14, n), rng.uniform(-16, 16, n), np.full(n, .005)]
        K.Schwarm("staub", st, p, rng.uniform(0, 6, (n, 3)), np.ones((n, 3)) * rng.lognormal(-4.15, .45, n)[:, None], np.ones((n, 3)) * [.75, .6, .45])
        K.licht((-7, -9, 11), (0, 0, 1), (8, 5), 3600, (1, .88, .74)); K.licht((-3, 13, 7), (0, 0, 1.5), (12, 3), 2600, (1, .7, .46)); K.licht((14, 2, 5), (0, 0, 1), (4, 9), 380, (.62, .76, 1))
        c = K.kamera(s, 85, .07)
        K.fahrt(c, [(0, (12.5, -18.5, 9.0), (.4, 0, 2.2), 22.5, 85), (1, (11.4, -16.8, 8.2), (.5, 0, 2.1), 19.8, 78)], d, .015)
    else:
        K.nachthimmel(s, DUNST); mat = K.teile_material(dunst=DUNST); vorlagen_cache = vorlagen(mat, 12); see = K.teile_material('see', DUNST, rau=.34); nachtlicht()
        if E == "B":
            setze_schiff(mat, bau=lambda o: (o[:, 0] + 14) / 200 * 2.75 + (o[:, 2] - 4) * .011)
            meer(see, -60, 330, -60, 60, False, lambda x, y: y > -14)
            c = K.kamera(s, 26, .12)
            K.fahrt(c, [(0, (4, 30, 9), (44, 4, 8), 30, 26), (.45, (78, 25, 7), (112, 3, 9), 28, 26), (.8, (150, 27, 6.5), (166, 0, 11), 28, 28), (1, (198, 40, 8), (150, 0, 13), 50, 30)], d, .12)
        else:
            setze_schiff(mat); gischt(mat)
            auge = np.array([240., 42.])
            def sicht(x, y):
                a = np.degrees(np.arctan2(y - auge[1], x - auge[0])); a = np.where(a > 0, a - 360, a); r = np.hypot(x - auge[0], y - auge[1]); return (a > -222) & (a < -108) & (r < 520) | (r < 30)
            meer(see, -260, 300, -330, 120, True, sicht)
            tau = bpy.data.materials.new("tau"); tau.use_nodes = True; tau.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .1, .07, 1)
            seil((144.8, 0, 40), (174, 0, 20), tau); seil((144.8, 0, 40), (21, 0, 37), tau, durch=3); seil((21, 0, 37), (1, 0, 16), tau)
            for y in (8, -8): seil((144.9, 0, 38), (138, y, 13), tau, durch=.2); seil((21, 0, 35), (14, y, 13), tau, durch=.2)
            c = K.kamera(s, 42, .1)
            K.fahrt(c, [(0, (232, 38, 5.6), (138, 5, 16.5), 64, 32), (1, (217, 29, 6.6), (138, 3, 17), 50, 32)], d, .22)
    return s

if __name__ == "__main__":
    art, E = sys.argv[1], sys.argv[2]; b = int(sys.argv[3]) if len(sys.argv) > 3 else 640; p = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    bilder = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(int(DAUER[E] * K.FPS))
    K.rechnen(szene(E), E, os.path.join(HIER, "bilder", art), bilder, b, p, blende=.3 if E == "B" else .5, fortsetzen=art == "film")
