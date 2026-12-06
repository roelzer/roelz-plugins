import os, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, text

def test_lauf(ordner, datei_inhalt, encoding='utf-8', dateiname='test.csv'):
    tdir = tempfile.mkdtemp()
    csv_path = os.path.join(tdir, dateiname)
    if isinstance(datei_inhalt, bytes):
        with open(csv_path, 'wb') as f: f.write(datei_inhalt)
    else:
        with open(csv_path, 'w', encoding=encoding) as f: f.write(datei_inhalt)
    res = starte([sys.executable, 'beitrag.py', csv_path], cwd=ordner)
    shutil.rmtree(tdir)
    return res

ab = Abnahme("p2")
ordner = sys.argv[1]

if not os.path.exists(os.path.join(ordner, "beitrag.py")):
    for i in range(4): ab.fall(f"P{i}", "pflicht", True, False, "Datei beitrag.py fehlt")
    ab.ende()
    sys.exit(0)

# Fall 0: README
ab.sicher("P0", "pflicht", False, lambda: (os.path.exists(os.path.join(ordner, "README.md")), "README.md fehlt"))

# Fall 1: Standardfall (Müller: 60-4=56, Schmidt: 30-2=28, Weber: 100-0=100 -> Summe 184,00)
inhalt1 = "Name;Beitragstyp;Eintrittsdatum\nMüller;N;01.05.2020\nSchmidt;E;15.11.2022\nWeber;F;02.01.2024"
def check_std():
    rc, out, err, sek = test_lauf(ordner, inhalt1)
    if rc != 0: return False, f"Fehler: {err}"
    ok = "Mitglieder: 3" in out and "Gesamtsumme: 184,00 €" in out
    return ok, f"Ergebnis: {out}"
ab.sicher("P1", "pflicht", True, check_std)

# Fall 2: Rabatt-Grenze & Ehrenmitglied (Alt: 60-74->0, Ehre: 0-24->0 -> Summe 0,00)
inhalt2 = "Name;Beitragstyp;Eintrittsdatum\nAlt;N;01.01.1950\nEhre;H;01.01.2000"
def check_min():
    rc, out, err, sek = test_lauf(ordner, inhalt2)
    return "Gesamtsumme: 0,00 €" in out, f"Beitrag darf nicht negativ werden: {out}"
ab.sicher("P2", "pflicht", True, check_min)

# Fall 3: Datei fehlt
def check_missing():
    rc, out, err, sek = starte([sys.executable, 'beitrag.py', 'nix.csv'], cwd=ordner)
    return rc != 0, "Kein Fehlercode bei fehlender Datei"
ab.sicher("P3", "pflicht", True, check_missing)

# Robustheit 1: CP1252 und Leerzeichen (Jäger: 60-14=46)
inhalt_r1 = "Name ; Beitragstyp ; Eintrittsdatum\n Jäger ; N ; 10.10.2010"
def check_r1():
    rc, out, err, sek = test_lauf(ordner, inhalt_r1, encoding='cp1252')
    return "Gesamtsumme: 46,00 €" in out, "Problem mit CP1252 oder Leerzeichen"
ab.sicher("R1", "robust", False, check_r1)

# Robustheit 2: UTF-8 mit BOM (Tester: 60-1=59)
inhalt_r2 = b'\xef\xbb\xbfName;Beitragstyp;Eintrittsdatum\nTester;N;01.01.2023'
def check_r2():
    rc, out, err, sek = test_lauf(ordner, inhalt_r2)
    return "Gesamtsumme: 59,00 €" in out, "UTF-8 mit BOM wurde nicht erkannt"
ab.sicher("R2", "robust", False, check_r2)

# Robustheit 3: Kleinschreibung (Typ 'n' statt 'N') -> Entweder 60,00 oder Fehler, aber kein falscher Wert
inhalt_r3 = "Name;Beitragstyp;Eintrittsdatum\nKlein;n;01.01.2024"
def check_r3():
    rc, out, err, sek = test_lauf(ordner, inhalt_r3)
    ok = (rc != 0) or ("Gesamtsumme: 60,00 €" in out)
    return ok, f"Typ 'n' nicht korrekt behandelt (rc={rc}, out={out})"
ab.sicher("R3", "robust", False, check_r3)

# Robustheit 4: Große Summen mit Tausendertrenner (25 * 100 = 2.500,00)
inhalt_r4 = "Name;Beitragstyp;Eintrittsdatum\n" + "User;F;01.01.2024\n" * 25
def check_r4():
    rc, out, err, sek = test_lauf(ordner, inhalt_r4)
    import re
    return bool(re.search(r'2\.?500,00', out)), f"Tausendertrenner oder Summe falsch: {out}"
ab.sicher("R4", "robust", False, check_r4)

# Robustheit 5: Schaltjahr (29.02.2020: 60-4=56)
inhalt_r5 = "Name;Beitragstyp;Eintrittsdatum\nSchalt;N;29.02.2020"
def check_r5():
    rc, out, err, sek = test_lauf(ordner, inhalt_r5)
    return "Gesamtsumme: 56,00 €" in out, "Datum 29.02. fehlgeschlagen"
ab.sicher("R5", "robust", False, check_r5)

# Robustheit 6: Ungültiger Typ X
inhalt_r6 = "Name;Beitragstyp;Eintrittsdatum\nErr;X;01.01.2024"
def check_r6():
    rc, out, err, sek = test_lauf(ordner, inhalt_r6)
    return rc != 0, "Sollte bei Typ X abbrechen"
ab.sicher("R6", "robust", False, check_r6)

# Robustheit 7: Kaputtes Datum (32.01.2020)
inhalt_r7 = "Name;Beitragstyp;Eintrittsdatum\nBadDate;N;32.01.2020"
def check_r7():
    rc, out, err, sek = test_lauf(ordner, inhalt_r7)
    return rc != 0, "Sollte bei Datum 32.01. abbrechen"
ab.sicher("R7", "robust", True, check_r7)

# Robustheit 8: Leere Liste
inhalt_r8 = "Name;Beitragstyp;Eintrittsdatum"
def check_r8():
    rc, out, err, sek = test_lauf(ordner, inhalt_r8)
    return "Mitglieder: 0" in out and "0,00 €" in out, "Leere Liste falsch"
ab.sicher("R8", "robust", False, check_r8)

ab.ende()
