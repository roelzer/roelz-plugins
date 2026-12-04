"""Scope-Sperre: Befehl vollständig prüfen (Unterbefehle, Schleifen, Schreibpfade)."""

import os
import re

from .listen import DOS_WERKZEUGE, DRITTE_WERKZEUGE, Gesperrt, INTERPRETER, POSITION_IST_ZIEL, SHELLS, STDIN_ZIELE
from .scope import erlaubt, pruefe_ziel
from .werkzeugpruefung import pruefe_werkzeug
from .zerlegen import befehlsstart, ersetze, ersetze_einschuebe, ist_netzwerkzeug, name_von, segmente
from .ziele import sieht_aus_wie_ziel, ziele_aus_datei, ziele_aus_text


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
