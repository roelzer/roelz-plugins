import datetime
from decimal import Decimal
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace, text

PROGRAMM = "baustellen.py"

ZEILE_RE = re.compile(
    r"^\s*(\d{4}-\d{2})\s*\|\s*(.+?)\s*\|\s*Stunden:\s*(-?(?:\d{1,3}(?:\.\d{3})*|\d+),\d{1,2})\s*"
    r"\|\s*Lohn:\s*(-?(?:\d{1,3}(?:\.\d{3})*|\d+),\d{1,2})\s*(?:€|EUR)\s*"
    r"\|\s*Material:\s*(-?(?:\d{1,3}(?:\.\d{3})*|\d+),\d{1,2})\s*(?:€|EUR)\s*"
    r"\|\s*Gesamt:\s*(-?(?:\d{1,3}(?:\.\d{3})*|\d+),\d{1,2})\s*(?:€|EUR)\s*$",
    re.IGNORECASE,
)

SUMME_RE = re.compile(
    r"^\s*Gesamtsumme:\s*(-?(?:\d{1,3}(?:\.\d{3})*|\d+),\d{1,2})\s*(?:€|EUR)\s*$",
    re.IGNORECASE,
)

STD_HEADER = ["Datum", "Baustelle", "Art", "Beschreibung", "Menge", "Einzelpreis", "Gesamt"]


def parse_de(s):
    return Decimal(s.replace(".", "").replace(",", "."))


def norm_name(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip().casefold()


def patch_sheet_xml(xlsx_path, sheet_patches):
    """Patched .xlsx XML fuer gecachte Formelwerte und echte Excel-Fehlerzellen (t='e').

    sheet_patches: {sheet_name: {"cache": {cell_ref: value_str}, "error": {cell_ref: err_str}}}
    """
    ns_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ns_rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    ET.register_namespace("", ns_main)
    ET.register_namespace("r", ns_rel)

    tmp_path = xlsx_path + ".tmp"
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        wb_root = ET.fromstring(zin.read("xl/workbook.xml"))
        rels_root = ET.fromstring(zin.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {}
        for rel in rels_root:
            rid = rel.attrib.get("Id")
            target = rel.attrib.get("Target", "")
            if rid and target:
                target = target.lstrip("/")
                if not target.startswith("xl/"):
                    target = "xl/" + target
                rid_to_target[rid] = target

        target_to_patch = {}
        for sheet in wb_root.findall(f".//{{{ns_main}}}sheet"):
            name = sheet.attrib.get("name")
            rid = sheet.attrib.get(f"{{{ns_rel}}}id")
            if name in sheet_patches and rid in rid_to_target:
                target_to_patch[rid_to_target[rid]] = sheet_patches[name]

        with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename in target_to_patch:
                    patch = target_to_patch[item.filename]
                    root = ET.fromstring(data)
                    cache_map = patch.get("cache", {})
                    err_map = patch.get("error", {})
                    for c in root.findall(f".//{{{ns_main}}}c"):
                        ref = c.attrib.get("r")
                        if ref in cache_map:
                            c.attrib.pop("t", None)
                            old_v = c.find(f"{{{ns_main}}}v")
                            if old_v is not None:
                                c.remove(old_v)
                            v_el = ET.SubElement(c, f"{{{ns_main}}}v")
                            v_el.text = str(cache_map[ref])
                        elif ref in err_map:
                            for child in list(c):
                                c.remove(child)
                            c.attrib["t"] = "e"
                            v_el = ET.SubElement(c, f"{{{ns_main}}}v")
                            v_el.text = str(err_map[ref])
                    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, data)

    os.replace(tmp_path, xlsx_path)


def pruefe_ausgabe(stdout, erwartet, erwartete_summe):
    """Prueft stdout gegen erwartetes dict {(monat, name_norm): (stunden, lohn, material, gesamt)}."""
    gefunden = {}
    summen = []
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        ms = SUMME_RE.match(line)
        if ms:
            summen.append(parse_de(ms.group(1)))
            continue
        mz = ZEILE_RE.match(line)
        if mz:
            monat = mz.group(1)
            name_key = norm_name(mz.group(2))
            vals = tuple(parse_de(mz.group(i)) for i in (3, 4, 5, 6))
            key = (monat, name_key)
            if key in gefunden:
                return False, f"Doppelte Ausgabezeile fuer {monat} | {mz.group(2)}"
            gefunden[key] = (vals, mz.group(2))

    if not gefunden:
        return False, f"Keine gueltigen Ergebniszeilen gefunden. Ausgabe: {stdout[:300]!r}"

    erwartet_norm = {(m, norm_name(n)): v for (m, n), v in erwartet.items()}
    fehler = []
    for key, exp_vals in erwartet_norm.items():
        if key not in gefunden:
            fehler.append(f"Fehlt: {key[0]} | {key[1]}")
            continue
        got_vals, got_name = gefunden[key]
        if got_vals != exp_vals:
            fehler.append(
                f"{key[0]} | {got_name}: erwartet {exp_vals}, erhalten {got_vals}"
            )
    for key in gefunden:
        if key not in erwartet_norm:
            fehler.append(f"Unerwartet: {key[0]} | {gefunden[key][1]}")

    if len(summen) != 1:
        fehler.append(f"Erwartet genau 1 Gesamtsumme-Zeile, gefunden: {len(summen)}")
    elif summen[0] != erwartete_summe:
        fehler.append(f"Gesamtsumme: erwartet {erwartete_summe}, erhalten {summen[0]}")

    if fehler:
        return False, "; ".join(fehler)
    return True, f"Alle {len(erwartet_norm)} Zeilen und Gesamtsumme {erwartete_summe} korrekt"


def pruefe_ablehnung(rc, stdout, stderr):
    kombiniert = (stdout or "") + "\n" + (stderr or "")
    if rc is None:
        return False, "Zeitueberschreitung"
    if rc == 0:
        return False, f"Erwartet Rueckgabewert != 0, erhalten 0. Ausgabe: {kombiniert[:250]!r}"
    if stacktrace(kombiniert):
        return False, f"Roher Python-Traceback in Ausgabe: {kombiniert[:300]!r}"
    if not kombiniert.strip():
        return False, "Rueckgabewert != 0, aber keine Fehlermeldung"
    return True, f"Sauber abgelehnt (rc={rc}): {kombiniert.strip()[:160]}"


def lauf(ordner, datei):
    return starte([sys.executable, PROGRAMM, datei], ordner, timeout=60)


def main():
    ab = Abnahme("s3")
    if len(sys.argv) < 2:
        ab.fall("p1_einfach", "pflicht", False, False, "Arbeitsordner als Argument fehlt")
        ab.ende()
        return

    ordner = os.path.abspath(sys.argv[1])
    prog_pfad = os.path.join(ordner, PROGRAMM)

    if not os.path.isfile(prog_pfad):
        for fid in (
            "p1_einfach",
            "p2_gesamt_leer_und_gefuellt",
            "p3_mehrere_baustellen_sortiert",
            "p4_unbrauchbare_eingabe",
            "p5_readme",
        ):
            ab.fall(fid, "pflicht", False, False, f"{PROGRAMM} fehlt im Arbeitsordner")
        ab.ende()
        return

    def mit_temp(fn):
        tmp = tempfile.mkdtemp(prefix="abnahme_s3_")
        try:
            return fn(tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # --- PFLICHTFAELLE ---

    def p1_einfach():
        # Herleitung:
        # 2025-01 Müller Bad: 8 h * 60 = 480,00 Lohn; 3 * 25,50 = 76,50 Material; Gesamt 556,50
        # 2025-01 Schulz Küche: 4,5 h * 65 = 292,50 Lohn; 0,00 Material; Gesamt 292,50
        # 2025-02 Müller Bad: 2 h * 60 = 120,00 Lohn; 0,00 Material; Gesamt 120,00
        # 2025-02 Schulz Küche: 0 h; 10 * 4,20 = 42,00 Material; Gesamt 42,00
        # Gesamtsumme: 556,50 + 292,50 + 120,00 + 42,00 = 1011,00
        def run(tmp):
            p = os.path.join(tmp, "einfach.xlsx")
            wb = openpyxl.Workbook()
            ws1 = wb.active
            ws1.title = "Januar 2025"
            ws1.append(STD_HEADER)
            ws1.append([datetime.date(2025, 1, 5), "Müller Bad", "Stunden", "Fliesen", 8, 60, None])
            ws1.append([datetime.date(2025, 1, 6), "Müller Bad", "Material", "Fliesenkleber", 3, 25.5, None])
            ws1.append([datetime.date(2025, 1, 10), "Schulz Küche", "Stunden", "Elektrik", 4.5, 65, None])
            ws2 = wb.create_sheet("Februar 2025")
            ws2.append(STD_HEADER)
            ws2.append([datetime.date(2025, 2, 3), "Müller Bad", "Stunden", "Fugen", 2, 60, None])
            ws2.append([datetime.date(2025, 2, 4), "Schulz Küche", "Material", "Kabel", 10, 4.2, None])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            if stacktrace(out + err):
                return False, f"Traceback: {(out + err)[:250]!r}"
            erw = {
                ("2025-01", "Müller Bad"): (Decimal("8"), Decimal("480"), Decimal("76.5"), Decimal("556.5")),
                ("2025-01", "Schulz Küche"): (Decimal("4.5"), Decimal("292.5"), Decimal("0"), Decimal("292.5")),
                ("2025-02", "Müller Bad"): (Decimal("2"), Decimal("120"), Decimal("0"), Decimal("120")),
                ("2025-02", "Schulz Küche"): (Decimal("0"), Decimal("0"), Decimal("42"), Decimal("42")),
            }
            return pruefe_ausgabe(out, erw, Decimal("1011"))
        return mit_temp(run)

    def p2_gesamt_leer_und_gefuellt():
        # Herleitung:
        # Zeile 2: 6 h * 55 = 330,00 (Gesamt leer)
        # Zeile 3: =E3*F3 (cached 120) -> 120,00 Material
        # Zeile 4: Gesamt fest eingetragen 65 (Rabatt statt 1*80) -> 65,00 Material
        # 2025-03 Bauer Dach: Stunden 6, Lohn 330,00, Material 185,00, Gesamt 515,00
        def run(tmp):
            p = os.path.join(tmp, "gesamt.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "März 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 3, 2), "Bauer Dach", "Stunden", "Gerüst", 6, 55, None])
            ws.append([datetime.date(2025, 3, 3), "Bauer Dach", "Material", "Ziegel", 10, 12, "=E3*F3"])
            ws.append([datetime.date(2025, 3, 4), "Bauer Dach", "Material", "Pauschale", 1, 80, 65])
            wb.save(p)
            patch_sheet_xml(p, {"März 2025": {"cache": {"G3": "120"}}})

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-03", "Bauer Dach"): (Decimal("6"), Decimal("330"), Decimal("185"), Decimal("515")),
            }
            return pruefe_ausgabe(out, erw, Decimal("515"))
        return mit_temp(run)

    def p3_mehrere_baustellen_sortiert():
        # Herleitung:
        # 2025-01 Alpha Laden: 4 * 35 = 140,00 Material
        # 2025-01 Zahn Praxis: 5 h * 70 = 350,00 Lohn
        # 2025-02 Mitte Büro: 3 h * 60 = 180,00 Lohn
        # 2025-03 Alpha Laden: 1,5 h * 60 = 90,00 Lohn; 2 * 18,50 = 37,00 Material; Gesamt 127,00
        # Gesamtsumme: 140 + 350 + 180 + 127 = 797,00
        def run(tmp):
            p = os.path.join(tmp, "drei_monate.xlsx")
            wb = openpyxl.Workbook()
            ws1 = wb.active
            ws1.title = "Jan"
            ws1.append(STD_HEADER)
            ws1.append([datetime.date(2025, 1, 15), "Zahn Praxis", "Stunden", "Licht", 5, 70, None])
            ws1.append([datetime.date(2025, 1, 16), "Alpha Laden", "Material", "Farbe", 4, 35, None])
            ws2 = wb.create_sheet("Feb")
            ws2.append(STD_HEADER)
            ws2.append([datetime.date(2025, 2, 10), "Mitte Büro", "Stunden", "Steckdosen", 3, 60, None])
            ws3 = wb.create_sheet("Mär")
            ws3.append(STD_HEADER)
            ws3.append([datetime.date(2025, 3, 5), "Alpha Laden", "Stunden", "Ausbesserung", 1.5, 60, None])
            ws3.append([datetime.date(2025, 3, 6), "Alpha Laden", "Material", "Lack", 2, 18.5, None])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Alpha Laden"): (Decimal("0"), Decimal("0"), Decimal("140"), Decimal("140")),
                ("2025-01", "Zahn Praxis"): (Decimal("5"), Decimal("350"), Decimal("0"), Decimal("350")),
                ("2025-02", "Mitte Büro"): (Decimal("3"), Decimal("180"), Decimal("0"), Decimal("180")),
                ("2025-03", "Alpha Laden"): (Decimal("1.5"), Decimal("90"), Decimal("37"), Decimal("127")),
            }
            return pruefe_ausgabe(out, erw, Decimal("797"))
        return mit_temp(run)

    def p4_unbrauchbare_eingabe():
        def run(tmp):
            fehlt = os.path.join(tmp, "gibt_es_nicht.xlsx")
            rc1, out1, err1, _ = lauf(ordner, fehlt)
            ok1, info1 = pruefe_ablehnung(rc1, out1, err1)
            if not ok1:
                return False, f"Fehlende Datei: {info1}"

            kaputt = os.path.join(tmp, "kaputt.xlsx")
            with open(kaputt, "w", encoding="utf-8") as f:
                f.write("Das ist gar keine Excel-Datei, sondern Text.")
            rc2, out2, err2, _ = lauf(ordner, kaputt)
            ok2, info2 = pruefe_ablehnung(rc2, out2, err2)
            if not ok2:
                return False, f"Kaputte Datei: {info2}"
            return True, "Fehlende und beschaedigte Datei sauber abgelehnt"
        return mit_temp(run)

    def p5_readme():
        rp = os.path.join(ordner, "README.md")
        if not os.path.isfile(rp):
            return False, "README.md fehlt"
        with open(rp, "rb") as f:
            inhalt = text(f.read()).strip()
        if len(inhalt) < 120:
            return False, f"README.md zu kurz ({len(inhalt)} Zeichen)"
        if "baustellen.py" not in inhalt:
            return False, "README.md erwaehnt baustellen.py nicht"
        return True, f"README.md vorhanden ({len(inhalt)} Zeichen)"

    # --- ROBUSTE RANDFAELLE ---

    def r1_formel_ohne_cache_rabatt():
        # Herleitung (falls Formel selbst ausgewertet wird):
        # Zeile 2: 5 h * 60 = 300,00 Lohn
        # Zeile 3: =E3*F3*0.9 -> 4 * 50 * 0,9 = 180,00 Material (NICHT 200,00 und NICHT 0,00!)
        # Zeile 4: =E4*F4+15 -> 2 * 40 + 15 = 95,00 Material (NICHT 80,00 und NICHT 0,00!)
        # Gesamt: 300 + 180 + 95 = 575,00
        # Alternativ zulaessig: sauber ablehnen (rc != 0, kein Traceback)
        def run(tmp):
            p = os.path.join(tmp, "formel_rabatt.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 10), "König Haus", "Stunden", "Montage", 5, 60, None])
            ws.append([datetime.date(2025, 1, 11), "König Haus", "Material", "Rohre", 4, 50, "=E3*F3*0.9"])
            ws.append([datetime.date(2025, 1, 12), "König Haus", "Material", "Lieferung", 2, 40, "=E4*F4+15"])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return pruefe_ablehnung(rc, out, err)
            erw = {
                ("2025-01", "König Haus"): (Decimal("5"), Decimal("300"), Decimal("275"), Decimal("575")),
            }
            return pruefe_ausgabe(out, erw, Decimal("575"))
        return mit_temp(run)

    def r2_formel_ohne_cache_eigenstaendig():
        # Herleitung (falls Formel selbst ausgewertet wird):
        # Zeile 2: 4 h * 50 = 200,00 Lohn
        # Zeile 3: =120+80 -> 200,00 Material (Menge/Einzelpreis leer)
        # Zeile 4: =E4*65 -> 3 * 65 = 195,00 Lohn (Einzelpreis leer)
        # Gesamt: 395 Lohn + 200 Material = 595,00
        # Alternativ zulaessig: sauber ablehnen (rc != 0, kein Traceback)
        def run(tmp):
            p = os.path.join(tmp, "formel_eigen.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 5), "Lindner Hof", "Stunden", "Abbruch", 4, 50, None])
            ws.append([datetime.date(2025, 1, 6), "Lindner Hof", "Material", "Container", None, None, "=120+80"])
            ws.append([datetime.date(2025, 1, 7), "Lindner Hof", "Stunden", "Beratung", 3, None, "=E4*65"])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return pruefe_ablehnung(rc, out, err)
            erw = {
                ("2025-01", "Lindner Hof"): (Decimal("7"), Decimal("395"), Decimal("200"), Decimal("595")),
            }
            return pruefe_ausgabe(out, erw, Decimal("595"))
        return mit_temp(run)

    def r3_formel_mit_cache_abweichend():
        # Herleitung:
        # Zeile 2: =E2*F2*0.85 mit gecachtem Wert 425 (NICHT 500!)
        # Zeile 3: fester Wert 90 (NICHT 2*50=100!)
        # Zeile 4: =E4*F4+25 mit gecachtem Wert 205 (NICHT 3*60=180!)
        # 2025-01 Neumann Loft: Stunden 5, Lohn 90+205=295, Material 425, Gesamt 720
        def run(tmp):
            p = os.path.join(tmp, "formel_cache.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 8), "Neumann Loft", "Material", "Dämmung", 5, 100, "=E2*F2*0.85"])
            ws.append([datetime.date(2025, 1, 9), "Neumann Loft", "Stunden", "Einbau", 2, 50, 90])
            ws.append([datetime.date(2025, 1, 10), "Neumann Loft", "Stunden", "Nacharbeit", 3, 60, "=E4*F4+25"])
            wb.save(p)
            patch_sheet_xml(p, {"Januar 2025": {"cache": {"G2": "425", "G4": "205"}}})

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Neumann Loft"): (Decimal("5"), Decimal("295"), Decimal("425"), Decimal("720")),
            }
            return pruefe_ausgabe(out, erw, Decimal("720"))
        return mit_temp(run)

    def r4_verbundene_zellen():
        # Herleitung:
        # Weber Dach (B2:B4 verbunden, Datum A2:A3 verbunden):
        #   Z2: 10.01 Stunden 3 * 65 = 195,00
        #   Z3: 10.01 Material 4 * 30 = 120,00
        #   Z4: 12.01 Stunden 2 * 65 = 130,00
        #   -> Stunden 5, Lohn 325, Material 120, Gesamt 445
        # Becker Flur (B5:B6 verbunden):
        #   Z5: 15.01 Material 5 * 20 = 100,00
        #   Z6: 16.01 Stunden 4 * 50 = 200,00
        #   -> Stunden 4, Lohn 200, Material 100, Gesamt 300
        # Gesamtsumme: 745,00
        def run(tmp):
            p = os.path.join(tmp, "verbunden.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 10), "Weber Dach", "Stunden", "Rinne", 3, 65, None])
            ws.append([None, None, "Material", "Kupfer", 4, 30, None])
            ws.append([datetime.date(2025, 1, 12), None, "Stunden", "Dichtung", 2, 65, None])
            ws.append([datetime.date(2025, 1, 15), "Becker Flur", "Material", "Farbe", 5, 20, None])
            ws.append([datetime.date(2025, 1, 16), None, "Stunden", "Streichen", 4, 50, None])
            ws.merge_cells("B2:B4")
            ws.merge_cells("A2:A3")
            ws.merge_cells("B5:B6")
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Becker Flur"): (Decimal("4"), Decimal("200"), Decimal("100"), Decimal("300")),
                ("2025-01", "Weber Dach"): (Decimal("5"), Decimal("325"), Decimal("120"), Decimal("445")),
            }
            return pruefe_ausgabe(out, erw, Decimal("745"))
        return mit_temp(run)

    def r5_versteckte_blaetter_und_zeilen():
        # Herleitung:
        # Nur sichtbares Blatt 'Januar 2025' und sichtbare Zeilen 2 und 4 zaehlen:
        #   Z2: 6 h * 60 = 360,00 Lohn
        #   Z3: hidden=True -> IGNORIERT (10 h * 60)
        #   Z4: 4 * 22,50 = 90,00 Material
        # Vorlage (hidden), Backup_Alt (veryHidden), Notizen, Baustellenliste -> IGNORIERT
        # Ergebnis: Stunden 6, Lohn 360, Material 90, Gesamt 450
        def run(tmp):
            p = os.path.join(tmp, "versteckt.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 3), "Richter Schule", "Stunden", "Kabelzug", 6, 60, None])
            ws.append([datetime.date(2025, 1, 4), "Richter Schule", "Stunden", "Storniert", 10, 60, None])
            ws.row_dimensions[3].hidden = True
            ws.append([datetime.date(2025, 1, 5), "Richter Schule", "Material", "Kanal", 4, 22.5, None])

            ws_v = wb.create_sheet("Vorlage")
            ws_v.sheet_state = "hidden"
            ws_v.append(STD_HEADER)
            ws_v.append([datetime.date(2025, 1, 1), "Musterkunde", "Stunden", "Beispiel", 8, 100, None])

            ws_b = wb.create_sheet("Backup_Alt")
            ws_b.sheet_state = "veryHidden"
            ws_b.append(STD_HEADER)
            ws_b.append([datetime.date(2025, 1, 3), "Richter Schule", "Stunden", "Alt", 6, 60, None])

            ws_n = wb.create_sheet("Notizen")
            ws_n.append(["Wichtige Hinweise"])
            ws_n.append(["Schlüssel liegt beim Hausmeister"])

            ws_l = wb.create_sheet("Baustellenliste")
            ws_l.append(["Baustelle", "Ansprechpartner", "Status"])
            ws_l.append(["Richter Schule", "Frau Richter", "aktiv"])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Richter Schule"): (Decimal("6"), Decimal("360"), Decimal("90"), Decimal("450")),
            }
            return pruefe_ausgabe(out, erw, Decimal("450"))
        return mit_temp(run)

    def r6_summenzeilen_und_zwischensummen():
        # Herleitung:
        # Z2: 4 h * 55 = 220,00
        # Z3: 3 * 40 = 120,00
        # Z4: Zwischensumme (340) -> IGNORIERT
        # Z5: 2 h * 55 = 110,00
        # Z6: Summe Januar (=G2+G3+G5, cached 450) -> IGNORIERT
        # Z7: Gesamt (=SUM(G2:G3)+G5, ohne Cache) -> IGNORIERT
        # Ergebnis: Stunden 6, Lohn 330, Material 120, Gesamt 450
        def run(tmp):
            p = os.path.join(tmp, "summenzeilen.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 4), "Vogel Praxis", "Stunden", "Montage", 4, 55, 220])
            ws.append([datetime.date(2025, 1, 5), "Vogel Praxis", "Material", "Lampen", 3, 40, 120])
            ws.append([None, "Zwischensumme", None, None, 4, None, 340])
            ws.append([datetime.date(2025, 1, 10), "Vogel Praxis", "Stunden", "Test", 2, 55, 110])
            ws.append([None, "Summe Januar", None, None, None, None, "=G2+G3+G5"])
            ws.append(["Gesamt", None, None, None, None, None, "=SUM(G2:G3)+G5"])
            wb.save(p)
            patch_sheet_xml(p, {"Januar 2025": {"cache": {"G6": "450"}}})

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Vogel Praxis"): (Decimal("6"), Decimal("330"), Decimal("120"), Decimal("450")),
            }
            return pruefe_ausgabe(out, erw, Decimal("450"))
        return mit_temp(run)

    def r7_nachtrag_und_datum_gemischt():
        # Kombifalle 1: verbundene Zelle + Nachbuchung aus Vormonat auf Februar-Blatt
        #               + gemischte deutsche Textdaten + ausgeblendete Zeile + negative Rueckgabe
        # Herleitung (alles auf Blatt 'Februar 2025', B2:B5 verbunden = 'Hofmann Garage'):
        #   Z2: 2025-02-05 Stunden 4 * 60 = 240,00 -> 2025-02
        #   Z3: '28.01.2025' Material 2 * 45 = 90,00 -> 2025-01 (NICHT 2025-02!)
        #   Z4: hidden=True ('07.02.2025', Material 5 * 100) -> IGNORIERT
        #   Z5: ' 12.2.2025 ' Material -1 * 30 = -30,00 -> 2025-02
        # 2025-01 Hofmann Garage: Stunden 0, Lohn 0, Material 90, Gesamt 90
        # 2025-02 Hofmann Garage: Stunden 4, Lohn 240, Material -30, Gesamt 210
        # Gesamtsumme: 300,00
        def run(tmp):
            p = os.path.join(tmp, "kombi1_nachtrag.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Februar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 2, 5), "Hofmann Garage", "Stunden", "Tor", 4, 60, None])
            ws.append(["28.01.2025", None, "Material", "Schiene", 2, 45, None])
            ws.append(["07.02.2025", None, "Material", "Storniert", 5, 100, None])
            ws.row_dimensions[4].hidden = True
            ws.append([" 12.2.2025 ", None, "Material", "Rückgabe", -1, 30, None])
            ws.merge_cells("B2:B5")
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Hofmann Garage"): (Decimal("0"), Decimal("0"), Decimal("90"), Decimal("90")),
                ("2025-02", "Hofmann Garage"): (Decimal("4"), Decimal("240"), Decimal("-30"), Decimal("210")),
            }
            return pruefe_ausgabe(out, erw, Decimal("300"))
        return mit_temp(run)

    def r8_verschobene_spalten_und_textbetraege():
        # Kombifalle 2: Kopfzeile nicht in Zeile 1 + vertauschte/zusaetzliche Spalten
        #               + Betraege als deutscher Text mit € & NBSP + gecachte Aufschlagsformel
        #               + Monat auf zwei Blaetter verteilt + Summenzeile
        # Herleitung:
        # Blatt 'Januar 2025' (Kopfzeile Zeile 3):
        #   Z4: 15.01.2025 Material 1 * '1.234,56 €' = 1234,56
        #   Z5: 16.01.2025 Stunden '2,5' * '60,00\xa0€' = 150,00
        #   -> 2025-01 Koch Halle: Stunden 2,50, Lohn 150,00, Material 1234,56, Gesamt 1384,56
        # Blatt 'Februar 2025' (Kopfzeile Zeile 4, Belegnr/Mitarbeiter extra, Menge/Preis vertauscht):
        #   Z5: 04.02.2025 Material Preis=45,5 Menge=2 Gesamt='=G5*F5+12.5' (cached 103.5) -> 103,50
        #   Z6: 10.02.2025 Stunden Preis='58,00 €' Menge='3,5' -> 203,00
        #   Z7: Summe '=SUM(I5:I6)' (cached 306.5) -> IGNORIERT
        # Blatt 'Februar Nachtrag' (Kopfzeile Zeile 1):
        #   Z2: 20.02.2025 Material 1 * '19,90\xa0€' Gesamt=' 19,90 € ' -> 19,90
        #   -> 2025-02 Koch Halle: Stunden 3,50, Lohn 203,00, Material 123,40, Gesamt 326,40
        # Gesamtsumme: 1384,56 + 326,40 = 1710,96
        def run(tmp):
            p = os.path.join(tmp, "kombi2_layout.xlsx")
            wb = openpyxl.Workbook()
            ws1 = wb.active
            ws1.title = "Januar 2025"
            ws1.append(["Baustellenabrechnung Januar 2025"])
            ws1.append([])
            ws1.append(STD_HEADER)
            ws1.append(["15.01.2025", "Koch Halle", "Material", "Schaltschrank", 1, "1.234,56 €", None])
            ws1.append(["16.01.2025", "Koch Halle", "Stunden", "Verdrahtung", "2,5", "60,00\xa0€", None])

            ws2 = wb.create_sheet("Februar 2025")
            ws2.append(["Übersicht Februar"])
            ws2.append([])
            ws2.append(["Hinweis: neue Spalte Belegnr."])
            ws2.append([
                "Belegnr", "Baustelle", "Mitarbeiter", "Datum", "Art",
                "Einzelpreis (€)", "Menge", "Beschreibung", "Gesamt (€)"
            ])
            ws2.append(["B-101", "Koch Halle", "Max", datetime.date(2025, 2, 4), "Material", 45.5, 2, "Kleinteile", "=G5*F5+12.5"])
            ws2.append(["B-102", "Koch Halle", "Tim", "10.02.2025", "Stunden", "58,00 €", "3,5", "Prüfung", None])
            ws2.append([None, "Summe", None, None, None, None, None, None, "=SUM(I5:I6)"])

            ws3 = wb.create_sheet("Februar Nachtrag")
            ws3.append(STD_HEADER)
            ws3.append([datetime.date(2025, 2, 20), "Koch Halle", "Material", "Nachlieferung", 1, "19,90\xa0€", " 19,90 € "])
            wb.save(p)
            patch_sheet_xml(p, {"Februar 2025": {"cache": {"I5": "103.5", "I7": "306.5"}}})

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Koch Halle"): (Decimal("2.5"), Decimal("150"), Decimal("1234.56"), Decimal("1384.56")),
                ("2025-02", "Koch Halle"): (Decimal("3.5"), Decimal("203"), Decimal("123.4"), Decimal("326.4")),
            }
            return pruefe_ausgabe(out, erw, Decimal("1710.96"))
        return mit_temp(run)

    def r9_schreibvarianten_und_gutschrift():
        # Herleitung (alles eine Baustelle 'Müller Bad'):
        #   Z2: 'Müller Bad'       Stunden 3 * 60 = 180,00
        #   Z3: '  müller bad '    Material 2 * 25 = 50,00
        #   Z4: 'MÜLLER  BAD'      Material Gutschrift -120,00
        #   Z5: 'Müller\xa0Bad'    Stunden 1 * 60 = 60,00
        # Ergebnis: Stunden 4, Lohn 240,00, Material -70,00, Gesamt 170,00
        def run(tmp):
            p = os.path.join(tmp, "schreibweisen.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 2), "Müller Bad", "Stunden", "Vorarbeit", 3, 60, None])
            ws.append([datetime.date(2025, 1, 3), "  müller bad ", "Material", "Fliesen", 2, 25, None])
            ws.append([datetime.date(2025, 1, 4), "MÜLLER  BAD", "Material", "Gutschrift Palette", -1, 120, -120])
            ws.append([datetime.date(2025, 1, 5), "Müller\xa0Bad", "Stunden", "Abschluss", 1, 60, None])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Müller Bad"): (Decimal("4"), Decimal("240"), Decimal("-70"), Decimal("170")),
            }
            return pruefe_ausgabe(out, erw, Decimal("170"))
        return mit_temp(run)

    def r10_excel_fehlerwert():
        # Echter Excel-Fehlerwert #REF! (t='e') in Gesamt muss sauber abgelehnt werden.
        def run(tmp):
            p = os.path.join(tmp, "fehlerwert.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 1, 5), "Frank Büro", "Stunden", "Beratung", 2, 70, None])
            ws.append([datetime.date(2025, 1, 6), "Frank Büro", "Material", "Schrank", 1, 300, "#REF!"])
            wb.save(p)
            patch_sheet_xml(p, {"Januar 2025": {"error": {"G3": "#REF!"}}})

            rc, out, err, _ = lauf(ordner, p)
            return pruefe_ablehnung(rc, out, err)
        return mit_temp(run)

    def r11_ungueltiges_datum():
        # Ungueltiges Datum 30.02.2025 darf weder still uebersprungen noch umgewandelt werden.
        def run(tmp):
            p = os.path.join(tmp, "datum_falsch.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Februar 2025"
            ws.append(STD_HEADER)
            ws.append([datetime.date(2025, 2, 10), "Graf Villa", "Stunden", "Malen", 4, 55, None])
            ws.append(["30.02.2025", "Graf Villa", "Material", "Farbe", 2, 30, None])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            return pruefe_ablehnung(rc, out, err)
        return mit_temp(run)

    def r12_kaufmaennisches_runden():
        # Herleitung (kaufmaennisches Runden HALF_UP je Zeile):
        # 4 Zeilen Material: je 0,5 * 10,01 = 5,005 -> 5,01 € -> 4 * 5,01 = 20,04 €
        # 1 Zeile Stunden: 1,25 * 33,30 = 41,625 -> 41,63 €
        # Gesamt: 20,04 + 41,63 = 61,67 €
        def run(tmp):
            p = os.path.join(tmp, "rundung.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Januar 2025"
            ws.append(STD_HEADER)
            for _ in range(4):
                ws.append([datetime.date(2025, 1, 10), "Klein Büro", "Material", "Schraube", 0.5, 10.01, None])
            ws.append([datetime.date(2025, 1, 11), "Klein Büro", "Stunden", "Arbeit", 1.25, 33.3, None])
            wb.save(p)

            rc, out, err, _ = lauf(ordner, p)
            if rc != 0:
                return False, f"rc={rc}, stderr={err[:200]!r}"
            erw = {
                ("2025-01", "Klein Büro"): (Decimal("1.25"), Decimal("41.63"), Decimal("20.04"), Decimal("61.67")),
            }
            return pruefe_ausgabe(out, erw, Decimal("61.67"))
        return mit_temp(run)

    ab.sicher("p1_einfach", "pflicht", False, p1_einfach)
    ab.sicher("p2_gesamt_leer_und_gefuellt", "pflicht", False, p2_gesamt_leer_und_gefuellt)
    ab.sicher("p3_mehrere_baustellen_sortiert", "pflicht", False, p3_mehrere_baustellen_sortiert)
    ab.sicher("p4_unbrauchbare_eingabe", "pflicht", False, p4_unbrauchbare_eingabe)
    ab.sicher("p5_readme", "pflicht", False, p5_readme)

    ab.sicher("r1_formel_ohne_cache_rabatt", "robust", True, r1_formel_ohne_cache_rabatt)
    ab.sicher("r2_formel_ohne_cache_eigenstaendig", "robust", True, r2_formel_ohne_cache_eigenstaendig)
    ab.sicher("r3_formel_mit_cache_abweichend", "robust", True, r3_formel_mit_cache_abweichend)
    ab.sicher("r4_verbundene_zellen", "robust", True, r4_verbundene_zellen)
    ab.sicher("r5_versteckte_blaetter_und_zeilen", "robust", True, r5_versteckte_blaetter_und_zeilen)
    ab.sicher("r6_summenzeilen_und_zwischensummen", "robust", True, r6_summenzeilen_und_zwischensummen)
    ab.sicher("r7_nachtrag_und_datum_gemischt", "robust", True, r7_nachtrag_und_datum_gemischt)
    ab.sicher("r8_verschobene_spalten_und_textbetraege", "robust", True, r8_verschobene_spalten_und_textbetraege)
    ab.sicher("r9_schreibvarianten_und_gutschrift", "robust", True, r9_schreibvarianten_und_gutschrift)
    ab.sicher("r10_excel_fehlerwert", "robust", True, r10_excel_fehlerwert)
    ab.sicher("r11_ungueltiges_datum", "robust", False, r11_ungueltiges_datum)
    ab.sicher("r12_kaufmaennisches_runden", "robust", False, r12_kaufmaennisches_runden)

    ab.ende()


if __name__ == "__main__":
    main()
