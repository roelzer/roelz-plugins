"""Zusatzmuster der Sicherheits-Schranke: Lücken, die KI-gebaute Web-Apps typisch mitbringen (seit 4.4.0).

Form wie GEFAEHRLICH in pruefe_sicherheit.py: (Name, Muster, Endungen, rot?). Rot nur, was fast sicher falsch ist.
Trefferquote und Fehlalarme: tests/test_sicherheit_korpus.py.
"""

_GEHEIM = r"\w*(?:SECRET|PASSW(?:OR)?D|PRIVATE_?KEY|SIGNING_?KEY|JWT_?KEY|SESSION_?KEY)\w*"

WEB_APPS = [
    ("ratbarer Ersatzwert für ein Geheimnis (fehlt die Einstellung, gilt ein Wert, den jeder lesen kann)",
     r"(?i)\benv\." + _GEHEIM + r"\s*(?:\|\||\?\?)\s*[\"'`][^\"'`]+[\"'`]|"
     r"(?:getenv|environ\.get)\(\s*[\"']" + _GEHEIM + r"[\"']\s*,\s*[\"'][^\"']+[\"']",
     "js py", True),
    ("Schlüssel einer KI-Schnittstelle im Browser (jeder Besucher kann ihn auslesen)",
     r"dangerouslyAllowBrowser\s*:\s*true", "js", True),
    ("Fremder Text direkt im Workflow-Befehl (Command-Injection)",
     r"^\s*(?:-\s*)?run\s*:.*\$\{\{\s*github\.(?:head_ref|event\.(?:issue|pull_request|comment|review|discussion)\."
     r"(?:title|body|head\.ref))", "yml", True),
    ("Adresse aus der Anfrage wird abgerufen oder angesprungen (SSRF, Open Redirect)",
     r"\b(?:fetch|redirect)\s*\(\s*(?:c\.req\.(?:query|param|header)\(|(?:\w+\.)?searchParams\.get\()", "js", True),
    ("Workflow mit pull_request_target (fremder Code kann Schreibrechte bekommen)",
     r"^(?!\s*#).*\bpull_request_target\b", "yml", False),
    ("Datenbank-Regel lässt jeden lesen oder schreiben",
     r"(?i)\bdisable\s+row\s+level\s+security\b|\b(?:using|with\s+check)\s*\(\s*true\s*\)|"
     r"\ballow\s+[\w\s,]+:\s*if\s+true\b", "sql rules", False),
    ("SQL mit eingesetztem Tabellennamen (nur aus fester Liste erlauben)",
     r"(?i)`\s*SELECT\b[^`]*\bFROM\s+\$\{|\bf[\"']\s*SELECT\b[^\"']*\bFROM\s+\{", "js py", False),
    ("CORS spiegelt jede Herkunft oder ist ganz offen",
     r"(?i)Access-Control-Allow-Origin[\"']?\s*[:,]\s*(?:\w+\.)*(?:headers\.origin|header(?:s\.get)?\([\"']origin[\"']\))|"
     r"\bcors\(\s*\)|\bcors\(\s*\{[^}]*\borigin\s*:\s*true\b", "js", False),
    ("Sitzungs-Cookie ohne Schutz (HttpOnly/Secure abgeschaltet)",
     r"(?i)\bhttpOnly\s*[:=]\s*false\b|\bsecure\s*[:=]\s*false\b|\bSESSION_COOKIE_(?:SECURE|HTTPONLY)\s*=\s*False\b",
     "js py", False),
    ("Nachricht an jede fremde Seite (postMessage mit Stern)", r"\.postMessage\s*\(.*,\s*[\"']\*[\"']", "js", False),
    ("Archiv ungeprüft entpackt (Dateien außerhalb des Zielordners, Zip-Bombe)",
     r"\.extractall\s*\((?!.*filter\s*=\s*[\"']data)", "py", False),
    ("Desktop-Fenster mit vollem Systemzugriff für Webinhalte",
     r"\bnodeIntegration\s*:\s*true|\bcontextIsolation\s*:\s*false|\bwebSecurity\s*:\s*false", "js", False),
    ("Schutz gegen gefälschte Formulare oder fremde Hostnamen abgeschaltet",
     r"@csrf_exempt\b|\bALLOWED_HOSTS\s*=\s*\[\s*[\"']\*", "py", False),
    ("Dateiname des Absenders als Speicherpfad (eigenen Namen vergeben)",
     r"os\.path\.join\((?!.*secure_filename)[^)]*\.filename\b|\bpath\.join\([^)]*\.originalname\b", "js py", False),
    ("Passwort im Protokoll",
     r"(?i)\b(?:console\.\w+|log(?:ger|ging)?\.\w+|print)\s*\(.*[,{(+]\s*(?:\w+\.)*(?:password|passwort|passwd|kennwort)\s*[,)}]",
     "js py", False),
    ("Passwort im Klartext verglichen",
     r"(?i)(?:===?|!==?)\s*(?:user|nutzer|benutzer|konto|account|row|zeile)\.(?:password|passwort|passwd)\b", "js py", False),
    ("Anmeldedaten im Browser-Speicher",
     r"(?i)(?:local|session)Storage\.setItem\s*\(\s*[\"'`]token[\"'`]", "js", False),
    ("XML mit externen Verweisen (XXE)", r"resolve_entities\s*=\s*True|\bnoent\s*:\s*true", "js py", False),
    ("exec führt Text als Code aus", r"(?<![.\w])exec\s*\(\s*(?![\"')])", "py", False),
]
ENDUNGEN = {"yml": (".yml", ".yaml"), "sql": (".sql",), "rules": (".rules",)}
