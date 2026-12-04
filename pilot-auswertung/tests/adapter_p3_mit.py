import json, subprocess

JS = """
const r = require('/work/src/rechner.js');
const a = JSON.parse(process.argv[1], (k, v) => v === 'NaN' ? NaN : v === 'Inf' ? Infinity : v);
try { const e = r.berechne({durchfluss:a[0], durchmesser:a[1], laenge:a[2], rauheit:a[3], temperatur:a[4]});
  const h = e.bereich === 'uebergang' ? 'Übergang' : (e.hinweise || []).filter(x => /bergang/.test(x)).join(' ');
  console.log(JSON.stringify({ok:1, v:e.geschwindigkeit, Re:e.reynolds, lam:e.reibungszahl, dp_pa:e.druckverlustPa, dp_mbar:e.druckverlustMbar, hinweis:h}));
} catch (x) { console.log(JSON.stringify({ok:0, err:String(x.message)})); }
"""

def _j(x):
    if isinstance(x, float) and x != x: return "NaN"
    if x == float("inf"): return "Inf"
    return x

def rechne(Q, D, L, eps, T):
    arg = json.dumps([_j(v) for v in (Q, D, L, eps, T)])
    out = json.loads(subprocess.run(["node", "-e", JS, arg], capture_output=True, text=True, check=True).stdout)
    if not out.pop("ok"):
        raise ValueError(out["err"])
    for k in ("v", "Re", "lam", "dp_pa", "dp_mbar"):
        if out[k] is None: out[k] = float("nan")  # JSON.stringify(NaN) -> null
    return out
