# Das eine gerechnete Bild. Beispiel: drei Gewächshäuser an einer Heizung, die Leitung zu Haus 2 ist kalt.
# Muster: Ursache (Heizung), Weg (Leitung) und Folge (Haus) hängen im Bild sichtbar zusammen; nur das Kranke ist rot.
import math
import random
from bild_kern import *

B = Bild(__file__, grund="#1d5a45")
ROT, weiss, holz, erde = fehlt(), lack("#f2f0e8", .5), stoff("#b98a56", .7), stoff("#4a3524", .95)
warm, platte, scheibe = lack("#f0a43a", .35), stoff("#d9d6c9", .85), glas("#eef6f4", .02)
random.seed(3)
kasten((0, .1, -.16), (11.4, 6.6, .16), platte, fase=.05)


def haus(x, krank=False):
    b, t, h, first = 2.5, 3.6, 1.15, 1.0
    rahmen = ROT if krank else weiss
    kasten((x, 1, 0), (b, t, .16), weiss, fase=.02)
    for y in [1 - t / 2 + t * i / 5 for i in range(6)]:
        for s in (-1, 1):
            rohr([(x + s * b / 2, y, .1), (x + s * b / 2, y, h), (x, y, h + first)], .035, rahmen, bogen=.02)
    for z, dx in ((h, b / 2), (h + first, 0)):
        for s in ((-1, 1) if dx else (1,)):
            kasten((x + s * dx, 1, z - .03), (.07, t, .07), rahmen, fase=.01)
    n = math.degrees(math.atan2(first, b / 2)); l = math.hypot(first, b / 2)
    for s in (-1, 1):
        kasten((x + s * b / 2, 1, .16), (.012, t, h - .16), scheibe, fase=0)
        d = kasten((x + s * b / 4, 1, h + first / 2), (l, t, .012), scheibe, fase=0); drehe(d, y=s * n)
    for reihe in (-.72, 0, .72):                       # Beete: gesund voll und grün, krank klein und fahl
        kasten((x + reihe, 1, .16), (.5, t - .5, .2), holz, fase=.02); kasten((x + reihe, 1, .33), (.42, t - .58, .05), erde, fase=0)
        for i in range(9):
            y = 1 - t / 2 + .45 + i * .34
            busch((x + reihe, y, .36), hoehe=.2 if krank else random.uniform(.36, .5), breite=.3, tiefe=.3,
                  farbe="#b7a765" if krank else random.choice(["#4f8f35", "#6aa640", "#3f7d3a"]), saat=i)


for i, x in enumerate((-3.7, 0, 3.7)):
    haus(x, krank=i == 1)
# Heizhaus vorn links, davon eine Leitung an allen Häusern vorbei
kasten((-4.2, -2.3, 0), (1.9, 1.15, .95), lack("#e7ddc8", .7), fase=.03)
drehe(kasten((-4.2, -2.3, 1.0), (2.1, 1.35, .1), lack("#3a4642", .5), fase=.02), x=6)
zylinder((-4.8, -2.1, .9), .14, .95, metall())
kasten((-3.9, -2.9, 0), (.5, .05, .75), holz, fase=.01)
rohr([(-3.3, -2.3, .2), (3.7, -2.3, .2), (3.7, -.75, .2)], .1, warm, bogen=.4)
rohr([(-3.3, -1.95, .2), (-2.6, -1.95, .2), (-2.6, -1.3, .2), (-3.7, -1.3, .2), (-3.7, -.75, .2)], .1, warm, bogen=.25)
rohr([(0, -2.3, .2), (0, -.75, .2)], .16, ROT, bogen=.05)
kugel((0, -2.3, .24), .3, ROT)                              # das kaputte Ventil: Ursache größer als in echt
for x, y in ((5.1, -2.6), (4.4, -2.8), (-5.2, -1.2), (5.2, -.9)):
    busch((x, y, 0), hoehe=.55, breite=.6, tiefe=.6, farbe="#4f8a3c", saat=int(x * 7) % 9)

B.schild("haus1", (-3.7, 1, 2.2)); B.schild("haus2", (0, 1, 2.2)); B.schild("haus3", (3.7, 1, 2.2)); B.schild("ventil", (0, -2.3, .5))
B.los(blick=(-20, 28), hoch=(-52, 40))
