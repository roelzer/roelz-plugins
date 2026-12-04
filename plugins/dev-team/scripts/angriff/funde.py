"""Scope-Sperre: funde.json gegen das Schema prüfen und Ende des Dauerangriffs feststellen."""

import datetime

from .listen import ASVS_RE, SCHWERE, STATUS, WSTG_RE
from .scope import jetzt, zeit


# ---------------------------------------------------------------------------------------------------------------
# funde.json
# ---------------------------------------------------------------------------------------------------------------
def funde_fehler(daten):
    f = []
    if not isinstance(daten, dict) or not isinstance(daten.get("funde"), list):
        return ["funde.json braucht ein Objekt mit der Liste „funde“."]
    ids = set()
    for i, fund in enumerate(daten["funde"]):
        wo = "Fund %d" % (i + 1)
        if not isinstance(fund, dict):
            f.append("%s ist kein Objekt." % wo)
            continue
        wo = "Fund %s" % fund.get("id", i + 1)
        for k in ("id", "titel", "schwere", "wstg", "asvs", "ziel", "nachweis", "status", "runde"):
            if k not in fund:
                f.append("%s: Feld „%s“ fehlt." % (wo, k))
        if fund.get("id") in ids:
            f.append("%s: id doppelt." % wo)
        ids.add(fund.get("id"))
        if "schwere" in fund and fund["schwere"] not in SCHWERE:
            f.append("%s: schwere muss eins von %s sein." % (wo, "/".join(SCHWERE)))
        if "status" in fund and fund["status"] not in STATUS:
            f.append("%s: status muss eins von %s sein." % (wo, "/".join(STATUS)))
        w = fund.get("wstg")
        if "wstg" in fund and not (isinstance(w, str) and (WSTG_RE.match(w) or w == "keine")):
            f.append("%s: wstg muss eine Kennung wie WSTG-ATHZ-04 sein (oder „keine“, dann zählt asvs)." % wo)
        if "asvs" in fund and not (isinstance(fund["asvs"], str) and ASVS_RE.match(fund["asvs"])):
            f.append("%s: asvs muss eine Kennung wie V8.2.1 sein." % wo)
        if "runde" in fund and (not isinstance(fund["runde"], int) or isinstance(fund["runde"], bool) or fund["runde"] < 0):
            f.append("%s: runde muss eine Zahl sein (0 = Sicherheitsprüfer ohne Runde)." % wo)
        n = fund.get("nachweis")
        if "nachweis" in fund:
            if not isinstance(n, dict) or not isinstance(n.get("schritte"), list) or not n.get("schritte"):
                f.append("%s: nachweis braucht „schritte“ (Liste, wie man den Fund nachstellt)." % wo)
            else:
                for k in ("anfrage", "antwort"):
                    if len(str(n.get(k) or "")) > 4000:
                        f.append("%s: nachweis.%s ist länger als 4000 Zeichen – bitte kürzen." % (wo, k))
        nt = fund.get("nachtest")
        if nt is not None and not (isinstance(nt, dict) and nt.get("ergebnis") in ("gescheitert", "noch_moeglich")
                                   and isinstance(nt.get("runde"), int)):
            f.append("%s: nachtest braucht „runde“ und „ergebnis“ (gescheitert / noch_moeglich)." % wo)
        if fund.get("status") == "nachgetestet" and not (isinstance(nt, dict) and nt.get("ergebnis") == "gescheitert"):
            f.append("%s: „nachgetestet“ heißt: derselbe Angriff scheitert jetzt – nachtest.ergebnis muss "
                     "„gescheitert“ sein." % wo)
        if fund.get("status") == "abgelehnt" and not str(fund.get("grund") or "").strip():
            f.append("%s: „abgelehnt“ braucht einen „grund“." % wo)
    ng = daten.get("nicht_geprueft") or []
    if not isinstance(ng, list) or not all(isinstance(x, dict) and x.get("pruefung") and x.get("grund") for x in ng):
        f.append("„nicht_geprueft“: jeder Eintrag braucht „pruefung“ und „grund“.")
    for r in daten.get("runden") or []:
        if not isinstance(r, dict) or not isinstance(r.get("nr"), int) or "beginn" not in r:
            f.append("„runden“: jede Runde braucht „nr“ und „beginn“.")
            break
    return f


def stand(scope, funde, stopp=False):
    """(weiter: bool, Grund) für den Dauerangriff."""
    if stopp:
        return False, "Notfall-Stopp aktiv."
    runden = sorted((r for r in funde.get("runden") or [] if isinstance(r, dict)), key=lambda r: r.get("nr", 0))
    fertig = [r for r in runden if r.get("ende")]
    t = jetzt()
    if t > zeit(scope["zeitfenster"]["bis"]):
        return False, "Zeitfenster abgelaufen."
    if runden and t - zeit(runden[0]["beginn"]) >= datetime.timedelta(hours=scope["zeitbudget_stunden"]):
        return False, "Zeitbudget von %s Stunden verbraucht." % scope["zeitbudget_stunden"]
    if len(fertig) >= scope["max_runden"]:
        return False, "Höchstzahl von %s Runden erreicht." % scope["max_runden"]
    schwer = [f for f in funde.get("funde", []) if f.get("schwere") in ("kritisch", "hoch")]
    offen = [f for f in schwer if f.get("status") in ("offen", "behoben")]
    if len(fertig) >= 2:
        letzte = {fertig[-1]["nr"], fertig[-2]["nr"]}
        neu = [f for f in schwer if f.get("runde") in letzte]
        if not neu and not offen:
            return False, "Zwei Runden in Folge ohne neuen Fund „hoch“ oder „kritisch“, keiner mehr offen."
    if offen:
        return True, "%d Fund(e) „hoch/kritisch“ noch nicht nachgetestet: %s" % (
            len(offen), ", ".join(str(f.get("id")) for f in offen))
    return True, "Nächste Runde (%d von höchstens %d)." % (len(fertig) + 1, scope["max_runden"])
