import os, sys, tempfile, shutil
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, text

ab = Abnahme("p3")
ordner = sys.argv[1]
prog = "heizkosten.py"
path_prog = os.path.join(ordner, prog)

pflicht_ids = ["README", "Standard_Abrechnung", "Rundung_05_Aufwaerts", "Fehler_Datei_Fehlt", "Ausgabeformat_DE", "Kommandozeile_Tausender"]

if not os.path.exists(path_prog):
    for pid in pflicht_ids: ab.fall(pid, "pflicht", True, False, f"{prog} fehlt")
    ab.ende(); sys.exit(0)

def test_readme():
    return os.path.exists(os.path.join(ordner, "README.md")), "README.md fehlt"
ab.sicher("README", "pflicht", False, test_readme)

def test_standard():
    # G=1000. F=300, V=700. A: 40qm, 100 Einheiten. B: 60qm, 200 Einheiten.
    # Summe qm: 100, Summe Einheiten: 300
    # A: (300*40/100) + (700*100/300) = 120 + 233,333... -> 353,33
    # B: (300*60/100) + (700*200/300) = 180 + 466,666... -> 646,67
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nMieter A;40;100;200\nMieter B;60;500;700"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "test.csv")
    with open(p, "w", encoding="utf-8") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "1000,00"], ordner)
    shutil.rmtree(d)
    ok = "353,33 €" in out and "646,67 €" in out
    return ok, f"Standardwerte falsch. Output: {out}"
ab.sicher("Standard_Abrechnung", "pflicht", True, test_standard)

def test_runden_05():
    # G=1,01. F=0,303. V=0,707. A (50% share): 0,1515 + 0,3535 = 0,505 -> 0,51
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nA;50;0;50\nB;50;0;50"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "rund.csv")
    with open(p, "w", encoding="utf-8") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "1,01"], ordner)
    shutil.rmtree(d)
    return "A: 0,51 €" in out, "Kaufmännisches Runden falsch (0,505 -> 0,51)"
ab.sicher("Rundung_05_Aufwaerts", "pflicht", True, test_runden_05)

def test_no_file():
    rc, out, err, t = starte([sys.executable, path_prog, "missing.csv", "100,00"], ordner)
    return rc != 0, "Kein Fehlercode bei fehlender Datei"
ab.sicher("Fehler_Datei_Fehlt", "pflicht", False, test_no_file)

def test_format_de():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nX;100;0;100"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "fmt.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "1.234,56"], ordner)
    shutil.rmtree(d)
    return "Gesamtkosten: 1.234,56 €" in out and "X: 1.234,56 €" in out, "Deutsches Format (Punkt/Komma) in Ausgabe fehlt"
ab.sicher("Ausgabeformat_DE", "pflicht", False, test_format_de)

def test_thousands_cli():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nA;100;0;100"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "cli.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "10.000,00"], ordner)
    shutil.rmtree(d)
    return "10.000,00 €" in out, "Tausenderpunkt im CLI-Argument nicht verarbeitet"
ab.sicher("Kommandozeile_Tausender", "pflicht", True, test_thousands_cli)

def test_robust_cp1252():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nMüller;100;0;100".encode("cp1252")
    d = tempfile.mkdtemp()
    p = os.path.join(d, "win.csv")
    with open(p, "wb") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "100,00"], ordner)
    shutil.rmtree(d)
    return "Mieter Müller: 100,00 €" in out, "Probleme mit CP1252 oder Umlauten"
ab.sicher("Robust_Umlaute", "robust", False, test_robust_cp1252)

def test_robust_zero():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nA;50;10;10\nB;50;20;20"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "zero.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "100,00"], ordner)
    shutil.rmtree(d)
    return rc != 0, "Fehler bei Division durch Null (Verbrauch=0) fehlt"
ab.sicher("Robust_Nullverbrauch", "robust", False, test_robust_zero)

def test_robust_csv_pts():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nA;1.500,50;0;1.000,00"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "pts.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "1.000,00"], ordner)
    shutil.rmtree(d)
    return "A: 1.000,00 €" in out, "Tausenderpunkte in CSV nicht erkannt"
ab.sicher("Robust_CSV_Format", "robust", False, test_robust_csv_pts)

def test_robust_bom():
    csv = "\ufeffMieter;Flaeche;ZaehlerStart;ZaehlerEnd\nA;100;0;100"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "bom.csv")
    with open(p, "w", encoding="utf-8") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "100,00"], ordner)
    shutil.rmtree(d)
    return "Mieter A: 100,00 €" in out, "UTF-8 BOM nicht ignoriert"
ab.sicher("Robust_BOM", "robust", False, test_robust_bom)

def test_robust_empty():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\n\nA;100;0;100\n\n"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "empty.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "100,00"], ordner)
    shutil.rmtree(d)
    return "Mieter A: 100,00 €" in out, "Leerzeilen in CSV nicht abgefangen"
ab.sicher("Robust_Leerzeilen", "robust", False, test_robust_empty)

def test_robust_kaputt():
    csv = "Mieter;Flaeche;ZaehlerStart;ZaehlerEnd\nFehler;100"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "kaputt.csv")
    with open(p, "w") as f: f.write(csv)
    rc, out, err, t = starte([sys.executable, path_prog, p, "100,00"], ordner)
    shutil.rmtree(d)
    return rc != 0, "Kein Fehlercode bei defekter CSV-Zeile"
ab.sicher("Robust_Defekte_Zeile", "robust", False, test_robust_kaputt)

ab.ende()
