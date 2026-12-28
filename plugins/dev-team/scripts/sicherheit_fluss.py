"""Sicherheits-Schranke: Wert aus der Anfrage, der ein paar Zeilen später an gefährlicher Stelle landet (seit 4.4.2).

Anlass (28.12.2026): 60 fremde Beispiele, 12 von 30 Lücken blieben still, meist weil Quelle und Ziel in verschiedenen
Zeilen stehen. Einfach gehalten: Quelle merken, im selben Abschnitt nach dem Ziel suchen, bekannte Schutzwörter dazwischen
gelten als Schutz. Darum immer nur Warnung; rot ist nur, was in einer Zeile eindeutig ist (PHP, Workflow-Befehl).
"""
import re

WEITE = 30      # so viele Zeilen nach der Quelle wird gesucht
_ANFRAGE = {
    "py": r"\brequest\.(?:args|form|GET|POST|query_params|path_params|json|get_json|values|files|data|headers|cookies)\b|\bawait\s+request\.(?:json|form)\(",
    "js": r"\b(?:req|request|ctx|c\.req)\.(?:query|params?|body|headers?|cookies)\b|\bsearchParams\.get\(|\bawait\s+(?:req|request)\.(?:json|formData)\(|\blocation\.(?:search|hash)\b",
    "php": r"\$_(?:GET|POST|REQUEST|COOKIE|FILES)\b(?![^;]*tmp_name)",
}
_ZUWEISUNG = {
    "py": r"^\s*(\w+)(?:\s*:\s*[\w\[\], |]+)?\s*=(?!=)\s*(.+)",
    "js": r"^\s*(?:const|let|var)\s+(\w+|\{[^}]*\}|\[[^\]]*\])(?:\s*:\s*[\w<>\[\], |]+)?\s*=(?!=)\s*(.+)",
    "php": r"^\s*(\$\w+)\s*=(?!=)\s*(.+)",
}
_ZAHL = re.compile(r"^(?:await\s+)?(?:int|float|bool|uuid\.UUID|UUID|Number|parseInt|parseFloat|intval|floatval|Boolean)\s*\(|^\((?:int|float|bool)\)")
_UMGEFORMT = re.compile(r"(?i)escape|quote|encodeURI|htmlspecialchars|sanitize|basename|secure_filename|maskier")
_ROUTE = re.compile(r"^\s*@\w+(?:\.\w+)*\.(?:get|post|put|patch|delete|route|api_route|websocket)\s*\(")
# FastAPI: eigene Klasse als Parameter (auftrag: Auftrag) hält ebenfalls Werte aus der Anfrage
_KLASSENWERT = re.compile(r"(\w+)\s*:\s*(?!Request\b|Response\b|Session\b|AsyncSession\b|BackgroundTasks\b|UploadFile\b|Annotated\b|Optional\b|HTTP\w*\b)[A-Z]\w+\s*(?=[,)]|=\s*Body)")
_TEXTWERT = re.compile(r"(\w+)\s*:\s*(?:str|Optional\[str\]|str\s*\|\s*None|Annotated\[str)\b")

_SQLTEIL = r"(?:\b(?:SELECT\b[^\n]*\bFROM|WHERE|AND|OR|LIKE|ILIKE|ORDER\s+BY|VALUES|SET)\b|=\s*')"

# Art -> (Name, Ziel je Sprache, Schutz irgendwo zwischen Quelle und Ziel bzw. in der Zielzeile)
ZIELE = [
    ("Pfad aus der Anfrage beim Datei-Zugriff (Path Traversal)", {
        "py": r"\b(?:open|send_file|FileResponse|Path|os\.path\.join|os\.remove|os\.unlink|shutil\.\w+)\s*\([^\n]*{v}|/\s*{v}\b(?![\"'])",
        "js": r"\b(?:path\.(?:join|resolve)|readFile(?:Sync)?|createReadStream|writeFile(?:Sync)?|unlink(?:Sync)?|sendFile|download)\s*\([^\n]*{v}",
        "php": r"\b(?:readfile|file_get_contents|file_put_contents|fopen|unlink|file|move_uploaded_file)\s*\([^\n]*{v}|\b(?:include|require)(?:_once)?\b[^\n]*{v}",
    }, r"secure_filename|safe_join|basename|send_from_directory|is_relative_to|commonpath|realpath|relative\(|starts_?with|uuid|isalnum|isdigit|fullmatch|\.match\(|\.test\(|preg_match|in_array|includes\(|\.has\(|\bin\s+[A-Z_]{3,}|\bext(?:name|ension)?\b"),
    ("Adresse aus der Anfrage wird abgerufen oder angesprungen (SSRF, Open Redirect)", {
        "py": r"\b(?:requests\.\w+|httpx\.\w+|urlopen|urlretrieve|\w*(?:client|session)\.(?:get|post)|redirect|RedirectResponse)\s*\(\s*(?:url\s*=\s*)?{v}\s*[,)]",
        "js": r"(?:(?<![\w.$])fetch|\baxios(?:\.\w+)?|\bgot(?:\.\w+)?|(?<![\w$])redirect)\s*\(\s*(?:\d+\s*,\s*)?{v}\s*[,)]",
        "php": r"\b(?:file_get_contents|curl_init|fopen)\s*\(\s*{v}|CURLOPT_URL\s*,\s*{v}|(?i:header)\s*\(\s*[\"'](?i:location)[^\n]*{v}",
    }, r"(?i)allow|erlaub|whitelist|hostname|urlparse|urlsplit|parse_url|netloc|new\s+URL\(|starts_?with|is_private|getaddrinfo|in_array|includes\(|\.has\(|pruef|check|valid|is_?safe"),
    ("Wert aus der Anfrage im Systembefehl (Command-Injection)", {
        "py": r"\b(?:os\.system|os\.popen|subprocess\.\w+)\s*\(\s*(?:f[\"'][^\n]*\{{\s*|[^\[\n]*\+\s*){v}",
        "js": r"\bexec(?:Sync)?\s*\([^\n]*{v}",
        "php": r"\b(?:exec|shell_exec|system|passthru|popen|proc_open)\s*\([^\n]*{v}",
    }, r"shlex|escapeshell|fullmatch|\.test\(|preg_match|isalnum|in_array|includes\("),
    ("Wert aus der Anfrage in einer SQL-Abfrage (SQL-Injection)", {
        "py": r"[\"'][^\n]*" + _SQLTEIL + r"[^\n?]*(?:\{{\s*{v}\s*\}}|[\"']\s*\+\s*{v}|[\"']\s*%\s*\(?\s*{v}|\.format\([^\n]*{v})",
        "js": r"[\"'`][^\n]*" + _SQLTEIL + r"[^\n]*(?:\$\{{\s*{v}\s*\}}|[\"']\s*\+\s*{v})",
        "php": _SQLTEIL + r"[^\n]*{v}",
    }, r"(?i)real_escape|->quote\(|escapeLiteral|escapeIdentifier|in_array|includes\(|\.has\(|\bin\s+[A-Z_]{3,}|\bnot\s+in\s+[A-Z(\[{]"),
    ("Wert aus der Anfrage in einen Textblock eingesetzt (SQL-Injection oder XSS)", {
        "py": r"^\s*(?:[^\n]*)(?:\"\"\"|''')\s*(?:%\s*\(?|\.format\()[^\n]*{v}",
        "js": r"(?!)", "php": r"(?!)",
    }, r"(?i)escape|sanitize|maskier|quote\("),
    ("Wert aus der Anfrage ungeschützt in der Seite (XSS)", {
        "py": r"\bf[\"']{{1,3}}[^\n]*<[^\n]*\{{\s*{v}\s*\}}|<[^\n]*[\"']\s*\+\s*{v}\b",
        "js": r"<[^\n]*\$\{{\s*{v}\s*\}}|<[^\n]*[\"']\s*\+\s*{v}\b",
        "php": r"(?:\becho\b|<\?=|\bprint\b)[^\n;]*{v}",
    }, r"(?i)escape|htmlspecialchars|htmlentities|htmlsafe|sanitize|DOMPurify|maskier|encodeURI|strip_tags|\besc\w*\(|number_format"),
]
_PHP_SQL = r"(?:SELECT\b[^;]*?\bFROM\b[^;]*?\b(?:WHERE|HAVING|LIMIT|JOIN|(?:ORDER|GROUP)\s+BY)\b|INSERT\s+INTO\b|UPDATE\s+\S+\s+SET\b|DELETE\s+FROM\b)"
_PHP_NAME = r"(?!\w*(?:table|tabelle|prefix|wpdb|this|spalte|column|platzhalter|placeholders|felder|sort|order|where)\w*\b)\w+"
PHP_ROT = [
    ("SQL aus zusammengesetztem Text (SQL-Injection)",
     re.compile(r"(?i)\"\s*" + _PHP_SQL + r"[^\"]*(?:\"\s*\.\s*\$|\{?\$)" + _PHP_NAME + r"|'\s*" + _PHP_SQL + r"(?:[^']|\\')*'\s*\.\s*\$" + _PHP_NAME),
     re.compile(r"(?i)\bintval\(|\(int\)|->quote\(|real_escape_string|->prepare\(\s*[\"'][^\"']*%[sd]")),
    ("Wert aus der Anfrage ungeschützt in der Seite (XSS)",
     re.compile(r"(?:\becho\b|<\?=|\bprint\b)[^;?]*\$_(?:GET|POST|REQUEST|COOKIE)\b"),
     re.compile(r"(?i)htmlspecialchars|htmlentities|\bintval\(|\(int\)|urlencode|json_encode|\besc\w*\(|\be\(|isset\([^)]*\)\s*\?\s*[\"']|===?")),
]
_PHP_AUSGABE = re.compile(r"(?:<\?=|\becho\b)\s*(?:nl2br\(\s*|trim\(\s*)?\$\w+(?:\[\s*[\"']|->)\w+[\"']?\]?\s*\)?\s*(?:;|\?>|\.)")
_PHP_UPLOAD = re.compile(r"\$_FILES\s*\[[^\]]+\]\s*\[\s*[\"']name[\"']\s*\]")
_SPRACHE = {".py": "py", ".js": "js", ".jsx": "js", ".ts": "js", ".tsx": "js", ".mjs": "js", ".cjs": "js", ".php": "php"}


def _sprache(pfad):
    m = re.search(r"\.\w+$", pfad.lower())
    return _SPRACHE.get(m.group(0)) if m else None


def _quellen(zeilen, sprache):
    """-> [(Zeile, Name)] aller Variablen, die einen Text aus der Anfrage halten."""
    aus = []
    anfrage, zuweisung = re.compile(_ANFRAGE[sprache]), re.compile(_ZUWEISUNG[sprache])
    for i, z in enumerate(zeilen):
        if len(z) > 1000:
            continue
        m = zuweisung.match(z)
        if m and anfrage.search(m.group(2)) and not _ZAHL.match(m.group(2).strip()):
            namen = re.findall(r"(?:\w+\s*:\s*)?(\w+)(?:\s*=[^,}]*)?\s*(?:[,}\]]|$)", m.group(1).strip("{[ ")) if m.group(1)[0] in "{[" else [m.group(1)]
            aus += [(i, n) for n in namen]
        if sprache == "py" and _ROUTE.match(z):       # FastAPI/Flask: Textwerte in der Funktionszeile
            kopf = ""
            for k in range(i + 1, min(i + 14, len(zeilen))):
                kopf += zeilen[k] + "\n"
                if re.search(r"\)\s*(?:->[^:]*)?:\s*$", zeilen[k]):
                    if re.search(r"\bdef\b", kopf):
                        aus += [(k, n) for n in _TEXTWERT.findall(kopf) + _KLASSENWERT.findall(kopf)]
                        aus += [(k, n) for n in re.findall(r"<(?:string:|path:)?(\w+)>", z)]
                    break
    return aus


def _abschnitt(zeilen, start, sprache):
    """Index hinter dem Abschnitt: höchstens WEITE Zeilen, bei Python bis zur nächsten Funktion auf gleicher Ebene."""
    bis = min(len(zeilen), start + 1 + WEITE)
    for k in range(start + 1, bis):
        if sprache == "py" and re.match(r"(?:async\s+)?def |@|class ", zeilen[k]):
            return k
        if sprache == "js" and re.match(r"(?:app|router)\.\w+\(|(?:export\s+)?(?:async\s+)?function\b|\}\);?\s*$", zeilen[k]):
            return k
    return bis


def _weiter(zeilen, sprache, quellen):
    """Ein Schritt weiter: Text, in den ein solcher Wert eingesetzt wird, gilt selbst als Quelle."""
    aus, zuweisung = list(quellen), re.compile(_ZUWEISUNG[sprache])
    for start, name in quellen:
        for k in range(start + 1, _abschnitt(zeilen, start, sprache)):
            m = zuweisung.match(zeilen[k]) if len(zeilen[k]) <= 1000 else None
            if m and re.match(r"\$?\w+$", m.group(1)) and re.search(r"[\"'`]", m.group(2)) \
                    and re.search(r"(?:\{\s*|\+\s*|%\s*\(?|\.\s*|\$\{\s*)" + re.escape(name) + r"\b", m.group(2)) \
                    and not _UMGEFORMT.search(m.group(2)) and (k, m.group(1)) not in aus:
                aus.append((k, m.group(1)))
    return aus[:200]


def _fluss(zeilen, sprache):
    for start, name in _weiter(zeilen, sprache, _quellen(zeilen, sprache)):
        v = (re.escape(name) + r"\b") if name.startswith("$") else r"\b" + re.escape(name) + r"\b(?:\??\.(?!get\b|filename\b)\w+\b(?!\())?"
        bis = _abschnitt(zeilen, start, sprache)
        for titel, ziele, schutz in ZIELE:
            ziel = re.compile(ziele[sprache].replace("{v}", v).replace("{{", "{").replace("}}", "}"))
            for k in range(start + 1, bis):
                z = zeilen[k]
                if len(z) > 1000 or not ziel.search(z):
                    continue
                if not re.search(schutz, "\n".join(x for x in zeilen[start:min(bis, k + 5)] if not re.match(r"\s*(?:async\s+)?def ", x))):
                    yield start, k, titel, False
                break


def _workflow(zeilen, fremdtext):
    """Fremder Text in einem mehrzeiligen run-Block."""
    tiefe = None
    for k, z in enumerate(zeilen):
        if not z.strip():
            continue
        einzug = len(z) - len(z.lstrip())
        if tiefe is not None and einzug <= tiefe:
            tiefe = None
        m = re.match(r"(\s*(?:-\s+)?)run\s*:\s*[|>]", z)
        if m:
            tiefe = len(m.group(1))
        elif tiefe is not None and re.search(fremdtext, z):
            yield k, k, "Fremder Text direkt im Workflow-Befehl (Command-Injection)", True


def _php(zeilen):
    zahl, sonst = set(), set()      # Variablen, die überall nur eine Zahl zugewiesen bekommen
    for z in zeilen:
        for m in re.finditer(r"(\$\w+)\s*=(?!=)\s*(\(int\)|\(float\)|intval\(|floatval\()?", z[:1000]):
            (zahl if m.group(2) else sonst).add(m.group(1))
        if re.search(r"\bfunction\b|\bfn\b|\bforeach\b|\blist\(", z[:1000]):
            sonst.update(re.findall(r"\$\w+", z[:1000]))
    zahl -= sonst
    for k, z in enumerate(zeilen):
        if len(z) > 1000 or re.match(r"\s*(?://|#|\*|/\*)", z):
            continue
        for titel, muster, schutz in PHP_ROT:
            ohne = re.sub(r"\b(?:md5|sha1|hash|count|strlen|floatval|number_format|bin2hex|base64_encode)"
                          r"\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)", "0", z)
            offen = re.sub(r"\$\w+", lambda m: "0" if m.group(0) in zahl else m.group(0), ohne)
            if muster.search(offen) and not schutz.search(z):
                yield k, k, titel, True
        if _PHP_AUSGABE.search(z):
            yield k, k, "Wert aus Daten ohne htmlspecialchars in der Seite (XSS)", False
        if _PHP_UPLOAD.search(z) and "=" in z and not re.search(r"(?i)basename|pathinfo|preg_|htmlspecialchars|empty\(|isset\(|===?|strlen|\bif\b", z):
            yield k, k, "Dateiname des Absenders als Speicherpfad (eigenen Namen vergeben)", False


def stellen(pfad, zeilen, fremdtext):
    """-> [(Quellzeile, Zielzeile, Titel, rot?)], jede Zielzeile je Titel einmal."""
    sprache, funde, gesehen = _sprache(pfad), [], set()
    if sprache:
        funde += _fluss(zeilen, sprache)
    if sprache == "php":
        funde += _php(zeilen)
    if pfad.lower().endswith((".yml", ".yaml")):
        funde += _workflow(zeilen, fremdtext)
    aus = []
    for f in sorted(funde, key=lambda f: not f[3]):
        if (f[1], f[2]) not in gesehen:
            gesehen.add((f[1], f[2]))
            aus.append(f)
    return aus
