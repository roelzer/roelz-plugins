"""Scope-Sperre: Scope laden und prüfen, ein einzelnes Ziel gegen den Scope prüfen."""

import datetime
import json
import os

from .listen import Gesperrt
from .rechner import art, gleicher_rechner, norm_host


# ---------------------------------------------------------------------------------------------------------------
# Scope laden und prüfen
# ---------------------------------------------------------------------------------------------------------------
def zeit(text):
    t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.astimezone()
    return t


def jetzt():
    fest = os.environ.get("DEV_TEAM_ANGRIFF_JETZT")   # nur für Tests
    return zeit(fest) if fest else datetime.datetime.now().astimezone()


def erlaubt(scope, name, standard):
    return (scope.get("erlaubt") or {}).get(name, standard)


def scope_fehler(scope):
    """Liste von Fehlern in einfachen Worten (leer = gültig)."""
    f = []
    if not isinstance(scope, dict):
        return ["Die Scope-Datei ist kein JSON-Objekt."]
    for k in ("projekt", "freigegeben_von", "freigegeben_am", "ziele", "zeitfenster", "max_runden",
              "zeitbudget_stunden", "notfall_stopp", "testdaten_bestaetigt"):
        if k not in scope:
            f.append("Pflichtfeld „%s“ fehlt." % k)
    if f:
        return f
    if scope.get("testdaten_bestaetigt") is not True:
        f.append("„testdaten_bestaetigt“ muss true sein: angegriffen wird nur eine Testkopie mit Testdaten.")
    ziele = scope.get("ziele")
    if not isinstance(ziele, list) or not ziele:
        f.append("„ziele“ muss mindestens ein Ziel enthalten.")
        ziele = []
    verboten = scope.get("verbotene_ziele") or []
    if not isinstance(verboten, list):
        f.append("„verbotene_ziele“ muss eine Liste sein.")
        verboten = []
    for z in ziele:
        if not isinstance(z, dict) or not isinstance(z.get("host"), str):
            f.append("Jedes Ziel braucht ein Feld „host“ (z. B. {\"host\": \"localhost\", \"ports\": [3000]}).")
            continue
        a = art(z["host"])
        if a == "oeffentlich":
            f.append("Ziel „%s“ ist eine Internet-Adresse. Erlaubt sind nur localhost, 127.0.0.1, ::1 und das "
                     "Docker-Netz – nie Live-Systeme." % z["host"])
        elif a == "metadaten":
            f.append("Ziel „%s“ ist eine Cloud-Metadaten-Adresse und nie erlaubt." % z["host"])
        elif a == "ungueltig":
            f.append("Ziel „%s“ ist keine gültige Adresse." % z["host"])
        elif a == "privat" and not erlaubt(scope, "privates_netz", False):
            f.append("Ziel „%s“ liegt im Firmennetz. Das geht nur mit \"erlaubt\": {\"privates_netz\": true} und "
                     "Simons ausdrücklicher Freigabe." % z["host"])
        elif a == "docker" and not erlaubt(scope, "docker_netz", True):
            f.append("Ziel „%s“ liegt im Docker-Netz, aber \"docker_netz\" ist abgeschaltet." % z["host"])
        ports = z.get("ports", [])
        if not isinstance(ports, list) or not all(isinstance(p, int) and 0 < p < 65536 for p in ports):
            f.append("Ziel „%s“: „ports“ muss eine Liste von Zahlen 1–65535 sein." % z["host"])
        for v in verboten:
            if isinstance(v, str) and gleicher_rechner(z["host"], v):
                f.append("Ziel „%s“ steht zugleich unter „verbotene_ziele“." % z["host"])
    fenster = scope.get("zeitfenster")
    try:
        von, bis = zeit(fenster["von"]), zeit(fenster["bis"])
        if bis <= von:
            f.append("Zeitfenster: „bis“ liegt nicht nach „von“.")
        elif bis - von > datetime.timedelta(days=7):
            f.append("Zeitfenster länger als 7 Tage – bitte enger fassen.")
    except (TypeError, KeyError, ValueError):
        f.append("„zeitfenster“ braucht „von“ und „bis“ als Datum mit Uhrzeit, z. B. 2026-12-02T08:00.")
    mr = scope.get("max_runden")
    if not isinstance(mr, int) or isinstance(mr, bool) or not 1 <= mr <= 50:
        f.append("„max_runden“ muss eine Zahl von 1 bis 50 sein.")
    zb = scope.get("zeitbudget_stunden")
    if not isinstance(zb, (int, float)) or isinstance(zb, bool) or not 0 < zb <= 168:
        f.append("„zeitbudget_stunden“ muss zwischen 0 und 168 liegen.")
    if not str(scope.get("notfall_stopp") or "").strip():
        f.append("„notfall_stopp“ muss beschreiben, wie der Angriff sofort angehalten wird.")
    for k in scope.get("testkonten") or []:
        if not isinstance(k, dict) or "passwort" in k:
            f.append("Testkonten: kein Passwort in den Scope schreiben, nur woher es kommt "
                     "(\"passwort_aus\": \"env:ANGRIFF_TESTKONTO_A\").")
            break
    for name in ("max_rate", "max_parallel", "max_schleife"):
        wert = erlaubt(scope, name, 1)
        if not isinstance(wert, int) or isinstance(wert, bool) or wert < 1:
            f.append("„erlaubt.%s“ muss eine positive Zahl sein." % name)
    return f


def lade_scope(pfad):
    if not os.path.isfile(pfad):
        raise Gesperrt("Kein Scope: %s fehlt. Ohne schriftlichen Scope (Vorlage vorlagen/angriff-scope.json, von "
                       "Simon freigegeben) gibt es keine Angriffe." % pfad)
    try:
        with open(pfad, encoding="utf-8") as fh:
            scope = json.load(fh)
    except (OSError, ValueError) as e:
        raise Gesperrt("Scope %s ist kein gültiges JSON (%s)." % (pfad, e))
    fehler = scope_fehler(scope)
    if fehler:
        raise Gesperrt("Scope ungültig: " + " ".join(fehler))
    return scope


def scope_text(scope):
    return ", ".join("%s%s" % (z["host"], (":" + "/".join(str(p) for p in z["ports"])) if z.get("ports") else "")
                     for z in scope.get("ziele", [])) or "keine"


def pruefe_ziel(host, port, scope, herkunft=""):
    h = norm_host(host)
    a = art(h)
    wo = " (aus „%s“)" % herkunft[:80] if herkunft and norm_host(herkunft) != h else ""
    if a == "metadaten":
        raise Gesperrt("%s ist eine Cloud-Metadaten- bzw. Link-Local-Adresse – als Ziel nie erlaubt%s." % (h, wo))
    if a == "ungueltig":
        raise Gesperrt("„%s“ ist keine eindeutige Adresse%s. Schreib localhost, 127.0.0.1 oder den Namen aus dem "
                       "Scope." % (h, wo))
    for v in scope.get("verbotene_ziele") or []:
        if isinstance(v, str) and (gleicher_rechner(h, v) or h.endswith("." + norm_host(v))):
            raise Gesperrt("%s steht im Scope unter „verbotene_ziele“%s." % (h, wo))
    if a == "oeffentlich":
        raise Gesperrt("%s ist ein Internet-Ziel%s. Angriffe gehen nur an die lokale Testkopie: %s."
                       % (h, wo, scope_text(scope)))
    passend = [z for z in scope.get("ziele", []) if gleicher_rechner(h, z["host"])]
    for z in passend:
        ports = z.get("ports") or []
        if port is None or not ports or port in ports:
            return
    if passend:
        raise Gesperrt("%s:%s – dieser Port steht nicht im Scope%s. Erlaubt: %s." % (h, port, wo, scope_text(scope)))
    raise Gesperrt("%s steht nicht im Scope%s. Erlaubt: %s." % (h, wo, scope_text(scope)))
