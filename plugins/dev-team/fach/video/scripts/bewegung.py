"""Macht MakeHuman-Figuren lebendig: echte Bewegungsaufnahmen (CMU-Mocap, frei auch für Firmen) auf das MPFB-Rig übertragen.

Im Szenen-Skript (über blender.sh):
    import mensch, bewegung
    rig, _ = mensch.mensch(...)
    n = bewegung.uebertrage(rig, "erklaeren_ruhig", dauer_s=3)   # oder ein eigener .bvh-Pfad mit start_s
    ... je Bild: scene.frame_set(f + 1) vor dem Rendern
Je Knochen wird die Richtung der Vorlage übernommen (Hüfte, Wirbelsäule, Kopf, Arme, Beine). Finger bleiben ruhig.
Lizenz: mocap.cs.cmu.edu – „free for use in research and commercial projects“; Zeile in LIZENZEN.md schreibt `lizenz()`.
"""
import hashlib
import math
import os
import urllib.request

QUELLE = "https://raw.githubusercontent.com/meshula/cmu-mocap/master/data"
CACHE = os.path.expanduser("~/.cache/dev-team/mocap")
# Name -> (Datei, sha256, Startsekunde, was man sieht). Weitere Aufnahmen: cmu-mocap-index-text.txt im selben Repo.
KLIPS = {
    "erklaeren_ruhig": ("018/18_08.bvh", "b57e6ba15cf2bde4e6e4233da53425dde6d91952fb2bff17a89c5fce18a1a0ce", 2.0,
                        "steht locker, kleine Gesten, Kopf bewegt sich (Wohnzimmer, Zuhören)"),
    "erklaeren_zeigen": ("018/18_08.bvh", "b57e6ba15cf2bde4e6e4233da53425dde6d91952fb2bff17a89c5fce18a1a0ce", 10.0,
                         "erklärt mit deutlichen Handbewegungen, zeigt zur Seite (Monteur am Gerät)"),
    "erklaeren_lebhaft": ("019/19_08.bvh", "ec71249b3b3315325a57268e3d26b8b06fc895007573d60b78a9805e3295b845", 5.0,
                          "große Gesten, auch über Kopf (sparsam einsetzen)"),
}


def lade(name):
    """Pfad zur geprüften BVH-Datei eines Klips (lädt beim ersten Mal)."""
    datei, sha, _, _ = KLIPS[name]
    ziel = os.path.join(CACHE, os.path.basename(datei))
    if not os.path.exists(ziel):
        os.makedirs(CACHE, exist_ok=True)
        with urllib.request.urlopen("%s/%s" % (QUELLE, datei), timeout=120) as r:
            daten = r.read()
        if hashlib.sha256(daten).hexdigest() != sha:
            raise SystemExit("Prüfsumme falsch für %s – nicht verwendet" % datei)
        with open(ziel, "wb") as d:
            d.write(daten)
    elif hashlib.sha256(open(ziel, "rb").read()).hexdigest() != sha:
        raise SystemExit("Prüfsumme falsch für %s im Zwischenspeicher – Datei löschen und neu laden" % ziel)
    return ziel


def lizenz(lizenzen, name):
    if name not in KLIPS:
        raise SystemExit("Eigene BVH-Datei: Lizenz selbst prüfen und in LIZENZEN.md eintragen")
    zeile = "- Bewegung „%s“ (%s): CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, frei auch für kommerzielle Nutzung\n" % (name, KLIPS[name][0])
    alt = open(lizenzen, encoding="utf-8").read() if os.path.exists(lizenzen) else ""
    if zeile not in alt:
        with open(lizenzen, "a", encoding="utf-8") as d:
            d.write(zeile)

# Zielknochen -> (Startgelenk, Endgelenk) der Vorlage; "~tail" = Ende des Vorlage-Knochens
ZUORDNUNG = [
    ("spine05", "LowerBack", "Spine"), ("spine04", "Spine", "Spine1"), ("spine03", "Spine1", "Neck"),
    ("spine02", "Spine1", "Neck"), ("spine01", "Spine1", "Neck"),
    ("neck01", "Neck", "Head"), ("neck02", "Neck", "Head"), ("neck03", "Neck", "Head"), ("head", "Head", "Head~tail"),
]
for s, q in (("L", "Left"), ("R", "Right")):
    ZUORDNUNG += [
        ("upperleg01.%s" % s, q + "UpLeg", q + "Leg"), ("upperleg02.%s" % s, q + "UpLeg", q + "Leg"),
        ("lowerleg01.%s" % s, q + "Leg", q + "Foot"), ("lowerleg02.%s" % s, q + "Leg", q + "Foot"),
        ("foot.%s" % s, q + "Foot", q + "ToeBase"),
        ("upperarm01.%s" % s, q + "Arm", q + "ForeArm"), ("upperarm02.%s" % s, q + "Arm", q + "ForeArm"),
        ("lowerarm01.%s" % s, q + "ForeArm", q + "Hand"), ("lowerarm02.%s" % s, q + "ForeArm", q + "Hand"),
        ("wrist.%s" % s, q + "Hand", q + "FingerBase"),
    ]


def _gelenke(quelle):
    d = {}
    for pb in quelle.pose.bones:
        d[pb.name] = quelle.matrix_world @ pb.head
        d[pb.name + "~tail"] = quelle.matrix_world @ pb.tail
    return d


def bild_rate(bvh):
    """Bilder je Sekunde laut „Frame Time“ im Dateikopf (CMU: 120)."""
    with open(bvh, encoding="utf-8", errors="replace") as d:
        for zeile in d:
            if zeile.strip().lower().startswith("frame time:"):
                return 1.0 / float(zeile.split(":", 1)[1])
    raise SystemExit("BVH ohne Frame Time: %s" % bvh)


def uebertrage(rig, bvh, start_s=None, dauer_s=4.0, fps=25, glaetten=2):
    """Legt eine Aktion auf `rig` (Bilder 1..dauer_s*fps). `bvh` ist ein Name aus KLIPS oder ein Pfad. Gibt die Bildzahl zurück."""
    import bpy
    from mathutils import Matrix, Vector
    if bvh in KLIPS:
        start_s = KLIPS[bvh][2] if start_s is None else start_s
        bvh = lade(bvh)
    start_s = 1.0 if start_s is None else start_s
    vorher = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=bvh, global_scale=1.0, rotate_mode="NATIVE", axis_forward="-Z", axis_up="Y")
    quelle = [o for o in bpy.data.objects if o not in vorher and o.type == "ARMATURE"][0]
    sc = bpy.context.scene
    act = quelle.animation_data.action
    q_fps = bild_rate(bvh)
    erstes = int(act.frame_range[0])
    n = int(dauer_s * fps)
    ende_s = start_s + dauer_s + (glaetten + 1) / q_fps
    laenge_s = (act.frame_range[1] - erstes) / q_fps
    if ende_s > laenge_s:
        bpy.data.objects.remove(quelle)
        raise SystemExit("Aufnahme %s ist nur %.1f s lang, gewünscht bis %.1f s – die Figur stünde am Ende still. "
                         "Kürzer wählen oder Klips aneinanderhängen." % (os.path.basename(bvh), laenge_s, ende_s))

    # Ausrichtung: Hüftlinie der Vorlage (Ruhehaltung, erstes Bild) auf die Hüftlinie des Ziels drehen
    sc.frame_set(erstes)
    g0 = _gelenke(quelle)
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    ziel_huefte = (rig.pose.bones["upperleg01.R"].head - rig.pose.bones["upperleg01.L"].head)
    hoehe_z = rig.pose.bones["upperleg01.L"].head.z
    hoehe_q = g0["Hips"].z - min(g0["LeftFoot"].z, g0["RightFoot"].z)
    massstab = hoehe_z / max(hoehe_q, 1e-6) * 0.9

    # Vorlage abtasten (geglättet über Nachbarbilder)
    proben = []
    for i in range(n):
        mitte = erstes + start_s * q_fps + i * q_fps / fps
        summe = None
        werte = [mitte + k for k in range(-glaetten, glaetten + 1)]
        for f in werte:
            sc.frame_set(int(f))
            g = _gelenke(quelle)
            summe = g if summe is None else {k: summe[k] + g[k] for k in g}
        proben.append({k: v / len(werte) for k, v in summe.items()})
    hips0 = proben[0]["Hips"].copy()
    # Ausrichtung: Hüftlinie der Vorlage im ersten genutzten Bild auf die Hüftlinie des Ziels drehen
    q_huefte = proben[0]["RightUpLeg"] - proben[0]["LeftUpLeg"]
    w = math.atan2(ziel_huefte.y, ziel_huefte.x) - math.atan2(q_huefte.y, q_huefte.x)
    dreh = Matrix.Rotation(w, 3, "Z")

    for i, g in enumerate(proben):
        for pb in rig.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
        # Hüfte: Drehung um die Hochachse und leichte Verlagerung
        h = dreh @ (g["RightUpLeg"] - g["LeftUpLeg"])
        gier = math.atan2(h.y, h.x) - math.atan2(ziel_huefte.y, ziel_huefte.x)
        root = rig.pose.bones["root"]
        versatz = dreh @ (g["Hips"] - hips0) * massstab
        root.matrix = Matrix.Translation(Vector((versatz.x * 0.5, versatz.y * 0.5, versatz.z))) @ \
            Matrix.Translation(root.head) @ Matrix.Rotation(gier, 4, "Z") @ Matrix.Translation(-root.head) @ root.matrix
        bpy.context.view_layer.update()
        for ziel, a, b in ZUORDNUNG:
            pb = rig.pose.bones.get(ziel)
            if pb is None:
                continue
            soll = dreh @ (g[b] - g[a])
            if soll.length < 1e-6:
                continue
            ist = pb.tail - pb.head
            q = ist.normalized().rotation_difference(soll.normalized())
            pb.matrix = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pb.head) @ pb.matrix
            bpy.context.view_layer.update()
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=i + 1)
        root.keyframe_insert("location", frame=i + 1)
    bpy.data.objects.remove(quelle)
    return n
