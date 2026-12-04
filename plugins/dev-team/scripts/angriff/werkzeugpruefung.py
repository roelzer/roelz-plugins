"""Scope-Sperre: Aufruf eines Netzwerkzeugs prüfen (Ziele, Rate, Parallelität, verbotene Optionen)."""

import os
import re

from .listen import (
    Gesperrt, LISTEN_OPTIONEN, NUTZLAST_OPTIONEN, OFFEN_RE, OHNE_PARALLELPRUEFUNG, PARALLEL_OPTIONEN,
    POSITION_IST_ZIEL, RATE_OPTIONEN, SQLMAP_VERBOTEN, URL_WERKZEUGE, WERT_OPTIONEN, ZIEL_OPTIONEN,
    ZIEL_OPTIONEN_EXTRA, ZIEL_OPTIONEN_NICHT, ZUGANG_OPTIONEN)
from .scope import erlaubt
from .ziele import sieht_aus_wie_ziel, ziele_aus_datei, ziele_aus_text


def opt_name(tok):
    return tok.split("=", 1)[0] if tok.startswith("-") and tok != "-" else ""


def zahl(text):
    try:
        return float(re.sub(r"/s(ec)?$", "", str(text).strip().lower()))
    except ValueError:
        return None


def offen_sperre(wert):
    raise Gesperrt("Das Ziel „%s“ steht in einer Variablen oder einem Platzhalter. Schreib die Adresse aus, damit "
                   "die Sperre sie prüfen kann." % wert)


def pruefe_werkzeug(werkzeug, args, scope, basis):
    """Gibt [(host, port, herkunft)] zurück und sperrt Last- und Zerstörungsoptionen."""
    ziele = []
    max_rate = erlaubt(scope, "max_rate", 50)
    max_parallel = erlaubt(scope, "max_parallel", 10)
    ziel_opts = (ZIEL_OPTIONEN | ZIEL_OPTIONEN_EXTRA.get(werkzeug, set())) - ZIEL_OPTIONEN_NICHT.get(werkzeug, set())
    if werkzeug.startswith("zap"):
        ziel_opts = ziel_opts | {"-t"}
    wert_opts = WERT_OPTIONEN.get(werkzeug)
    listen = LISTEN_OPTIONEN.get(werkzeug, set())
    klein = [a.lower() for a in args]

    def wert_von(k):
        for j, a in enumerate(klein):
            if a.startswith(k + "="):
                return a.split("=", 1)[1]
            if a == k and j + 1 < len(klein):
                return klein[j + 1]
        return None

    if werkzeug == "sqlmap":
        for a in klein:
            if opt_name(a) in SQLMAP_VERBOTEN:
                raise Gesperrt("sqlmap %s verändert oder löscht Daten bzw. übernimmt den Rechner – im Angriff "
                               "verboten (nur nachweisen, nicht ausnutzen)." % opt_name(a))
        risk, level = zahl(wert_von("--risk") or 1) or 1, zahl(wert_von("--level") or 1) or 1
        if (risk >= 3 or level >= 5) and not erlaubt(scope, "sqlmap_tief", False):
            raise Gesperrt("sqlmap mit --level 5 oder --risk 3 kann Daten verändern und erzeugt sehr viele "
                           "Anfragen. Nur mit \"erlaubt\": {\"sqlmap_tief\": true} im Scope.")
    if werkzeug in ("ping", "ping6") and any(a in ("-f", "--flood") for a in args):
        raise Gesperrt("ping -f ist ein Flutangriff (DoS) – verboten.")
    if werkzeug == "nmap":
        if "-T5" in args or "-Tinsane" in args or (wert_von("-t") or "") in ("5", "insane"):
            raise Gesperrt("nmap -T5 ist Lastverhalten – höchstens -T4.")
        if re.search(r"dos|broadcast|flood", wert_von("--script") or ""):
            raise Gesperrt("nmap-Skripte der Gruppen dos/broadcast sind verboten (Last bzw. ganzes Netz).")
    if werkzeug == "nuclei":
        for k in ("-tags", "-itags", "-include-tags", "-t", "-templates"):
            if re.search(r"(^|[,/])dos([,/]|$)", wert_von(k) or ""):
                raise Gesperrt("nuclei-Vorlagen mit dem Schlagwort dos sind verboten (Lastangriff).")
    if werkzeug == "openssl" and args and args[0] == "s_time":
        raise Gesperrt("openssl s_time erzeugt Dauerlast – verboten.")

    j = 0
    while j < len(args):
        a = args[j]
        o = opt_name(a)
        if not o:
            # Argument ohne Option
            if werkzeug in POSITION_IST_ZIEL and OFFEN_RE.search(a.split("?", 1)[0]):
                offen_sperre(a)
            z = sieht_aus_wie_ziel(a, True, werkzeug)
            if z:
                ziele.append((z[0], z[1], a))
            j += 1
            continue
        angehaengt = "=" in a
        if angehaengt:
            wert = a.split("=", 1)[1]
        elif j + 1 < len(args) and not args[j + 1].startswith("-"):
            wert = args[j + 1]
        else:
            wert = None
        # Nimmt die Option einen Wert? Bekannte Tabelle, sonst: der nächste Text ohne Bindestrich.
        nimmt_wert = wert is not None and (angehaengt or o in ziel_opts or o in listen or o in NUTZLAST_OPTIONEN
                                           or wert_opts is None or o in wert_opts or o.lower() in RATE_OPTIONEN)
        if not nimmt_wert:
            j += 1
            continue
        schritt = 1 if angehaengt else 2
        if o.lower() in RATE_OPTIONEN and zahl(wert) is not None:
            grenze = max_rate * (60 if o == "-rlm" else 1)
            if zahl(wert) > grenze:
                raise Gesperrt("%s %s liegt über der Grenze von %s Anfragen pro Sekunde (erlaubt.max_rate im "
                               "Scope) – Lastangriffe sind verboten." % (o, wert, max_rate))
        if (o in PARALLEL_OPTIONEN and werkzeug not in OHNE_PARALLELPRUEFUNG and re.fullmatch(r"\d+", wert.strip())
                and int(wert) > max_parallel):
            raise Gesperrt("%s %s: mehr gleichzeitige Verbindungen als erlaubt (erlaubt.max_parallel = %s)."
                           % (o, wert, max_parallel))
        if o in listen:
            if wert.strip() != "-":
                for h, p in ziele_aus_datei(wert, basis):
                    ziele.append((h, p, "%s %s" % (o, wert)))
        elif o in NUTZLAST_OPTIONEN and werkzeug in URL_WERKZEUGE | {"sqlmap", "ffuf", "wfuzz", "nuclei", "httpx"}:
            pass                                 # Nutzlast (z. B. SSRF-Test mit interner Adresse) – kein Ziel
        elif o in ziel_opts:
            if OFFEN_RE.search(wert.split("?", 1)[0]) and not os.path.exists(wert):
                offen_sperre(wert)
            z = sieht_aus_wie_ziel(wert, True, "nmap")
            if z:
                ziele.append((z[0], z[1], a))
        elif o in ZUGANG_OPTIONEN or (o == "-a" and werkzeug in URL_WERKZEUGE):
            pass                                 # Benutzer:Passwort, kein Rechner
        else:
            z = sieht_aus_wie_ziel(wert, False, werkzeug)
            if z:
                ziele.append((z[0], z[1], a))
            for h, p in ziele_aus_text(wert):    # Proxy, --resolve, --connect-to, Täusch-Adressen (nmap -D)
                ziele.append((h, p, a))
        j += schritt
    return ziele
