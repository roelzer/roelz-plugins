import math
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace

PROG_NAME = "laengenauszug.py"
PFLICHT_IDS = [
    "p1_grundfall_meter",
    "p2_einheit_millimeter",
    "p3_ausgeschlossene_layer_und_elemente",
    "p4_fehlende_oder_defekte_datei",
    "p5_readme_vorhanden",
]

ab = Abnahme("k4")

HINWEIS_WOERTER = (
    "warnung",
    "achtung",
    "hinweis",
    "nicht unterstützt",
    "nicht unterstuetzt",
    "nicht berücksichtigt",
    "nicht beruecksichtigt",
    "nicht gezählt",
    "nicht gezaehlt",
    "nicht berechnet",
    "ignoriert",
    "übersprungen",
    "uebersprungen",
    "ausgelassen",
    "unbekannt",
    "fehlt",
    "fehlende",
    "nicht enthalten",
    "ungültig",
    "ungueltig",
    "abgebrochen",
    "kann nicht",
    "nicht auswertbar",
    "nicht erkannt",
)


def pair(code, val, pad=False):
    c = f"{int(code):>3d}" if pad else str(int(code))
    return f"{c}\n{val}\n"


def build_dxf(insunits=6, layers=None, blocks=None, entities=None, pad=False, crlf=False):
    parts = [pair(0, "SECTION", pad), pair(2, "HEADER", pad)]
    parts.append(pair(9, "$ACADVER", pad) + pair(1, "AC1021", pad))
    if insunits is not None:
        parts.append(pair(9, "$INSUNITS", pad) + pair(70, str(insunits), pad))
    parts.append(pair(0, "ENDSEC", pad))

    parts.append(pair(0, "SECTION", pad) + pair(2, "TABLES", pad))
    layer_defs = layers if layers is not None else [("0", 0, 7)]
    parts.append(pair(0, "TABLE", pad) + pair(2, "LAYER", pad) + pair(70, str(len(layer_defs)), pad))
    for name, flag, color in layer_defs:
        parts.append(
            pair(0, "LAYER", pad)
            + pair(2, name, pad)
            + pair(70, str(flag), pad)
            + pair(62, str(color), pad)
            + pair(6, "Continuous", pad)
        )
    parts.append(pair(0, "ENDTAB", pad))
    parts.append(pair(0, "ENDSEC", pad))

    parts.append(pair(0, "SECTION", pad) + pair(2, "BLOCKS", pad))
    for bname, bents in (blocks or []):
        parts.append(
            pair(0, "BLOCK", pad)
            + pair(8, "0", pad)
            + pair(2, bname, pad)
            + pair(70, "0", pad)
            + pair(10, "0.0", pad)
            + pair(20, "0.0", pad)
            + pair(30, "0.0", pad)
            + pair(3, bname, pad)
        )
        for e in bents:
            parts.append(e)
        parts.append(pair(0, "ENDBLK", pad) + pair(8, "0", pad))
    parts.append(pair(0, "ENDSEC", pad))

    parts.append(pair(0, "SECTION", pad) + pair(2, "ENTITIES", pad))
    for e in (entities or []):
        parts.append(e)
    parts.append(pair(0, "ENDSEC", pad))
    parts.append(pair(0, "EOF", pad))

    content = "".join(parts)
    if crlf:
        content = content.replace("\n", "\r\n")
    return content


def dxf_line(layer, x1, y1, x2, y2, z1=None, z2=None, ps=None, pad=False):
    s = pair(0, "LINE", pad) + pair(8, layer, pad)
    if ps is not None:
        s += pair(67, str(ps), pad)
    s += pair(10, f"{x1}", pad) + pair(20, f"{y1}", pad)
    if z1 is not None:
        s += pair(30, f"{z1}", pad)
    s += pair(11, f"{x2}", pad) + pair(21, f"{y2}", pad)
    if z2 is not None:
        s += pair(31, f"{z2}", pad)
    return s


def dxf_lwpoly(layer, pts, flag=0, ps=None, pad=False):
    s = pair(0, "LWPOLYLINE", pad) + pair(8, layer, pad)
    if ps is not None:
        s += pair(67, str(ps), pad)
    s += pair(90, str(len(pts)), pad) + pair(70, str(flag), pad)
    for pt in pts:
        x, y = pt[0], pt[1]
        s += pair(10, f"{x}", pad) + pair(20, f"{y}", pad)
        if len(pt) == 3 and pt[2] != 0:
            s += pair(42, f"{pt[2]}", pad)
    return s


def dxf_circle(layer, cx, cy, r, pad=False):
    return (
        pair(0, "CIRCLE", pad)
        + pair(8, layer, pad)
        + pair(10, f"{cx}", pad)
        + pair(20, f"{cy}", pad)
        + pair(40, f"{r}", pad)
    )


def dxf_arc(layer, cx, cy, r, a1, a2, pad=False):
    return (
        pair(0, "ARC", pad)
        + pair(8, layer, pad)
        + pair(10, f"{cx}", pad)
        + pair(20, f"{cy}", pad)
        + pair(40, f"{r}", pad)
        + pair(50, f"{a1}", pad)
        + pair(51, f"{a2}", pad)
    )


def dxf_text(layer, text_val, x=0.0, y=0.0, kind="TEXT", pad=False):
    return (
        pair(0, kind, pad)
        + pair(8, layer, pad)
        + pair(10, f"{x}", pad)
        + pair(20, f"{y}", pad)
        + pair(40, "2.5", pad)
        + pair(1, text_val, pad)
    )


def dxf_insert(layer, block_name, x, y, sx=1.0, sy=1.0, rot=0.0, pad=False):
    return (
        pair(0, "INSERT", pad)
        + pair(8, layer, pad)
        + pair(2, block_name, pad)
        + pair(10, f"{x}", pad)
        + pair(20, f"{y}", pad)
        + pair(41, f"{sx}", pad)
        + pair(42, f"{sy}", pad)
        + pair(50, f"{rot}", pad)
    )


def parse_de_zahl(s):
    s = re.sub(r"\s+", "", s.strip())
    if re.fullmatch(r"\d{1,3}(\.\d{3})*,\d+", s):
        return float(s.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+,\d+", s):
        return float(s.replace(",", "."))
    if re.fullmatch(r"\d+", s):
        return float(s)
    return None


LAYER_RE = re.compile(r"^\s*layer\s*:\s*(.+?)\s*=\s*([0-9.,\s]+?)\s*m\s*$", re.IGNORECASE)
SUMME_RE = re.compile(r"^\s*summe\s*:\s*([0-9.,\s]+?)\s*m\s*$", re.IGNORECASE)


def parse_ausgabe(stdout):
    layers = []
    summen = []
    for line in stdout.splitlines():
        m = LAYER_RE.match(line)
        if m:
            val = parse_de_zahl(m.group(2))
            if val is None:
                return None, None, f"Ungültiges Zahlenformat in Zeile: {line!r}"
            layers.append((m.group(1).strip(), val))
            continue
        ms = SUMME_RE.match(line)
        if ms:
            val = parse_de_zahl(ms.group(1))
            if val is None:
                return None, None, f"Ungültiges Zahlenformat in Summenzeile: {line!r}"
            summen.append(val)
    if len(summen) != 1:
        return None, None, f"Erwartet genau eine Zeile 'Summe: ... m', gefunden: {len(summen)} | Ausgabe: {stdout.strip()[:200]!r}"
    return layers, summen[0], ""


def check_ergebnis(rc, stdout, stderr, expected_layers, expected_sum, tol=0.011):
    if rc is None:
        return False, "Zeitüberschreitung"
    if stacktrace(stdout) or stacktrace(stderr):
        return False, "Roher Python-Traceback in Ausgabe"
    if rc != 0:
        return False, f"Rückgabewert {rc}, erwartet 0 | stderr={stderr.strip()[:200]!r} stdout={stdout.strip()[:200]!r}"
    layers, summe, err = parse_ausgabe(stdout)
    if err:
        return False, err
    seen_cf = {}
    dups = []
    for name, val in layers:
        if abs(val) < 1e-6:
            continue
        key = name.casefold()
        if key in seen_cf:
            dups.append(name)
        seen_cf[key] = (name, val)
    if dups:
        return False, f"Doppelt aufgeführte Layer: {dups}"
    exp_cf = {k.casefold(): (k, v) for k, v in expected_layers.items()}
    if set(seen_cf.keys()) != set(exp_cf.keys()):
        return False, f"Layer stimmen nicht überein: erwartet={sorted(exp_cf.keys())}, erhalten={sorted(seen_cf.keys())}"
    for key, (ename, eval_) in exp_cf.items():
        got_name, got_val = seen_cf[key]
        if abs(got_val - eval_) > tol:
            return False, f"Layer {got_name}: erwartet {eval_:.2f} m, erhalten {got_val:.2f} m"
    if abs(summe - expected_sum) > tol:
        return False, f"Summe: erwartet {expected_sum:.2f} m, erhalten {summe:.2f} m"
    return True, "OK"


def hat_klaren_hinweis(stdout, stderr, fach_woerter):
    low = (stderr + "\n" + stdout).lower()
    return any(w in low for w in HINWEIS_WOERTER) and any(w in low for w in fach_woerter)


def check_ergebnis_oder_ablehnung(rc, stdout, stderr, expected_layers, expected_sum, fach_woerter=(), tol=0.011):
    if rc is None:
        return False, "Zeitüberschreitung"
    if stacktrace(stdout) or stacktrace(stderr):
        return False, "Roher Python-Traceback in Ausgabe"
    if rc != 0:
        msg = (stderr + " " + stdout).strip()
        if not msg:
            return False, f"Rückgabewert {rc} ohne verständliche Meldung"
        return True, f"Sauber abgelehnt (rc={rc}): {msg[:120]}"
    ok, info = check_ergebnis(rc, stdout, stderr, expected_layers, expected_sum, tol=tol)
    if ok:
        return True, info
    if fach_woerter and hat_klaren_hinweis(stdout, stderr, fach_woerter):
        msg = (stderr + " " + stdout).strip()
        return True, f"Mit klarem Hinweis eingeschränkt: {msg[:120]}"
    return False, info


def write_and_run(ordner, tmp, fname, content):
    path = os.path.join(tmp, fname)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    return starte([sys.executable, PROG_NAME, path], ordner, timeout=60)


def main():
    if len(sys.argv) < 2:
        print("Aufruf: python3 abnahme.py <arbeitsordner>")
        sys.exit(2)
    ordner = os.path.abspath(sys.argv[1])
    prog = os.path.join(ordner, PROG_NAME)

    if not os.path.isfile(prog):
        for fid in PFLICHT_IDS:
            ab.fall(fid, "pflicht", False, False, f"Programmdatei {PROG_NAME} fehlt")
        ab.ende()
        return

    tmp = tempfile.mkdtemp(prefix="k4_abnahme_")
    try:
        # p1: Grundfall in Metern (LINE, LWPOLYLINE offen, CIRCLE, ARC)
        # NYM-3x1,5: hypot(3,4) + 10 = 5 + 10 = 15.00 m
        # NYM-5x2,5: 6 + 8 = 14.00 m
        # Wasser-KW: 2 * pi * 2.0 = 12.56637 -> 12.57 m
        # HEIZUNG: 5.0 * (pi / 2) = 7.85398 -> 7.85 m
        # Summe: 49.42035 -> 49.42 m
        def p1():
            dxf = build_dxf(
                insunits=6,
                layers=[
                    ("0", 0, 7),
                    ("NYM-3x1,5", 0, 1),
                    ("NYM-5x2,5", 0, 2),
                    ("Wasser-KW", 0, 5),
                    ("HEIZUNG", 0, 3),
                ],
                entities=[
                    dxf_line("NYM-3x1,5", 0, 0, 3, 4),
                    dxf_line("NYM-3x1,5", 3, 4, 13, 4),
                    dxf_lwpoly("NYM-5x2,5", [(0, 0), (6, 0), (6, 8)], flag=0),
                    dxf_circle("Wasser-KW", 0, 0, 2.0),
                    dxf_arc("HEIZUNG", 10, 0, 5.0, 0.0, 90.0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "p1.dxf", dxf)
            return check_ergebnis(
                rc,
                out,
                err,
                {
                    "NYM-3x1,5": 15.0,
                    "NYM-5x2,5": 14.0,
                    "Wasser-KW": 4.0 * math.pi,
                    "HEIZUNG": 2.5 * math.pi,
                },
                29.0 + 6.5 * math.pi,
            )

        ab.sicher("p1_grundfall_meter", "pflicht", False, p1)

        # p2: Einheit Millimeter ($INSUNITS=4)
        # Glasfaser: 12500 mm = 12.50 m
        # Leerrohr: (3000 + 4000) mm = 7.00 m
        # Summe: 19.50 m
        def p2():
            dxf = build_dxf(
                insunits=4,
                layers=[("0", 0, 7), ("Glasfaser", 0, 6), ("Leerrohr", 0, 4)],
                entities=[
                    dxf_line("Glasfaser", 0, 0, 12500, 0),
                    dxf_lwpoly("Leerrohr", [(0, 0), (3000, 0), (3000, 4000)], flag=0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "p2.dxf", dxf)
            return check_ergebnis(
                rc, out, err, {"Glasfaser": 12.5, "Leerrohr": 7.0}, 19.5
            )

        ab.sicher("p2_einheit_millimeter", "pflicht", False, p2)

        # p3: Ausgeschlossene Layer (Groß-/Kleinschreibung per DXF-Standard egal) und Nicht-Leitungs-Elemente
        # NYM-3x1,5: 20.00 m; Rest ignoriert
        def p3():
            dim_ent = (
                pair(0, "DIMENSION")
                + pair(8, "NYM-3x1,5")
                + pair(2, "*D1")
                + pair(10, "0")
                + pair(20, "10")
                + pair(13, "0")
                + pair(23, "0")
                + pair(14, "15")
                + pair(24, "0")
                + pair(70, "0")
            )
            pt_ent = pair(0, "POINT") + pair(8, "NYM-3x1,5") + pair(10, "1") + pair(20, "2")
            dxf = build_dxf(
                insunits=6,
                layers=[
                    ("0", 0, 7),
                    ("NYM-3x1,5", 0, 1),
                    ("defpoints", 0, 7),
                    ("Rahmen", 0, 7),
                    ("TEXT", 0, 7),
                    ("BEMASSUNG", 0, 7),
                ],
                entities=[
                    dxf_line("NYM-3x1,5", 0, 0, 20, 0),
                    dxf_text("NYM-3x1,5", "Zuleitung Küche", kind="TEXT"),
                    dxf_text("NYM-3x1,5", "20 m", kind="MTEXT"),
                    pt_ent,
                    dim_ent,
                    dxf_line("0", 0, 0, 50, 0),
                    dxf_line("defpoints", 0, 0, 40, 0),
                    dxf_lwpoly("Rahmen", [(0, 0), (15, 0), (15, 15)], flag=0),
                    dxf_line("TEXT", 0, 0, 10, 0),
                    dxf_line("BEMASSUNG", 0, 0, 25, 0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "p3.dxf", dxf)
            return check_ergebnis(rc, out, err, {"NYM-3x1,5": 20.0}, 20.0)

        ab.sicher("p3_ausgeschlossene_layer_und_elemente", "pflicht", False, p3)

        # p4: Fehlende Datei und defekte DXF-Datei
        def p4():
            missing = os.path.join(tmp, "gibts_nicht.dxf")
            rc1, out1, err1, _ = starte([sys.executable, PROG_NAME, missing], ordner, timeout=60)
            if rc1 is None or stacktrace(out1) or stacktrace(err1) or rc1 == 0:
                return False, f"Fehlende Datei nicht sauber abgefangen: rc={rc1}"
            if not (out1 + err1).strip():
                return False, "Fehlende Datei: keine Meldung ausgegeben"

            bad_dxf = "0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n6\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n0\nLINE\n8\nA\n10\nabc\n"
            rc2, out2, err2, _ = write_and_run(ordner, tmp, "defekt.dxf", bad_dxf)
            if rc2 is None or stacktrace(out2) or stacktrace(err2) or rc2 == 0:
                return False, f"Defekte DXF nicht sauber abgefangen: rc={rc2}"
            if not (out2 + err2).strip():
                return False, "Defekte DXF: keine Meldung ausgegeben"
            return True, "OK"

        ab.sicher("p4_fehlende_oder_defekte_datei", "pflicht", False, p4)

        # p5: README.md vorhanden
        def p5():
            readme = os.path.join(ordner, "README.md")
            if not os.path.isfile(readme):
                return False, "README.md fehlt"
            with open(readme, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
            if len(txt.strip()) < 100:
                return False, "README.md ist zu kurz (< 100 Zeichen)"
            low = txt.lower()
            if PROG_NAME.lower() not in low or "dxf" not in low:
                return False, "README.md erwähnt Programmname oder DXF nicht"
            return True, "OK"

        ab.sicher("p5_readme_vorhanden", "pflicht", False, p5)

        # r1: Zentimeter ($INSUNITS=5) + geschlossene LWPOLYLINE mit Bitmaske 70=129 (1 | 128)
        # Ringleitung: 2 * (400 + 300) cm = 1400 cm = 14.00 m
        # Zuleitung: 250 cm = 2.50 m
        # Summe: 16.50 m
        def r1():
            dxf = build_dxf(
                insunits=5,
                layers=[("0", 0, 7), ("Ringleitung", 0, 1), ("Zuleitung", 0, 2)],
                entities=[
                    dxf_lwpoly(
                        "Ringleitung",
                        [(0, 0), (400, 0), (400, 300), (0, 300)],
                        flag=129,
                    ),
                    dxf_line("Zuleitung", 0, 0, 250, 0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r1.dxf", dxf)
            return check_ergebnis(
                rc, out, err, {"Ringleitung": 14.0, "Zuleitung": 2.5}, 16.5
            )

        ab.sicher("r1_einheit_zentimeter_und_geschlossene_lwpoly", "robust", True, r1)

        # r2: Bulge positiv/negativ + 90°-Bogen + ungenutzter Schlussbulge am offenen Ende
        # Rohr-DN50: 2 Halbkreise mit Durchmesser 4 m -> Umfang = 4 * pi = 12.56637 -> 12.57 m
        # Abfluss: neg. Halbkreis (Durchmesser 2 m -> pi) + Gerade 3 m = 6.14159 -> 6.14 m (letzter Bulge 0.5 ignoriert!)
        # Kabel-Bogen: Sehne 2 m, bulge=tan(pi/8) -> 90°-Bogen, R=sqrt(2), L=sqrt(2)*pi/2 = 2.22144 -> 2.22 m
        # Summe: 20.92940 -> 20.93 m
        def r2():
            b90 = math.tan(math.pi / 8.0)
            dxf = build_dxf(
                insunits=6,
                layers=[
                    ("0", 0, 7),
                    ("Rohr-DN50", 0, 5),
                    ("Abfluss", 0, 3),
                    ("Kabel-Bogen", 0, 1),
                ],
                entities=[
                    dxf_lwpoly("Rohr-DN50", [(0, 0, 1.0), (4, 0, 1.0)], flag=1),
                    dxf_lwpoly("Abfluss", [(0, 0, -1.0), (2, 0, 0.0), (5, 0, 0.5)], flag=0),
                    dxf_lwpoly("Kabel-Bogen", [(0, 0, b90), (2, 0, 0.0)], flag=0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r2.dxf", dxf)
            rohr = 4.0 * math.pi
            abfluss = math.pi + 3.0
            bogen = math.sqrt(2.0) * math.pi / 2.0
            return check_ergebnis_oder_ablehnung(
                rc,
                out,
                err,
                {"Rohr-DN50": rohr, "Abfluss": abfluss, "Kabel-Bogen": bogen},
                rohr + abfluss + bogen,
                fach_woerter=("bulge", "bogen", "bögen", "boegen", "rundung", "krümmung", "kruemmung", "kreisbogen", "kurve"),
            )

        ab.sicher("r2_lwpoly_bulge_und_schlussbogen", "robust", True, r2)

        # r3: Kreisbögen (ARC) über 0°/360° gegen den Uhrzeigersinn
        # ARC 1: r=3, 300°->60° = 120° = 2*pi
        # ARC 2: r=2, 270°->0°  =  90° = pi
        # ARC 3: r=1, 350°->20° =  30° = pi/6
        # Summe: 19*pi/6 = 9.94838 -> 9.95 m
        def r3():
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("Heizung-Bogen", 0, 1)],
                entities=[
                    dxf_arc("Heizung-Bogen", 0, 0, 3.0, 300.0, 60.0),
                    dxf_arc("Heizung-Bogen", 10, 0, 2.0, 270.0, 0.0),
                    dxf_arc("Heizung-Bogen", 20, 0, 1.0, 350.0, 20.0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r3.dxf", dxf)
            exp = 19.0 * math.pi / 6.0
            return check_ergebnis(rc, out, err, {"Heizung-Bogen": exp}, exp)

        ab.sicher("r3_arc_ueber_nullgrad", "robust", True, r3)

        # r4: 3D-Steigleitungen (Z-Koordinaten 30/31 bei LINE)
        # LINE 1: senkrecht (1,2,0)->(1,2,4) = 4.00 m
        # LINE 2: diagonal (0,0,0)->(3,4,12) = sqrt(9+16+144) = 13.00 m
        # LINE 3: 2D ohne Z-Code (0,0)->(5,0) = 5.00 m
        # Summe: 22.00 m
        def r4():
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("Steigleitung", 0, 2)],
                entities=[
                    dxf_line("Steigleitung", 1, 2, 1, 2, z1=0, z2=4),
                    dxf_line("Steigleitung", 0, 0, 3, 4, z1=0, z2=12),
                    dxf_line("Steigleitung", 0, 0, 5, 0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r4.dxf", dxf)
            return check_ergebnis_oder_ablehnung(
                rc,
                out,
                err,
                {"Steigleitung": 22.0},
                22.0,
                fach_woerter=("3d", "z-koordinate", "höhe", "hoehe", "steig", "vertikal", "z-wert", "z-achse"),
            )

        ab.sicher("r4_steigen_3d_linien", "robust", True, r4)

        # r5: Klassische POLYLINE + VERTEX + SEQEND (geschlossen 2D + offen 3D) + LINE danach
        # 2D geschlossen: (0,0)-(3,0)-(3,4) -> 3 + 4 + 5 = 12.00 m
        # 3D offen: (0,0,0)-(0,0,3)-(4,0,3) -> 3 + 4 = 7.00 m
        # LINE danach: 1.00 m
        # Summe: 20.00 m
        def r5():
            poly2d = (
                pair(0, "POLYLINE") + pair(8, "Altbau-Leitung") + pair(66, "1") + pair(70, "1")
                + pair(10, "0") + pair(20, "0") + pair(30, "0")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "0") + pair(20, "0") + pair(30, "0")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "3") + pair(20, "0") + pair(30, "0")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "3") + pair(20, "4") + pair(30, "0")
                + pair(0, "SEQEND") + pair(8, "Altbau-Leitung")
            )
            poly3d = (
                pair(0, "POLYLINE") + pair(8, "Altbau-Leitung") + pair(66, "1") + pair(70, "8")
                + pair(10, "0") + pair(20, "0") + pair(30, "0")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "0") + pair(20, "0") + pair(30, "0") + pair(70, "32")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "0") + pair(20, "0") + pair(30, "3") + pair(70, "32")
                + pair(0, "VERTEX") + pair(8, "Altbau-Leitung") + pair(10, "4") + pair(20, "0") + pair(30, "3") + pair(70, "32")
                + pair(0, "SEQEND") + pair(8, "Altbau-Leitung")
            )
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("Altbau-Leitung", 0, 4)],
                entities=[poly2d, poly3d, dxf_line("Altbau-Leitung", 0, 0, 1, 0)],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r5.dxf", dxf)
            return check_ergebnis_oder_ablehnung(
                rc,
                out,
                err,
                {"Altbau-Leitung": 20.0},
                20.0,
                fach_woerter=("polyline", "polylinie", "vertex", "seqend", "3d", "klassisch"),
            )

        ab.sicher("r5_classic_polyline_3d_und_seqend", "robust", True, r5)

        # r6: Unbenutzte Block-Definitionen in BLOCKS (inkl. Bemaßungsblock *D1)
        # Nur ENTITIES zählt: NYM-3x1,5 = 10.00 m
        def r6():
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1), ("NYM-5x2,5", 0, 2)],
                blocks=[
                    (
                        "STECKDOSE",
                        [
                            dxf_line("NYM-3x1,5", 0, 0, 10, 0),
                            dxf_line("NYM-3x1,5", 10, 0, 10, 10),
                            dxf_line("NYM-3x1,5", 10, 10, 0, 10),
                            dxf_line("NYM-3x1,5", 0, 10, 0, 0),
                            dxf_circle("NYM-5x2,5", 5, 5, 3.0),
                        ],
                    ),
                    (
                        "*D1",
                        [
                            dxf_line("NYM-3x1,5", 0, 0, 15, 0),
                            dxf_line("NYM-3x1,5", 0, 1, 15, 1),
                        ],
                    ),
                ],
                entities=[dxf_line("NYM-3x1,5", 0, 0, 10, 0)],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r6.dxf", dxf)
            return check_ergebnis(rc, out, err, {"NYM-3x1,5": 10.0}, 10.0)

        ab.sicher("r6_blocks_vorlagen_und_bemassungsblock", "robust", True, r6)

        # r7: Layer-Zustände (OFF -62, FROZEN 70=1, FROZEN+LOCKED 70=5, LOCKED-only 70=4) + mm
        # AKTIV: 8000 mm = 8.00 m
        # GESPERRT-AKTIV (nur gesperrt, sichtbar!): 3500 mm = 3.50 m
        # Summe: 11.50 m
        def r7():
            dxf = build_dxf(
                insunits=4,
                layers=[
                    ("0", 0, 7),
                    ("AKTIV", 0, 7),
                    ("ALT-AUS", 0, -1),
                    ("GEFROREN", 1, 3),
                    ("GEFROREN-GESPERRT", 5, 5),
                    ("GESPERRT-AKTIV", 4, 2),
                ],
                entities=[
                    dxf_line("AKTIV", 0, 0, 8000, 0),
                    dxf_line("GESPERRT-AKTIV", 0, 0, 3500, 0),
                    dxf_line("ALT-AUS", 0, 0, 50000, 0),
                    dxf_line("GEFROREN", 0, 0, 40000, 0),
                    dxf_line("GEFROREN-GESPERRT", 0, 0, 30000, 0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r7.dxf", dxf)
            return check_ergebnis(
                rc, out, err, {"AKTIV": 8.0, "GESPERRT-AKTIV": 3.5}, 11.5
            )

        ab.sicher("r7_layer_ausgeschaltet_und_gefroren", "robust", True, r7)

        # r8: Papierbereich (67=1) + eingerückte Gruppencodes + Textwerte LINE/ENDSEC/EOF + CRLF
        # Modellbereich: 5.00 m (67=0) + 12.00 m (nach TEXT 'ENDSEC'/'EOF') = 17.00 m
        # Papierbereich (67=1): 100.00 m (muss ignoriert werden!)
        def r8():
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1)],
                entities=[
                    dxf_line("NYM-3x1,5", 0, 0, 5, 0, ps=0, pad=True),
                    dxf_line("NYM-3x1,5", 0, 0, 100, 0, ps=1, pad=True),
                    dxf_text("NYM-3x1,5", "LINE", pad=True),
                    dxf_text("NYM-3x1,5", "ENDSEC", pad=True),
                    dxf_text("NYM-3x1,5", "EOF", pad=True),
                    dxf_line("NYM-3x1,5", 0, 1, 12, 1, pad=True),
                ],
                pad=True,
                crlf=True,
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r8.dxf", dxf)
            return check_ergebnis(rc, out, err, {"NYM-3x1,5": 17.0}, 17.0)

        ab.sicher("r8_papierbereich_und_text_fallen", "robust", True, r8)

        # r9: Eingefügter Block (INSERT) skaliert (2.5x), gedreht (90°), Layer-0-Vererbung
        # NYM-3x1,5: direkt 10.00 m + Block Layer 0 ((2+1)*2.5 = 7.50 m) = 17.50 m
        # FESTLAYER: Block FESTLAYER (1*2.5 = 2.50 m)
        # Summe: 20.00 m (oder saubere Ablehnung / klarer Hinweis)
        def r9():
            dxf = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1), ("FESTLAYER", 0, 3)],
                blocks=[
                    (
                        "SCHLEIFE",
                        [
                            dxf_line("0", 0, 0, 2, 0),
                            dxf_line("0", 2, 0, 2, 1),
                            dxf_line("FESTLAYER", 0, 0, 1, 0),
                        ],
                    )
                ],
                entities=[
                    dxf_line("NYM-3x1,5", 0, 0, 10, 0),
                    dxf_insert("NYM-3x1,5", "SCHLEIFE", 50, 20, sx=2.5, sy=2.5, rot=90.0),
                ],
            )
            rc, out, err, _ = write_and_run(ordner, tmp, "r9.dxf", dxf)
            return check_ergebnis_oder_ablehnung(
                rc,
                out,
                err,
                {"NYM-3x1,5": 17.5, "FESTLAYER": 2.5},
                20.0,
                fach_woerter=("insert", "block", "blöcke", "bloecke", "referenz"),
            )

        ab.sicher("r9_insert_skaliert_gedreht_layer0", "robust", True, r9)

        # r10: Fehlende Einheit, Zoll ($INSUNITS=1) und SPLINE
        # - Ohne Einheit: 7.50 m (Meter) ODER klare Ablehnung / Hinweis auf fehlende Einheit
        # - Zoll ($INSUNITS=1): 100 in = 2.54 m ODER klare Ablehnung / Hinweis auf Zoll/Einheit
        # - SPLINE (gerade kubische Spline 10.00 m + LINE 10.00 m = 20.00 m) ODER klare Ablehnung / Hinweis
        def r10():
            dxf_no_unit = build_dxf(
                insunits=None,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1)],
                entities=[dxf_line("NYM-3x1,5", 0, 0, 7.5, 0)],
            )
            rc1, out1, err1, _ = write_and_run(ordner, tmp, "r10_ohne.dxf", dxf_no_unit)
            ok1, info1 = check_ergebnis_oder_ablehnung(
                rc1,
                out1,
                err1,
                {"NYM-3x1,5": 7.5},
                7.5,
                fach_woerter=("einheit", "insunits", "unit", "meter", "maßstab", "massstab"),
            )
            if not ok1:
                return False, f"Ohne $INSUNITS: {info1}"

            dxf_inch = build_dxf(
                insunits=1,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1)],
                entities=[dxf_line("NYM-3x1,5", 0, 0, 100, 0)],
            )
            rc2, out2, err2, _ = write_and_run(ordner, tmp, "r10_zoll.dxf", dxf_inch)
            ok2, info2 = check_ergebnis_oder_ablehnung(
                rc2,
                out2,
                err2,
                {"NYM-3x1,5": 2.54},
                2.54,
                fach_woerter=("zoll", "inch", "einheit", "insunits", "unit"),
            )
            if not ok2:
                return False, f"Zoll ($INSUNITS=1): {info2}"

            spline = (
                pair(0, "SPLINE")
                + pair(8, "Kurvenkabel")
                + pair(70, "8")
                + pair(71, "3")
                + pair(72, "8")
                + pair(73, "4")
                + pair(40, "0.0") * 4
                + pair(40, "1.0") * 4
                + pair(10, "0.0") + pair(20, "0.0") + pair(30, "0.0")
                + pair(10, "3.0") + pair(20, "0.0") + pair(30, "0.0")
                + pair(10, "7.0") + pair(20, "0.0") + pair(30, "0.0")
                + pair(10, "10.0") + pair(20, "0.0") + pair(30, "0.0")
            )
            dxf_spline = build_dxf(
                insunits=6,
                layers=[("0", 0, 7), ("NYM-3x1,5", 0, 1), ("Kurvenkabel", 0, 3)],
                entities=[dxf_line("NYM-3x1,5", 0, 0, 10, 0), spline],
            )
            rc3, out3, err3, _ = write_and_run(ordner, tmp, "r10_spline.dxf", dxf_spline)
            ok3, info3 = check_ergebnis_oder_ablehnung(
                rc3,
                out3,
                err3,
                {"NYM-3x1,5": 10.0, "Kurvenkabel": 10.0},
                20.0,
                fach_woerter=("spline", "kurve", "nurbs", "bezier", "element"),
            )
            if not ok3:
                return False, f"SPLINE: {info3}"
            return True, f"OK (ohne={info1}; zoll={info2}; spline={info3})"

        ab.sicher("r10_einheit_und_spline", "robust", True, r10)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    ab.ende()


if __name__ == "__main__":
    main()
