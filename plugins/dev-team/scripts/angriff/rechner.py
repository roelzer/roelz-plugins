"""Scope-Sperre: Rechner einordnen (loopback, Docker-Netz, privat, Metadaten, Internet)."""

import ipaddress
import re

from .listen import NAME_RE


# ---------------------------------------------------------------------------------------------------------------
# Rechner einordnen
# ---------------------------------------------------------------------------------------------------------------
def norm_host(host):
    h = (host or "").strip().strip("'\"").lower()
    if "@" in h:
        h = h.rsplit("@", 1)[1]
    if h.startswith("[") and "]" in h:
        h = h[1:h.index("]")]
    h = h.split("%", 1)[0]           # IPv6-Zonen-Kennung
    return h.rstrip(".")


def als_ip(host):
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return None
    if ip.version == 6 and ip.ipv4_mapped:
        return ip.ipv4_mapped
    return ip


def als_netz(host):
    try:
        if "/" in host:
            return ipaddress.ip_network(host, strict=False)
    except ValueError:
        return None
    return None


DOCKER_NETZ = ipaddress.ip_network("172.16.0.0/12")
LOKALE_NAMEN = {"localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback"}
DOCKER_NAMEN = {"host.docker.internal", "gateway.docker.internal", "host.containers.internal"}


def art(host):
    """loopback | docker | privat | metadaten | oeffentlich | ungueltig"""
    h = norm_host(host)
    if not h:
        return "ungueltig"
    netz = als_netz(h)
    ip = als_ip(h)
    if netz is not None:
        if netz.version == 4 and netz.subnet_of(ipaddress.ip_network("127.0.0.0/8")):
            return "loopback"
        if netz.version == 6 and netz.num_addresses == 1 and netz.network_address.is_loopback:
            return "loopback"
        if netz.version == 4 and netz.subnet_of(DOCKER_NETZ):
            return "docker"
        if netz.is_link_local:
            return "metadaten"
        if netz.is_private:
            return "privat"
        return "oeffentlich"
    if ip is not None:
        if ip.is_loopback or str(ip) == "0.0.0.0" or str(ip) == "::":
            return "loopback"
        if ip.is_link_local:
            return "metadaten"          # 169.254.169.254 = Cloud-Metadaten, nie
        if ip.version == 4 and ip in DOCKER_NETZ:
            return "docker"
        if ip.is_private:
            return "privat"
        return "oeffentlich"
    if not NAME_RE.match(h):
        return "ungueltig"
    if h in LOKALE_NAMEN or h.endswith(".localhost"):
        return "loopback"
    if h in DOCKER_NAMEN:
        return "docker"
    if re.fullmatch(r"[0-9.]+|0x[0-9a-fx.]+", h):
        return "ungueltig"              # Zahlenformen wie 2130706433, 0x7f000001 oder 127.1 – nicht eindeutig
    if "." not in h:
        return "docker"                 # Dienstname im Docker-Netz (docker compose), z. B. „app“ oder „db“
    if h.endswith(".internal") and h.count(".") == 1:
        return "docker"
    return "oeffentlich"


def gleicher_rechner(a, b):
    a, b = norm_host(a), norm_host(b)
    if art(a) == "loopback" and art(b) == "loopback":
        return True
    if a == b:
        return True
    ipa, nb = als_ip(a), als_netz(b)
    if ipa is not None and nb is not None:
        return ipa.version == nb.version and ipa in nb
    ipa, ipb = als_ip(a), als_ip(b)
    return ipa is not None and ipb is not None and ipa == ipb
