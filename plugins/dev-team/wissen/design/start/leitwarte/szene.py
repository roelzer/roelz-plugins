# Leitwarte: das Modell gesund bauen, jede Station anmelden. Was gestört ist, entscheiden später die Messwerte in der Seite.
# Beispiel: Milchkühlung, eine Kälteanlage, eine Leitung, vier Tanks mit je einem Ventil.
from bild_kern import *

B = Bild(__file__, grund="#48558f")
stahl, dunkel, weiss = metall("#eceff1", .36), stoff("#39404f", .6), lack("#f1efe8", .5)
kalt, holz, platte = lack("#49b4e6", .35), stoff("#b98a56", .7), stoff("#d5d2c8", .85)
kasten((0, .1, -.18), (12.6, 6.4, .18), platte, fase=.05)
for i in range(1, 6): kasten((-6.3 + i * 2.1, .1, -.001), (.03, 6.3, .006), stoff("#b9b5a8", .9), fase=0)      # Fugen
for y in (-1.4, .9, 2.4): kasten((0, y, -.001), (12.5, .03, .006), stoff("#b9b5a8", .9), fase=0)

for i, x in enumerate((-2.6, -.1, 2.4, 4.9)):
    r, z = .92, .55
    teile = [zylinder((x, 1.3, z), r, 2.1, stahl), kugel((x, 1.3, z + 2.08), .2, stahl),
             drehkoerper([(0, .34), (.45, .28), (.8, .12), (r, 0)], stahl, (x, 1.3, z + 2.1)),
             drehkoerper([(r, 0), (.5, -.22), (.12, -.3), (0, -.3)], stahl, (x, 1.3, z))]
    for h in (.45, 1.65): teile.append(zylinder((x, 1.3, z + h), r + .025, .07, dunkel))
    for a, b in ((-.6, -.5), (.6, -.5), (-.6, .5), (.6, .5)): teile.append(zylinder((x + a, 1.3 + b, 0), .06, .6, dunkel))
    teile.append(drehe(zylinder((x, .42, z + 1.05), .3, .1, dunkel), x=90))                                    # Mannloch
    for s in (-.16, .16): rohr([(x + .55 + s, .5, .02), (x + .55 + s, .5, 2.7)], .022, dunkel)                    # Leiter
    for k in range(8): rohr([(x + .39, .5, .3 + k * .32), (x + .71, .5, .3 + k * .32)], .016, dunkel)
    ast = rohr([(x - .3, -1.6, .3), (x - .3, .1, .3), (x - .3, .1, .95), (x - .3, .6, .95)], .085, kalt, bogen=.2)
    ventil = [kugel((x - .3, -.75, .32), .24, dunkel), zylinder((x - .3, -.75, .5), .04, .28, dunkel), zylinder((x - .3, -.75, .78), .2, .05, dunkel)]
    B.station(f"tank{i + 1}", teile, (x, 1.3, 3.05)); B.station(f"ventil{i + 1}", [ast, ventil], (x - .3, -.75, .85))

haupt = rohr([(-4.3, -1.6, .3), (4.62, -1.6, .3)], .11, kalt)
anlage = [kasten((-5.1, -1.3, .1), (1.7, 2.3, 1.35), weiss, fase=.05), kasten((-5.1, -1.3, 0), (1.5, 2.1, .1), dunkel)]
for y in (-1.85, -.75):
    anlage += [zylinder((-5.1, y, 1.44), .44, .1, dunkel), zylinder((-5.1, y, 1.52), .12, .06, stahl)]
    for w in (0, 60, 120): anlage.append(drehe(kasten((-5.1, y, 1.53), (.8, .1, .02), stahl, fase=0), z=w))
for k in range(6): kasten((-5.1, -2.46, .35 + k * .16), (1.3, .03, .05), dunkel, fase=0)
B.station("anlage", anlage, (-5.1, -1.3, 1.6)); B.station("haupt", [haupt])
for x, y in ((3.2, -2.5), (3.75, -2.45), (4.3, -2.55)):                                                           # Milchkannen
    drehkoerper([(0, 0), (.21, 0), (.22, .5), (.12, .64), (.12, .74), (.17, .78), (0, .78)], stahl, (x, y, 0))
for k in range(3): kasten((-1.2, -2.5, k * .24), (.75, .5, .2), holz, fase=.02)
kasten((-.3, -2.5, 0), (.75, .5, .2), holz, fase=.02)

B.los(blick=(-20, 30), hoch=(-30, 42))
