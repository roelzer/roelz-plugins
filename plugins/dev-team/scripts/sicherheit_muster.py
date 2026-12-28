"""Zusatzmuster der Sicherheits-Schranke: Lücken, die KI-gebaute Web-Apps typisch mitbringen (seit 4.4.0).

Form wie GEFAEHRLICH in pruefe_sicherheit.py: (Name, Muster, Endungen, rot?). Rot nur, was fast sicher falsch ist.
MEHRZEILIG: (Name, Muster, Endungen) über mehrere Zeilen, immer Warnung. Kommentarzeilen zählen nicht (KOMMENTAR).
Trefferquote und Fehlalarme: tests/test_sicherheit_korpus.py.
"""
import re

KOMMENTAR = re.compile(r"^\s*(?://|#(?!!\[)|/?\*|<!--|--\s)")

# Der Name muss auf das Geheimnis enden: JWT_SECRET ja, PASSWORD_MIN_LENGTH und SECRET_NAME nein
_GEHEIM = r"\w*(?:SECRET(?:_?KEY)?|PASSW(?:OR)?D|PASSWORT|(?:PRIVATE|SIGNING|JWT|SESSION|ENCRYPTION|API|ACCESS|MASTER)_?KEY|" \
          r"(?:AUTH|ACCESS|REFRESH|API|ADMIN|BOT|SESSION)_?TOKEN)"
_ENV = r"(?:\benv\.{g}\b|\benv\[\s*[\"']{g}[\"']\s*\])".format(g=_GEHEIM)
_WERT = r"[\"'`][^\"'`]+[\"'`]"
# Wert direkt aus der Anfrage (Hono, Workers, Express, Next)
_ANFRAGE = r"(?:c\.req\.(?:query|param|header)\(\s*[\"'`][^)]*\)|(?:[\w.]+\.)?searchParams\.get\(\s*[\"'`][^)]*\)|" \
           r"(?:ctx\.)?(?:req|request)\.(?:query|params|body)(?:\.\w+|\[[^\]]+\]))"
_FREMDTEXT = r"\$\{\{\s*github\.(?:head_ref|event\.(?:issue|pull_request|comment|review|discussion)\.(?:title|body|head\.ref))"
_OFFEN = r"(?:true|1\s*=\s*1)"
_PW = r"(?:password|passwort|passwd|kennwort)"

WEB_APPS = [
    ("ratbarer Ersatzwert für ein Geheimnis (fehlt die Einstellung, gilt ein Wert, den jeder lesen kann)",
     r"(?i)" + _ENV + r"\s*(?:\|\||\?\?)\s*" + _WERT + r"|(?:getenv|environ\.get|\benv\.get)\(\s*[\"']" + _GEHEIM +
     r"[\"']\s*(?:,\s*|\)\s*or\s+)" + _WERT, "js py", True),
    ("festes Geheimnis für Sitzungen oder Anmeldung im Code (jeder mit dem Code kann sich als jeder ausgeben)",
     r"(?:\bSECRET_KEY|\bsecret_key)[\"']?\s*\]?\s*[:=]\s*(?![\"'`][A-Z][A-Z0-9_]*[\"'`])" + _WERT +
     r"|\bsession\(\s*\{[^}]*\bsecret\s*:\s*" + _WERT, "js py", True),
    ("festes Geheimnis im Code (prüfen, ob es ein echter Wert ist)",
     r"(?i:\b(?:JWT|SESSION|COOKIE|AUTH|TOKEN)_?SECRET(?:_KEY)?)[\"']?\s*\]?\s*[:=]\s*(?![\"'`][A-Z][A-Z0-9_]*[\"'`])" + _WERT, "js py", False),
    ("Schlüssel einer KI-Schnittstelle im Browser (jeder Besucher kann ihn auslesen)",
     r"^(?!.*//.*dangerouslyAllowBrowser).*\bdangerouslyAllowBrowser\s*:\s*true", "js", True),
    ("Fremder Text direkt im Workflow-Befehl (Command-Injection)",
     r"^\s*(?:-\s*)?run\s*:.*" + _FREMDTEXT, "yml", True),
    ("Adresse aus der Anfrage wird abgerufen oder angesprungen (SSRF, Open Redirect)",
     r"(?:(?<![\w.$])fetch|(?<![\w$])redirect)\s*\(\s*(?:new\s+URL\(\s*)?" + _ANFRAGE + r"\s*(?:as\s+string\s*)?[!]?\s*[,)]", "js", True),
    ("Adresse mit Teilen aus der Anfrage (SSRF, Open Redirect)",
     r"(?:(?<![\w.$])fetch|(?<![\w$])redirect|\baxios(?:\.\w+)?)\s*\((?!\s*[\"'`]https?://[\w.-]+/)(?!\s*[\"'`]/[\w-])[^;?]*?" + _ANFRAGE + r"(?!\s*\?[^?.])", "js", False),
    ("Weiterleitung auf Adresse aus der Anfrage (Open Redirect)",
     r"\bRedirectResponse\s*\(\s*(?:url\s*=\s*)?request\.(?:query_params|path_params|headers)", "py", True),
    ("Fremder Text in einem Workflow-Befehl (über eine Umgebungsvariable übergeben)",
     r"^(?!\s*(?:-\s*)?[\w-]+\s*:\s*[\"']?\$\{\{[^}]*\}\}[\"']?\s*$)(?!\s*(?:-\s*)?(?:if|name|run-name|group|concurrency)\s*:).*" + _FREMDTEXT, "yml", False),
    ("Workflow mit pull_request_target (fremder Code kann Schreibrechte bekommen)",
     r"\bpull_request_target\b", "yml", False),
    ("Datenbank-Regel lässt jeden lesen oder schreiben",
     r"(?i)\bdisable\s+row\s+level\s+security\b|\b(?:using|with\s+check)\s*\(\s*\(*\s*" + _OFFEN + r"\s*\)|"
     r"\ballow\s+[\w\s,]+(?::\s*if\s+true\b|;)|\bgrant\s+(?=.*\b(?:all|insert|update|delete)\b).*\bto\s+(?:[\w\s]+,\s*)?(?:anon|public)\b|\"\.(?:read|write)\"\s*:\s*(?:true|\"true\")",
     "sql rules", False),
    ("SQL mit eingesetztem Tabellennamen (nur aus fester Liste erlauben)",
     r"(?i)`\s*SELECT\b[^`]*\bFROM\s+[\"\[]?\$\{|\bf[\"']{1,3}\s*SELECT\b[^\"']*\bFROM\s+\{|[\"']\s*(?-i:SELECT)\b[^\"']*\b(?-i:FROM)\s*[\"']\s*\+",
     "js py", False),
    ("CORS spiegelt jede Herkunft oder ist ganz offen",
     r"(?i)Access-Control-Allow-Origin[\"']?\s*\]?\s*[:,=]\s*(?:\w+\.)*(?:headers\.origin|header(?:s\.get)?\([\"']origin[\"']\)|get\([\"']origin[\"']\))|"
     r"(?<!\.)\bcors\(\s*\)|\bcors\(\s*\{[^}]*\borigin\s*:\s*(?:true\b|\(?\s*\w+\s*\)?\s*=>\s*\w+\s*[,}])|\bCORS\(\s*app\s*\)", "js py", False),
    ("Sitzungs-Cookie ohne Schutz (HttpOnly/Secure abgeschaltet)",
     r"(?i)\bhttp_?only[\"']?\s*[:=]\s*false\b|^(?!.*\b(?:smtp|mail|transport|port)\b).*\bsecure[\"']?\s*[:=]\s*false\b|"
     r"\b(?:SESSION|CSRF)_COOKIE_(?:SECURE|HTTPONLY)[\"']?\s*\]?\s*=\s*False\b", "js py", False),
    ("Nachricht an jede fremde Seite (postMessage mit Stern)",
     r"\.postMessage\s*\(.*,\s*(?:\{[^}]*targetOrigin\s*:\s*)?[\"'`]\*[\"'`]", "js", False),
    ("Archiv ungeprüft entpackt (Dateien außerhalb des Zielordners, Zip-Bombe)",
     r"\.extractall\s*\((?!.*filter\s*=)|\bunpack_archive\s*\((?!.*filter\s*=)", "py", False),
    ("Desktop-Fenster mit vollem Systemzugriff für Webinhalte",
     r"\bnodeIntegration\w*[\"']?\s*:\s*true|\bcontextIsolation[\"']?\s*:\s*false|\bwebSecurity[\"']?\s*:\s*false", "js", False),
    ("Schutz gegen gefälschte Formulare oder fremde Hostnamen abgeschaltet",
     r"@csrf_exempt\b|@csrf\.exempt\b|(?<!def )\bcsrf_exempt\(|\bALLOWED_HOSTS\s*=\s*[\[(]\s*[\"']\*|\bWTF_CSRF_ENABLED[\"']?\s*\]?\s*=\s*False", "py", False),
    ("Dateiname des Absenders als Speicherpfad (eigenen Namen vergeben)",
     r"^(?!.*(?:secure_filename|basename|uuid|\bsuffix\b|\bext(?:name)?\b)).*(?:(?:join|open|save|write_bytes|writeFile(?:Sync)?|Path|resolve)\s*\(|/\s*)"
     r"[^;]*\b(?:file|datei|upload|f|foto|bild|anhang)\w*\.(?:filename|originalname)\b(?!\s*(?:===?|!==?|\.(?:ends|starts)))", "js py", False),
    ("Passwort im Protokoll",
     r"(?i)\b(?:console\.\w+|log(?:ger|ging)?\.\w+|print)\s*\((?:[^\"'`]*|.*[,{(+]\s*|.*(?:\$?\{))\s*(?:[\w$]+\??\.)*" + _PW + r"\s*[,)}!]",
     "js py", False),
    ("Passwort im Klartext verglichen",
     r"(?i)^(?!.*\btypeof\b).*(?:===?|!==?)\s*(?:[\w$]+(?:\.|\[[\"']))+" + _PW + r"\b|\b(?:user|nutzer|benutzer|konto|account|row|zeile)(?:\.|\[[\"'])" + _PW +
     r"(?:[\"']\])?\s*(?:===?|!==?)(?!=)(?!\s*(?:[\"'`]|null\b|undefined\b|None\b))", "js py", False),
    ("Anmeldedaten im Browser-Speicher",
     r"(?i)(?:local|session)Storage(?:\.setItem\s*\(\s*[\"'`]|\.|\[[\"'])(?:session_?|id_?|bearer_?|user_?)?(?:token|jwt)[\"'`]?\]?\s*[,=](?!=)", "js", False),
    ("XML mit externen Verweisen (XXE)", r"resolve_entities\s*=\s*True|\bnoent\s*:\s*true|\bload_dtd\s*=\s*True", "js py", False),
    ("Debug-Modus", r"\buvicorn\.run\([^)]*\bdebug\s*=\s*True|\bFastAPI\([^)]*debug\s*=\s*True", "py", False),
    ("exec/eval führt Text als Code aus", r"(?<![.\w])exec\s*\(\s*(?!f?[\"')])", "py", False),
]
_NAH = r"(?:[^\n]*\n){0,8}?[^\n]*?"
MEHRZEILIG = [
    ("Adresse aus der Anfrage landet in einem Abruf oder einer Weiterleitung (SSRF, Open Redirect)",
     r"\b(?:const|let|var)\s+(\w+)\s*=\s*(?:await\s+)?" + _ANFRAGE + _NAH + r"(?:(?<![\w.$])fetch|(?<![\w$])redirect)\s*\(\s*\1\s*[,)]", "js"),
    ("Adresse aus der Anfrage landet in einem Abruf oder einer Weiterleitung (SSRF, Open Redirect)",
     r"\b(?:const|let|var)\s*\{\s*(\w+)\s*\}\s*=\s*(?:req|request|ctx)\.(?:query|params|body)\b" + _NAH +
     r"(?:(?<![\w.$])fetch|(?<![\w$])redirect|\baxios(?:\.\w+)?|\bgot)\s*\(\s*\1\s*[,)]", "js"),
    ("Adresse aus der Anfrage landet in einem Abruf oder einer Weiterleitung (SSRF, Open Redirect)",
     r"\b(\w+)\s*=\s*request\.(?:args|form|GET|POST|query_params|json)\b" + _NAH +
     r"\b(?:requests\.\w+|httpx\.\w+|urlopen|redirect|RedirectResponse)\s*\(\s*(?:url\s*=\s*)?\1\s*[,)]", "py"),
]
ENDUNGEN = {"yml": (".yml", ".yaml"), "sql": (".sql",), "rules": (".rules", "database.rules.json")}
# Mitkopierte Bibliotheken: Dateiname, Versionsangabe, erste Version ohne bekannte Lücke (osv.dev, Stand 28.12.2026)
_V = r"(\d+\.\d+\.\d+)"
KOPIEN = {
    "SheetJS": (r"xlsx\b.*", r"\.version\s*=\s*[\"']" + _V, "0.20.2"),
    "jsPDF": (r"jspdf\b.*", r"\.version\s*=\s*[\"']" + _V, "4.2.1"),
    "jQuery": (r"jquery(?:[-.]\d[\d.]*)?(?:\.slim)?(?:\.min)?\.js", r"jQuery (?:JavaScript Library )?v" + _V, "3.5.0"),
}
