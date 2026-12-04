#!/usr/bin/env python3
"""Scope-Sperre für den Angreifer (Dev-Team). Nur Standardbibliothek.

Wozu: Der Angreifer greift die eigene Anwendung wirklich an. Damit das nie ein fremdes System trifft, steht in
.dev-team/angriff-scope.json schriftlich, was angegriffen werden darf (Vorlage vorlagen/angriff-scope.json), und
dieses Skript prüft jeden Shell-Befehl, bevor er läuft (Hook scripts/angriff-sperre.sh). Ein Ziel außerhalb des
Scopes, ein Lastangriff (DoS) oder ein abgelaufenes Zeitfenster wird gesperrt (Exit 2 mit Begründung).

Grenzen (ehrlich): Die Sperre liest Befehle, sie ist keine Firewall. Ein Programm, das sich seine Adresse erst zur
Laufzeit zusammenbaut, sieht sie nicht. Deshalb gilt zusätzlich: nur Testkopie mit Testdaten, nur lokale Ziele.

Aufrufe:
  angriff_scope.py pruefen [--scope DATEI]                 Scope prüfen und in einfachen Worten zeigen (0 = gültig)
  angriff_scope.py befehl "<Befehl>" [--scope DATEI]       einen Befehl prüfen (0 = erlaubt, 2 = gesperrt)
  angriff_scope.py hook                                    PreToolUse-Hook, JSON auf stdin (0 = erlaubt, 2 = gesperrt)
  angriff_scope.py funde [DATEI]                           funde.json gegen das Schema prüfen (0 = gültig)
  angriff_scope.py stand [--scope DATEI] [--funde DATEI]   Dauerangriff: weiter (0) oder fertig (3)
"""

import json
import os
import sys

# Die Bausteine stehen im Paket angriff/ (ein Modul je Prüfungsart). Hier: Aufrufe und Kommandozeile.
# Alle Namen werden weiter hier angeboten, damit Tests und andere Skripte unverändert funktionieren.
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from angriff.listen import (  # noqa: F401,E402
    ASVS_RE, CONTAINER, DATEI_ENDUNGEN, DOCKER_WERT_OPTIONEN, DOS_WERKZEUGE, DRITTE_WERKZEUGE,
    FUNDE_REL, Gesperrt, HYDRA_DIENST_RE, INTERPRETER, IPV4_RE, IPV6_KLAMMER_RE,
    LISTEN_OPTIONEN, MARKE_REL, NAME_RE, NETZ_WERKZEUGE, NUTZLAST_OPTIONEN, OFFEN_RE,
    OHNE_PARALLELPRUEFUNG, PARALLEL_OPTIONEN, POSITION_IST_ZIEL, RATE_OPTIONEN, SCHWERE, SCOPE_REL,
    SHELLS, SQLMAP_VERBOTEN, STANDARD_PORTS, STATUS, STDIN_ZIELE, STOPP_REL,
    TLD_RE, URL_RE, URL_WERKZEUGE, WERT_OPTIONEN, WRAPPER, WSTG_RE,
    ZIEL_OPTIONEN, ZIEL_OPTIONEN_EXTRA, ZIEL_OPTIONEN_NICHT, ZUGANG_OPTIONEN)
from angriff.rechner import (  # noqa: F401,E402
    DOCKER_NAMEN, DOCKER_NETZ, LOKALE_NAMEN, als_ip, als_netz, art,
    gleicher_rechner, norm_host)
from angriff.scope import (  # noqa: F401,E402
    erlaubt, jetzt, lade_scope, pruefe_ziel, scope_fehler, scope_text,
    zeit)
from angriff.zerlegen import (  # noqa: F401,E402
    ERSATZ, OHNE_BEFEHL, TRENNER, UMLEITUNG, VOR_BEFEHL, ZUWEISUNG_RE,
    befehlsstart, ersetze, ersetze_einschuebe, ist_netzwerkzeug, name_von, segmente,
    tokens)
from angriff.ziele import (  # noqa: F401,E402
    sieht_aus_wie_ziel, zerlege_url, ziele_aus_datei, ziele_aus_text)
from angriff.werkzeugpruefung import (  # noqa: F401,E402
    offen_sperre, opt_name, pruefe_werkzeug, zahl)
from angriff.analyse import (  # noqa: F401,E402
    Analyse, LOESCH_RE, analysiere, pruefe_befehl, pruefe_schleifen, pruefe_schreibpfad)
from angriff.hook import (  # noqa: F401,E402
    LEER, hook, rolle_von)
from angriff.funde import (  # noqa: F401,E402
    funde_fehler, stand)


# ---------------------------------------------------------------------------------------------------------------
# Kommandozeile
# ---------------------------------------------------------------------------------------------------------------
def option(argv, name, standard):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return standard


def main(argv):
    projekt = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if not argv:
        print(__doc__)
        return 1
    befehl = argv[0]
    scope_pfad = option(argv, "--scope", os.path.join(projekt, SCOPE_REL))
    try:
        if befehl == "hook":
            try:
                daten = json.loads(sys.stdin.read() or "{}")
            except ValueError:
                return 0
            hook(daten, projekt)
            return 0
        if befehl == "pruefen":
            scope = lade_scope(scope_pfad)
            print("Scope gültig: %s (freigegeben von %s am %s)" % (scope["projekt"], scope["freigegeben_von"],
                                                                  scope["freigegeben_am"]))
            for z in scope["ziele"]:
                print("  erlaubt: %s%s – %s" % (z["host"], (" Port " + ", ".join(map(str, z["ports"]))) if z.get("ports") else
                                               " (alle Ports)", z.get("zweck", "")))
            for v in scope.get("verbotene_ziele") or []:
                print("  verboten: %s" % v)
            print("  Zeitfenster: %s bis %s · höchstens %s Runden · Zeitbudget %s Stunden" % (
                scope["zeitfenster"]["von"], scope["zeitfenster"]["bis"], scope["max_runden"],
                scope["zeitbudget_stunden"]))
            print("  Notfall-Stopp: %s" % scope["notfall_stopp"])
            return 0
        if befehl == "befehl":
            if len(argv) < 2:
                print("Aufruf: angriff_scope.py befehl \"<Befehl>\"")
                return 1
            scope = lade_scope(scope_pfad)
            pruefe_befehl(argv[1], scope, os.getcwd(), option(argv, "--rolle", ""))
            print("erlaubt")
            return 0
        if befehl == "funde":
            pfad = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else os.path.join(projekt, FUNDE_REL)
            try:
                with open(pfad, encoding="utf-8") as fh:
                    daten = json.load(fh)
            except (OSError, ValueError) as e:
                print("funde.json nicht lesbar: %s" % e)
                return 1
            fehler = funde_fehler(daten)
            for z in fehler:
                print("FEHLER: " + z)
            if not fehler:
                print("funde.json gültig: %d Fund(e)." % len(daten["funde"]))
            return 1 if fehler else 0
        if befehl == "stand":
            scope = lade_scope(scope_pfad)
            pfad = option(argv, "--funde", os.path.join(projekt, FUNDE_REL))
            funde = {"funde": []}
            if os.path.isfile(pfad):
                with open(pfad, encoding="utf-8") as fh:
                    funde = json.load(fh)
            weiter, grund = stand(scope, funde, os.path.isfile(os.path.join(projekt, STOPP_REL)))
            print(("WEITER: " if weiter else "FERTIG: ") + grund)
            return 0 if weiter else 3
    except Gesperrt as e:
        if befehl in ("pruefen", "stand"):
            print("FEHLER: %s" % e)
            return 1
        print("⛔ Angriffs-Sperre: %s" % e, file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001 – im Hook nie „durchlassen“ wegen eines Fehlers in der Prüfung
        if befehl in ("hook", "befehl"):
            print("⛔ Angriffs-Sperre: Prüfung fehlgeschlagen (%s: %s) – im Angriffsmodus wird dann gesperrt."
                  % (type(e).__name__, e), file=sys.stderr)
            return 2
        raise
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
