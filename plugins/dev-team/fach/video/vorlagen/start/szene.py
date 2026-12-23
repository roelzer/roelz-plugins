# Beispiel: Wie eine Filterkaffeemaschine arbeitet. Zum Abschauen, nicht zum Umfärben – dein Modell kommt aus deinem Thema.
import sys
sys.path.insert(0, "<P>/fach/video/scripts")
from szene_kern import *

S = Szene(__file__, grund="#e8e1d5")
gehaeuse, chrom, wasserblau, heiss = lack("#2f4a45", rau=.35), metall("#d2d2d0", rau=.22), wasser("#3f9bd0"), leuchten("#ff6a1e")
kaffee = stoff("#3a1c0c", rau=.08, glanz=.6)

# Sockel, Rücken, Kopf
sockel = kasten((0, 0, .03), (.5, .3, .06), gehaeuse, .015)
kopf = kasten((.02, 0, .50), (.46, .26, .06), gehaeuse, .015)
platte = zylinder((.11, 0, .06), .085, .008, metall("#55585a", rau=.4))
# Wassertank links, aufgeschnitten
tank = behaelter((-.15, 0, .06), .085, .41, glas(), wand=.006, schnitt=(215, 325))
tank_ring = drehkoerper([(.086, 0), (.09, 0), (.09, .012), (.086, .012), (.086, 0)], chrom, (-.15, 0, .455))
voll = fuellung((-.15, 0, .06), .085, .33, wasserblau, voll=.41, wand=.006, schnitt=(215, 325))
rest = fuellung((-.15, 0, .06), .085, .05, wasserblau, voll=.41, wand=.006, schnitt=(215, 325))
# Steigrohr mit Heizung
weg_r = [(-.15, -.02, .075), (-.02, -.09, .075), (-.02, -.09, .47), (.11, -.02, .47), (.11, 0, .44)]
rohr_glas = rohr(weg_r, .011, glas(), .04)
rohr_wasser = weg(rohr(weg_r, .0075, wasserblau, .04), "laenge", 0, .7)
wendel = [(-.02 + .02 * math.cos(a), -.09 + .02 * math.sin(a), .13 + .012 * a / 6.28) for a in np.linspace(0, 6.28 * 7, 120)]
spule_kalt = rohr(wendel, .004, metall("#8a5a3a", rau=.35), 0)
spule_heiss = weg(rohr(wendel, .0042, heiss, 0), "laenge", 0, .5)
# Filter und Kanne
filterkorb = drehkoerper([(.03, 0), (.08, .1), (.085, .1), (.035, -.004), (.03, 0)], lack("#d8cdb8"), (.11, 0, .32), (200, 340))
pulver = drehkoerper([(.0001, .005), (.031, .005), (.062, .06), (.0001, .066), (.0001, .005)], textur("brown_mud_dry", .2, farbe="#6b4630"), (.11, 0, .32), (199, 341))
kanne = behaelter((.11, 0, .068), .075, .16, glas(), wand=.004, bauch=.16, schnitt=None)
griff = rohr([(.185, 0, .2), (.24, 0, .2), (.24, 0, .1), (.19, 0, .1)], .008, gummi(), .03)
tropf = weg(strahl((.11, 0, .322), (.11, 0, .09), 0, kaffee, radius=.004, tropfen=24, streu=.001), "laenge", .1, .45)
kanne_voll = weg(fuellung((.11, 0, .068), .075, .11, kaffee, bauch=.16, voll=.16, wand=.004, schnitt=None), "hoehe", .3, 1)

alles = [sockel, kopf, tank, kanne, griff]
S.station("1-ganz", zeigt=alles, aus=[], an=[voll], da=[spule_kalt], weg="hoehe")
S.station("2-heizen", zeigt=[tank, spule_kalt, rohr_glas], aus=[spule_kalt], an=[spule_heiss, rohr_wasser], da=[voll])
S.station("3-bruehen", zeigt=[filterkorb, kanne, griff], aus=[voll], an=[rest, tropf, kanne_voll], da=[rohr_wasser, spule_heiss])
S.station("4-fertig", zeigt=alles, aus=[spule_heiss], an=[spule_kalt], da=[rest, kanne_voll])
S.los()
