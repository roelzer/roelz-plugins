"""Baukasten für Schnittmodell-Filme in Blender. Du schreibst nur das Modell und die Stationen, Licht, Kamera, Material,
Aufdecken und Rendern kommen von hier. Beispiel zum Abschauen: fach/video/vorlagen/start/szene.py (Kaffeemaschine).

  bash <P>/fach/video/scripts/blender.sh video/<name>/arbeit/szene.py grob          alle Stationen 640 px + Blatt, etwa 1 Minute
  bash <P>/fach/video/scripts/blender.sh video/<name>/arbeit/szene.py grob 2-pumpe  nur diese Station
  bash <P>/fach/video/scripts/blender.sh video/<name>/arbeit/szene.py fein          Endbilder 1920 px (im Hintergrund)
Ergebnis je Station in arbeit/bilder/<grob|fein>/: <station>-aus.png, <station>-an.png und <station>-karte.png (wann welcher Punkt
umspringt). Genau die liest schnitt.py. Dazu blatt.jpg. Einheit Meter, z nach oben, Blick schräg von vorn rechts.

ANFANG   import sys; sys.path.insert(0, "<P>/fach/video/scripts"); from szene_kern import *
         S = Szene(__file__, grund="#e9e4da", tag=True)          # heller ruhiger Grund, weiches Licht; tag=False: Abend
                                                                 # textseite="links" (Vorgabe) | "rechts" | "unten" (breite Modelle), im Drehbuch "seite" gleich
MATERIAL lack("#b5532a", rau=.4)  metall("#c9c9c9", rau=.3)  glas()  wasser()  leuchten("#ffc44d")  gummi("#222")  stoff("#6b4a30", rau=.8, glanz=0)
         textur("wood_planks", meter=1.0)                         # Poly Haven (CC0), Namen: polyhaven.py suche <wort> --art textures
KÖRPER   alle geben das Objekt zurück; Kanten sind gefast; ort = Mitte, bei stehenden Dingen Mitte unten
         kasten(ort, (b,t,h), mat, fase=.01)   zylinder(ort, radius, hoehe, mat)   kugel(ort, radius, mat)
         drehkoerper([(r,z),…], mat, ort, schnitt=(200,340))      # Profil um die Hochachse; schnitt = Winkel, die offen bleiben (270 = vorn)
         behaelter(ort, radius, hoehe, mat, wand=.02, bauch=.0, schnitt=(200,340))   # offener aufgeschnittener Topf, Tonne, Tank
         fuellung(ort, radius, hoehe, mat, bauch=.0)              # Inhalt dazu (gleiche Zahlen wie behaelter)
         rohr([(x,y,z),…], radius, mat, bogen=.06)                # Rohr oder Kabel mit runden Bögen, Punkte in Fließrichtung
         strahl(von, nach, hoehe, mat, radius=.006, tropfen=60)   # Wurfbogen aus Tropfen und Strahl (Düse, Auslauf)
         block(ort, (b,t,h), mat, decke=mat2, rauh=.02)           # Erdblock, Mauerstück, Dachstück mit eigener Oberseite
         rasen(ort, (b,t), hoehe=.05, dichte=9000)   regen((x,y,z)unten, (b,t,h), n=250)
         schrift3d("Text", ort, hoehe, mat)                       # nur für echte Beschriftung am Gerät
         baum(ort, hoehe=4.5, saat=2)  busch(ort, hoehe=.8, breite=3, tiefe=.6)  # Garten, Straße, Dorf: macht aus dem Klotz einen Ort
         modell("potted_plant_01", ort, hoehe=.6, drehung=30)     # echtes Modell, Poly Haven CC0: polyhaven.py suche <wort>
         datei("teil.glb", ort, hoehe=…)                          # eigenes oder fremdes Modell mit Lizenz
FORMEN   drehe(obj, x=0, y=0, z=0)   gruppe(a, b, …)  verschiebe(obj, dx, dy, dz)   loch(obj, ort, (b,t,h))  loch_rund(obj, ort, r, h)   dazu(a, b)
ZUSTAND  Was sich ändert, gibt es zweimal: nur "aus" oder nur "an" sichtbar.
         weg(obj, "laenge")          deckt in Fließrichtung auf (rohr, strahl)      weg(obj, "hoehe") steigt von unten
         weg(obj, (x,y,z))           breitet sich von diesem Punkt aus              weg(obj, "sofort", 0.8) springt bei 80 % um
         weg(obj, "laenge", .3, .7)  nur in diesem Teil des Ablaufs, so laufen Dinge nacheinander
STATION  S.station("1-sammeln", zeigt=[obj, …], aus=[…], an=[…], blick=(az, el), rand=1.08)
         zeigt = was groß im Bild sein soll; der Abstand rechnet sich selbst, links bleibt der Textplatz frei
         aus / an = Objekte, die nur im einen Zustand da sind (z. B. an=[wasser_im_rohr, lampe_an]); da = in beiden.
         Was in irgendeiner Station unter aus, an oder da steht, ist überall sonst unsichtbar; alles andere ist immer da.
         weg= als Vorgabe für alles, was keinen eigenen Weg hat: "blende" (Standard)
         licht_aus / licht_an = "tag" | "abend" | "nacht" | "regen"  (Vorgabe wie Szene)
ENDE     S.los()
"""
import json, math, os, re, shutil, subprocess, sys, time
from pathlib import Path

import bpy          # vor bmesh: das Modul kommt aus bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

HIER = Path(__file__).resolve().parent
_mat = {}
_szene = None


# ---------- Farben und Material
def _lin(h):
    h = h.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)


def _bsdf(name, **werte):
    if name in _mat:
        return _mat[name]
    m = bpy.data.materials.new(name[:60]); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in werte.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            b.inputs[k].default_value = v
    _mat[name] = m
    return m


def _unruhe(m, staerke=.12, groesse=6, relief=.0):
    """Feine Rauheits- und Farbschwankung, damit Flächen nicht nach Plastik aussehen."""
    t = m.node_tree; b = t.nodes["Principled BSDF"]
    if any(n.type == "TEX_NOISE" for n in t.nodes):
        return m
    k = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); r = t.nodes.new("ShaderNodeMapRange")
    n.inputs["Scale"].default_value = groesse; n.inputs["Detail"].default_value = 6
    basis = b.inputs["Roughness"].default_value
    r.inputs["To Min"].default_value = max(0, basis - staerke); r.inputs["To Max"].default_value = min(1, basis + staerke)
    t.links.new(k.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], r.inputs["Value"]); t.links.new(r.outputs[0], b.inputs["Roughness"])
    if relief:
        f = t.nodes.new("ShaderNodeBump"); f.inputs["Strength"].default_value = relief; f.inputs["Distance"].default_value = .01
        t.links.new(n.outputs[0], f.inputs["Height"]); t.links.new(f.outputs[0], b.inputs["Normal"])
    return m


def lack(farbe, rau=.42):
    return _unruhe(_bsdf(f"lack{farbe}{rau}", Base_Color=_lin(farbe), Roughness=rau, Coat_Weight=.15, Coat_Roughness=.2))


def metall(farbe="#c4c6c8", rau=.3):
    return _unruhe(_bsdf(f"metall{farbe}{rau}", Base_Color=_lin(farbe), Metallic=1.0, Roughness=rau), .08, 25)


def stoff(farbe, rau=.5, glanz=0.0):
    """Alles andere: Kaffee, Erde, Papier, Stoff. glanz = nasse, klare Schicht darüber."""
    return _unruhe(_bsdf(f"stoff{farbe}{rau}{glanz}", Base_Color=_lin(farbe), Roughness=rau, Coat_Weight=glanz, Coat_Roughness=.05), min(.12, rau))


def gummi(farbe="#26272a"):
    return _unruhe(_bsdf(f"gummi{farbe}", Base_Color=_lin(farbe), Roughness=.7), .1, 30)


def glas(farbe="#eef6f4", rau=.03):
    """Klares dünnes Glas: durchsichtig mit Spiegelung am Rand, keine Brechung (keine schwarzen Kanten, schnell)."""
    name = f"glas{farbe}{rau}"
    if name in _mat:
        return _mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; m["klar"] = 1; t = m.node_tree; t.nodes.clear(); n = lambda k: t.nodes.new("ShaderNode" + k)
    aus, mix, klar, glanz, rand, kurve = n("OutputMaterial"), n("MixShader"), n("BsdfTransparent"), n("BsdfGlossy"), n("LayerWeight"), n("MapRange")
    klar.inputs[0].default_value = tuple(v ** .5 for v in _lin(farbe)[:3]) + (1,); glanz.inputs["Roughness"].default_value = rau; glanz.inputs[0].default_value = (.9, .95, .95, 1)
    rand.inputs[0].default_value = .35; kurve.inputs["To Min"].default_value = .03; kurve.inputs["To Max"].default_value = .5
    t.links.new(rand.outputs["Facing"], kurve.inputs["Value"]); t.links.new(kurve.outputs[0], mix.inputs[0]); t.links.new(klar.outputs[0], mix.inputs[1]); t.links.new(glanz.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], aus.inputs[0])
    _mat[name] = m
    return m


def wasser(farbe="#2f8fc4"):
    return _bsdf(f"wasser{farbe}", Base_Color=_lin(farbe), Roughness=.05, Transmission_Weight=.12, IOR=1.33, Coat_Weight=.6, Coat_Roughness=.03)


def leuchten(farbe, staerke=.9):
    return _bsdf(f"leuchten{farbe}{staerke}", Base_Color=_lin(farbe), Emission_Color=_lin(farbe), Emission_Strength=staerke, Roughness=.4)


def _polyhaven(art, name):
    ziel = _szene.arbeit / "modelle"
    if not (ziel / name).exists():
        p = subprocess.run([sys.executable, str(HIER / "polyhaven.py"), art, name, "--ziel", str(ziel), "--aufloesung", "1k" if art == "modell" else "2k",
                            "--lizenzen", str(_szene.arbeit.parent / "LIZENZEN.md")], capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"Poly Haven: {name} nicht gefunden. Suchen: python3 {HIER}/polyhaven.py suche <wort> --art {'models' if art == 'modell' else 'textures'}\n{p.stderr[-300:]}")
    return ziel / name


def textur(name, meter=1.0, rau=None, farbe=None, hell=1.0):
    """Echte Oberfläche, von allen Seiten aufgelegt (keine UVs nötig). meter = Kantenlänge einer Kachel. farbe tönt, hell=2 macht doppelt so hell."""
    schluessel = f"textur{name}{meter}{farbe}{hell}"
    if schluessel in _mat:
        return _mat[schluessel]
    ordner = _polyhaven("textur", name)
    bilder = [p for p in ordner.rglob("*") if p.suffix.lower() in (".jpg", ".png", ".exr")]
    finde = lambda *w: next((p for p in bilder if any(re.search(x, p.name, re.I) for x in w)), None)
    m = _bsdf(schluessel, Roughness=rau if rau is not None else .7)
    t = m.node_tree; b = t.nodes["Principled BSDF"]
    k = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / meter,) * 3
    t.links.new(k.outputs["Object"], mp.inputs["Vector"])

    def bild(p, daten):
        n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(str(p)); n.projection = "BOX"; n.projection_blend = .25
        if daten:
            n.image.colorspace_settings.name = "Non-Color"
        t.links.new(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]
    f, r, nn = finde("diff", "_col", "color", "albedo"), finde("rough"), finde("nor_gl", "nor")
    if f:
        aus = bild(f, False)
        if farbe or hell != 1:
            mix = t.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1
            t.links.new(aus, mix.inputs[6]); mix.inputs[7].default_value = tuple(v * hell for v in _lin(farbe or "#ffffff")[:3]) + (1,); aus = mix.outputs[2]
        t.links.new(aus, b.inputs["Base Color"])
    if r and rau is None:
        t.links.new(bild(r, True), b.inputs["Roughness"])
    if nn:
        q = t.nodes.new("ShaderNodeNormalMap"); q.inputs["Strength"].default_value = .8
        t.links.new(bild(nn, True), q.inputs["Color"]); t.links.new(q.outputs[0], b.inputs["Normal"])
    return m


# ---------- Körper
def _netz(name, ecken, flaechen, mat, ort=(0, 0, 0), glatt=True, laenge=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, e)) for e in ecken], [], flaechen); me.update()
    if laenge is not None:
        me.attributes.new("laenge", "FLOAT", "POINT").data.foreach_set("value", np.asarray(laenge, "f"))
    o = bpy.data.objects.new(name, me); o.location = ort
    bpy.context.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    if glatt:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def _richten(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def _fase(o, breite, teile=3):
    if breite > 0:
        b = o.modifiers.new("fase", "BEVEL"); b.width = breite; b.segments = teile; b.limit_method = "ANGLE"; b.angle_limit = math.radians(35); b.harden_normals = True
    return o


def kasten(ort, mass, mat, fase=None):
    b, t, h = (m / 2 for m in mass)
    e = [(x, y, z) for x in (-b, b) for y in (-t, t) for z in (-h, h)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return _fase(_richten(_netz("kasten", e, f, mat, ort)), min(mass) * .08 if fase is None else fase)


def drehkoerper(profil, mat, ort=(0, 0, 0), schnitt=None, teile=96, fase=0.0):
    """Geschlossenes oder offenes Profil [(r,z),…] um z. schnitt=(von,bis) in Grad bleibt offen, die Schnittflächen sind geschlossen."""
    offen = bool(schnitt) and schnitt[1] > schnitt[0]
    start, ende = (schnitt[1], schnitt[0] + 360) if offen else (0, 360)
    n = max(8, int(teile * (ende - start) / 360)); wi = np.radians(np.linspace(start, ende, n + 1 if offen else n, endpoint=offen))
    p = list(profil); zu = p[0] == p[-1]
    if zu:
        p = p[:-1]
    m = len(p); ecken = [(r * math.cos(w), r * math.sin(w), z) for w in wi for r, z in p]; k = len(wi)
    fl = [(i * m + j, ((i + 1) % k) * m + j, ((i + 1) % k) * m + (j + 1) % m, i * m + (j + 1) % m)
          for i in range(k - 1 if offen else k) for j in range(m if (zu or offen) else m - 1)]
    if offen:
        fl += [tuple(range(m)), tuple((k - 1) * m + j for j in reversed(range(m)))]
    o = _richten(_netz("drehkoerper", ecken, fl, mat, ort))
    bm = bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges:   # scharfe Kanten scharf lassen
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40):
            e.smooth = False
    bm.to_mesh(o.data); bm.free()
    return _fase(o, fase)


def zylinder(ort, radius, hoehe, mat, fase=None):
    f = min(radius, hoehe) * .1 if fase is None else fase
    p = [(0, 0), (radius - f, 0), (radius - f * .3, f * .3), (radius, f), (radius, hoehe - f), (radius - f * .3, hoehe - f * .3), (radius - f, hoehe), (0, hoehe)]
    return drehkoerper(p, mat, ort)


def kugel(ort, radius, mat):
    return drehkoerper([(radius * math.sin(a), -radius * math.cos(a)) for a in np.linspace(0, math.pi, 32)], mat, ort)


def _bauchlinie(radius, hoehe, bauch, n=18, ab=0.0, bis=None):
    bis = hoehe if bis is None else bis
    return [(radius * (1 + bauch * math.sin(math.pi * z / hoehe)), z) for z in np.linspace(ab, bis, n)]


def behaelter(ort, radius, hoehe, mat, wand=.02, bauch=0.0, schnitt=(200, 340)):
    aussen = _bauchlinie(radius, hoehe, bauch)
    innen = [(r - wand, z) for r, z in _bauchlinie(radius, hoehe, bauch, ab=wand)]
    o = drehkoerper([(0.0001, 0)] + aussen + innen[::-1] + [(0.0001, wand), (0.0001, 0)], mat, ort, schnitt)
    o["voll"] = hoehe; o["wand"] = wand
    return o


def fuellung(ort, radius, hoehe, mat, bauch=0.0, voll=None, wand=.02, schnitt=(200, 340)):
    """Inhalt eines behaelter(): hoehe = Füllstand, voll = Höhe des Behälters (für den Bauch), radius/bauch/wand/schnitt wie dort."""
    linie = [(r - wand - .001, z) for r, z in _bauchlinie(radius, voll or hoehe, bauch, ab=wand + .001, bis=hoehe)]
    s = (schnitt[0] - 1.5, schnitt[1] + 1.5) if schnitt else None
    return drehkoerper([(0.0001, wand + .001)] + linie + [(0.0001, hoehe), (0.0001, wand + .001)], mat, ort, s)


def _runden(punkte, bogen):
    p = [Vector(x) for x in punkte]
    if len(p) < 3 or bogen <= 0:
        return p
    aus = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        r = min(bogen, (a - b).length * .45, (c - b).length * .45); u, v = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        aus += [u.lerp(b, t).lerp(b.lerp(v, t), t) for t in np.linspace(0, 1, 9)]
    return aus + [p[-1]]


def rohr(punkte, radius, mat, bogen=.06, ecken=20):
    if _szene is not None and _szene.haus and mat.name.startswith("leuchten"):
        radius = min(radius, .016)      # dicke Leuchtrohre im Haus wirken wie Spielzeug (sechs von sechs blinden Urteilen)
    p = _runden(punkte, bogen); laenge = [0.0]
    for a, b in zip(p, p[1:]):
        laenge.append(laenge[-1] + (b - a).length)
    # Zwischenpunkte, damit das Aufdecken gleichmäßig läuft
    q, s = [p[0]], [0.0]
    for i in range(1, len(p)):
        n = max(1, int((laenge[i] - laenge[i - 1]) / max(radius * 1.5, laenge[-1] / 200)))
        for j in range(1, n + 1):
            q.append(p[i - 1].lerp(p[i], j / n)); s.append(laenge[i - 1] + (laenge[i] - laenge[i - 1]) * j / n)
    tang = [(q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized() for i in range(len(q))]
    nn = tang[0].orthogonal().normalized(); v, wert = [], []
    for i, (pt, t) in enumerate(zip(q, tang)):
        nn = (nn - t * nn.dot(t)).normalized(); bb = t.cross(nn)
        v += [pt + (nn * math.cos(w) + bb * math.sin(w)) * radius for w in np.linspace(0, 2 * math.pi, ecken, endpoint=False)]
        wert += [s[i] / (laenge[-1] or 1)] * ecken
    f = [(i * ecken + j, i * ecken + (j + 1) % ecken, (i + 1) * ecken + (j + 1) % ecken, (i + 1) * ecken + j) for i in range(len(q) - 1) for j in range(ecken)]
    f += [tuple(reversed(range(ecken))), tuple((len(q) - 1) * ecken + j for j in range(ecken))]
    o = _netz("rohr", v, f, mat, laenge=wert)
    if _szene is not None and _szene.haus and mat.name.startswith("leuchten"):
        _szene.adern.append((o, np.repeat(np.array(q, "f4"), ecken, 0), np.array(v, "f4"), radius))
    for poly in list(o.data.polygons)[-2:]:
        poly.use_smooth = False
    return o


def _kugelnetz(n=8, m=6):
    e = [(math.sin(a) * math.cos(w), math.sin(a) * math.sin(w), math.cos(a)) for a in np.linspace(0, math.pi, m) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)]
    return np.array(e), f


def _tropfenwolke(orte, groessen, streck, mat, laenge=None, name="tropfen"):
    ke, kf = _kugelnetz(); v, f, w = [], [], []
    for i, (o, g) in enumerate(zip(orte, groessen)):
        d = Vector(streck[i]) if streck is not None else None
        e = ke * g
        if d is not None and d.length:
            r = np.array(d.to_track_quat("Z", "Y").to_matrix()); e = (ke * np.array([g, g, g * (1 + d.length)])) @ r.T
        v.append(e + np.array(o)); f += [tuple(x + i * len(ke) for x in q) for q in kf]
        w += [laenge[i] if laenge is not None else 0] * len(ke)
    return _netz(name, np.concatenate(v), f, mat, laenge=w)


def _zwilling(a, b):
    """Zweite Aufnahme derselben Tropfen: schnitt.py lässt beide wandernd wechseln, dadurch bewegt sich das Wasser."""
    b.hide_render = True; b["werkzeug"] = 1; a["zwilling"] = b.name
    return a


def strahl(von, nach, hoehe, mat, radius=.006, tropfen=60, streu=.03, _saat=None):
    """Wasserbogen: vorn ein dünner Strahl, der in Tropfen zerfällt. hoehe = Scheitel über von."""
    a, b = Vector(von), Vector(nach); rnd = np.random.default_rng(_saat or 7)

    def ort(t):
        p = a.lerp(b, t); p.z += 4 * hoehe * t * (1 - t); return p
    kern = rohr([ort(t) for t in np.linspace(0, .45, 14)], radius, mat, 0, 10)
    kern.data.attributes["laenge"].data.foreach_set("value", np.repeat(np.linspace(0, .45, len(kern.data.vertices) // 10), 10).astype("f"))
    ts = np.sort(rnd.uniform(.12, 1, tropfen)); orte, streck = [], []
    for t in ts:
        orte.append(ort(t) + Vector(rnd.normal(0, streu * t, 3))); streck.append((ort(min(1, t + .02)) - ort(t - .02)).normalized() * 1.2)
    o = dazu(kern, _tropfenwolke(orte, radius * rnd.uniform(.7, 1.7, tropfen), streck, mat, ts))
    return o if _saat else _zwilling(o, strahl(von, nach, hoehe, mat, radius, tropfen, streu, 8))


def regen(ort, mass, n=250, mat=None, groesse=.006, _saat=None):
    rnd = np.random.default_rng(_saat or 3); x, y, z = ort; b, t, h = mass
    p = np.column_stack([rnd.uniform(x - b / 2, x + b / 2, n), rnd.uniform(y - t / 2, y + t / 2, n), rnd.uniform(z, z + h, n)])
    o = _tropfenwolke(p, groesse * rnd.uniform(.7, 1.3, n), [(0.05, 0, 7)] * n, mat or wasser("#8fbfdc"), 1 - (p[:, 2] - z) / h, "regen")
    return o if _saat else _zwilling(o, regen(ort, mass, n, mat, groesse, 4))


def block(ort, mass, mat, decke=None, rauh=0.0, fase=.012):
    b, t, h = mass; n = 40; rnd = np.random.default_rng(5)
    o = kasten((ort[0], ort[1], ort[2] + h / 2), mass, mat, fase)
    if not decke:
        return o
    xs, ys = np.linspace(-b / 2, b / 2, n), np.linspace(-t / 2, t / 2, n)
    k = rnd.normal(0, 1, (n, n))
    for _ in range(2):
        k = (k + np.roll(k, 1, 0) + np.roll(k, 1, 1) + np.roll(k, -1, 0) + np.roll(k, -1, 1)) / 5
    e = [(x, y, .004 + max(0, rauh * (1 + k[i, j]))) for i, x in enumerate(xs) for j, y in enumerate(ys)]
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    rand = [i * n for i in range(n)] + [(n - 1) * n + j for j in range(1, n)] + [i * n + n - 1 for i in range(n - 2, -1, -1)] + [j for j in range(n - 2, 0, -1)]
    unten = len(e); e += [(e[r][0], e[r][1], -.01) for r in rand]
    f += [(rand[i], rand[(i + 1) % len(rand)], unten + (i + 1) % len(rand), unten + i) for i in range(len(rand))]
    d = _netz("decke", e, f, decke, (ort[0], ort[1], ort[2] + h))
    d.parent = o; d.matrix_parent_inverse = o.matrix_basis.inverted()
    return o


def rasen(ort, mass, hoehe=.05, dichte=9000, farbe="#5f8f35"):
    rnd = np.random.default_rng(11); b, t = mass; n = min(60000, int(dichte * b * t))
    x, y = rnd.uniform(-b / 2, b / 2, n), rnd.uniform(-t / 2, t / 2, n); w = rnd.uniform(0, math.pi, n); h = hoehe * rnd.uniform(.5, 1.2, n); br = hoehe * .07
    nx, ny = rnd.normal(0, .3, n) * h, rnd.normal(0, .3, n) * h; e = np.zeros((n, 5, 3)); c, s = np.cos(w) * br, np.sin(w) * br
    for i, (q, z, k) in enumerate(((-1, 0, 0), (1, 0, 0), (-.7, .55, .35), (.7, .55, .35), (0, 1, 1))):
        e[:, i, 0] = x + c * q + nx * k; e[:, i, 1] = y + s * q + ny * k; e[:, i, 2] = h * z
    f = [fl for i in range(0, n * 5, 5) for fl in ((i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 4))]
    m = _bsdf(f"gras{farbe}", Base_Color=_lin(farbe), Roughness=.6, Transmission_Weight=0)
    if not any(k.type == "OBJECT_INFO" or k.type == "TEX_NOISE" for k in m.node_tree.nodes):
        tr = m.node_tree; k = tr.nodes.new("ShaderNodeTexCoord"); no = tr.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9
        ra = tr.nodes.new("ShaderNodeMix"); ra.data_type = "RGBA"; g = _lin(farbe)
        ra.inputs[6].default_value = tuple(v * .55 for v in g[:3]) + (1,); ra.inputs[7].default_value = tuple(min(1, v * 1.5) for v in g[:3]) + (1,)
        tr.links.new(k.outputs["Object"], no.inputs["Vector"]); tr.links.new(no.outputs[0], ra.inputs[0]); tr.links.new(ra.outputs[2], tr.nodes["Principled BSDF"].inputs["Base Color"])
    return _netz("rasen", e.reshape(-1, 3), f, m, ort)


def _laub(ort, mass, mat, blatt, n, saat):
    """Blattwolke: viele kleine Blätter auf mehreren Ballen, in einem Netz (schnell zu rechnen)."""
    z = np.random.default_rng(saat); k = 16
    m = z.normal(size=(k, 3)); m /= np.linalg.norm(m, axis=1)[:, None]; m *= .56 * z.random((k, 1)) ** .4; m[0] = 0
    i = z.integers(0, k, n); r = z.normal(size=(n, 3)); r /= np.linalg.norm(r, axis=1)[:, None]
    p = m[i] + r * (.36 + .1 * z.random((n, 1))); q = z.normal(size=(n, 3)); a = r * .55 + z.normal(size=(n, 3)) * .5
    a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, q); b /= np.linalg.norm(b, axis=1)[:, None]; c = np.cross(a, b)
    g = blatt * (.7 + .6 * z.random((n, 1))); p = p * (np.array(mass) / 2) + np.array(ort)
    e = np.stack([p - c * g, p + b * g * .42, p + c * g, p - b * g * .42], 1).reshape(-1, 3)
    return _netz("laub", e.tolist(), [(4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3) for j in range(n)], mat, glatt=False)


def _laubfarbe(farbe):
    m = stoff(farbe, rau=.55); m = m.copy(); t = m.node_tree; b = next(k for k in t.nodes if k.type == "BSDF_PRINCIPLED")
    g = t.nodes.new("ShaderNodeNewGeometry"); r = t.nodes.new("ShaderNodeMapRange"); h = t.nodes.new("ShaderNodeHueSaturation")
    t.links.new(g.outputs["Random Per Island"], r.inputs["Value"]); r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .65, 1.5
    h.inputs["Color"].default_value = _lin(farbe); t.links.new(r.outputs[0], h.inputs["Value"])
    for l in list(b.inputs["Base Color"].links):
        t.links.remove(l)
    t.links.new(h.outputs[0], b.inputs["Base Color"]); b.inputs["Transmission Weight"].default_value = 0
    return m


def baum(ort, hoehe=4.0, breite=None, farbe="#6f9a3c", saat=1):
    """Laubbaum mit Stamm, Höhe in Metern."""
    x, y, z = ort; b = breite or hoehe * .62; h = hoehe * .68; stamm = stoff("#6a4f38", rau=.9); r = hoehe * .022
    teile = [rohr([(x, y, z - .05), (x + r, y, z + hoehe * .28), (x, y - r, z + hoehe * .62)], r, stamm, .1)]
    for w in (20, 150, 265):
        c, s = math.cos(math.radians(w + saat * 40)), math.sin(math.radians(w + saat * 40))
        teile.append(rohr([(x, y, z + hoehe * .3), (x + c * b * .26, y + s * b * .26, z + hoehe * .6)], r * .55, stamm, 0))
    return gruppe(*teile, _laub((x, y, z + hoehe - h / 2), (b, b, h), _laubfarbe(farbe), hoehe * .021, 9000, saat))


def busch(ort, hoehe=.8, breite=None, tiefe=None, farbe="#5c8a3a", saat=1):
    """Busch oder Hecke (breite und tiefe größer als hoehe)."""
    x, y, z = ort; b = breite or hoehe * 1.2; t = tiefe or min(b, hoehe * 1.2)
    return gruppe(_laub((x, y, z + hoehe * .46), (b, t, hoehe * 1.08), _laubfarbe(farbe), hoehe * .06, int(4200 * max(1, b / hoehe * .7)), saat))


def schrift3d(text, ort, hoehe, mat, tiefe=.002):
    c = bpy.data.curves.new("schrift", "FONT"); c.body = text; c.size = hoehe * 1.4; c.extrude = tiefe; c.align_x = "CENTER"; c.align_y = "CENTER"
    o = bpy.data.objects.new("schrift", c); o.location = ort; o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(mat)
    bpy.context.collection.objects.link(o)
    return o


# ---------- Fremde Modelle
def _wurzel(neu, ort, hoehe, breite, drehung, name):
    bpy.context.view_layer.update()
    w = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(w)
    lo, hi = _grenzen([o for o in neu if o.type == "MESH"])
    mitte = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); f = hoehe / (hi.z - lo.z) if hoehe else breite / max(hi.x - lo.x, hi.y - lo.y) if breite else 1
    for o in neu:
        if o.parent is None:
            o.parent = w
    w.matrix_basis = Matrix.Translation(Vector(ort)) @ Matrix.Rotation(math.radians(drehung), 4, "Z") @ Matrix.Scale(f, 4) @ Matrix.Translation(-mitte)
    return w


def datei(pfad, ort=(0, 0, 0), hoehe=None, breite=None, drehung=0):
    vor = set(bpy.data.objects); p = str(pfad)
    if p.lower().endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=p)
    elif p.lower().endswith(".obj"):
        bpy.ops.wm.obj_import(filepath=p)
    elif p.lower().endswith(".stl"):
        bpy.ops.wm.stl_import(filepath=p)
    else:
        sys.exit(f"Dieses Format lade ich nicht: {p} (glb, gltf, obj, stl)")
    neu = [o for o in bpy.data.objects if o not in vor]
    return _wurzel(neu, ort, hoehe, breite, drehung, Path(p).stem)


def modell(name, ort=(0, 0, 0), hoehe=None, breite=None, drehung=0):
    ordner = _polyhaven("modell", name)
    return datei(next(ordner.rglob("*.gltf")), ort, hoehe, breite, drehung)


# ---------- Formen ändern
def drehe(o, x=0, y=0, z=0):
    o.matrix_basis = Matrix.Translation(o.matrix_basis.translation) @ (Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")) @ Matrix.Translation(-o.matrix_basis.translation) @ o.matrix_basis
    return o


def verschiebe(o, dx=0, dy=0, dz=0):
    o.matrix_basis = Matrix.Translation((dx, dy, dz)) @ o.matrix_basis
    return o


def gruppe(*teile):
    """Leeres Elternteil: drehe() und verschiebe() wirken dann auf alle; auch in zeigt/aus/an verwendbar."""
    w = bpy.data.objects.new("gruppe", None); bpy.context.collection.objects.link(w)
    for o in teile:
        o.parent = w
    return w


def dazu(a, b):
    """Zwei Netze zu einem Objekt (Merkmal laenge bleibt)."""
    with bpy.context.temp_override(active_object=a, selected_editable_objects=[a, b], selected_objects=[a, b]):
        bpy.ops.object.join()
    return a


def _bool(o, werkzeug):
    werkzeug.hide_render = True; werkzeug.hide_viewport = True; werkzeug["werkzeug"] = 1
    m = o.modifiers.new("loch", "BOOLEAN"); m.object = werkzeug; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def loch(o, ort, mass):
    return _bool(o, kasten(ort, mass, None, 0))


def loch_rund(o, ort, radius, hoehe):
    return _bool(o, zylinder(ort, radius, hoehe, None, 0))


# ---------- Aufdecken
def weg(o, art="laenge", von=0.0, bis=1.0):
    for x in _alle(o):
        x["weg_art"] = "punkt" if isinstance(art, (tuple, list)) else art
        if isinstance(art, (tuple, list)):
            x["weg_punkt"] = [float(v) for v in art]
        x["weg_von"], x["weg_bis"] = float(von), float(max(bis, von) if art != "sofort" else von)
    return o


def _alle(o):
    return [o, *o.children_recursive]


def _punkte(objs, hoechstens=300, versteckt=False):
    """Echte Umrisspunkte (nicht nur die Hüllkästen), damit das Motiv das Bild wirklich füllt."""
    dg = bpy.context.evaluated_depsgraph_get(); aus = []
    for o in objs:
        for x in _alle(o):
            if x.type in ("MESH", "FONT") and (versteckt or not x.get("werkzeug")):
                e = x.evaluated_get(dg); me = e.to_mesh(); co = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
                wahl = set(np.linspace(0, len(co) - 1, min(hoechstens, len(co))).astype(int)) | {int(f(co @ r)) for f in (np.argmin, np.argmax) for r in np.random.default_rng(1).normal(size=(40, 3))}
                aus += [e.matrix_world @ Vector(co[i]) for i in wahl]; e.to_mesh_clear()
    return aus


def _grenzen(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        for x in _alle(o):
            if x.type in ("MESH", "FONT", "CURVE") and not x.get("werkzeug"):
                e = x.evaluated_get(dg); pts += [e.matrix_world @ Vector(c) for c in e.bound_box]
    if not pts:
        sys.exit("zeigt=[…] enthält keinen sichtbaren Körper.")
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


LICHT = {  # Umgebung (Farbe, Stärke), Hauptlicht (Farbe, Stärke), Bodenton
    "tag": (("#eef2f7", .6), ("#fff1de", .55), 1.0),
    "abend": (("#8f9fc4", .35), ("#ffb273", .5), .8),
    "nacht": (("#3a4c80", .22), ("#9db4ec", .14), .55),
    "regen": (("#b9c4cf", .6), ("#dfe6ee", .32), .9),
}


# Häuser (haus.py schaltet das ein): echte Sonne neben der Kamera, die durch die offene Schnittseite in die Zimmer fällt, dazu
# Himmel von oben blau nach unten hell. Spiegelungen sehen nur den ruhigen Grund. Nach Nyxera0x/blueprint, MIT, © 2026 Nyxera0x.
HAUSLICHT = {  # Sonne (Farbe, Stärke, Azimut, Höhe), Himmel (Zenit, Horizont, Stärke), Grund (Farbton, Faktor), Belichtung
    "tag": (("#ffe9cb", 4.0, -80, 38), ("#b4cdec", "#f6f3ec", .85), ("#ffffff", 1.0), .0),
    "abend": (("#ffc596", 3.3, -70, 27), ("#a3aed0", "#f0dccb", .5), ("#f8efe6", .88), .05),
    "nacht": (("#8fa8e6", .8, -150, 42), ("#6f7fa8", "#94a1c2", .2), ("#8b99bf", .10), .3),
    "regen": (("#e6ebf0", .9, -72, 55), ("#b4bfca", "#dfe4e8", .75), ("#dfe6ec", .78), .1),
}


KULISSE = {"tag": "#a9cbe8", "abend": "#e3bfa6", "nacht": "#070d26", "regen": "#8495a4"}      # Himmel hinter dem Haus, oben im Bild


class Szene:
    haus = False
    adern = ()            # leuchtende Leitungen: im Bild überall gleich breit, in der Totalen gut zu sehen und nah nicht klobig
    lampen_haus = ()      # Zimmerlampen aus haus.py: brennen nur, wo eine Station sie nennt

    def __init__(self, skript, grund="#e9e4da", tag=True, textseite="links"):
        global _szene
        _szene = self; self.adern = []
        self.arbeit = Path(skript).resolve().parent
        if self.arbeit.name != "arbeit":
            self.arbeit = self.arbeit / "arbeit"
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.grundfarbe, self.licht, self.stationen, self.textseite = _lin(grund), "tag" if tag else "abend", [], textseite
        bpy.context.scene.world = bpy.data.worlds.new("welt")

    def station(self, name, zeigt, aus=(), an=(), da=(), blick=None, rand=1.08, brennweite=55, weg="blende", licht_aus=None, licht_an=None):
        blick = blick or ((-106, 16) if self.haus else (-58, 20))
        self.stationen.append(dict(name=name, zeigt=list(zeigt), aus=[*aus, *da], an=[*an, *da], blick=blick, rand=rand, f=brennweite, weg=weg,
                                   licht_aus=licht_aus or self.licht, licht_an=licht_an or licht_aus or self.licht))

        az, el = blick
        if el < 14 or min(abs(az + 90), abs(az - 90), abs(az), abs(abs(az) - 180)) < 14:
            print(f"  {name}: Blick {blick} ist fast flach von vorn, das wirkt wie ein Spielzeugkasten. Besser schräg: (-58, 20) oder (-122, 22)", flush=True)

    # Kamera so weit weg, dass zeigt genau in das freie Feld neben dem Text passt
    def _kamera(self, s):
        az, el = (math.radians(v) for v in s["blick"]); r = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        lo, hi = _grenzen(s["zeigt"]); m = (lo + hi) / 2; ecken = [v - m for v in _punkte(s["zeigt"])]
        if self.haus and hi.z - lo.z < 2.8:      # Nahaufnahme im Haus: ein ganzes Geschoss bleibt im Bild, sonst sieht man nur kahle Wand
            zu = (2.8 - hi.z + lo.z) / 2; ecken += [Vector((0, 0, z)) for z in ((lo.z - m.z) - zu * .7, (hi.z - m.z) + zu * 1.3)]
        rechts = Vector((-math.sin(az), math.cos(az), 0)); oben = r.cross(rechts)
        k = s["f"] / 36.0; feld_b, feld_h, versatz = (.60, .86, .16) if self.textseite == "links" else (.60, .86, -.16) if self.textseite == "rechts" else (.86, .72, 0)
        u, o = .01, 200.0
        for _ in range(50):
            d = (u + o) / 2; xs, ys, ok = [], [], True
            for e in ecken:
                t = d - e.dot(r)
                if t <= .01:
                    ok = False; break
                xs.append(e.dot(rechts) / t * k); ys.append(e.dot(oben) / t * k)
            if ok and max(xs) - min(xs) <= feld_b / s["rand"] and max(ys) - min(ys) <= feld_h * 9 / 16 / s["rand"]:
                o = d; px, py = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
            else:
                u = d
        c = self.cam; c.location = m + r * o; c.rotation_euler = r.to_track_quat("Z", "Y").to_euler()
        c.data.lens = s["f"]; c.data.shift_x = px - versatz; c.data.shift_y = py - (.025 if self.haus else 0) + (.03 if self.textseite == "unten" else 0)
        c.data.clip_start = .01; c.data.clip_end = 500
        c.data.dof.use_dof = False

    def _aufbau(self, fein):
        sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles
        cy.device = "CPU"; cy.samples = 14 if fein else 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06 if fein else .1
        cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 7; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6
        cy.transparent_max_bounces = 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.blur_glossy = 1
        sc.render.use_persistent_data = True
        sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if fein else (640, 360); sc.render.resolution_percentage = 100
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .25
        if self.haus:      # AgX macht Holz und Dach rosa
            sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.look = "None"
        lo, hi = _grenzen([o for o in sc.objects if o.parent is None and not o.get("werkzeug") and (o.type in ("MESH", "FONT") or o.children)])
        self.mitte, self.gross = (lo + hi) / 2, max((hi - lo).length, .3); g = self.gross
        # Boden mit weichem Übergang nach hinten: ein ruhiger Grund ohne Horizontlinie
        self.boden_mat = b = _bsdf("grund", Base_Color=self.grundfarbe, Roughness=.75)
        zu = lo.z - .002
        self.boden = _netz("boden", [(-60 * g, -60 * g, 0), (60 * g, -60 * g, 0), (60 * g, 60 * g, 0), (-60 * g, 60 * g, 0)], [(0, 1, 2, 3)], b, (self.mitte.x, self.mitte.y, zu), False)
        # In der Ferne geht der Boden weich in die Hintergrundfarbe über, sonst steht oben ein dunkler Streifen
        t = b.node_tree; bs = next(k for k in t.nodes if k.type == "BSDF_PRINCIPLED"); ziel = next(k for k in t.nodes if k.type == "OUTPUT_MATERIAL")
        ort, ab, weit, self.fern, mix = (t.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "VectorMath", "MapRange", "Emission", "MixShader"))
        ab.operation = "DISTANCE"; ab.inputs[1].default_value = (self.mitte.x, self.mitte.y, zu); weit.interpolation_type = "SMOOTHERSTEP"
        weit.inputs["From Min"].default_value, weit.inputs["From Max"].default_value = .75 * g, 2.6 * g
        t.links.new(ort.outputs["Position"], ab.inputs[0]); t.links.new(ab.outputs["Value"], weit.inputs["Value"]); t.links.new(weit.outputs[0], mix.inputs[0])
        t.links.new(bs.outputs[0], mix.inputs[1]); t.links.new(self.fern.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], ziel.inputs[0])
        self.lampen = []
        if self.haus:
            l = bpy.data.lights.new("sonne", "SUN"); l.angle = math.radians(1.2); self.sonne = bpy.data.objects.new("sonne", l); sc.collection.objects.link(self.sonne); self.lampen.append((l, 1, 1))
        for name, az, el, d, gr, w, rolle in (("haupt", -112, 46, 2.2, .6, 1.15, 1), ("fuell", 0, 25, 2.6, 2.2, .16, 0), ("kante", 120, 38, 2.4, 1.0, .75, 1)) if not self.haus else ():
            l = bpy.data.lights.new(name, "AREA"); l.size = gr * g; ob = bpy.data.objects.new(name, l); sc.collection.objects.link(ob)
            a, e = math.radians(az), math.radians(el); r = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
            ob.location = self.mitte + r * d * g; ob.rotation_euler = r.to_track_quat("Z", "Y").to_euler()
            self.lampen.append((l, 62 * w * (d * g) ** 2, rolle))
        self.cam = bpy.data.objects.new("kamera", bpy.data.cameras.new("kamera")); sc.collection.objects.link(self.cam); sc.camera = self.cam
        w = sc.world; w.use_nodes = True; t = w.node_tree; t.nodes.clear()
        aus = t.nodes.new("ShaderNodeOutputWorld"); mix = t.nodes.new("ShaderNodeMixShader"); lp = t.nodes.new("ShaderNodeLightPath")
        self.w_licht, self.w_bild = t.nodes.new("ShaderNodeBackground"), t.nodes.new("ShaderNodeBackground")
        t.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); t.links.new(self.w_licht.outputs[0], mix.inputs[1]); t.links.new(self.w_bild.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], aus.inputs[0])
        if self.haus:
            beide = t.nodes.new("ShaderNodeMath"); beide.operation = "MAXIMUM"; t.links.new(lp.outputs["Is Camera Ray"], beide.inputs[0]); t.links.new(lp.outputs["Is Glossy Ray"], beide.inputs[1]); t.links.new(beide.outputs[0], mix.inputs[0])
            k, tr, self.himmel = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeMix"); self.himmel.data_type = "RGBA"
            t.links.new(k.outputs["Generated"], tr.inputs[0]); t.links.new(tr.outputs["Z"], self.himmel.inputs[0]); t.links.new(self.himmel.outputs[2], self.w_licht.inputs[0])

    def _kulisse(self, art):
        """Weicher Himmel hinter dem Haus, hängt an der Kamera und ist nur für sie da: nachts mit Mond und Sternen."""
        alt = getattr(self, "_himmel", None)
        if alt:
            for o in alt:
                bpy.data.objects.remove(o)
        c = self.cam; el = math.asin((c.matrix_basis.to_3x3() @ Vector((0, 0, 1))).z); tiefe = (c.location - self.mitte).length + 7; k = c.data.lens / 36
        rand = (math.sin(el) - (c.location.z - self.boden.location.z) / tiefe) / math.cos(el)      # hier schneidet der Boden die Kulisse
        oben = (.5 * 9 / 16 + c.data.shift_y) / k; m = Matrix.Translation(c.location) @ c.rotation_euler.to_matrix().to_4x4(); ort = lambda x, y, t=tiefe: m @ Vector((x * t, y * t, -t))
        seite = lambda u: ((u - .5) + c.data.shift_x) / k; hoch = lambda v: ((v - .5) * 9 / 16 + c.data.shift_y) / k; teile = []
        if oben > rand + .01:
            n = 24; e = [ort(seite(u), rand + (oben * 1.02 - rand) * i / n) for i in range(n + 1) for u in (-.1, 1.1)]
            mt = bpy.data.materials.new("himmel"); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); a, em, kl, mi, aus = (t.nodes.new("ShaderNode" + x) for x in ("Attribute", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
            a.attribute_name = "hoehe"; em.inputs[0].default_value = _lin(KULISSE[art]); t.links.new(a.outputs["Fac"], mi.inputs[0]); t.links.new(kl.outputs[0], mi.inputs[1]); t.links.new(em.outputs[0], mi.inputs[2]); t.links.new(mi.outputs[0], aus.inputs[0])
            o = _netz("himmel", e, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mt); f = np.repeat(np.linspace(0, 1, n + 1), 2); o.data.attributes.new("hoehe", "FLOAT", "POINT").data.foreach_set("value", (f * f * (3 - 2 * f) * .92).astype("f4")); teile.append(o)
            if art == "nacht" and hoch(.8) > rand:
                x = {"links": .47, "rechts": .53}.get(self.textseite, .16); r = .023 * tiefe / k; t2 = tiefe - .4
                teile.append(kugel(ort(seite(x), hoch(.87), t2), r, leuchten("#f3efe0", 1.5)))
                zufall = np.random.default_rng(5)
                teile += [kugel(ort(seite(u), hoch(v), t2), tiefe / k * zufall.uniform(.0005, .0011), leuchten("#dfe6ff", 1.6)) for u, v in zip(zufall.uniform(.02, .98, 46), zufall.uniform(.8, .99, 46))]
        for o in teile:
            o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
        self._himmel = teile

    def _anschnitt(self, s):
        """Meldet, was der Bildrand abschneidet: Halbes wirkt wie ein Fehler und wird nicht verstanden."""
        from bpy_extras.object_utils import world_to_camera_view as sicht
        sc = bpy.context.scene; bpy.context.view_layer.update(); weg = []
        for o in s["zeigt"] + s["an"]:
            q = [sicht(sc, self.cam, v) for v in _punkte([o], 60, True)]
            raus = sum(not (0 <= v.x <= 1 and 0 <= v.y <= 1) for v in q) / max(1, len(q))
            if .04 < raus < .98:
                weg.append(f"{o.name} zu {raus:.0%}")
        if weg:
            print(f"  {s['name']}: vom Bildrand angeschnitten: {', '.join(dict.fromkeys(weg))} – in zeigt aufnehmen oder Ausschnitt weiter", flush=True)

    def _stimmung(self, art):
        if self.haus:
            (sf, ss, az, el), (oben, unten, hs), (ton, f), bel = HAUSLICHT[art]; l = self.lampen[0][0]; l.color = _lin(sf)[:3]; l.energy = ss
            a, e = math.radians(az), math.radians(el); self.sonne.rotation_euler = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))).to_track_quat("Z", "Y").to_euler()
            self.himmel.inputs[6].default_value, self.himmel.inputs[7].default_value = _lin(unten), _lin(oben); self.w_licht.inputs[1].default_value = hs
            self.fern.inputs[0].default_value = self.w_bild.inputs[0].default_value = tuple(v * k * f for v, k in zip(self.grundfarbe[:3], _lin(ton))) + (1,)
            bpy.context.scene.view_settings.exposure = bel; self._kulisse(art)
            anzeige = lambda v: 255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)      # Farbe des Grundes im fertigen Bild: darauf legt schnitt.py den Text
            return [round(anzeige(min(1, v * 2 ** bel))) for v in self.fern.inputs[0].default_value[:3]]
        (uf, us), (hf, hs), ton = LICHT[art]
        self.w_licht.inputs[0].default_value = _lin(uf); self.w_licht.inputs[1].default_value = us
        self.w_bild.inputs[0].default_value = tuple(v * ton * (.9 if art == "tag" else us) for v in self.grundfarbe[:3]) + (1,); self.w_bild.inputs[1].default_value = 1
        f = {"tag": 2.3, "abend": 1.2, "nacht": .13, "regen": 1.0}.get(art, 1.0); h = _lin({"tag": "#ffffff", "abend": "#f2b8a6"}.get(art, hf))
        self.fern.inputs[0].default_value = self.w_bild.inputs[0].default_value = tuple(v * k * f for v, k in zip(self.grundfarbe[:3], h)) + (1,)
        for l, e, rolle in self.lampen:
            l.color = _lin(hf if rolle else uf)[:3]; l.energy = e * hs

    def _ausschnitt(self, objs, rand):
        """Rechnet nur das Bildfeld um diese Objekte; der Rest bleibt schwarz und schnitt.py nimmt dort die andere Aufnahme."""
        from bpy_extras.object_utils import world_to_camera_view as sicht
        sc = bpy.context.scene; bpy.context.view_layer.update(); q = [sicht(sc, self.cam, v) for v in _punkte(objs, 60, True)]
        if not q:
            return
        a, b, c, d = max(0, min(v.x for v in q) - rand), min(1, max(v.x for v in q) + rand), max(0, min(v.y for v in q) - rand), min(1, max(v.y for v in q) + rand * 1.6)
        if b - a > .05 and d - c > .05 and (b - a) * (d - c) < .7:
            r = sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = a, b, c, d

    def _adern(self, s):
        """Leuchtende Leitungen im Haus für diese Kamera breiter oder schmaler machen."""
        soll = .0024 * (self.cam.location - self.mitte).length / (s["f"] / 36)
        for o, mitte, aussen, radius in self.adern:
            o.data.vertices.foreach_set("co", (mitte + (aussen - mitte) * (min(max(soll, .011), .045) / radius)).ravel()); o.data.update()

    def _zustand(self, s, z):
        for o in self.lampen_haus:
            for x in _alle(o):
                x.hide_render = True
        for andere in self.stationen:      # was nur in einem Zustand irgendeiner Station vorkommt, ist sonst weg
            for o in andere["aus"] + andere["an"]:
                for x in _alle(o):
                    x.hide_render = True
        for o in s[z]:
            for x in _alle(o):
                x.hide_render = bool(x.get("werkzeug"))

    def _karte(self, s, pfad):
        """Ein Bild ohne Licht: Helligkeit = Zeitpunkt des Umspringens (0,1 bis 1), Schwarz = ändert sich nur durch Licht und Schatten."""
        sc = bpy.context.scene; cy = sc.cycles; alt = (cy.samples, cy.use_denoising, cy.use_adaptive_sampling, sc.view_settings.view_transform, sc.view_settings.look, sc.render.filter_size if hasattr(sc.render, "filter_size") else 1.5)
        schwarz = _bsdf("karte-schwarz", Base_Color=(0, 0, 0, 1), Roughness=1, Specular_IOR_Level=0)
        dg = bpy.context.evaluated_depsgraph_get(); wandel = [x for o in s["aus"] + s["an"] for x in _alle(o) if x.type in ("MESH", "FONT") and not x.get("werkzeug")]
        merk, neu = [], []
        an = {x.name for o in s["an"] for x in _alle(o)}
        # Durchsichtiges (Glas, Wasser davor) darf die Karte nicht verdecken
        for o in list(sc.objects):
            if o.type in ("MESH", "FONT") and o not in wandel and not o.hide_render:
                ms = [q.material for q in o.material_slots]
                if ms and all(m and m.get("klar") for m in ms):
                    o.hide_render = True; merk.append(o)
        # An-Zustand deckt auf; was nur im Aus-Zustand da ist, zählt nur, wo nichts Neues kommt (gleicher Weg)
        for x in wandel:
            x.hide_render = True
            art = x.get("weg_art", s["weg"])
            if art == "blende" or (x.name not in an and "weg_art" not in x):
                continue
            me = bpy.data.meshes.new_from_object(x.evaluated_get(dg)); me.transform(x.matrix_world)
            co = np.empty(len(me.vertices) * 3, "f"); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            if art == "laenge" and "laenge" in me.attributes:
                v = np.empty(len(co), "f"); me.attributes["laenge"].data.foreach_get("value", v)
            elif art == "hoehe":
                v = (co[:, 2] - co[:, 2].min()) / max(np.ptp(co[:, 2]), 1e-6)
            elif art == "punkt":
                v = np.linalg.norm(co - np.array(x["weg_punkt"]), axis=1); v = (v - v.min()) / max(np.ptp(v), 1e-6)
            else:
                v = np.zeros(len(co))
            v = x.get("weg_von", 0) + v * (x.get("weg_bis", 1) - x.get("weg_von", 0))
            if "karte" in me.attributes:
                me.attributes.remove(me.attributes["karte"])
            me.attributes.new("karte", "FLOAT", "POINT").data.foreach_set("value", (.1 + .9 * v).astype("f"))
            m = bpy.data.materials.new("karte"); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
            a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "karte"; e = t.nodes.new("ShaderNodeEmission"); aus = t.nodes.new("ShaderNodeOutputMaterial")
            t.links.new(a.outputs["Fac"], e.inputs["Strength"]); t.links.new(e.outputs[0], aus.inputs[0])
            me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("material_index", [0] * len(me.polygons))
            k = bpy.data.objects.new("karte", me); sc.collection.objects.link(k); neu.append(k)
        if neu:
            wl, wb = self.w_licht.inputs[1].default_value, self.w_bild.inputs[1].default_value
            self.w_licht.inputs[1].default_value = self.w_bild.inputs[1].default_value = 0
            energie = [l.energy for l, *_ in self.lampen]
            for l, *_ in self.lampen:
                l.energy = 0
            gl = [(o, [q.material for q in o.material_slots]) for o in sc.objects if o.type == "MESH" and o not in neu and not o.hide_render]
            bpy.context.view_layer.material_override = None
            for o, ms in gl:     # Leuchtendes darf in der Karte nicht strahlen
                for q in o.material_slots:
                    q.material = schwarz
            bounces = cy.max_bounces; cy.max_bounces = 0; cy.samples = 4; cy.use_denoising = False; cy.use_adaptive_sampling = False; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"
            sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "BW"; sc.render.image_settings.color_depth = "16"; sc.render.filepath = str(pfad)
            bpy.ops.render.render(write_still=True)
            cy.max_bounces = bounces
            for o, ms in gl:
                for q, m in zip(o.material_slots, ms):
                    q.material = m
            for (l, *_), e in zip(self.lampen, energie):
                l.energy = e
            self.w_licht.inputs[1].default_value, self.w_bild.inputs[1].default_value = wl, wb
        elif pfad.exists():
            pfad.unlink()
        for k in neu:
            bpy.data.objects.remove(k)
        for o in merk:
            o.hide_render = False
        cy.samples, cy.use_denoising, cy.use_adaptive_sampling, sc.view_settings.view_transform, sc.view_settings.look = alt[:5]

    def los(self):
        fein = "fein" in sys.argv[1:]; nur = [a for a in sys.argv[1:] if a not in ("grob", "fein")]
        ziel = self.arbeit / "bilder" / ("fein" if fein else "grob"); ziel.mkdir(parents=True, exist_ok=True); self._aufbau(fein); sc = bpy.context.scene
        liste = [s for s in self.stationen if not nur or s["name"] in nur]
        if not liste:
            sys.exit("Station unbekannt. Es gibt: " + ", ".join(s["name"] for s in self.stationen))
        for s in liste:
            t = time.time(); self._kamera(s); self._adern(s); self._anschnitt(s)
            for z in ("aus", "an"):
                if z == "an" and not s["an"] and not s["aus"] and s["licht_aus"] == s["licht_an"]:
                    (ziel / f"{s['name']}-an.png").unlink(missing_ok=True); continue
                self._zustand(s, z); grund = self._stimmung(s["licht_" + z])
                if grund:
                    datei_ = ziel / "grund.json"; alle = json.loads(datei_.read_text()) if datei_.exists() else {}; alle[s["name"]] = {**(alle.get(s["name"], {}) if z == "an" else {}), z: grund}; datei_.write_text(json.dumps(alle))
                # Fein und bei gleichem Licht wird nachher nur gerechnet, was sich ändert, samt Schatten ringsum
                wandel = [o for o in s["aus"] + s["an"] if (o in s["aus"]) != (o in s["an"])]
                if fein and z == "an" and s["licht_aus"] == s["licht_an"] and wandel:
                    self._ausschnitt(wandel, .07)
                sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.color_depth = "8"; sc.render.filepath = str(ziel / f"{s['name']}-{z}.png")
                bpy.ops.render.render(write_still=True); sc.render.use_border = False
            zw = [x for o in s["an"] for x in _alle(o) if x.get("zwilling")]; p2 = ziel / f"{s['name']}-an2.png"; p2.unlink(missing_ok=True)
            if zw:
                for x in zw:
                    x.hide_render = True; y = bpy.data.objects[x["zwilling"]]; y.matrix_world = x.matrix_world; y.hide_render = False
                sc.render.filepath = str(p2)
                self._ausschnitt([bpy.data.objects[x["zwilling"]] for x in zw], .03)
                bpy.ops.render.render(write_still=True); sc.render.use_border = False
                for x in zw:
                    bpy.data.objects[x["zwilling"]].hide_render = True
            self._zustand(s, "an"); self._karte(s, ziel / f"{s['name']}-karte.png")
            print(f"{s['name']}: {time.time() - t:.0f} s", flush=True)
        subprocess.run(["python3", str(HIER / "schnitt.py"), "blatt", str(ziel)], check=False)
        ab = self.arbeit.parent / ("probe/stationen" if fein else "stilproben"); ab.mkdir(parents=True, exist_ok=True)   # Ablage, die die Abschluss-Sperre erwartet
        for q in ([p for s in liste for z in ("aus", "an") if (p := ziel / f"{s['name']}-{z}.png").exists()] if fein else [ziel / "blatt.jpg"]):
            shutil.copy(q, ab / q.name)
