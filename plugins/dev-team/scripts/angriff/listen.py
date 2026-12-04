"""Scope-Sperre: Werkzeuglisten, Optionen und Muster (nur Daten, keine Logik)."""

import os
import re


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
