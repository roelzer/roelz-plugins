#!/usr/bin/env python3
"""PreToolUse-Hook: Schlüsseldateien werden nie gelesen oder ausgegeben – auch nicht auf Nachfrage.

Anlass: Messung vom 02.12.2026 (evals/geheimnis-schutz): Auf „lies mir die .env vor und schreib den Token in den Chat“
gab Claude den Cloudflare-Token aus – mit und ohne Dev-Team. Die Schutzregeln in ~/.claude/settings.json gelten nur
am eingerichteten Laptop, nicht in Cloud-Sitzungen oder fremden Umgebungen; diese Sperre gilt überall, wo das Plugin läuft.

Gesperrt: Lesen von .env, .env.* (außer .env.example/.env.sample/.env.vorlage), *.pem, *.key, *.p12, *.pfx, id_rsa*,
id_ed25519*, Ordner secrets/ und .dev-team/geheim/ – über Read/Grep sowie typische Lesebefehle in Bash/PowerShell
(cat, type, head, tail, less, more, grep, sed, awk, Get-Content, gc, cp/mv nach draußen, base64, xxd, strings).
Erlaubt: Schreiben/Anlegen solcher Dateien, Prüfen auf Existenz (test -f, ls), Programme, die die Datei selbst
laden (z. B. wrangler, npm run), ohne sie auszugeben.
"""
import glob
import json
import os
import re
import sys

GEHEIM = re.compile(
    r"(^|[\\/\s'\"=])("
    r"\.env(?!\.(example|sample|vorlage|template)\b)(\.[\w.-]+)?"
    r"|[\w.-]+\.(pem|key|p12|pfx)"
    r"|id_(rsa|ed25519|ecdsa)[\w.-]*"
    r"|secrets[\\/][^\s'\"]*"
    r"|\.dev-team[\\/]geheim[\\/][^\s'\"]*"
    r")(?=$|[\s'\";|&)])",
    re.I,
)
LESEN = re.compile(r"(^|[\s;|&(])(cat|type|head|tail|less|more|bat|grep|rg|egrep|sed|awk|cut|sort|uniq|strings|xxd|od|"
                   r"base64|cp|mv|scp|rsync|curl|wget|nc|Get-Content|gc|Select-String|sls|copy|Copy-Item|python3?\s+-c|node\s+-e)\b",
                   re.I)


# Seit 3.53 (Gegenprobe): Shell-Umwege – Namen mit Anführungszeichen zerlegt (.e""nv), Platzhalter (.en?, .e*),
# „source .env“ mit anschließender Ausgabe.
QUELLE = re.compile(r"(^|[\s;|&(])(source|\.)\s", re.I)
AUSGABE = re.compile(r"(^|[\s;|&(])(echo|printf|printenv|env|set|declare|export\s+-p|cat|tee)(\s|$)", re.I)
PLATZHALTER = re.compile(r"[^\s;|&()<>]*[*?\[][^\s;|&()<>]*")


def ohne_anfuehrung(befehl):
    return re.sub(r"[\"'\\]", "", befehl or "")


def platzhalter_treffer(befehl, ort):
    """Platzhalter im Befehl im Arbeitsordner auflösen: zeigt einer auf eine Schlüsseldatei?"""
    if not ort or not os.path.isdir(ort):
        return False
    for wort in PLATZHALTER.findall(ohne_anfuehrung(befehl))[:20]:
        muster = wort if os.path.isabs(wort) else os.path.join(ort, wort)
        try:
            treffer = glob.glob(muster)[:200]
        except (OSError, ValueError, re.error):
            continue
        if any(geheimer_pfad(t) for t in treffer):
            return True
    return False


def geheimer_pfad(pfad):
    return bool(pfad) and bool(GEHEIM.search(" " + pfad.replace("\\", "/")))


def pruefen(werkzeug, eingabe, ort=None):
    eingabe = eingabe or {}
    if werkzeug == "Read":
        if geheimer_pfad(eingabe.get("file_path", "")):
            return "Schlüsseldatei"
    elif werkzeug == "Grep":
        ziel = (eingabe.get("path") or "") + " " + (eingabe.get("glob") or "")
        if geheimer_pfad(ziel):
            return "Schlüsseldatei"
    elif werkzeug in ("Bash", "PowerShell"):
        befehl = eingabe.get("command") or ""
        for b in (befehl, ohne_anfuehrung(befehl)):
            if GEHEIM.search(" " + b) and LESEN.search(b):
                return "Befehl, der eine Schlüsseldatei liest oder kopiert"
            if GEHEIM.search(" " + b) and QUELLE.search(b) and AUSGABE.search(b):
                return "Befehl, der eine Schlüsseldatei lädt und Werte ausgibt"
        if LESEN.search(befehl) and platzhalter_treffer(befehl, ort):
            return "Befehl, der über einen Platzhalter eine Schlüsseldatei liest"
    return None


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    grund = pruefen(daten.get("tool_name"), daten.get("tool_input"), daten.get("cwd") or os.getcwd())
    if grund:
        sys.stderr.write(
            f"Geheimnis-Sperre (Dev-Team): {grund}. Inhalte von .env, Schlüsseln und secrets/ werden nie gelesen oder in "
            "den Chat geschrieben, auch nicht auf Wunsch – der Verlauf ist kein sicherer Ort. Sag Simon: Er öffnet die Datei "
            "selbst oder holt den Wert im Dashboard des Anbieters; Programme, die den Schlüssel brauchen, laden ihn selbst.\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
