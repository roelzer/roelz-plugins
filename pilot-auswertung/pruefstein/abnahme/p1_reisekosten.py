import os, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, text

def run_test():
    work_dir = sys.argv[1]
    prog = os.path.join(work_dir, "fahrtenbuch.py")
    readme = os.path.join(work_dir, "README.md")
    ab = Abnahme("p1")

    # Pflicht-IDs
    pflicht = ["existenz", "basis", "formatierung", "readme"]

    if not os.path.exists(prog):
        for p in pflicht:
            ab.fall(p, "pflicht", True, False, "Programmdatei 'fahrtenbuch.py' nicht gefunden.")
        ab.ende()
        return

    tmp = tempfile.mkdtemp()

    # Fall: Existenz
    ab.fall("existenz", "pflicht", True, True, "Datei vorhanden")

    # Fall: README
    def check_readme():
        return os.path.exists(readme), "README.md fehlt"
    ab.sicher("readme", "pflicht", False, check_readme)

    # Fall: Basis-Berechnung (Pflicht)
    def test_basis():
        # 10,5 + 20,0 = 30,5 km. Erstattung: 30,5 * 0,3 = 9,15 EUR
        csv = os.path.join(tmp, "basis.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n01.01.2024;Heim;Kunde;10,5\n01.01.2024;Kunde;Heim;20,0\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        if rc != 0: return False, "Programm beendet mit Fehler"
        ok = "Gesamtstrecke: 30,50 km" in out and "Erstattung: 9,15 €" in out
        return ok, f"Ausgabe falsch: {out.strip()}"
    ab.sicher("basis", "pflicht", True, test_basis)

    # Fall: Deutsches Format & Komma-Ausgabe (Pflicht)
    def test_format():
        # 1.000,5 km. Erstattung: 1000,5 * 0,3 = 300,15 EUR
        csv = os.path.join(tmp, "format.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n01.02.2024;Start;Ziel;1.000,5\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        ok = "Gesamtstrecke: 1.000,50 km" in out and "Erstattung: 300,15 €" in out
        return rc == 0 and ok, "Tausenderpunkt oder Dezimalkomma in Ausgabe/Eingabe fehlerhaft"
    ab.sicher("formatierung", "pflicht", True, test_format)

    # --- Robuste Randfälle ---

    # Fall: Kaufmännisches Runden (0,5 Cent auf)
    def test_rundung():
        # 0,15 km * 0,30 EUR/km = 0,045 EUR. Kaufmännisch gerundet: 0,05 EUR.
        csv = os.path.join(tmp, "rundung.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n01.03.2024;A;B;0,15\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return "Erstattung: 0,05 €" in out, "Rundung nicht kaufmännisch (0,045 -> 0,05)"
    ab.sicher("rundung", "robust", True, test_rundung)

    # Fall: Windows-1252 Kodierung (Excel Standard)
    def test_cp1252():
        csv = os.path.join(tmp, "excel.csv")
        # 'Büro' enthält Umlaut, Kilometer 10,0
        content = "Datum;Start;Ziel;Kilometer\n01.01.2024;Büro;Baustelle;10,0".encode("cp1252")
        with open(csv, "wb") as f: f.write(content)
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return rc == 0 and "Gesamtstrecke: 10,00 km" in out, "Fehler bei Windows-1252 Kodierung"
    ab.sicher("encoding", "robust", False, test_cp1252)

    # Fall: Leerzeilen und Leerzeichen
    def test_noise():
        csv = os.path.join(tmp, "noise.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n\n01.01.2024 ; Start ; Ziel ;  5,5 \n\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return rc == 0 and "Gesamtstrecke: 5,50 km" in out, "Problem mit Leerzeilen oder Leerzeichen"
    ab.sicher("noise", "robust", False, test_noise)

    # Fall: Nur Kopfzeile (0 km)
    def test_empty():
        csv = os.path.join(tmp, "empty.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return rc == 0 and "0,00 km" in out, "Problem bei leerer Liste (nur Header)"
    ab.sicher("empty_list", "robust", False, test_empty)

    # Fall: UTF-8 mit BOM
    def test_bom():
        csv = os.path.join(tmp, "bom.csv")
        with open(csv, "w", encoding="utf-8-sig") as f:
            f.write("Datum;Start;Ziel;Kilometer\n01.01.2024;A;B;1,0\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return rc == 0 and "1,00 km" in out, "Fehler bei UTF-8 mit BOM"
    ab.sicher("bom", "robust", False, test_bom)

    # Fall: Fehlerhafte Datei (Keine Zahl)
    def test_corrupt():
        csv = os.path.join(tmp, "kaputt.csv")
        with open(csv, "w", encoding="utf-8") as f:
            f.write("Datum;Start;Ziel;Kilometer\n01.01.2024;A;B;keineZahl\n")
        rc, out, err, dur = starte([sys.executable, prog, csv], cwd=tmp)
        return rc != 0, "Programm sollte bei Text statt Zahl in Kilometer-Spalte abbrechen"
    ab.sicher("error_handling", "robust", False, test_corrupt)

    # Fall: Datei fehlt
    def test_missing():
        rc, out, err, dur = starte([sys.executable, prog, "fehlt.csv"], cwd=tmp)
        return rc != 0 and len(err+out) > 5, "Programm sollte Fehler melden, wenn Datei fehlt"
    ab.sicher("missing_file", "robust", False, test_missing)

    shutil.rmtree(tmp)
    ab.ende()

if __name__ == "__main__":
    run_test()
