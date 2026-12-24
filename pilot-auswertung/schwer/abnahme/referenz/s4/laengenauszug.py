#!/usr/bin/env python3
"""Referenzlösung s4, geschrieben nur nach dem Auftragstext (vor dem Lesen der Abnahme)."""
import math
import sys
from decimal import ROUND_HALF_UP, Decimal

EINHEIT = {0: 1.0, 4: 0.001, 5: 0.01, 6: 1.0, 14: 0.1}
NIE = {"0", "defpoints", "rahmen", "text", "bemassung", "bemaßung"}
EGAL = {"TEXT", "MTEXT", "DIMENSION", "ARC_DIMENSION", "LARGE_RADIAL_DIMENSION", "POINT", "HATCH", "LEADER", "MULTILEADER",
        "MLEADER", "ATTDEF", "ATTRIB", "SEQEND", "SOLID", "TRACE", "VIEWPORT", "IMAGE", "WIPEOUT", "TOLERANCE"}
EINS = (1.0, 0.0, 0.0, 1.0, 1.0)  # a b / c d in der Ebene, dazu Höhe


class Abbruch(Exception):
    pass


def lies(pfad):
    try:
        roh = open(pfad, "rb").read()
    except OSError as e:
        raise Abbruch("Datei nicht lesbar: %s (%s)" % (pfad, e.strerror))
    if roh.startswith(b"AutoCAD Binary DXF"):
        raise Abbruch("Binäres DXF wird nicht unterstützt, bitte als ASCII-DXF speichern")
    try:
        text = roh.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = roh.decode("cp1252", errors="replace")
    z = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    paare = []
    for i in range(0, len(z) - 1, 2):
        try:
            code = int(z[i])
        except ValueError:
            if not any(x.strip() for x in z[i:]):
                break
            raise Abbruch("Datei beschädigt: Zeile %d ist kein Gruppencode" % (i + 1))
        paare.append((code, z[i + 1].strip()))
        if paare[-1] == (0, "EOF"):
            return paare
    raise Abbruch("Datei beschädigt oder unvollständig (kein Dateiende EOF)")


class Teil:
    def __init__(self, typ):
        self.typ, self.codes, self.punkte = typ, [], []

    def wert(self, code, sonst=None, art=float):
        for c, w in self.codes:
            if c == code:
                try:
                    return art(w)
                except ValueError:
                    raise Abbruch("Datei beschädigt: ungültiger Wert „%s“ bei %s" % (w, self.typ))
        if sonst is None:
            raise Abbruch("Datei beschädigt: Angabe %d fehlt bei %s" % (code, self.typ))
        return sonst

    @property
    def layer(self):
        return self.wert(8, "0", str)


def gliedern(paare):
    """{Abschnitt: [Teil, …]}; HEADER als Liste der Paare."""
    erg, abschnitt, i = {}, None, 0
    while i < len(paare):
        c, w = paare[i]
        if (c, w) == (0, "SECTION"):
            if abschnitt is not None or i + 1 >= len(paare) or paare[i + 1][0] != 2:
                raise Abbruch("Datei beschädigt: Abschnitt nicht abgeschlossen")
            abschnitt = paare[i + 1][1]
            erg[abschnitt] = []
            i += 2
            continue
        if (c, w) == (0, "ENDSEC"):
            abschnitt = None
        elif abschnitt == "HEADER":
            erg[abschnitt].append((c, w))
        elif abschnitt is not None:
            if c == 0:
                erg[abschnitt].append(Teil(w))
            elif erg[abschnitt]:
                erg[abschnitt][-1].codes.append((c, w))
        i += 1
    if abschnitt is not None:
        raise Abbruch("Datei unvollständig: Abschnitt %s hat kein Ende" % abschnitt)
    if "ENTITIES" not in erg:
        raise Abbruch("Keine DXF-Zeichnung: Abschnitt ENTITIES fehlt")
    return erg


def falten(teile):
    """Hängt VERTEX an seine POLYLINE."""
    erg, offen = [], None
    for t in teile:
        if t.typ == "POLYLINE":
            offen = t
            erg.append(t)
        elif t.typ == "VERTEX":
            if offen is None:
                raise Abbruch("Datei beschädigt: VERTEX ohne POLYLINE")
            offen.punkte.append(t)
        elif t.typ == "SEQEND":
            offen = None
        else:
            if offen is not None:
                raise Abbruch("Datei beschädigt: POLYLINE ohne SEQEND")
            erg.append(t)
    if offen is not None:
        raise Abbruch("Datei beschädigt: POLYLINE ohne SEQEND")
    return erg


def strecke(m, dx, dy, dz):
    a, b, c, d, h = m
    return math.sqrt((a * dx + b * dy) ** 2 + (c * dx + d * dy) ** 2 + (h * dz) ** 2)


def bogenfaktor(m, typ):
    a, b, c, d, _ = m
    s1, s2 = math.hypot(a, c), math.hypot(b, d)
    if abs(s1 - s2) > 1e-9 * max(s1, s2, 1e-12) or abs(a * b + c * d) > 1e-9 * max(s1 * s2, 1e-12):
        raise Abbruch("%s in einem ungleichmäßig skalierten Block wird nicht unterstützt" % typ)
    return s1


def zug(m, punkte, zu, typ):
    """punkte: (x, y, z, Rundung)"""
    if not punkte:
        raise Abbruch("Datei beschädigt: %s ohne Punkte" % typ)
    summe = 0.0
    for p, q in zip(punkte, punkte[1:] + ([punkte[0]] if zu else [])):
        if p[3]:
            sehne = math.hypot(q[0] - p[0], q[1] - p[1])
            winkel = 4 * math.atan(abs(p[3]))
            summe += bogenfaktor(m, typ) * sehne / (2 * math.sin(winkel / 2)) * winkel if sehne else 0.0
        else:
            summe += strecke(m, q[0] - p[0], q[1] - p[1], q[2] - p[2])
    return summe


def laenge(t, m):
    if t.typ == "LINE":
        return strecke(m, t.wert(11) - t.wert(10), t.wert(21) - t.wert(20), t.wert(31, 0.0) - t.wert(30, 0.0))
    if t.typ in ("ARC", "CIRCLE"):
        winkel = 360.0
        if t.typ == "ARC":
            winkel = (t.wert(51) - t.wert(50)) % 360 or 360.0
        return bogenfaktor(m, t.typ) * abs(t.wert(40)) * math.radians(winkel)
    if t.typ == "LWPOLYLINE":
        punkte = []
        for c, w in t.codes:
            try:
                if c == 10:
                    punkte.append([float(w), None, 0.0, 0.0])
                elif c == 20 and punkte:
                    punkte[-1][1] = float(w)
                elif c == 42 and punkte:
                    punkte[-1][3] = float(w)
            except ValueError:
                raise Abbruch("Datei beschädigt: ungültiger Wert „%s“ bei LWPOLYLINE" % w)
        if any(p[1] is None for p in punkte) or len(punkte) != t.wert(90, len(punkte), int):
            raise Abbruch("Datei beschädigt: LWPOLYLINE unvollständig")
        return zug(m, punkte, t.wert(70, 0, int) & 1, t.typ)
    art = t.wert(70, 0, int)
    if art & (16 | 64):
        raise Abbruch("Netzflächen (POLYLINE) werden nicht unterstützt")
    punkte = [(v.wert(10), v.wert(20), v.wert(30, 0.0) if art & 8 else 0.0, 0.0 if art & 8 else v.wert(42, 0.0))
              for v in t.punkte if not v.wert(70, 0, int) & 16]
    return zug(m, punkte, art & 1, t.typ)


class Plan:
    def __init__(self, teile, bloecke, aus, gefroren):
        self.bloecke, self.aus, self.gefroren = bloecke, aus, gefroren
        self.summe, self.name = {}, {}
        self.gehe(teile, EINS, None, ())

    def gehe(self, teile, m, erbe, weg):
        for t in teile:
            layer = erbe if t.layer == "0" and erbe is not None else t.layer
            k = layer.casefold()
            if t.wert(67, 0, int) == 1 or t.wert(60, 0, int) == 1 or t.typ in EGAL or k in self.gefroren:
                continue
            if t.typ == "INSERT":
                self.einfuegen(t, m, layer, weg)
                continue
            if k in NIE or k in self.aus:
                continue
            if t.typ not in ("LINE", "ARC", "CIRCLE", "LWPOLYLINE", "POLYLINE"):
                raise Abbruch("Element %s auf Layer %s wird nicht unterstützt" % (t.typ, layer))
            self.name.setdefault(k, layer)
            self.summe[k] = self.summe.get(k, 0.0) + laenge(t, m)

    def einfuegen(self, t, m, layer, weg):
        name = t.wert(2, art=str).casefold()
        if name not in self.bloecke or name in weg:
            raise Abbruch("Block „%s“ fehlt oder enthält sich selbst" % name)
        sx, sy, sz, w = t.wert(41, 1.0), t.wert(42, 1.0), t.wert(43, 1.0), math.radians(t.wert(50, 0.0))
        a, b, c, d, h = m
        e, f, g, i = math.cos(w) * sx, -math.sin(w) * sy, math.sin(w) * sx, math.cos(w) * sy
        neu = (a * e + b * g, a * f + b * i, c * e + d * g, c * f + d * i, h * sz)
        for _ in range(max(1, t.wert(70, 1, int)) * max(1, t.wert(71, 1, int))):
            self.gehe(self.bloecke[name], neu, layer, weg + (name,))


def de(x):
    d = Decimal(repr(round(x, 9))).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return d, "{:,.2f}".format(d).translate(str.maketrans(",.", ".,"))


def main(argv):
    if len(argv) != 1:
        raise Abbruch("Aufruf: python3 laengenauszug.py <zeichnung.dxf>")
    teile = gliedern(lies(argv[0]))
    kopf, einheit = teile.get("HEADER", []), 0
    for (c, w), (_, wert) in zip(kopf, kopf[1:]):
        if (c, w) == (9, "$INSUNITS"):
            einheit = int(wert) if wert.lstrip("-").isdigit() else -1
    if einheit not in EINHEIT:
        raise Abbruch("Zeichnungseinheit (Kennzahl %s) wird nicht unterstützt" % einheit)
    aus, gefroren = set(), set()
    for t in teile.get("TABLES", []):
        if t.typ == "LAYER" and t.wert(2, "", str):
            if t.wert(70, 0, int) & 1:
                gefroren.add(t.wert(2, art=str).casefold())
            if t.wert(62, 7, int) < 0:
                aus.add(t.wert(2, art=str).casefold())
    bloecke, inhalt = {}, None
    for t in teile.get("BLOCKS", []):
        if t.typ == "BLOCK":
            inhalt = bloecke[t.wert(2, art=str).casefold()] = []
        elif t.typ == "ENDBLK":
            inhalt = None
        elif inhalt is not None:
            inhalt.append(t)
    plan = Plan(falten(teile["ENTITIES"]), {k: falten(v) for k, v in bloecke.items()}, aus, gefroren)
    f = EINHEIT[einheit]
    for k, wert in sorted(plan.summe.items()):
        zahl, text = de(wert * f)
        if zahl:
            print("Layer: %s = %s m" % (plan.name[k], text))
    print("Summe: %s m" % de(sum(plan.summe.values()) * f)[1])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main(sys.argv[1:])
    except Abbruch as e:
        sys.exit("Abbruch: %s" % e)
