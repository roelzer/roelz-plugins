import sys
sys.path.insert(0, "/work")
from druckverlust.rechner import berechne

def rechne(Q, D, L, eps, T):
    e = berechne(Q * 3600, D * 1000, L, eps * 1000, T)
    return dict(v=e.geschwindigkeit, Re=e.reynolds, lam=e.reibungszahl, dp_pa=e.druckverlust_pa,
                dp_mbar=e.druckverlust_pa / 100.0, hinweis="Übergang" if e.stroemung == "Übergang" else "")
