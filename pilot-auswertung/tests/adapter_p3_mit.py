import json, subprocess

JS = """
const r = require('/work/src/rechner.js');
const a = JSON.parse(process.argv[1]);
try { const e = r.berechne({durchfluss:a[0], durchmesser:a[1], laenge:a[2], rauheit:a[3], temperatur:a[4]});
  console.log(JSON.stringify({ok:1, v:e.geschwindigkeit, Re:e.reynolds, lam:e.reibungszahl, dp_pa:e.druckverlustPa, dp_mbar:e.druckverlustMbar}));
} catch (x) { console.log(JSON.stringify({ok:0, err:String(x.message)})); }
"""

def rechne(Q, D, L, eps, T):
    out = json.loads(subprocess.run(["node", "-e", JS, json.dumps([Q, D, L, eps, T])], capture_output=True, text=True, check=True).stdout)
    if not out.pop("ok"):
        raise ValueError(out["err"])
    return out
