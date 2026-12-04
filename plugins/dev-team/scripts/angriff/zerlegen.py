"""Scope-Sperre: Shell-Befehl in Segmente und Wörter zerlegen, Befehlsanfang finden."""

import re
import shlex

from .listen import CONTAINER, DOCKER_WERT_OPTIONEN, DOS_WERKZEUGE, DRITTE_WERKZEUGE, NETZ_WERKZEUGE, SHELLS, WRAPPER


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
