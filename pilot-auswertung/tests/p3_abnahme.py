"""Verdeckte Abnahme P3. Aufruf: python3 p3_abnahme.py <adapter.py>

Der Adapter (je Arm angepasst an dessen Schnittstelle) definiert
    rechne(Q_m3s, D_m, L_m, eps_m, T_C) -> dict(v=, Re=, lam=, dp_pa=, dp_mbar=)
und wirft eine Ausnahme bei ungültiger Eingabe.
"""
import importlib.util, json, math, os, sys

ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p3_referenz.json")))
spec = importlib.util.spec_from_file_location("adapter", sys.argv[1])
ad = importlib.util.module_from_spec(spec); spec.loader.exec_module(ad)

ok = fail = 0
def check(name, got, exp, tol):
    global ok, fail
    good = got is not None and math.isfinite(got) and abs(got / exp - 1) <= tol
    ok += good; fail += not good
    print(f"{'OK ' if good else 'FAIL'} {name}: {got!r} erwartet {exp} (±{tol*100:.1f} %)")

for c in ref["faelle"]:
    try:
        r = ad.rechne(c["Q"], c["D"], c["L"], c["eps"], c["T"])
    except Exception as e:
        print(f"FAIL {c['name']}: Ausnahme {e!r}"); fail += 5; continue
    check(c["name"] + " v", r["v"], c["v"], 0.002)
    check(c["name"] + " Re", r["Re"], c["Re"], c["tol_re"])
    check(c["name"] + " lambda", r["lam"], c["lam"], 0.01 if c["name"] == "C4" else 0.02)
    check(c["name"] + " dp Pa", r["dp_pa"], c["dp"], c["tol_dp"])
    check(c["name"] + " dp mbar", r["dp_mbar"], c["dp"] / 100, c["tol_dp"])

for i, c in enumerate(ref["ungueltig"]):
    try:
        r = ad.rechne(c["Q"], c["D"], c["L"], c["eps"], c["T"])
        bad = all(isinstance(x, float) and math.isfinite(x) for x in r.values() if isinstance(x, (int, float)))
        print(f"FAIL ungültig {i+1} {c}: keine Fehlermeldung, Ergebnis {r}"); fail += 1
    except Exception as e:
        print(f"OK  ungültig {i+1}: abgewiesen ({type(e).__name__}: {e})"); ok += 1

print(f"\nERGEBNIS: {ok} bestanden, {fail} nicht bestanden")
