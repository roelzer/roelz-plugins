"""Freigestelltes Bild eines echten 3D-Gegenstands (durchsichtiger Grund, Studiolicht). Aufruf nur über holen.py --ding:
blender.sh ding <modell.gltf> <ziel.png> [azimut] [höhe in Grad] [breite in Pixeln]"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fach/video/scripts"))
import szene_kern as k

modell, ziel = sys.argv[1:3]
az, el, breite = (float(v) for v in (sys.argv[3:6] + ["-55", "18", "1400"][len(sys.argv) - 3:]))
k._szene = None
bpy.ops.wm.read_factory_settings(use_empty=True)
ding = k.datei(modell)
s = k.Szene.__new__(k.Szene)
s.grundfarbe, s.licht, s.stationen, s.textseite = (.8, .8, .8, 1), "tag", [], "mitte"
bpy.context.scene.world = bpy.data.worlds.new("welt")
s._aufbau(True)
s.boden.hide_render = True
s._stimmung("tag")
punkte = k._punkte([ding])
s._kamera({"zeigt": [ding], "blick": (az, el), "f": 85, "rand": 1.0})
sc = bpy.context.scene
sc.render.film_transparent = True
sc.cycles.samples = 16
sc.render.resolution_x = sc.render.resolution_y = int(breite)
from bpy_extras.object_utils import world_to_camera_view as sicht  # Bildausschnitt eng um den Gegenstand
s.cam.data.shift_x = s.cam.data.shift_y = 0
for _ in range(12):
    bpy.context.view_layer.update()
    q = [sicht(sc, s.cam, p) for p in punkte]
    b = max(max(v.x for v in q) - min(v.x for v in q), max(v.y for v in q) - min(v.y for v in q))
    s.cam.data.shift_x += (max(v.x for v in q) + min(v.x for v in q)) / 2 - .5
    s.cam.data.shift_y += (max(v.y for v in q) + min(v.y for v in q)) / 2 - .5
    s.cam.data.lens *= .96 / b
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = ziel
bpy.ops.render.render(write_still=True)
