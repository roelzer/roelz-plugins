#!/usr/bin/env python3
"""Regel-Wächter (Simon, 10.12.2026: „genau dafür geb ich doch Anweisungen, ich kann doch nicht alles 10 mal kontrollieren“).

Liest wissen/regeln.json (Simons gewichtige Regeln, je Regel ihre Nachweise) und meldet je Regel:
  🟢 gesichert      – jeder Nachweis da, Messfälle zuletzt mindestens 75 %
  🟡 nie gemessen   – Nachweise da, aber ein Messfall hat noch kein Ergebnis
  🔴 greift nicht   – ein Messfall lag zuletzt unter 75 %
  🔴 Nachweis kaputt – Skript, Test oder Messfall fehlt, oder das Skript hängt nicht in hooks.json
  🔴 ungeprüft      – kein automatischer Nachweis (Regel steht nur als Text)

Ohne KI, kostet nichts. Ergebnisse der Messfälle kommen aus evals/stand.json (Kern) und evals/regel-stand.json (übrige Regel-Fälle,
letzte Messung), überschrieben von --ergebnis
(JSON {fall: quote}, z. B. von `messen.py --regeln --json <datei>`).

Aufruf aus dem Repo-Hauptordner:
  python3 plugins/dev-team/scripts/regel_waechter.py                 # Bericht, Exit 1 bei 🔴
  python3 plugins/dev-team/scripts/regel_waechter.py --struktur      # nur kaputte Nachweise (pruefe-plugin.sh)
  python3 plugins/dev-team/scripts/regel_waechter.py --faelle        # Messfälle der Regeln, je Zeile einer
  python3 plugins/dev-team/scripts/regel_waechter.py --ergebnis e.json
"""
import argparse
import json
import os
import re
import sys

SCHWELLE = 0.75
REIHENFOLGE = ["kaputt", "ungeprueft", "greift-nicht", "nie-gemessen", "gesichert"]
ZEICHEN = {
    "kaputt": "🔴 Nachweis kaputt",
    "ungeprueft": "🔴 ungeprüft",
    "greift-nicht": "🔴 greift nicht",
    "nie-gemessen": "🟡 nie gemessen",
    "gesichert": "🟢 gesichert",
}


def laden(pfad):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def hook_skripte(plugin):
    """Skripte, die Hooks ausführen: direkt in hooks.json oder eine Ebene tiefer aus einer .sh-Hülle (auch fach/)."""
    text = open(os.path.join(plugin, "hooks", "hooks.json"), encoding="utf-8").read()
    direkt = set(re.findall(r"scripts/([\w.-]+)", text))
    alle = {"scripts/" + n for n in direkt}
    for name in direkt:
        pfad = os.path.join(plugin, "scripts", name)
        if name.endswith(".sh") and os.path.isfile(pfad):
            text = "\n".join(z for z in open(pfad, encoding="utf-8").read().splitlines()
                              if not z.lstrip().startswith("#"))  # Kommentare zählen nicht
            alle |= set(re.findall(r"(?:scripts|fach)/[\w./-]+\.(?:py|mjs)", text))
            # Aufruf neben der Hülle: "$hier/x.py" liegt selbst in scripts/
            alle |= {"scripts/" + n for n in re.findall(r"\$\{?hier\}?/([\w.-]+\.(?:py|mjs))", text)}
            # Hülle mit Platzhalter: fach/$ziel.mjs → jede passende Datei im Ordner
            for ordner, endung in re.findall(r"(fach|scripts)/\$\w+\.(py|mjs)", text):
                for datei in os.listdir(os.path.join(plugin, ordner)):
                    if datei.endswith("." + endung):
                        alle.add("%s/%s" % (ordner, datei))
    return alle


def pruefe_nachweis(plugin, n, hooks, quoten):
    """Liefert (zustand, text) für einen Nachweis."""
    if n.get("art") == "hook":
        skript, test = n.get("skript", ""), n.get("test", "")
        if not os.path.isfile(os.path.join(plugin, skript)):
            return "kaputt", "Sperre %s fehlt" % skript
        if skript not in hooks:
            return "kaputt", "Sperre %s hängt nicht in hooks.json" % skript
        if not test or not os.path.isfile(os.path.join(plugin, test)):
            return "kaputt", "Test zu %s fehlt (%s)" % (skript, test or "keiner genannt")
        stamm = os.path.splitext(os.path.basename(skript))[0]
        if stamm not in open(os.path.join(plugin, test), encoding="utf-8").read():
            return "kaputt", "%s prüft %s nicht" % (test, skript)
        return "gesichert", "Sperre %s" % os.path.basename(skript)
    if n.get("art") == "messfall":
        fall, pruefer = n.get("fall", ""), n.get("pruefer")
        if not os.path.isfile(os.path.join(plugin, "evals", fall, "prompt.md")):
            return "kaputt", "Messfall %s fehlt" % fall
        if pruefer:
            if not os.path.isfile(os.path.join(plugin, "evals", fall, "graders", pruefer + ".md")):
                return "kaputt", "Prüfer %s im Messfall %s fehlt" % (pruefer, fall)
            fall = "%s:%s" % (fall, pruefer)  # nur dieser Prüfer belegt die Regel
        q = quoten.get(fall)
        if q is None:
            return "nie-gemessen", "Messfall %s nie gemessen" % fall
        if q < SCHWELLE:
            return "greift-nicht", "Messfall %s nur %d %%" % (fall, round(q * 100))
        return "gesichert", "Messfall %s %d %%" % (fall, round(q * 100))
    return "kaputt", "unbekannte Nachweis-Art %r" % n.get("art")


def bewerten(plugin, regeln, quoten):
    """Liefert je Regel (id, regel, zustand, [texte])."""
    hooks = hook_skripte(plugin)
    zeilen = []
    for r in regeln:
        nachweise = r.get("nachweise") or []
        if not nachweise:
            zeilen.append((r["id"], r["regel"], "ungeprueft", ["kein automatischer Nachweis"]))
            continue
        ergebnisse = [pruefe_nachweis(plugin, n, hooks, quoten) for n in nachweise]
        zustand = min((z for z, _ in ergebnisse), key=REIHENFOLGE.index)
        zeilen.append((r["id"], r["regel"], zustand, [t for _, t in ergebnisse]))
    return zeilen


def messfaelle(regeln):
    return sorted({n["fall"] for r in regeln for n in r.get("nachweise") or [] if n.get("art") == "messfall"})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", default="plugins/dev-team")
    ap.add_argument("--ergebnis", help="JSON {fall: quote} aus dem letzten Messlauf")
    ap.add_argument("--struktur", action="store_true", help="nur kaputte Nachweise melden")
    ap.add_argument("--faelle", action="store_true", help="Messfälle der Regeln ausgeben")
    a = ap.parse_args(argv)
    regeln = laden(os.path.join(a.plugin, "wissen", "regeln.json"))["regeln"]
    if a.faelle:
        print("\n".join(messfaelle(regeln)))
        return 0
    standdatei = os.path.join(a.plugin, "evals", "stand.json")
    quoten = laden(standdatei) if os.path.exists(standdatei) else {}
    regelstand = os.path.join(a.plugin, "evals", "regel-stand.json")
    if os.path.exists(regelstand):
        quoten.update(laden(regelstand))
    if a.ergebnis:
        quoten.update(laden(a.ergebnis))  # null = Messung im letzten Lauf gescheitert → „nie gemessen“
    zeilen = bewerten(a.plugin, regeln, quoten)
    if a.struktur:
        kaputt = [z for z in zeilen if z[2] == "kaputt"]
        for rid, _, _, texte in kaputt:
            print("FEHLER: Regel %s: %s" % (rid, "; ".join(texte)))
        return 1 if kaputt else 0
    zaehler = {z: sum(1 for x in zeilen if x[2] == z) for z in REIHENFOLGE}
    print("Regel-Wächter: %d Regeln – %d gesichert, %d nie gemessen, %d greifen nicht, %d ungeprüft, %d kaputt\n" % (
        len(zeilen), zaehler["gesichert"], zaehler["nie-gemessen"], zaehler["greift-nicht"],
        zaehler["ungeprueft"], zaehler["kaputt"]))
    print("| Regel | Zustand | Nachweis |\n|---|---|---|")
    for rid, regel, zustand, texte in sorted(zeilen, key=lambda z: REIHENFOLGE.index(z[2])):
        print("| %s | %s | %s |" % (regel, ZEICHEN[zustand], "; ".join(texte)))
    rot = zaehler["kaputt"] + zaehler["ungeprueft"] + zaehler["greift-nicht"]
    return 1 if rot else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("FEHLER: Regel-Wächter kann regeln.json, hooks.json oder Messwerte nicht lesen: %s" % e)
        sys.exit(1)
