"""Was wird in HTML oder SQL eingesetzt? Bewertet die Einsatzstellen statt nur das Muster (seit 4.4.1).

Anlass: In 17 echten Projekten waren alle roten XSS- und SQL-Treffer Fehlalarme, weil die Schranke nur die erste
Zeile sah. Stufen: 0 harmlos (Text, Zahl, maskiert), 1 ansehen, 2 fremder Wert ungeschützt. Im Zweifel 2.
"""
import re
import time

MASKE = re.compile(r"(?i)^(?!.*unescape)(?:[\w$]+\.)*(?:h|e|_?esc|esc_?html|\w*escape\w*|\w*sanitize\w*|\w*maskier\w*|encodeURI(?:Component)?)$")
ZAHL_RUF = re.compile(r"(?:^|\.)(?:Number|parseInt|parseFloat|Math\.\w+|toFixed|indexOf|getTime|getFullYear|has|includes)$")
DURCHREICHE = re.compile(r"(?:^|\.)(?:String|trim|to(?:Locale)?(?:Upper|Lower)Case|replace|replaceAll|slice|substring|substr|"
                         r"padStart|padEnd|concat|repeat|stringify|parse|toString|decodeURI(?:Component)?|unescape|join|filter|"
                         r"sort|reverse|reduce|get|getItem|getAttribute|text|json|at|pop|shift|find|querySelector|normalize)$")
ZAHL_FELD = re.compile(r"(?:\.|^)(?:index|idx|length|size|anzahl)$")
KENNUNG = re.compile(r"\.(?:id|nr)$")
# Kommt direkt vom Besucher: nie harmlos, egal an welcher Stelle
ANFRAGE = re.compile(r"\b(?:req|request|ctx|params|query|searchParams|location|event\.body)\s*(?:\.|\[|\()|\b(?:queryString|path)Parameters\b|\bargs\.get\(")
KONSTANTE = re.compile(r"^[A-ZÄÖÜ][A-ZÄÖÜ0-9_]+(?:\.\w+|\[[^\]]*\])*$")
NAME = re.compile(r"^[A-Za-z_$][\w$]*$")
PFAD = re.compile(r"^[A-Za-z_$][\w$]*(?:\??\.[\w$]+|\[[^\]]*\])*!?$")
MAX_LAENGE = 20_000
MAX_SEKUNDEN = 5       # je Datei; danach gilt jede weitere Stelle als ungeprüft (Stufe 2)


def ueberspringen(t, i):
    """Index hinter Zeichenkette, Vorlage, Kommentar oder regulärem Ausdruck ab i; sonst i."""
    c = t[i]
    if c in "\"'":
        i += 1
        while i < len(t) and t[i] != c and t[i] != "\n":
            i += 2 if t[i] == "\\" else 1
        return i + 1
    if c == "`":
        i += 1
        while i < len(t) and t[i] != "`":
            if t[i] == "\\":
                i += 2
            elif t.startswith("${", i):
                i = ende(t, i + 2, "}") + 1
            else:
                i += 1
        return i + 1
    if t.startswith("//", i):
        n = t.find("\n", i)
        return len(t) if n < 0 else n
    if t.startswith("/*", i):
        n = t.find("*/", i)
        return len(t) if n < 0 else n + 2
    if c == "/" and re.search(r"(?:^|[(,=:\[!&|?{;>]|\breturn)\s*$", t[max(0, i - 12):i]):
        m = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/\w*").match(t, i)
        return m.end() if m else i
    return i


def ende(t, i, stopp):
    """Index des ersten Zeichens aus stopp auf oberster Ebene (oder einer schließenden Klammer zu viel)."""
    tiefe = 0
    while i < len(t):
        n = ueberspringen(t, i)
        if n > i:
            i = n
            continue
        c = t[i]
        if tiefe == 0 and c in stopp:
            return i
        if c in "([{":
            tiefe += 1
        elif c in ")]}":
            if tiefe == 0:
                return i
            tiefe -= 1
        elif c == "\n" and tiefe == 0 and "\n" not in stopp and ";" in stopp:
            vor, nach = t[max(0, i - 200):i].rstrip()[-1:], t[i:i + 200].lstrip()[:1]
            if vor not in tuple("=+?:&|,.(>") and nach not in tuple("+?:&|.,)"):
                return i
        i += 1
    return len(t)


def teilen(t, zeichen):
    """An Operatoren der obersten Ebene teilen. zeichen: Liste wie ['||', '+']."""
    teile, start, i, tiefe = [], 0, 0, 0
    while i < len(t):
        n = ueberspringen(t, i)
        if n > i:
            i = n
            continue
        if t[i] in "([{":
            tiefe += 1
        elif t[i] in ")]}":
            tiefe -= 1
        elif tiefe == 0:
            z = next((z for z in zeichen if t.startswith(z, i)), None)
            if z and not (z == "?" and t[i + 1:i + 2] in ".?") and not (z == "?" and t[i - 1:i] == "?") \
                    and t[i:i + 2] not in ("=>", "++", "--"):
                teile.append(t[start:i])
                i += len(z)
                start = i
                continue
        i += 1
    return teile + [t[start:]]


def vorlage_einsaetze(t):
    """`…${a}…${b}…` -> [a, b]"""
    aus, i = [], 1
    while i < len(t) - 1:
        if t[i] == "\\":
            i += 2
        elif t.startswith("${", i):
            e = ende(t, i + 2, "}")
            aus.append(t[i + 2:e])
            i = e + 1
        else:
            i += 1
    return aus


def _rueckgaben(koerper):
    aus = []
    for m in re.finditer(r"\breturn\b(?!\s*[;}])", koerper):
        aus.append(koerper[m.end():ende(koerper, m.end(), ";")])
    return aus


def _pfeil(arg):
    """(x) => ausdruck  ->  Liste der möglichen Ergebnisse oder None"""
    m = re.match(r"\s*(?:async\s+)?(?:\([^()]*(?:\([^()]*\)[^()]*)*\)|[\w$]+)\s*=>\s*", arg)
    if not m:
        return None
    rest = arg[m.end():].strip()
    return _rueckgaben(rest) if rest.startswith("{") else [rest]


class Html:
    """Bewertet einen JavaScript-Ausdruck, der als HTML eingesetzt wird."""

    def __init__(self, text, werte=None, bis=None):
        self.text = text
        self.werte = {} if werte is None else werte      # Name -> Zuweisungen, je Datei nur einmal suchen
        self.bis = bis or time.monotonic() + MAX_SEKUNDEN
        self.offen = []          # ungeschützte Einsatzstellen, für die Meldung
        self.maskiert = False
        self.gesehen = set()

    def grad(self, a, tiefe=0):
        return self._grad(a.strip(), tiefe)

    def _merke(self, a, g=2):
        self.offen.append(" ".join(a.split())[:40])
        return g

    def _max(self, teile, tiefe):
        return max([self.grad(x, tiefe) for x in teile] or [0])

    def _grad(self, a, tiefe):
        a = re.sub(r"^(?:/\*.*?\*/|//[^\n]*\n|\s)+", "", a, flags=re.S).strip()
        if tiefe > 12 or time.monotonic() > self.bis:
            return self._merke(a)
        while a.startswith("(") and ende(a, 1, "") == len(a) - 1:
            a = a[1:-1].strip()
        if not a or re.fullmatch(r"[\d.]+|true|false|null|undefined|void 0", a):
            return 0
        if a[0] in "\"'`" and ueberspringen(a, 0) >= len(a):
            return self._max(vorlage_einsaetze(a), tiefe + 1) if a[0] == "`" else 0
        t = teilen(a, ["?"])
        if len(t) > 1:
            rest = a[len(t[0]) + 1:]
            zweige = teilen(rest, [":"]) if len(t) == 2 else None
            if zweige and len(zweige) == 2:
                return self._max(zweige, tiefe + 1)
            i = self._doppelpunkt(rest)
            return self._max([rest[:i], rest[i + 1:]], tiefe + 1)
        for zeichen in (["||", "??"], ["&&"]):
            t = teilen(a, zeichen)
            if len(t) > 1:
                return self._max(t if zeichen[0] == "||" else t[-1:], tiefe + 1)
        if len(teilen(a, ["===", "!==", "==", "!="])) > 1 or a.startswith("!"):
            return 0
        t = teilen(a, ["+"])
        if len(t) > 1:
            return self._max(t, tiefe + 1)
        if len(teilen(a, ["*", "%", " - ", " / "])) > 1:
            return 0
        if a.startswith(("await ", "new ")):
            return self._merke(a)
        if a.startswith("[") and ende(a, 1, "") == len(a) - 1:
            return self._max(teilen(a[1:-1], [","]), tiefe + 1)
        if a.endswith(")"):
            return self._ruf(a, tiefe)
        a = a.rstrip("!")
        if ANFRAGE.search(a):
            return self._merke(a)
        if ZAHL_FELD.search(a):
            return 0
        if KONSTANTE.match(a) or KENNUNG.search(a):
            return self._merke(a, 1)
        if NAME.match(a):
            return self._name(a, tiefe)
        return self._merke(a)

    @staticmethod
    def _doppelpunkt(rest):
        """Doppelpunkt, der zum ersten Fragezeichen gehört (verschachtelte Bedingungen)."""
        i = tiefe = offen = 0
        while i < len(rest):
            n = ueberspringen(rest, i)
            if n > i:
                i = n
                continue
            c = rest[i]
            tiefe += (c in "([{") - (c in ")]}")
            if tiefe == 0 and c == "?" and rest[i + 1:i + 2] not in (".", "?") and rest[i - 1:i] != "?":
                offen += 1
            elif tiefe == 0 and c == ":":
                if not offen:
                    return i
                offen -= 1
            i += 1
        return len(rest)

    def _ruf(self, a, tiefe):
        i = letzte = 0
        while i < len(a):          # letzte öffnende Klammer der obersten Ebene
            n = ueberspringen(a, i)
            if n > i:
                i = n
                continue
            if a[i] in "([{":
                letzte = i
                i = ende(a, i + 1, "") + 1
                continue
            i += 1
        kopf, arg = a[:letzte].strip(), a[letzte + 1:-1]
        if MASKE.match(kopf):
            self.maskiert = True
            return 0
        if ZAHL_RUF.search(kopf):
            return 0
        if re.search(r"\.replace$", kopf) and re.match(r"\s*/(?:<|\[[^\]]*<[^\]]*\])/g", arg):
            self.maskiert = True
            return 0
        m = re.search(r"\.(map|flatMap|join|filter|sort|slice|reverse|concat)$", kopf)
        if m:
            quelle = kopf[:m.start()].strip()
            if m.group(1) in ("map", "flatMap"):
                if MASKE.match(arg.strip()) or arg.strip() == "Number":
                    self.maskiert = True
                    return 0
                erg = _pfeil(arg)
                if erg is None:
                    return self._merke(arg, 1 if NAME.match(arg.strip()) else 2)
                if re.match(r"^[A-ZÄÖÜ][A-ZÄÖÜ0-9_]+$", quelle):   # feste Liste aus dem Code
                    p = re.match(r"\s*\(?\s*([\w$]+)", arg)
                    erg = [re.sub(r"(?<![\w$.])%s(?=[.\[}])" % re.escape(p.group(1)), "FEST", e) for e in erg] if p else erg
                return self._max(erg, tiefe + 1)
            return max(self.grad(quelle, tiefe + 1),
                       self._max(teilen(arg, [","]), tiefe + 1) if m.group(1) in ("concat", "join") else 0)
        if DURCHREICHE.search(kopf):
            quelle = kopf.rsplit(".", 1)[0] if "." in kopf else ""
            if re.search(r"\.replace(?:All)?$", kopf):       # auch der Ersatztext landet auf der Seite
                ersatz = teilen(arg, [","])[1:]
                return max(self.grad(quelle, tiefe + 1), self._max([y for x in ersatz for y in (_pfeil(x) or [x])], tiefe + 1))
            if kopf.endswith(".reduce"):
                teile = teilen(arg, [","])
                return max(self.grad(quelle, tiefe + 1),
                           self._max([y for x in teile for y in (_pfeil(x) or [x])], tiefe + 1))
            if quelle and quelle not in ("JSON", "_"):
                return self.grad(quelle, tiefe + 1)
            return self._max(teilen(arg, [","]), tiefe + 1)
        if ANFRAGE.search(a):
            return self._merke(a)
        return self._merke(kopf + "(…)", 1)      # eigene Funktion: ob sie maskiert, steht woanders

    def _name(self, a, tiefe):
        if a in self.gesehen:
            return 0
        self.gesehen.add(a)
        if a not in self.werte:
            self.werte[a] = self._zuweisungen(a)
        werte = self.werte[a]
        try:
            if werte:
                vorher = len(self.offen)
                g = self._max(werte, tiefe + 1)
                if g < 2:        # über eine Variable nie ganz still: eine Änderung anderswo wäre sonst unsichtbar
                    return self._merke(a, 1)
                del self.offen[vorher:]
        finally:
            self.gesehen.discard(a)
        return self._merke(a)

    def _zuweisungen(self, a):
        """Alles, was der Name je bekommt; leer, wenn er auch von außen kommen kann (Parameter, Schleife, Zerlegung)."""
        n, t = re.escape(a), self.text
        if re.search(r"(?<![\w$.])%s\s*=>|\(([^()]*,)?\s*%s\s*(?:=[^=()>][^()]*)?(?:,[^()]*)?\)\s*(?:=>|\{)|"
                     r"(?<![\w$.])%s\s+(?:of|in)\s|[\[{,]\s*(?:\w+\s*:\s*)?%s\s*(?:=[^=,\]}]+)?(?:,[^\[\]{}()]*)?[\]}][ \t]*(?:=(?![=>])|\)\s*(?:=>|\{)|\s(?:of|in)\s|,[^()]*\)\s*(?:=>|\{))"
                     % (n, n, n, n), t):
            return []
        # TypeScript-Parameter, verschachtelte Zerlegung, nachträglich gefüllte Liste
        if re.search(r"[(,]\s*%s\s*\??\s*:(?!:)[^=;{}?]*[,)=]|[{,:]\s*%s\s*(?:=[^=}]*)?\}[\s}]*=(?![=>])|"
                     r"(?<![\w$.])%s\s*(?:\.(?:push|unshift|splice|fill|concat|set|add)\s*\(|\[[^\]]*\]\s*\+?=(?!=))" % (n, n, n), t):
            return []
        return [t[m.end():m.end() + ende(t[m.end():m.end() + MAX_LAENGE], 0, ";,")]
                for m in re.finditer(r"(?<![\w$.])%s\s*(?:\+|\|\||\?\?|&&)?=(?![=>])" % n, t)]


HTML_STELLE = re.compile(r"\.(?:inner|outer)HTML\s*\+?=(?!=)|\.insertAdjacentHTML\s*\(")


def html_stellen(text):
    """-> [(start, ende, stufe 1|2, ungeschützte Einsätze)] je Zuweisung an innerHTML & Co."""
    aus, werte, bis = [], {}, time.monotonic() + MAX_SEKUNDEN
    for m in HTML_STELLE.finditer(text):
        anf = text.rfind("\n", 0, m.start()) + 1
        if re.match(r"\s*(?://|\*|/\*)", text[anf:m.start() + 1]):
            continue
        i = m.end()
        e = text.find("\n", i) if "\n" in text[i:i + 3000] else min(len(text), i + 3000)
        if time.monotonic() > bis:
            aus.append((m.start(), e, 2, ["zu aufwendig zum Bewerten"]))
            continue
        h = Html(text, werte, bis)
        try:
            teil = text[i:i + MAX_LAENGE]
            j = ende(teil, 0, ",") + 1 if m.group(0).endswith("(") else 0
            k = ende(teil, j, "" if j else ";")
            e = i + k
            g = h.grad(teil[j:k])
        except RecursionError:
            g, h.offen, h.maskiert = 2, ["zu tief verschachtelt"], False
        if g:
            aus.append((m.start(), e, 1 if h.maskiert and not any(map(ANFRAGE.search, h.offen)) else g, list(dict.fromkeys(h.offen))))
    return aus


# --- SQL -----------------------------------------------------------------------------------------------------------
_PLATZ = re.compile(r"(?i)^(?:platz(?:halter)?|placeholders?|qs|marks|fragezeichen)$")


# "?" * n, ["?"] * n, map(() => "?"), fill("?"), "?" for _ in …, k + " = ?"
_FRAGEZEICHEN = re.compile(r"""["'`]\?,?\s?["'`]\s*\]?\s*\*|=>\s*["'`]\?["'`]|\bfill\(["'`]\?|["'`]\?["'`]\s+for\s|\+\s*["'`]\s?=\s?\?["'`]""")


def _sql_grad(vor, ausdruck, nach):
    a = ausdruck.strip()
    if ANFRAGE.search(a):
        return 2
    if KONSTANTE.match(a) or _PLATZ.match(a) or _FRAGEZEICHEN.search(a):
        return 1     # feste Spaltenliste, Platzhalter „?, ?“ oder „feld = ?“
    if re.search(r"(?i)[\"'`] (?:AND|OR) [\"'`]\)?\.join\(|\.join\([\"'`] (?:AND|OR) ", a) or re.search(r"(?i)\bINTO\s+\S+\s*\($", vor):
        return 1     # zusammengesetzte Bedingungen oder Spaltenliste eines INSERT
    if re.search(r"(?i)\b(?:SELECT|SET|INTO|FROM|JOIN|UPDATE|TABLE|DISTINCT)\s*[\"\[`]?$", vor):
        return 1     # Name einer Spalte oder Tabelle: nur aus fester Liste
    if re.search(r"(?i)\b(?:AND|OR|WHERE|ON)\s+$", vor) and re.match(r"(?i)\s*(?:=|<|>|!=|\bIN\b|\bLIKE\b|\bIS\b)", nach):
        return 1     # Spaltenname vor einem Vergleich
    return 2


def sql_grad(zeichenkette, js):
    """Stufe der Einsatzstellen in einer SQL-Zeichenkette (Vorlage oder f-String)."""
    grade, i, offen = [], 0, "${" if js else "{"
    while True:
        i = zeichenkette.find(offen, i)
        if i < 0:
            break
        if not js and zeichenkette.startswith("{{", i):
            i += 2
            continue
        e = ende(zeichenkette, i + len(offen), "}")
        grade.append(_sql_grad(zeichenkette[:i], zeichenkette[i + len(offen):e], zeichenkette[e + 1:]))
        i = e + 1
    return max(grade or [2])       # nichts erkannt: im Zweifel sperren


def sql_zeichenkette(text, start):
    """Ganze Vorlage/f-String ab start (Treffer des SQL-Musters) oder None bei "…" + x."""
    if text[start] == "`":
        return text[start:ueberspringen(text, start)], True
    m = re.compile(r"[fF](\"\"\"|'''|\"|')").match(text, start)
    if not m:
        return None, False
    q, i = m.group(1), m.end()
    while i < len(text) and not text.startswith(q, i):
        if text[i] == "{" and not text.startswith("{{", i):      # im f-String dürfen andere Anführungszeichen stehen
            i = ende(text, i + 1, "}")
        i += 2 if text.startswith(("\\", "{{"), i) else 1
    return text[m.end():i], False


def sql_stelle(text, start):
    try:
        inhalt, js = sql_zeichenkette(text, start)
        return 2 if inhalt is None else sql_grad(inhalt, js)
    except RecursionError:
        return 2
