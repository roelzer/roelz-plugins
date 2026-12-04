import sys
sys.path.insert(0, "/work")
from druckverlust.rechner import berechne

def rechne(Q, D, L, eps, T):
    e = berechne(Q * 3600, D * 1000, L, eps * 1000, T)
    hinweis = (e.stroemung if e.stroemung.lower().startswith("über") else "") or " ".join(h for h in e.hinweise if "bergang" in h)
    return dict(v=e.geschwindigkeit_m_s, Re=e.reynolds, lam=e.reibungszahl,
                dp_pa=e.druckverlust_pa, dp_mbar=e.druckverlust_mbar, hinweis=hinweis)
