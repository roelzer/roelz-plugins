#!/usr/bin/env python3
"""Kino-Bausteine für Blender: Tausende bewegte Einzelteile, Kamerafahrt, Lichtstimmung, Entwicklung, Film rechnen.

Für Filme, die wie Kino wirken sollen (Wissen: wissen/kino.md, Beispiel: vorlagen/start/kino_schiff.py). Im Szenen-Skript:
    import kino_kern as K
    s = K.neu(); K.nachthimmel(s, dunst); mat = K.teile_material(dunst=dunst)
    K.Schwarm(name, vorlage, ort, dreh, groesse, farbe, leucht, bewege=lambda t: (ort, dreh, groesse))
    c = K.kamera(s, 32, .1); K.fahrt(c, [(0, ort, ziel, schaerfe_m, linse), (1, …)], sekunden)
    K.rechnen(s, "C", ordner, bilder, breite, proben)       # legt Rohbild und fertig entwickeltes Bild ab, setzt fort
Gestartet über blender.sh. Braucht nur bpy und numpy. Gemessen auf 4 Kernen ohne Grafikkarte: 60.000 Teile in
1280×720 mit 16 Proben 20 bis 35 s je Bild (24.12.2026).
"""
import math
import os
import time

import bpy      # muss vor bmesh kommen
import bmesh
import numpy as np
from mathutils import Vector

FPS = 24
SCHWAERME = []


class Schwarm:
    """n Kopien von `vorlage`. bewege(t) -> (ort n×3, drehung n×3, groesse n×3) in Sekunden; farbe n×3, leucht n."""
    def __init__(s, name, vorlage, ort, dreh=None, groesse=None, farbe=None, leucht=None, bewege=None):
        n = s.n = len(ort)
        s.bewege = bewege
        s.me = bpy.data.meshes.new(name)
        s.me.vertices.add(n)
        for a, typ in (("dreh", "FLOAT_VECTOR"), ("groesse", "FLOAT_VECTOR"), ("farbe", "FLOAT_COLOR"), ("leucht", "FLOAT")):
            s.me.attributes.new(a, typ, "POINT")
        s.ob = bpy.data.objects.new(name, s.me)
        bpy.context.scene.collection.objects.link(s.ob)
        s.setze(ort, np.zeros((n, 3)) if dreh is None else dreh, np.ones((n, 3)) if groesse is None else groesse)
        s.farbe(np.ones((n, 3)) * .5 if farbe is None else farbe, np.zeros(n) if leucht is None else leucht)
        g = bpy.data.node_groups.new(name, "GeometryNodeTree")
        g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        N, L = g.nodes, g.links
        ein, aus = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
        pts, inst, oi = N.new("GeometryNodeMeshToPoints"), N.new("GeometryNodeInstanceOnPoints"), N.new("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = vorlage
        oi.inputs["As Instance"].default_value = True
        def attr(nm):
            a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT_VECTOR"; a.inputs["Name"].default_value = nm
            return next(o for o in a.outputs if o.enabled and o.name == "Attribute")
        L.new(ein.outputs[0], pts.inputs["Mesh"]); L.new(pts.outputs[0], inst.inputs["Points"])
        L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
        L.new(attr("dreh"), inst.inputs["Rotation"]); L.new(attr("groesse"), inst.inputs["Scale"])
        L.new(inst.outputs[0], aus.inputs[0])
        m = s.ob.modifiers.new("teile", "NODES"); m.node_group = g
        SCHWAERME.append(s)

    def setze(s, ort, dreh, groesse):
        s.me.attributes["position"].data.foreach_set("vector", np.asarray(ort, np.float32).ravel())
        s.me.attributes["dreh"].data.foreach_set("vector", np.asarray(dreh, np.float32).ravel())
        s.me.attributes["groesse"].data.foreach_set("vector", np.asarray(groesse, np.float32).ravel())
        s.me.update()

    def farbe(s, f, l):
        f = np.asarray(f, np.float32)
        s.me.attributes["farbe"].data.foreach_set("color", np.c_[f, np.ones(len(f), np.float32)].ravel())
        s.me.attributes["leucht"].data.foreach_set("value", np.asarray(l, np.float32))

    def zeit(s, t):
        if s.bewege and not s.ob.hide_render:
            s.setze(*s.bewege(t))


def takt(fps):
    """Hält alle Schwärme auch zwischen den Bildern aktuell: nötig für Bewegungsunschärfe."""
    def h(sc, *_):
        for s in SCHWAERME: s.zeit(sc.frame_current_final / fps)
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(h)


def stein(nx, ny, h=1.2, seg=16, material=None, fase=.035, noppen=True, rund=False):
    """Klemmbaustein, 1 Einheit = 1 Noppenabstand, Unterkante z=0, unten hohl."""
    bm = bmesh.new()
    sp = .015
    if rund:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg * 2, radius1=nx / 2 - sp, radius2=nx / 2 - sp, depth=h)
    else:
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co.x *= nx - 2 * sp; v.co.y *= ny - 2 * sp; v.co.z *= h
    for v in bm.verts: v.co.z += h / 2
    unten = min(bm.faces, key=lambda f: f.calc_center_median().z)
    if not rund:
        bmesh.ops.inset_individual(bm, faces=[unten], thickness=.16)
        for v in unten.verts: v.co.z += h * .8
    kanten = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > .6]
    bmesh.ops.bevel(bm, geom=kanten, offset=fase, segments=2, affect="EDGES", profile=.7)
    if noppen:
        for i in range(nx if not rund else 1):
            for j in range(ny if not rund else 1):
                x, y = (i - (nx - 1) / 2, j - (ny - 1) / 2) if not rund else (0, 0)
                ringe = []
                for r_, z in ((.3, h - .01), (.3, h + .185), (.292, h + .205), (.27, h + .213)):
                    ringe.append([bm.verts.new((x + r_ * math.cos(2 * math.pi * k / seg), y + r_ * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
                for a, b in zip(ringe, ringe[1:]):
                    for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
                bm.faces.new(ringe[-1])
    bm.normal_update()
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new("stein"); bm.to_mesh(me); bm.free()
    me.set_sharp_from_angle(angle=math.radians(32))
    if material: me.materials.append(material)
    o = bpy.data.objects.new("v_stein", me); bpy.context.scene.collection.objects.link(o)
    o.location = (0, 0, -5000)
    return o


def teile_material(name="teile", dunst=None, nah=False, rau=.2):
    """Kunststoff, Farbe und Leuchten je Teil. dunst=(farbe, ab, weite): Luftperspektive ohne Rauschen."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, aus = N["Principled BSDF"], N["Material Output"]
    def at(nm):
        a = N.new("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = nm; return a
    f, l = at("farbe"), at("leucht")
    L.new(f.outputs["Color"], b.inputs["Base Color"]); L.new(f.outputs["Color"], b.inputs["Emission Color"])
    L.new(l.outputs["Fac"], b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = rau
    b.inputs["IOR"].default_value = 1.53
    if nah:
        ko = N.new("ShaderNodeTexCoord")
        n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.2; n1.inputs["Detail"].default_value = 6
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .35; mr.inputs["From Max"].default_value = .7
        mr.inputs["To Min"].default_value = .11; mr.inputs["To Max"].default_value = .3
        L.new(ko.outputs["Object"], n1.inputs["Vector"]); L.new(n1.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs[0], b.inputs["Roughness"])
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.1
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .05; bu.inputs["Distance"].default_value = .1
        L.new(ko.outputs["Object"], n2.inputs["Vector"]); L.new(n2.outputs["Fac"], bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"])
        b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.25, .12, .08); b.inputs["Subsurface Scale"].default_value = .6
    if dunst: _dunst(N, L, b.outputs[0], aus, dunst)
    return m


def _dunst(N, L, quelle, aus, dunst):
    farbe, ab, weite = dunst
    c, r = N.new("ShaderNodeCameraData"), N.new("ShaderNodeLightPath")
    m1, m2, m3, m4 = (N.new("ShaderNodeMath") for _ in range(4))
    m1.operation = "SUBTRACT"; m1.inputs[1].default_value = ab
    m2.operation = "DIVIDE"; m2.inputs[1].default_value = -weite
    m3.operation = "EXPONENT"; m4.operation = "SUBTRACT"; m4.inputs[0].default_value = 1; m4.use_clamp = True
    m5 = N.new("ShaderNodeMath"); m5.operation = "MULTIPLY"
    e, mi = N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"); e.inputs[0].default_value = (*farbe, 1)
    L.new(c.outputs["View Distance"], m1.inputs[0]); L.new(m1.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], m3.inputs[0]); L.new(m3.outputs[0], m4.inputs[1])
    L.new(m4.outputs[0], m5.inputs[0]); L.new(r.outputs["Is Camera Ray"], m5.inputs[1])
    L.new(m5.outputs[0], mi.inputs[0]); L.new(quelle, mi.inputs[1]); L.new(e.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], aus.inputs["Surface"])


def licht(ort, ziel, groesse, watt, farbe, spiegel=1.0):
    d = bpy.data.lights.new("l", "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = groesse; d.energy = watt; d.color = farbe; d.specular_factor = spiegel
    o = bpy.data.objects.new("l", d); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o); return o


def linear(h):
    """Hex-Farbe (ohne #) in die lineare Farbe, die Blender rechnet."""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def weich(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True); SCHWAERME.clear()
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.render.fps = FPS
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
    return s


def nachthimmel(s, dunst):
    """Dunkler Verlauf mit Sternen; am Horizont genau die Dunstfarbe, damit das Meer in den Himmel übergeht."""
    N, L = s.world.node_tree.nodes, s.world.node_tree.links; bg = N["Background"]
    ko, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(ko.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements; e[0].position = 0; e[0].color = (*dunst[0], 1); e[1].position = .45; e[1].color = (.0012, .0022, .0065, 1)
    v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; L.new(ko.outputs["Generated"], v.inputs["Vector"])
    st = N.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = .05; L.new(v.outputs["Distance"], st.inputs[0])
    sc = N.new("ShaderNodeSeparateColor"); L.new(v.outputs["Color"], sc.inputs[0])
    p = N.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 7; L.new(sc.outputs[0], p.inputs[0])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(st.outputs[0], mu.inputs[0]); L.new(p.outputs[0], mu.inputs[1])
    ad = N.new("ShaderNodeMixRGB"); ad.blend_type = "ADD"; ad.inputs[0].default_value = 1
    cm = N.new("ShaderNodeMixRGB"); cm.inputs[1].default_value = (0, 0, 0, 1); cm.inputs[2].default_value = (.75, .85, 1, 1); L.new(mu.outputs[0], cm.inputs[0])
    L.new(ramp.outputs[0], ad.inputs[1]); L.new(cm.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], bg.inputs[0])

def kamera(s, linse, fstop=None):
    c = bpy.data.objects.new("k", bpy.data.cameras.new("k")); s.collection.objects.link(c); s.camera = c
    c.data.lens = linse; c.data.clip_end = 5000; c.data.clip_start = .05
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.aperture_blades = 7
    return c

def fahrt(c, punkte, dauer, zittern=0.0):
    """punkte: [(anteil, ort, ziel, schärfe, linse)], weich dazwischen; Schlüssel je Bild."""
    t = np.array([p[0] for p in punkte])
    def wert(i, u):
        w = np.array([np.atleast_1d(p[i]) for p in punkte], float)
        k = min(max(np.searchsorted(t, u) - 1, 0), len(t) - 2); a = weich((u - t[k]) / (t[k + 1] - t[k]))
        if len(t) > 2:  # gleichmäßige Kurve ohne Halt an den Zwischenpunkten
            m = np.gradient(w, t, axis=0); m[0] = m[-1] = 0; h = t[k + 1] - t[k]; x = np.clip((u - t[k]) / h, 0, 1)
            return (2*x**3-3*x*x+1)*w[k] + (x**3-2*x*x+x)*h*m[k] + (3*x*x-2*x**3)*w[k+1] + (x**3-x*x)*h*m[k+1]
        return w[k] * (1 - a) + w[k + 1] * a
    n = int(dauer * FPS)
    for f in range(-1, n + 2):
        u = f / n; o, z = wert(1, u), wert(2, u); s = f / FPS
        o = o + zittern * np.array([math.sin(s * 2.1) + .5 * math.sin(s * 5.3), math.sin(s * 1.7 + 1), math.sin(s * 2.6 + 2) + .4 * math.sin(s * 6.1)])
        c.location = o; c.rotation_mode = "QUATERNION"; q = (Vector(z) - Vector(o)).to_track_quat("-Z", "Y")
        if f > -1 and q.dot(c.rotation_quaternion) < 0: q = -q
        c.rotation_quaternion = q; c.data.dof.focus_distance = float(wert(3, u)[0]); c.data.lens = float(wert(4, u)[0])
        for d, p in ((c, "location"), (c, "rotation_quaternion"), (c.data.dof, "focus_distance"), (c.data, "lens")): d.keyframe_insert(p, frame=f)


def _weichzeichnen(x, sigma):
    """Gauß über die Fourier-Zerlegung, Rand gespiegelt."""
    r = int(3 * sigma) + 1; x = np.pad(x, ((r, r), (r, r), (0, 0)), "symmetric" if r <= min(x.shape[:2]) else "wrap")
    fy, fx = np.fft.fftfreq(x.shape[0])[:, None], np.fft.rfftfreq(x.shape[1])[None]
    k = np.exp(-2 * (math.pi * sigma) ** 2 * (fx * fx + fy * fy))[..., None]
    return np.fft.irfft2(np.fft.rfft2(x, axes=(0, 1)) * k, s=x.shape[:2], axes=(0, 1))[r:-r, r:-r]


def entwickle_feld(x, nr=0, hof=.35, korn=.011):
    """Bild h×b×3 (0 bis 1): Lichthof um Helles, sanftes Ausreißen, dunkler Rand, kühle Lichter, Korn."""
    h, b = x.shape[:2]; lin = np.clip(x, 0, 1) ** 2.2
    hell = lin * np.clip((lin.max(2, keepdims=True) - .55) / .35, 0, 1)
    if hof: lin = lin + hof * sum(k * _weichzeichnen(hell, b * s) for s, k in ((.003, .35), (.012, .3), (.045, .35)))
    x = np.clip(lin, 0, None) ** (1 / 2.2); x = np.where(x > .82, .82 + .18 * np.tanh((x - .82) / .18), x)
    yy, xx = np.mgrid[0:h, 0:b]; x = x * (1 - .55 * ((xx / b - .5) ** 2 + (yy / h - .5) ** 2 * .7))[..., None]
    l = x.mean(2, keepdims=True); x = x + (1 - l) ** 3 * np.array([-.002, .004, .012]) + l * np.array([.008, 0, -.012])
    if korn:
        k = _weichzeichnen(np.random.default_rng(nr).normal(0, 1, (h, b, 1)), .7); x = x + k / k.std() * korn * .45
    return np.clip(x, 0, 1)


def entwickeln(ein, aus, nr=0, hof=.35, korn=.011):
    """Rohbild (PNG 16 Bit) entwickeln und als PNG speichern."""
    q = bpy.data.images.load(ein); q.colorspace_settings.name = "Non-Color"; b, h = q.size
    p = np.empty(b * h * 4, np.float32); q.pixels.foreach_get(p); bpy.data.images.remove(q); p = p.reshape(h, b, 4)
    p[..., :3] = entwickle_feld(p[..., :3], nr, hof, korn); p[..., 3] = 1
    z = bpy.data.images.new("aus", b, h, alpha=False); z.colorspace_settings.name = "Non-Color"; z.pixels.foreach_set(p.ravel())
    z.filepath_raw = aus; z.file_format = "PNG"; z.save(); bpy.data.images.remove(z)


def rechnen(s, name, ordner, bilder, breite=640, proben=16, blende=.5, hof=.35, fortsetzen=True):
    """Rechnet die Bilder: <ordner>/roh_<name>/0000.png und <ordner>/<name>/0000.png. Fertige werden übersprungen."""
    takt(FPS); r, c = s.render, s.cycles
    r.resolution_x, r.resolution_y = breite, breite * 9 // 16; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "16"
    r.use_motion_blur = blende > 0; r.motion_blur_shutter = blende or .5
    c.samples = proben; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 2; c.sample_clamp_indirect = 4
    c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True
    roh, fertig = os.path.join(ordner, "roh_" + name), os.path.join(ordner, name)
    os.makedirs(roh, exist_ok=True); os.makedirs(fertig, exist_ok=True)
    for f in bilder:
        ziel = os.path.join(fertig, "%04d.png" % f)
        if fortsetzen and os.path.exists(ziel): continue
        t = time.time(); s.frame_set(f); r.filepath = os.path.join(roh, "%04d.png" % f); bpy.ops.render.render(write_still=True)
        entwickeln(r.filepath, ziel, f, hof); print("BILD %s %d %.1fs" % (name, f, time.time() - t), flush=True)
