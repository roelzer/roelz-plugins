"""Scope-Sperre: Ziele (Rechner, Ports, URLs) in Befehlen, Texten und Dateien finden."""

import os
import re

from .listen import (
    DATEI_ENDUNGEN, Gesperrt, HYDRA_DIENST_RE, IPV4_RE, IPV6_KLAMMER_RE, NAME_RE, POSITION_IST_ZIEL,
    STANDARD_PORTS, TLD_RE, URL_RE, URL_WERKZEUGE)
from .rechner import LOKALE_NAMEN, als_ip, als_netz, norm_host


# ---------------------------------------------------------------------------------------------------------------
# Ziele finden
# ---------------------------------------------------------------------------------------------------------------
def zerlege_url(schema, rest):
    """(host, port) aus dem Teil nach „schema://“."""
    rest = rest.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0].split("\\", 1)[0]
    if "@" in rest:
        rest = rest.rsplit("@", 1)[1]
    port = None
    if rest.startswith("["):
        host, _, nach = rest[1:].partition("]")
        if nach.startswith(":") and nach[1:].isdigit():
            port = int(nach[1:])
    elif rest.count(":") == 1:
        host, _, p = rest.partition(":")
        if p.isdigit():
            port = int(p)
        elif p:
            host = rest
    else:
        host = rest
    if port is None:
        port = STANDARD_PORTS.get(schema.lower())
    return norm_host(host), port


def sieht_aus_wie_ziel(tok, position, werkzeug):
    """(host, port), wenn der Text wie ein Rechner bzw. eine Adresse aussieht, sonst None.
    position=True: Argument ohne Option bzw. Wert einer Ziel-Option – dann zählt auch ein einzelner Name."""
    t = tok.strip().strip("'\"")
    if not t or t.startswith("-"):
        return None
    m = URL_RE.match(t)
    if m:
        return None if m.group(1).lower() == "file" else zerlege_url(m.group(1), m.group(2))
    if als_netz(t) is not None:
        return norm_host(t), None
    if t.startswith(("./", "../", "~/", "/", "@")) or os.path.exists(t):
        return None
    kern = t.split("/", 1)[0]
    if kern.startswith("["):
        return zerlege_url("", kern)
    if als_ip(kern) is not None:
        return norm_host(kern), None
    if kern.count(":") > 1:
        h, _, p = kern.rpartition(":")
        if als_ip(h.strip("[]")) is not None and p.isdigit():
            return norm_host(h), int(p)
        return None
    host, port = kern, None
    if kern.count(":") == 1:
        host, _, p = kern.partition(":")
        if not p.isdigit():
            return None
        port = int(p)
    if not NAME_RE.match(host):
        return None
    klein = host.lower()
    if re.fullmatch(r"[\d.]+|0x[0-9a-f.x]+", klein):
        # 2130706433, 0x7f000001, 127.1: Kurzformen, die curl als Adresse versteht – nicht eindeutig, also sperren.
        if port is not None or (position and werkzeug in URL_WERKZEUGE
                                and (klein.count(".") in (1, 2) or len(klein) >= 8 or klein.startswith("0x"))):
            return klein, port
        return None
    if klein in LOKALE_NAMEN or klein.endswith(".localhost") or port is not None:
        return norm_host(host), port
    if klein.endswith(DATEI_ENDUNGEN):
        return None
    if "." in klein and TLD_RE.search(klein):
        return norm_host(host), None
    if position and werkzeug in POSITION_IST_ZIEL and "." not in klein:
        if werkzeug in ("hydra", "medusa") and HYDRA_DIENST_RE.match(klein):
            return None
        return norm_host(host), None       # einzelner Rechnername (Docker-Dienst)
    return None


def ziele_aus_text(text):
    """Alle URLs und IP-Adressen in einem beliebigen Text (Code, Dateiinhalt, Proxy-Variable)."""
    gefunden = []
    for m in URL_RE.finditer(text):
        if m.group(1).lower() != "file":
            gefunden.append(zerlege_url(m.group(1), m.group(2)))
    for m in IPV4_RE.finditer(text):
        if als_ip(m.group(1)) is not None:
            gefunden.append((m.group(1) + ("/" + m.group(2) if m.group(2) else ""), None))
    for m in IPV6_KLAMMER_RE.finditer(text):
        if als_ip(norm_host(m.group(1))) is not None:
            gefunden.append((norm_host(m.group(1)), None))
    for m in re.finditer(r"(?im)^\s*host:\s*(\S+)", text):
        gefunden.append(zerlege_url("", m.group(1)))
    return gefunden


def ziele_aus_datei(pfad, basis):
    p = pfad if os.path.isabs(pfad) else os.path.join(basis, pfad)
    try:
        if os.path.getsize(p) > 2_000_000:
            raise Gesperrt("Die Zielliste „%s“ ist zu groß für die Prüfung." % pfad)
        with open(p, encoding="utf-8", errors="replace") as fh:
            inhalt = fh.read()
    except OSError:
        raise Gesperrt("Die Zielliste „%s“ ist nicht lesbar – ohne Prüfung keine Angriffe." % pfad)
    ziele = ziele_aus_text(inhalt)
    for zeile in inhalt.splitlines():
        z = sieht_aus_wie_ziel(zeile.strip(), True, "nmap")
        if z:
            ziele.append(z)
    return ziele
