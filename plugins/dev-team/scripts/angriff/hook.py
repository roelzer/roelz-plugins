"""Scope-Sperre: PreToolUse-Hook (Bash-Befehle und Schreibzugriffe von Angreifer/Sicherheitsprüfer)."""

import os

from .analyse import analysiere, pruefe_schreibpfad
from .listen import Gesperrt, MARKE_REL, SCOPE_REL, STOPP_REL
from .scope import jetzt, lade_scope, pruefe_ziel, zeit


# ---------------------------------------------------------------------------------------------------------------
# Hook
# ---------------------------------------------------------------------------------------------------------------
def rolle_von(daten):
    r = str(daten.get("agent_type") or "").split(":")[-1].lower()
    return r[len("dev-team-"):] if r.startswith("dev-team-") else r


LEER = {"ziele": [], "erlaubt": {}}


def hook(daten, projekt):
    werkzeug = daten.get("tool_name") or ""
    ti = daten.get("tool_input") or {}
    rolle = rolle_von(daten)
    if werkzeug in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        if rolle in ("angreifer", "sicherheitspruefer"):
            pruefe_schreibpfad(ti.get("file_path") or ti.get("notebook_path") or "", projekt, rolle)
        return
    if werkzeug != "Bash":
        return
    marke = os.path.isfile(os.path.join(projekt, MARKE_REL))
    stopp = os.path.isfile(os.path.join(projekt, STOPP_REL))
    # Aktiv nur während eines Angriffs (Marke) – und immer für den Angreifer selbst, auch wenn die Marke fehlt
    # (neuer Cloud-Container ohne .dev-team/), damit er nie ohne Sperre angreift.
    if not (marke or stopp or rolle == "angreifer"):
        return
    befehl = str(ti.get("command") or "")
    basis = daten.get("cwd") or projekt
    try:
        scope, grund = lade_scope(os.path.join(projekt, SCOPE_REL)), ""
    except Gesperrt as e:
        scope, grund = None, str(e)
    erg = analysiere(befehl, scope or LEER, basis, rolle)
    if not erg.netz and not erg.ziele:
        return                                   # nichts mit Netz – git, Tests, Dateien lesen laufen normal
    if stopp:
        raise Gesperrt("Notfall-Stopp aktiv (.dev-team/angriff-stopp). Keine Angriffe und keine Netzwerkzeuge, "
                       "bis Simon ihn aufhebt.")
    if scope is None:
        raise Gesperrt(grund)
    t = jetzt()
    if not zeit(scope["zeitfenster"]["von"]) <= t <= zeit(scope["zeitfenster"]["bis"]):
        raise Gesperrt("Außerhalb des Zeitfensters im Scope (%s bis %s). Keine Angriffe." % (
            scope["zeitfenster"]["von"], scope["zeitfenster"]["bis"]))
    for h, p, herkunft in erg.ziele:
        pruefe_ziel(h, p, scope, herkunft)
