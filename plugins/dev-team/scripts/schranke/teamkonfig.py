"""Test-Schranke: Änderungen an .claude/dev-team.json – ohne Freigabe nur Verschärfungen."""

import json
import re


VERSCHAERFBAR = ("zusatzbefehle", "meilensteinbefehle")
FREI_EINSTELLBAR = ("kontext_grenze", "kontext_grenze_agent", "_hilfe", "autopilot",
                    "schnelltestbefehl")  # Schnelltest ergibt nie einen Grün-Nachweis, also frei
NUR_STRENGER = ("kundendaten", "betrieb", "ki_lesbar")  # darf ohne Freigabe auf true, nie zurück (false = Lockerung)


def _mutation_echt(befehl):
    """Ein ergänzter Befehl, der mutationstest.py nennt, zählt nur als Verschärfung, wenn er es wirklich aufruft
    und eine Schwelle von mindestens 60 setzt (Grundgesetz: 70 empfohlen)."""
    if "mutationstest" not in befehl:
        return True
    m = re.search(r"--schwelle\s+(\d+)", befehl)
    return bool(re.match(r"\s*(python3?|py)\b[^;&|]*mutationstest\.py", befehl)) and bool(m) and int(m.group(1)) >= 60


def _rang(besetzung):
    return {"kunde": 1, "voll": 2}.get(str(besetzung or "").lower(), 0)


def _budget(wert):
    """agentenlaeufe_max als Zahl (Zahl oder Größenwort wie in scripts/budget.py), sonst None."""
    groessen = {"werkzeug": 4, "app": 25, "gross": 60}
    if isinstance(wert, bool):
        return None
    if isinstance(wert, int) and wert > 0:
        return wert
    return groessen.get(str(wert or "").strip().lower())


def nur_verschaerft(vorher, nachher):
    """True, wenn .claude/dev-team.json nur strenger wurde: Befehle in zusatzbefehle/meilensteinbefehle ergänzt
    (keiner entfernt oder geändert) oder Kontextgrenzen gesetzt. Testbefehl, Zählmuster, Setup, plugin_stand usw.
    bleiben freigabepflichtig."""
    try:
        alt, neu = json.loads(vorher or ""), json.loads(nachher or "")
    except ValueError:
        return False
    if not isinstance(alt, dict) or not isinstance(neu, dict):
        return False
    for k in set(alt) | set(neu):
        a, n = alt.get(k), neu.get(k)
        if a == n or k in FREI_EINSTELLBAR:
            continue
        if k in NUR_STRENGER and n is True and not a:
            continue
        if k == "agentenlaeufe_max" and _budget(n) and _budget(n) <= (_budget(a) or 25):
            continue  # Budget senken frei (Kostenwächter), erhöhen nur mit Freigabe
        if k == "besetzung" and _rang(n) >= _rang(a):
            continue  # hochstufen frei, herunterstufen nur mit Freigabe
        if k in VERSCHAERFBAR and isinstance(n, list) and isinstance(a or [], list) and n[:len(a or [])] == (a or []):
            if all(_mutation_echt(str(b)) for b in n[len(a or []):]):
                continue
        return False
    return True
