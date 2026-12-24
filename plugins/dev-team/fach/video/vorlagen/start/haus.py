# Beispiel: Regenwasser spült das WC. Zum Abschauen, nicht zum Umfärben – Haus, Zimmer und Anlage kommen aus deinem Thema.
import sys
sys.path.insert(0, "<P>/fach/video/scripts")
from haus import *

S = Szene(__file__, grund="#dfe6ea")
h = Haus(keller=True, eg=[("bad", .4), ("wohnen", .6)], og=[("schlafen", .5), ("buero", .5)], ug=[("technik", .6), ("lager", .4)])
t, b = h.raum["technik"], h.raum["bad"]
blau, grau = leuchten("#2f9be0", .7), metall("#a9b0b4", rau=.35)

# Tank und Pumpe im Keller, an der Rückwand
tank = behaelter((t.frei + .55, t.hinten - .75, t.boden), .55, 1.5, lack("#5d7f6d"), wand=.03)
leer, voll = (fuellung((t.frei + .55, t.hinten - .75, t.boden), .55, m, wasser("#2f8fc4"), voll=1.5, wand=.03, schnitt=(201, 339)) for m in (.3, 1.2))
pumpe = schrank((t.frei + 1.75, t.hinten - .2, t.boden + .7), (.45, .3, .5), anzeige="#54d08a")
# Rinne → Fallrohr → Tank, außen an der linken Wand und innen an der Rückwand entlang
xl = h.links - .1
ab = [(xl, h.vorn + .1, h.rinne.z - .3), (xl, h.vorn + .1, .3), (xl, h.vorn + .1, t.decke - .25), (t.frei + .55, h.vorn + .1, t.decke - .25), (t.frei + .55, t.hinten - .75, t.decke - .25), (t.frei + .55, t.hinten - .75, t.boden + 1.35)]
fall, fall_an = h.leitung(ab, grau), weg(h.leitung(ab, blau, .02), "laenge", 0, .6)
# Pumpe → Spülkasten
wx = b.x0 + 1.45      # hier steht das WC im Bad
auf = [(t.frei + .95, t.hinten - .5, t.boden + .25), (t.frei + 1.75, t.hinten - .5, t.boden + .25), (t.frei + 1.75, t.hinten - .5, t.boden + .8), (t.frei + 2.15, t.hinten - .12, t.boden + .95), (t.frei + 2.15, t.hinten - .12, t.decke - .1), (wx, b.hinten - .1, .1), (wx, b.hinten - .1, .8)]
steig, steig_an = h.leitung(auf, grau), weg(h.leitung(auf, blau, .02), "laenge", 0, .8)
regen_ = regen((0, 0, h.first - 1.2), (h.b + 1, h.t + 1, 2.2), n=350)

anlage = [tank, pumpe]
S.station("1-regen", zeigt=[h.alles], an=[regen_, fall_an], licht_aus="tag", licht_an="regen", da=[leer])
S.station("2-sammeln", zeigt=anlage, rand=1.35, aus=[leer], an=[weg(voll, "hoehe", .2, 1)], da=[fall_an, h.licht["technik"]], licht_aus="regen")
S.station("3-pumpen", zeigt=[*anlage, steig], rand=1.2, an=[steig_an], da=[voll, h.licht["technik"]])
S.station("4-ganz", zeigt=[h.alles], da=[voll, steig_an], an=h.lampen_an(), licht_aus="tag", licht_an="abend")
S.los()
