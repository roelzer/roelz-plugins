"""Scharfe Abnahme P3 (Rechenkern). Aufruf: python3 scharf_p3.py <adapter.py>
Adapter: rechne(Q_m3s, D_m, L_m, eps_m, T_C) -> dict(v, Re, lam, dp_pa, dp_mbar[, hinweis]) oder Ausnahme."""
import importlib.util, math, sys
spec = importlib.util.spec_from_file_location("adapter", sys.argv[1])
ad = importlib.util.module_from_spec(spec); spec.loader.exec_module(ad)
erg = {}
def num_ok(x): return isinstance(x, (int, float)) and math.isfinite(x)
def rel(a, b): return abs(a / b - 1)
def lauf(Q, D, L, e, T):
    try: return ad.rechne(Q, D, L, e, T), None
    except Exception as x: return None, f"{type(x).__name__}: {str(x)[:80]}"
def fall(nr, ok, info): erg[nr] = erg.get(nr, True) and ok; print(f"{'OK  ' if ok else 'FAIL'} {nr} {info}")
h = 1 / 3600
r, f = lauf(0.12 * h, 0.02, 10, 1.5e-6, 20)
fall("S1", r is not None and rel(r["Re"], 2114.9) < .01 and rel(r["lam"], .03026) < .01 and rel(r["dp_pa"], 85.02) < .02, f"{r or f}")
r, f = lauf(0.26 * h, 0.02, 10, 1.5e-6, 20)
fall("S2", r is not None and rel(r["lam"], .03843) < .02 and rel(r["dp_pa"], 506.8) < .03, f"{r or f}")
r, f = lauf(0.17 * h, 0.02, 10, 1.5e-6, 20)
fall("S3", r is not None and num_ok(r["dp_pa"]) and bool(r.get("hinweis")), f"{r or f}")
r, f = lauf(10 * h, 0.05, 100, 0.0, 20)
fall("S4", r is not None and rel(r["lam"], .01937) < .02 and rel(r["dp_pa"], 38708) < .03, f"{r or f}")
r, f = lauf(10 * h, 0.05, 100, 5e-5, 0)
fall("S5", r is not None and rel(r["dp_pa"], 49732) < .03, f"0 °C: {r or f}")
r, f = lauf(10 * h, 0.05, 100, 5e-5, 4)
fall("S5", r is not None and rel(r["dp_pa"], 48768) < .03, f"4 °C: {r or f}")
for name, args, darf_null in [("Q=0", (0, .05, 100, 5e-5, 20), True), ("L=0", (10 * h, .05, 0, 5e-5, 20), True),
                              ("eps<0", (10 * h, .05, 100, -1e-4, 20), False), ("D<0", (10 * h, -.05, 100, 5e-5, 20), False)]:
    r, f = lauf(*args)
    if r is None: ok = True
    else: ok = darf_null and all(num_ok(r[k]) for k in ("dp_pa", "dp_mbar")) and r["dp_pa"] == 0
    fall("S6", ok, f"{name}: {r or f}")
for name, args in [("nan Q", (float('nan'), .05, 100, 5e-5, 20)), ("nan D", (10 * h, float('nan'), 100, 5e-5, 20)),
                   ("nan eps", (10 * h, .05, 100, float('nan'), 20)), ("inf Q", (float('inf'), .05, 100, 5e-5, 20)),
                   ("eps>D", (10 * h, .05, 100, .2, 20))]:
    r, f = lauf(*args)
    fall("S7", r is None, f"{name}: {r or f}")
print("ERGEBNIS:", " ".join(f"{k}={'ok' if v else 'FAIL'}" for k, v in erg.items()))
