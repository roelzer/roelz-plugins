"""Rote Ebenen der Vorlage leitwarte (bild_kern.py) mit echtem Blender, winzig gerechnet. Ohne eingerichtetes Blender übersprungen."""
import os, pathlib, subprocess, tempfile, unittest

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(os.environ.get("BPY_UMGEBUNG") or os.path.expanduser("~/.cache/dev-team/bpy-5.3.1"), "bin", "python")
SZENE = """import sys; sys.path.insert(0, {kern!r})
import bild_kern; from bild_kern import *
for f in bild_kern.FORMATE: bild_kern.FORMATE[f] = ((160, 100), (.1, .1, .9, .9))
B = Bild(__file__); weiss = stoff("#ffffff")
a = kasten((-2, 0, 0), (1, 1, 1), weiss); b = a.copy(); b.location.x += 4; bpy.context.scene.collection.objects.link(b)   # gleiches Netz
B.station("heiss", [a]); B.station("eis", [b], kalt=True); B.station("versteckt", [kasten((-2, 0, .4), (.1, .1, .1), weiss)])
B.los(fenster=False)
px = lambda n: (lambda i: np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4))(bpy.data.images.load(str(B.ordner / n)))
for n in ("heiss", "eis"):
    q = px(f"rot-quer-{{n}}.webp"); an = q[:, :, 3] > .9; r, g, bl = q[an][:, :3].mean(0); xs = np.where(an)[1] / q.shape[1]
    print("MASS", n, "links" if xs.max() < .5 else "rechts" if xs.min() > .5 else "beide", "rot" if r > bl else "blau")
"""


@unittest.skipUnless(os.path.exists(PY), "Blender nicht eingerichtet")
class RoteEbenen(unittest.TestCase):
    def test_jede_station_einzeln_und_fremde_dateien_bleiben(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for n in ("rot-quer-alt.webp", "rot-hoch-alt.webp", "rot-marke-neu.webp"): (d / n).write_bytes(b"x")
            (d / "szene.py").write_text(SZENE.format(kern=os.path.join(P, "fach", "video", "scripts")), encoding="utf-8")
            r = subprocess.run([PY, str(d / "szene.py"), "grob"], capture_output=True, text=True, timeout=110)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            self.assertEqual([z for z in r.stdout.splitlines() if z.startswith("MASS")], ["MASS heiss links rot", "MASS eis rechts blau"])
            self.assertIn("Station versteckt: in bild-quer nicht zu sehen", r.stdout)
            self.assertEqual(sorted(x.name for x in d.glob("rot-*")),
                             ["rot-marke-neu.webp", "rot-quer-eis.webp", "rot-quer-heiss.webp", "rot-quer-versteckt.webp"])


if __name__ == "__main__":
    unittest.main()
