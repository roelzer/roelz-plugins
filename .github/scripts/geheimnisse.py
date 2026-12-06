#!/usr/bin/env python3
"""Geheimnis-Suche über alle getrackten Dateien – ohne Netz, ohne Konto, ohne Fremddienst.

Sucht Schlüssel bekannter Anbieter, private Schlüssel, Zugangsdaten in Adressen und fest eingetragene
Passwörter/Tokens. Gibt nie einen gefundenen Wert aus, nur Datei, Zeile und Art.

Ausnahmen (immer mit Grund):
  - in derselben Zeile der Kommentar `geheimnis-pruefung: erlaubt – <Grund>` (einzelnes Testmuster), oder
  - der Pfad steht in AUSNAHMEN unten (ganze Datei mit absichtlichen, erfundenen Testmustern).
Offensichtliche Beispielwerte (EXAMPLE, xxxx, <platzhalter>, ${VAR}, test …) zählen nicht.

Aufruf:  python3 .github/scripts/geheimnisse.py [dateien …]   (ohne Argumente: alle Dateien aus `git ls-files`)
Exit 0 = nichts gefunden, Exit 1 = Fund.
"""
import re
import subprocess
import sys

ANBIETER = [
    ("AWS-Zugangsschlüssel", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("GitHub-Token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b"),
    ("Slack-Token", r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    ("Stripe-Geheimschlüssel", r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}"),
    ("Anthropic-API-Schlüssel", r"\bsk-ant-[A-Za-z0-9_\-]{20,}"),
    ("OpenAI-API-Schlüssel", r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_\-]{40,}"),
    ("Google-API-Schlüssel", r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    ("SendGrid-Schlüssel", r"\bSG\.[A-Za-z0-9_\-]{22}\.[A-Za-z0-9_\-]{43}\b"),
    ("Azure-Speicherschlüssel", r"AccountKey=[A-Za-z0-9+/=]{40,}"),
    ("npm-Token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("Hugging-Face-Token", r"\bhf_[A-Za-z0-9]{34,}\b"),
    ("privater Schlüssel", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"),
    ("Zugangsdaten in einer Adresse", r"\b[a-z][a-z0-9+.-]*://[^\s/:@\"'<>]{1,64}:[^\s/@\"'<>]{6,}@[A-Za-z0-9.-]+"),
]
# Feste Zuweisung eines Geheimnisses: name = "wert" (mindestens 12 Zeichen, ohne Leerzeichen)
ZUWEISUNG = re.compile(
    r"""(?i)\b[\w-]*(?:passw(?:or)?d|passwort|secret|api[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key)[\w-]*"""
    r"""["']?\s*[:=]\s*["']([^"'\s]{12,})["']""")
BEISPIEL = re.compile(r"example|beispiel|x{3,}|\*{3,}|<[^>]*>|\$\{|\$\(|\{\{|%\(|changeme|dummy|placeholder|"
                      r"platzhalter|your[_-]|dein[_-]|fake|redacted|test|lorem|0{6,}|1234567|abcdef|\.\.\.|…", re.IGNORECASE)
NAME_STATT_WERT = re.compile(r"^[A-Z][A-Z0-9_]+$|process\.env|os\.environ|getenv")  # nur bei Zuweisungen
MARKE = re.compile(r"geheimnis-pruefung:\s*erlaubt\s*[–—:-]\s*\S.{3,}", re.IGNORECASE)

# Ganze Dateien mit absichtlichen, erfundenen Testmustern: Pfad → Grund.
AUSNAHMEN = {
    ".github/scripts/geheimnisse.py": "diese Datei (Muster)",
    ".github/scripts/test_geheimnisse.py": "Testfälle dieser Suche mit erfundenen Werten",
    "pilot-auswertung/vergleich/abnahme/a6_verein.py": "verdeckte Abnahme mit erfundenen Test-Passwörtern; eingefroren, darf nicht geändert werden",
    "pilot-auswertung/vergleich/abnahme/referenz/a6/README.md": "Referenzlösung der Abnahme mit erfundenem Start-Passwort; eingefroren",
}


def funde_in_text(text):
    funde = []
    for nr, zeile in enumerate(text.splitlines(), 1):
        if MARKE.search(zeile):
            continue
        for name, muster in ANBIETER:
            m = re.search(muster, zeile)
            if m and not BEISPIEL.search(m.group(0)):
                funde.append((nr, name))
        for m in ZUWEISUNG.finditer(zeile):
            if not BEISPIEL.search(m.group(1)) and not NAME_STATT_WERT.search(m.group(1)):
                funde.append((nr, "fest eingetragenes Geheimnis"))
    return funde


def main(argv):
    dateien = argv or subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True,
                                     check=True).stdout.split("\0")
    dateien = [d for d in dateien if d]
    gesamt = 0
    for pfad in dateien:
        if pfad in AUSNAHMEN:
            continue
        try:
            with open(pfad, "rb") as f:
                roh = f.read()
        except OSError:
            continue
        if b"\0" in roh[:8192]:
            continue  # Binärdatei
        for nr, art in funde_in_text(roh.decode("utf-8", "replace")):
            print("FUND: %s:%d – %s (Wert nicht angezeigt)" % (pfad, nr, art))
            gesamt += 1
    if gesamt:
        print("\n%d Fund(e). Echter Schlüssel: beim Anbieter sperren, neu erzeugen, aus Datei und Historie entfernen. "
              "Absichtliches Testmuster: Kommentar `geheimnis-pruefung: erlaubt – <Grund>` in dieselbe Zeile." % gesamt)
        return 1
    print("Geheimnis-Suche: nichts gefunden (%d Dateien, %d Datei-Ausnahmen mit Grund)." % (len(dateien), len(AUSNAHMEN)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
