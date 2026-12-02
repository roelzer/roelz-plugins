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

import datetime
import ipaddress
import json
import os
import re
import shlex
import sys

SCOPE_REL = os.path.join(".dev-team", "angriff-scope.json")
MARKE_REL = os.path.join(".dev-team", "angriff-laeuft")
STOPP_REL = os.path.join(".dev-team", "angriff-stopp")
FUNDE_REL = os.path.join("docs", "angriff", "funde.json")

# ---------------------------------------------------------------------------------------------------------------
# Werkzeuglisten
# ---------------------------------------------------------------------------------------------------------------
NETZ_WERKZEUGE = {
    "curl", "wget", "http", "https", "httpie", "xh", "nuclei", "sqlmap", "strix", "nmap", "masscan", "rustscan",
    "naabu", "ffuf", "gobuster", "feroxbuster", "dirb", "dirsearch", "wfuzz", "nikto", "httpx", "hydra", "medusa",
    "ncrack", "nc", "ncat", "netcat", "socat", "telnet", "openssl", "testssl", "testssl.sh", "sslscan", "sslyze",
    "whatweb", "wpscan", "katana", "dalfox", "commix", "xsstrike", "arjun", "hakrawler", "gospider", "ping",
    "ping6", "traceroute", "tracepath", "mtr", "dig", "nslookup", "host", "zaproxy", "owasp-zap", "zap-cli",
    "interactsh-client", "jwt_tool", "ssh", "ftp", "smbclient", "redis-cli", "psql", "mysql", "mongo", "mongosh",
}
# Last- und Überlastungswerkzeuge: im Angriffsmodus immer gesperrt, auch gegen localhost.
DOS_WERKZEUGE = {
    "hping", "hping2", "hping3", "slowloris", "slowhttptest", "goldeneye", "hulk", "loic", "hoic", "xerxes", "t50",
    "thc-ssl-dos", "torshammer", "pyloris", "rudy", "mhddos", "ab", "wrk", "wrk2", "siege", "vegeta", "hey",
    "bombardier", "locust", "k6", "jmeter", "artillery", "oha", "zmap", "synflood", "ddosify",
}
# Werkzeuge, die das Ziel an fremde Dienste melden oder bei ihnen abfragen (Daten an Dritte): immer gesperrt.
DRITTE_WERKZEUGE = {"shodan", "censys", "gau", "waybackurls", "subfinder", "amass", "theharvester", "chaos",
                    "assetfinder", "findomain", "uncover"}
# Bei diesen Werkzeugen sind Argumente ohne Bindestrich Ziele (Rechnername genügt).
POSITION_IST_ZIEL = {"curl", "wget", "http", "https", "httpie", "xh", "nmap", "masscan", "nc", "ncat", "netcat",
                     "telnet", "wfuzz", "hydra", "medusa", "ping", "ping6", "traceroute", "tracepath", "mtr",
                     "testssl", "testssl.sh", "sslscan", "sslyze", "whatweb", "nikto", "dig", "nslookup", "host",
                     "ssh", "ftp", "socat", "dalfox", "redis-cli", "rustscan"}
URL_WERKZEUGE = {"curl", "wget", "http", "https", "httpie", "xh"}
# Werkzeuge, die Ziele auch über die Standardeingabe lesen (echo … | httpx).
STDIN_ZIELE = {"nuclei", "httpx", "naabu", "katana", "hakrawler", "dalfox", "nmap", "masscan", "gospider"}
# Optionen, deren Wert ein Ziel ist. Groß-/Kleinschreibung zählt (curl -k ist nicht curl -K).
ZIEL_OPTIONEN = {"-u", "--url", "-url", "--target", "-target", "--host", "-host", "--targets", "-targets"}
ZIEL_OPTIONEN_EXTRA = {
    "nikto": {"-h", "-host"}, "rustscan": {"-a", "--addresses"}, "openssl": {"-connect"}, "psql": {"-h"},
    "mysql": {"-h"}, "redis-cli": {"-h"}, "mongosh": {"--host"}, "mongo": {"--host"}, "gobuster": {"-d", "--domain"},
    "strix": {"-t"}, "ssh": {"-J"}, "sqlmap": {"-d"},
}
ZIEL_OPTIONEN_NICHT = {"curl": {"-u"}, "wget": {"-u"}, "hydra": {"-u"}, "medusa": {"-u"}, "nc": {"-u"},
                       "ncat": {"-u"}, "socat": {"-u"}, "ssh": {"-u"}}
# Optionen, die eine Datei mit Zielen lesen.
LISTEN_OPTIONEN = {
    "nuclei": {"-l", "-list"}, "httpx": {"-l", "-list"}, "naabu": {"-l", "-list"}, "katana": {"-l", "-list"},
    "nmap": {"-iL"}, "masscan": {"-iL", "--includefile"}, "sqlmap": {"-m", "-r"}, "ffuf": {"-request"},
    "curl": {"-K", "--config"}, "wget": {"-i", "--input-file"}, "hydra": {"-M"}, "dirsearch": {"-l", "--urls-file"},
    "medusa": {"-H"}, "feroxbuster": {"--resume-from"},
}
# Optionen, deren Wert eine Nutzlast ist (Formulardaten, Kopfzeilen). Eine interne Adresse darin ist ein Test
# (SSRF), keine Verbindung – sie wird nicht als Ziel geprüft.
NUTZLAST_OPTIONEN = {"-d", "--data", "--data-raw", "--data-binary", "--data-urlencode", "--data-ascii", "--json",
                     "-F", "--form", "--form-string", "-H", "--header", "-e", "--referer", "--post-data",
                     "--body-data", "--url-query", "-b", "--cookie", "-A", "--user-agent", "--headers"}
# Optionen, die einen Wert nehmen (damit der Wert nicht als Rechnername zählt). Fehlt ein Werkzeug hier, gilt:
# Auf eine Option folgt ihr Wert, und der Wert wird nur geprüft, wenn er eindeutig wie eine Adresse aussieht.
WERT_OPTIONEN = {
    "curl": {"-o", "-H", "-d", "-X", "-A", "-b", "-c", "-e", "-F", "-u", "-w", "-m", "-T", "-K", "-x", "-U", "-E",
             "-r", "-Y", "-y", "-z", "-Q", "-P", "-C", "--output", "--header", "--data", "--data-raw",
             "--data-binary", "--data-urlencode", "--data-ascii", "--json", "--request", "--user-agent", "--cookie",
             "--cookie-jar", "--referer", "--form", "--form-string", "--user", "--write-out", "--max-time",
             "--connect-timeout", "--retry", "--upload-file", "--config", "--proxy", "--proxy-user", "--resolve",
             "--connect-to", "--cacert", "--capath", "--cert", "--key", "--interface", "--limit-rate", "--range",
             "--url-query", "--oauth2-bearer", "--retry-delay", "--retry-max-time", "--max-filesize", "--max-redirs",
             "--rate", "--parallel-max", "--variable", "--dns-servers", "--doh-url", "--preproxy", "--socks5",
             "--socks5-hostname", "--socks4", "--socks4a", "--trace", "--trace-ascii", "--stderr", "--dump-header",
             "--output-dir", "--url"},
    "wget": {"-O", "-o", "-a", "-e", "-P", "-t", "-T", "-w", "-U", "-i", "-B", "-Q", "--output-document",
             "--user-agent", "--header", "--post-data", "--post-file", "--user", "--password", "--http-user",
             "--http-password", "--directory-prefix", "--tries", "--timeout", "--wait", "--limit-rate",
             "--load-cookies", "--save-cookies", "--referer", "--input-file", "--base", "--bind-address", "--quota",
             "--method", "--body-data", "--body-file", "--output-file", "--append-output"},
    "nmap": {"-p", "-oN", "-oX", "-oG", "-oA", "-oS", "--script", "--script-args", "-iL", "-e", "-S", "-D", "-g",
             "--source-port", "--exclude", "--excludefile", "--max-retries", "--host-timeout", "--scan-delay",
             "--min-rate", "--max-rate", "--top-ports", "--data-length", "--ttl", "--dns-servers",
             "--version-intensity", "--min-hostgroup", "--max-hostgroup", "--min-parallelism", "--max-parallelism",
             "--max-scan-delay", "--stylesheet", "--resume", "-T"},
    "hydra": {"-l", "-L", "-p", "-P", "-C", "-M", "-o", "-t", "-T", "-s", "-w", "-W", "-m", "-e", "-x", "-b", "-c"},
    "medusa": {"-h", "-H", "-u", "-U", "-p", "-P", "-C", "-O", "-M", "-m", "-n", "-t", "-T", "-r", "-R", "-L"},
    "masscan": {"-p", "--ports", "--rate", "--max-rate", "-oX", "-oJ", "-oL", "-oG", "--excludefile", "--exclude",
                "-iL", "--source-ip", "--source-port", "--adapter", "--router-mac", "--wait", "--retries"},
    "nc": {"-p", "-s", "-w", "-i", "-e", "-c", "-x", "-X", "-o", "-q", "-O", "-T", "-I"},
    "ncat": {"-p", "-s", "-w", "-i", "-e", "-c", "-x", "-o", "--proxy", "--proxy-type", "--exec", "--sh-exec",
             "--source-port", "--output"},
    "ssh": {"-p", "-i", "-l", "-o", "-L", "-R", "-D", "-J", "-F", "-b", "-c", "-E", "-m", "-O", "-S", "-W", "-w",
            "-B", "-e", "-I", "-Q"},
    "ping": {"-c", "-i", "-s", "-t", "-w", "-W", "-I", "-p", "-l", "-m", "-Q", "-M"},
    "wfuzz": {"-w", "-z", "-t", "-s", "-p", "-d", "-H", "-b", "-u", "-e", "-o", "-f", "-X", "-R", "-m",
              "--hc", "--hl", "--hw", "--hh", "--sc", "--sl", "--sw", "--sh", "--ss", "--hs", "--filter", "--basic"},
    "http": {"-a", "--auth", "-o", "--output", "--session", "--session-read-only", "--proxy", "--verify", "--cert",
             "--cert-key", "--timeout", "-p", "--print", "--pretty", "-s", "--style", "-A", "--auth-type"},
    "dig": {"-p", "-b", "-f", "-k", "-q", "-t", "-c", "-x", "-y"},
}
for _n in ("ping6",):
    WERT_OPTIONEN[_n] = WERT_OPTIONEN["ping"]
for _n in ("https", "httpie", "xh"):
    WERT_OPTIONEN[_n] = WERT_OPTIONEN["http"]
WERT_OPTIONEN["netcat"] = WERT_OPTIONEN["nc"]
HYDRA_DIENST_RE = re.compile(r"^(https?|ftp|ftps|ssh|mysql|postgres|rdp|smb|smb2|telnet|vnc|redis|smtp|smtps|pop3|"
                             r"pop3s|imap|imaps|ldap\d?|ldap\d?s|mssql|snmp|mongodb|socks5|svn|sip|xmpp|irc)"
                             r"(-[a-z\-]+)?$", re.I)
ZUGANG_OPTIONEN = {"-u", "--user", "-U", "--proxy-user", "--http-user", "--http-password", "--password", "--auth",
                   "--oauth2-bearer", "-l", "-L", "-P", "-C"}
RATE_OPTIONEN = {"-rate", "--rate", "-rl", "-rate-limit", "--rate-limit", "--max-rate", "--min-rate", "-rlm",
                 "--max-rate-per-second", "--requests-per-second", "-rps", "--rps"}
PARALLEL_OPTIONEN = {"-c", "-concurrency", "--concurrency", "--threads", "-threads", "-t", "-T", "-bs",
                     "-bulk-size", "--workers", "-tasks", "--tasks", "--max-parallelism", "--min-parallelism"}
OHNE_PARALLELPRUEFUNG = {"curl", "wget", "ssh", "nc", "ncat", "netcat", "ping", "ping6", "socat", "dig", "host",
                         "psql", "mysql", "redis-cli", "openssl", "telnet", "traceroute", "mtr", "nmap"}
SQLMAP_VERBOTEN = {"--os-shell", "--os-pwn", "--os-smbrelay", "--os-bof", "--os-cmd", "--priv-esc", "--file-write",
                   "--file-dest", "--reg-add", "--reg-del", "--reg-value", "--reg-data", "--sql-shell", "--sql-query",
                   "--sql-file", "--dump-all", "--udf-inject", "--shared-lib", "--purge"}
WRAPPER = {"sudo", "env", "timeout", "nice", "nohup", "time", "command", "exec", "stdbuf", "ionice", "doas",
           "unbuffer", "proxychains", "proxychains4", "torsocks", "torify", "chronic", "caffeinate"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
INTERPRETER = {"python", "python3", "python2", "py", "node", "deno", "bun", "perl", "ruby", "php"}
CONTAINER = {"docker", "podman", "nerdctl"}
DOCKER_WERT_OPTIONEN = {"-v", "--volume", "-e", "--env", "-p", "--publish", "--name", "--network", "--net", "-w",
                        "--workdir", "--env-file", "--add-host", "-u", "--user", "--entrypoint", "--mount", "-l",
                        "--label", "--platform", "-m", "--memory", "--cpus", "--hostname", "-h", "--dns",
                        "--cap-add", "--cap-drop", "--device", "--pull", "--restart", "--ulimit", "--shm-size",
                        "--security-opt", "--tmpfs", "--log-driver", "--ip", "--link", "-f", "--file", "-p",
                        "--project-name", "--project-directory", "--profile", "--cidfile", "--gpus", "--runtime"}
STANDARD_PORTS = {"http": 80, "https": 443, "ws": 80, "wss": 443, "ftp": 21, "ssh": 22, "mysql": 3306,
                  "postgres": 5432, "postgresql": 5432, "redis": 6379, "mongodb": 27017, "ldap": 389, "ldaps": 636,
                  "smtp": 25, "telnet": 23}
DATEI_ENDUNGEN = (".txt", ".json", ".jsonl", ".html", ".htm", ".xml", ".csv", ".log", ".md", ".py", ".js", ".ts",
                  ".yaml", ".yml", ".har", ".req", ".pdf", ".png", ".jpg", ".jpeg", ".zip", ".gz", ".tar", ".sh",
                  ".conf", ".cfg", ".lst", ".list", ".db", ".sqlite", ".sarif", ".out", ".pem", ".key", ".crt",
                  ".ini", ".toml", ".env", ".sql", ".wordlist", ".dic", ".rb", ".go", ".rs", ".java", ".php")

URL_RE = re.compile(r"(?i)\b([a-z][a-z0-9+.\-]{1,15})://([^\s'\"<>`]+)")
IPV4_RE = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?:/(\d{1,2}))?(?![\w.])")
IPV6_KLAMMER_RE = re.compile(r"\[([0-9A-Fa-f:.%]+)\]")
NAME_RE = re.compile(r"^(?=.{1,253}$)[a-z0-9](?:[a-z0-9\-_]{0,62})(?:\.[a-z0-9\-_]{1,63})*\.?$", re.I)
TLD_RE = re.compile(r"\.[a-z]{2,24}\.?$", re.I)
OFFEN_RE = re.compile(r"[$`*]|\{\}|\{\{|<\(")
SCHWERE = ("kritisch", "hoch", "mittel", "niedrig", "info")
STATUS = ("offen", "behoben", "nachgetestet", "abgelehnt")
WSTG_RE = re.compile(r"^WSTG-(INFO|CONF|IDNT|ATHN|ATHZ|SESS|INPV|ERRH|CRYP|BUSL|CLNT|APIT)-\d{2}$")
ASVS_RE = re.compile(r"^V\d{1,2}(\.\d{1,2}){0,2}$")


class Gesperrt(Exception):
    pass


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


# ---------------------------------------------------------------------------------------------------------------
# Befehl zerlegen
# ---------------------------------------------------------------------------------------------------------------
TRENNER = {";", "&&", "||", "|", "&", "(", ")", "|&", ";;", ";&", "{", "}"}
UMLEITUNG = {">", ">>", "<", ">&", "&>", "<&", ">|", "<<", "<<<", "&>>", "<>"}
# Shell-Schlüsselwörter: danach kommt der eigentliche Befehl (if curl …; then curl …; done).
VOR_BEFEHL = {"do", "then", "else", "elif", "if", "while", "until", "!", "done", "fi", "esac", "{", "}"}
OHNE_BEFEHL = {"for", "select", "case", "function", "in"}
ERSATZ = "$ERSATZ"   # steht für $( … ) bzw. `…`; der Inhalt wird für sich geprüft


def ersetze_einschuebe(text):
    """Ersetzt $( … ) und `…` durch einen Platzhalter und gibt (Text, [innere Befehle]) zurück.
    Ohne das zerlegt die Shell-Zerlegung „-v $(pwd):/zap/wrk“ in Bruchstücke."""
    aus, inner, i, einfach = [], [], 0, False
    while i < len(text):
        c = text[i]
        if c == "'" and (i == 0 or text[i - 1] != "\\"):
            einfach = not einfach
        if not einfach and text.startswith("$(", i) and not text.startswith("$((", i):
            tiefe, j = 1, i + 2
            while j < len(text) and tiefe:
                tiefe += {"(": 1, ")": -1}.get(text[j], 0)
                j += 1
            inner.append(text[i + 2:j - 1])
            aus.append(ERSATZ)
            i = j
            continue
        if not einfach and c == "`":
            j = text.find("`", i + 1)
            if j > i:
                inner.append(text[i + 1:j])
                aus.append(ERSATZ)
                i = j + 1
                continue
        aus.append(c)
        i += 1
    return "".join(aus), inner


def tokens(befehl):
    text = befehl.replace("\\\n", " ").replace("\r", "")
    text = re.sub(r"\n", " ; ", text)
    lx = shlex.shlex(text, posix=True, punctuation_chars=True)
    lx.whitespace_split = True
    lx.commenters = ""
    try:
        return list(lx)
    except ValueError:
        return text.split()


def segmente(befehl):
    """Liste von (Tokens, kam_aus_pipe, Umleitungen [(Operator, Ziel)])."""
    roh = tokens(befehl)
    erg, akt, umleitungen, pipe = [], [], [], False
    i = 0
    while i < len(roh):
        t = roh[i]
        if t in TRENNER:
            if akt or umleitungen:
                erg.append((akt, pipe, umleitungen))
            pipe = t in ("|", "|&")
            akt, umleitungen = [], []
            i += 1
            continue
        if t in UMLEITUNG:
            if akt and re.fullmatch(r"\d", akt[-1]):
                akt.pop()
            if i + 1 < len(roh) and t not in ("<<", "<<<"):
                umleitungen.append((t, roh[i + 1]))
            i += 2
            continue
        akt.append(t)
        i += 1
    if akt or umleitungen:
        erg.append((akt, pipe, umleitungen))
    return erg


ZUWEISUNG_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.S)


def ersetze(tok, variablen):
    def rep(m):
        name = m.group(1) or m.group(2)
        return variablen.get(name, m.group(0))
    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)", rep, tok)


def name_von(tok):
    t = tok.strip().replace("\\", "/").rstrip("/").rsplit("/", 1)[-1].split("@", 1)[0]
    if ":" in t:
        t = t.split(":", 1)[0]        # Docker-Bild mit Versionszeichen
    t = t.lower()
    return t[:-4] if t.endswith(".exe") else t


def ist_netzwerkzeug(name):
    return name in NETZ_WERKZEUGE or name.startswith("zap") or name.startswith("strix")


def befehlsstart(toks, variablen):
    """Sucht den eigentlichen Befehl hinter Zuweisungen, Wrappern (sudo, timeout …) und Containern (docker run).
    Gibt (index, innere_befehle) zurück; innere_befehle = Texte aus sh -c / eval, die rekursiv geprüft werden."""
    i, inner = 0, []
    while i < len(toks):
        t = toks[i]
        m = ZUWEISUNG_RE.match(t)
        if m:
            variablen[m.group(1)] = ersetze(m.group(2), variablen)
            i += 1
            continue
        n = name_von(t)
        if t in VOR_BEFEHL:
            i += 1
            continue
        if t in OHNE_BEFEHL and i == 0:
            return len(toks), inner
        if n in ("export", "local", "declare", "readonly"):
            for x in toks[i + 1:]:
                m2 = ZUWEISUNG_RE.match(x)
                if m2:
                    variablen[m2.group(1)] = ersetze(m2.group(2), variablen)
            return len(toks), inner
        if n in WRAPPER:
            i += 1
            while i < len(toks) and (toks[i].startswith("-") or ZUWEISUNG_RE.match(toks[i])
                                     or (n == "timeout" and re.fullmatch(r"[\d.]+[smhd]?", toks[i]))):
                m3 = ZUWEISUNG_RE.match(toks[i])
                if m3:
                    variablen[m3.group(1)] = ersetze(m3.group(2), variablen)
                if n in ("sudo", "stdbuf", "nice", "timeout", "ionice", "doas") and toks[i] in (
                        "-u", "-g", "-k", "-s", "-n", "-o", "-e", "-i", "-c", "-C", "-p"):
                    i += 1
                i += 1
            continue
        if n in ("xargs", "parallel", "watch"):
            i += 1
            while i < len(toks) and toks[i].startswith("-"):
                if toks[i] in ("-I", "-n", "-P", "-L", "-d", "-E", "-s", "-a", "-j", "--jobs", "--interval",
                               "--max-procs", "--max-args", "--delimiter", "--arg-file"):
                    i += 1
                i += 1
            continue
        if n in CONTAINER:
            i += 1
            while i < len(toks) and toks[i].startswith("-"):
                i += 1
            if i < len(toks) and toks[i] in ("compose", "container"):
                i += 1
                while i < len(toks) and toks[i].startswith("-"):
                    if toks[i] in DOCKER_WERT_OPTIONEN:
                        i += 1
                    i += 1
            if i < len(toks) and toks[i] in ("run", "exec", "create"):
                i += 1
                while i < len(toks) and toks[i].startswith("-"):
                    if toks[i] in DOCKER_WERT_OPTIONEN:
                        i += 1
                    i += 1
                if i < len(toks):
                    bild = name_von(toks[i])
                    if ist_netzwerkzeug(bild) or bild in DOS_WERKZEUGE or bild in DRITTE_WERKZEUGE:
                        return i, inner          # das Bild ist selbst das Werkzeug (projectdiscovery/nuclei)
                    i += 1                       # Bild bzw. Container überspringen, dahinter steht der Befehl
                continue
            return len(toks), inner              # docker ps, docker logs …
        if n in SHELLS:
            j = i + 1
            while j < len(toks) and toks[j].startswith("-"):
                if "c" in toks[j].lstrip("-") and not toks[j].startswith("--"):
                    if j + 1 < len(toks):
                        inner.append(toks[j + 1])
                    return len(toks), inner
                j += 1
            return i, inner
        if n == "eval":
            inner.append(" ".join(toks[i + 1:]))
            return len(toks), inner
        return i, inner
    return i, inner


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


LOESCH_RE = re.compile(
    r"(?ix)(^|[\s;&|(])(rm\s+(-[a-z]*[rf][a-z]*\s|--recursive|--force)|git\s+(push|reset\s+--hard|clean\b|"
    r"checkout\s+--\s|restore\b|branch\s+-D|stash\s+(drop|clear))|docker\s+(rm|rmi|system\s+prune|volume\s+(rm|prune)|"
    r"image\s+prune|compose\s+down\s+.*-v)|dropdb\b|shred\b|mkfs|dd\s+if=|truncate\s+-s)|"
    r"\b(drop\s+(table|database|schema)|truncate\s+table|delete\s+from)\b")


class Analyse:
    def __init__(self):
        self.ziele = []        # [(host, port, herkunft)]
        self.netz = False      # ein Netzwerkzeug kommt vor


def analysiere(befehl, scope, basis, rolle="", tiefe=0, erg=None):
    """Zerlegt den Befehl, sperrt Last-, Dritt- und Zerstörungswerkzeuge sofort und sammelt alle Ziele."""
    erg = erg or Analyse()
    if tiefe > 4:
        raise Gesperrt("Zu tief verschachtelter Befehl – bitte einfacher schreiben.")
    if rolle == "angreifer" and LOESCH_RE.search(befehl):
        raise Gesperrt("Löschen, Zurücksetzen und Pushen sind für den Angreifer verboten (nur nachweisen, nichts "
                       "zerstören).")
    variablen = {}
    vorher = None
    rest, einschuebe = ersetze_einschuebe(befehl)
    for text in einschuebe:
        analysiere(text, scope, basis, rolle, tiefe + 1, erg)
    for toks, aus_pipe, umleitungen in segmente(rest):
        if rolle == "angreifer":
            for op, ziel in umleitungen:
                if op.startswith(">") or op.startswith("&>"):
                    pruefe_schreibpfad(ziel, basis, "angreifer")
        toks = [ersetze(t, variablen) for t in toks]
        start, inner = befehlsstart(toks, variablen)
        for text in inner:
            analysiere(text, scope, basis, rolle, tiefe + 1, erg)
        if start >= len(toks):
            vorher = toks
            continue
        werkzeug = name_von(toks[start])
        args = toks[start + 1:]
        if rolle == "angreifer" and werkzeug == "tee":
            for a in args:
                if not a.startswith("-"):
                    pruefe_schreibpfad(a, basis, "angreifer")
        if werkzeug in DOS_WERKZEUGE:
            raise Gesperrt("„%s“ ist ein Last- bzw. Überlastungswerkzeug. Lastangriffe (DoS) sind im Angriff immer "
                           "verboten, auch gegen localhost." % werkzeug)
        if werkzeug in DRITTE_WERKZEUGE:
            raise Gesperrt("„%s“ fragt fremde Dienste nach dem Ziel ab (Daten an Dritte) – verboten." % werkzeug)
        if werkzeug in INTERPRETER or (werkzeug in SHELLS and rolle == "angreifer"):
            code = [args[k + 1] for k, a in enumerate(args[:-1]) if a in ("-c", "-e", "-r", "--eval", "-E", "-p")]
            datei = next((a for a in args if not a.startswith("-")), None) if not code else None
            if datei and rolle == "angreifer":
                pfad = datei if os.path.isabs(datei) else os.path.join(basis, datei)
                if os.path.isfile(pfad):
                    try:
                        with open(pfad, encoding="utf-8", errors="replace") as fh:
                            inhalt = fh.read(1_000_000)
                    except OSError:
                        inhalt = ""
                    if werkzeug in SHELLS:
                        analysiere(inhalt, scope, basis, rolle, tiefe + 1, erg)
                    else:
                        code.append(inhalt)
            for c in code:
                treffer = ziele_aus_text(c)
                for h, p in treffer:
                    erg.ziele.append((h, p, werkzeug + " (Code)"))
                if treffer or re.search(r"requests|urllib|http\.client|socket|fetch\(|axios|httpx|aiohttp|LWP|"
                                        r"Net::HTTP|curl_", c):
                    erg.netz = True
                    pruefe_schleifen(c, scope)
            vorher = toks
            continue
        if not (ist_netzwerkzeug(werkzeug) or werkzeug in POSITION_IST_ZIEL):
            vorher = toks
            continue
        if werkzeug == "openssl" and (not args or args[0] not in ("s_client", "s_time")):
            vorher = toks
            continue
        erg.netz = True
        for t in toks[:start]:                   # Proxy-Variablen, docker --add-host, Container-Umgebung
            for h, p in ziele_aus_text(t):
                erg.ziele.append((h, p, t))
        erg.ziele += pruefe_werkzeug(werkzeug, args, scope, basis)
        if aus_pipe and vorher and werkzeug in STDIN_ZIELE:
            if name_von(vorher[0]) == "cat":
                for d in vorher[1:]:
                    if not d.startswith("-"):
                        for h, p in ziele_aus_datei(d, basis):
                            erg.ziele.append((h, p, "cat " + d))
            for t in vorher[1:]:
                for h, p in ziele_aus_text(t):
                    erg.ziele.append((h, p, t))
                z = sieht_aus_wie_ziel(t, False, werkzeug)
                if z:
                    erg.ziele.append((z[0], z[1], t))
        vorher = toks
    if tiefe == 0 and erg.netz:
        pruefe_schleifen(befehl, scope)
    return erg


def pruefe_befehl(befehl, scope, basis, rolle=""):
    """Prüft einen Befehl vollständig gegen den Scope. Gibt die geprüften Ziele zurück oder wirft Gesperrt."""
    erg = analysiere(befehl, scope, basis, rolle)
    for h, p, herkunft in erg.ziele:
        pruefe_ziel(h, p, scope, herkunft)
    return erg.ziele


def pruefe_schleifen(text, scope):
    grenze = erlaubt(scope, "max_schleife", 200)
    parallel = erlaubt(scope, "max_parallel", 10)
    if re.search(r"\bwhile\s+(true|:|\[\s*1\s*\]|1\b|True\b)|\buntil\s+false\b|\bfor\s*\(\s*;\s*;\s*\)|"
                 r"\bwhile\s*\(\s*(1|true)\s*\)|\bitertools\.count\b|\bsetInterval\s*\(|\byes\s*\|", text):
        raise Gesperrt("Endlosschleife mit Netzwerkzugriff = Lastangriff – verboten. Höchstens %s Wiederholungen "
                       "(erlaubt.max_schleife)." % grenze)
    zahlen = [int(b) - int(a) for a, b in re.findall(r"\{(\d+)\.\.(\d+)", text)]
    zahlen += [int(x) for x in re.findall(r"\bseq\s+(?:-\S+\s+)*(?:\d+\s+){0,2}(\d+)", text)]
    zahlen += [int(x) for x in re.findall(r"\brange\(\s*(?:\d+\s*,\s*)?(\d+)", text)]
    zahlen += [int(x) for x in re.findall(r"\bArray\(\s*(\d+)\s*\)", text)]
    if zahlen and max(zahlen) > grenze:
        raise Gesperrt("Schleife mit %s Wiederholungen liegt über der Grenze von %s (erlaubt.max_schleife) – "
                       "Lastangriffe sind verboten." % (max(zahlen), grenze))
    for x in re.findall(r"(?:\s-P\s*|\s--max-procs[ =]|\s-j\s*|\s--jobs[ =])(\d+)", " " + text):
        if int(x) > parallel:
            raise Gesperrt("%s parallele Aufrufe liegen über erlaubt.max_parallel = %s." % (x, parallel))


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


def pruefe_schreibpfad(pfad, basis, rolle):
    pfad = str(pfad or "")
    if pfad in ("/dev/null", "/dev/stdout", "/dev/stderr", "") or pfad.startswith(("&", "/dev/fd/")) or pfad.isdigit():
        return
    erlaubt_rel = {"angreifer": "docs/angriff", "sicherheitspruefer": "docs/sicherheit"}[rolle]
    p = pfad if os.path.isabs(pfad) else os.path.join(basis, pfad)
    real = os.path.realpath(p)
    ziel = os.path.realpath(os.path.join(basis, erlaubt_rel))
    if real == ziel or real.startswith(ziel + os.sep):
        return
    projekt = os.path.realpath(basis)
    if rolle == "angreifer" and not (real == projekt or real.startswith(projekt + os.sep)):
        for t in {os.path.realpath(d) for d in ("/tmp", os.environ.get("TMPDIR") or "/tmp")}:
            if real.startswith(t + os.sep):
                return
    raise Gesperrt("Der %s schreibt nur in %s/ (nicht: %s)." % (
        "Angreifer" if rolle == "angreifer" else "Sicherheitsprüfer", erlaubt_rel, pfad))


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
