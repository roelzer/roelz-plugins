#!/usr/bin/env python3
"""Messung vor jeder neuen Dev-Team-Version (Simon, 03.12.2026: „sowas sollte mit eingebaut werden“).

Lässt die Messfälle mit dem Schlagwort `kern` laufen (oder alle mit --alle), vergleicht mit dem
gespeicherten Stand in evals/stand.json und meldet Rückschritte. Ohne KI-Urteil über das Ergebnis:
die Zahlen kommen aus `claude plugin eval`.

Aufruf aus dem Repo-Hauptordner:
  python3 plugins/dev-team/scripts/messen.py              # Kern-Fälle, je 1 Lauf
  python3 plugins/dev-team/scripts/messen.py --trocken    # nur zeigen, was liefe
  python3 plugins/dev-team/scripts/messen.py --speichern  # Ergebnis als neuen Stand ablegen

Exit 0 = kein Rückschritt, 1 = Rückschritt, 2 = Messung nicht möglich (z. B. bubblewrap/socat fehlen).
Rückschritt heißt: Ein Fall, der im Stand mindestens 75 % bestand, scheitert jetzt zweimal hintereinander.
Kostet Abo-Kontingent (etwa 0,20–0,60 $ je Lauf).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCHWELLE = 0.75


def faelle(evals, alle):
    """Liefert die Namen der Messfälle (Ordner mit prompt.md), bei alle=False nur mit Schlagwort kern."""
    ergebnis = []
    for name in sorted(os.listdir(evals)):
        prompt = os.path.join(evals, name, "prompt.md")
        if not os.path.isfile(prompt):
            continue
        kopf = open(prompt, encoding="utf-8").read().split("---")
        tags = re.search(r"^tags:\s*\[(.*?)\]", kopf[1] if len(kopf) > 2 else "", re.M)
        schlagworte = [t.strip() for t in tags.group(1).split(",")] if tags else []
        if alle or "kern" in schlagworte:
            ergebnis.append(name)
    return ergebnis


def bewerten(stand, neu):
    """Vergleicht Bestehensquoten. neu: {fall: [quote_lauf1, quote_lauf2?]}. Liefert (zeilen, rueckschritt)."""
    zeilen, rueckschritt = [], False
    for fall, quoten in sorted(neu.items()):
        alt = stand.get(fall)
        jetzt = quoten[-1]
        if alt is None:
            urteil = "neu (kein Stand)"
        elif alt >= SCHWELLE and all(q < SCHWELLE for q in quoten) and len(quoten) >= 2:
            urteil = "RÜCKSCHRITT"
            rueckschritt = True
        elif jetzt < alt:
            urteil = "schwächer (Zufall möglich)"
        elif jetzt > alt:
            urteil = "besser"
        else:
            urteil = "gleich"
        zeilen.append("| %s | %s | %s | %s |" % (
            fall, "–" if alt is None else "%d %%" % round(alt * 100),
            " / ".join("%d %%" % round(q * 100) for q in quoten), urteil))
    return zeilen, rueckschritt


def laufen(plugin, fall, runs):
    """Ein Messlauf; liefert (Bestehensquote, Sekunden, Dollar) oder None bei Fehler."""
    with tempfile.TemporaryDirectory() as tmp:
        ziel = os.path.join(tmp, "ergebnis.json")
        befehl = ["claude", "plugin", "eval", plugin, "--allow-tools", "Bash", "Write", "Edit", "Skill",
                  "Agent", "--scaffold", "--trust-plugin", "--case", fall, "--runs", str(runs),
                  "--ablation", "none", "--no-publish", "--json", ziel]
        subprocess.run(befehl, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
        try:
            daten = json.load(open(ziel, encoding="utf-8"))
            fall_daten = daten["cases"][0]
            agg = fall_daten["aggregates"]
            dauer = daten.get("durationSeconds")
            kosten = daten.get("costUsd")
            return float(agg["passRate"]), dauer, kosten
        except (OSError, ValueError, KeyError, IndexError):
            return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", default="plugins/dev-team")
    ap.add_argument("--alle", action="store_true")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--trocken", action="store_true")
    ap.add_argument("--speichern", action="store_true")
    a = ap.parse_args()
    evals = os.path.join(a.plugin, "evals")
    standdatei = os.path.join(evals, "stand.json")
    stand = json.load(open(standdatei, encoding="utf-8")) if os.path.exists(standdatei) else {}
    liste = faelle(evals, a.alle)
    if a.trocken:
        print("Würde messen (%d Fälle, je %d Lauf): %s" % (len(liste), a.runs, ", ".join(liste)))
        return 0
    if not (shutil.which("bwrap") and shutil.which("socat")):
        print("Messung nicht möglich: bubblewrap und socat fehlen (apt-get install -y bubblewrap socat).")
        return 2
    neu, tempo = {}, {}
    for fall in liste:
        r = laufen(a.plugin, fall, a.runs)
        if r is None:
            print("Messung von %s fehlgeschlagen (Limit, Fehler im Fall?)" % fall)
            continue
        q, dauer, kosten = r
        neu[fall] = [q]
        tempo[fall] = (dauer, kosten)
        if (stand.get(fall) or 0) >= SCHWELLE and q < SCHWELLE:
            r2 = laufen(a.plugin, fall, a.runs)  # zweiter Versuch gegen Zufall
            if r2 is not None:
                neu[fall].append(r2[0])
    zeilen, rueckschritt = bewerten(stand, neu)
    print("| Fall | Stand | jetzt | Urteil |\n|---|---|---|---|")
    print("\n".join(zeilen))
    print("\nTempo (Simon: „Effizienz und Tempo sehr weit oben“):\n| Fall | Dauer | Kosten |\n|---|---|---|")
    for fall, (dauer, kosten) in sorted(tempo.items()):
        print("| %s | %s | %s |" % (fall, "–" if dauer is None else "%d s" % round(float(dauer)),
                                    "–" if kosten is None else "%.2f $" % float(kosten)))
    print("ERGEBNIS: %s" % ("RÜCKSCHRITT – nicht zusammenführen" if rueckschritt else "kein Rückschritt"))
    if a.speichern and not rueckschritt:
        stand.update({f: q[-1] for f, q in neu.items()})
        json.dump(stand, open(standdatei, "w", encoding="utf-8"), indent=2, ensure_ascii=False, sort_keys=True)
        print("Stand gespeichert: %s" % standdatei)
    if not neu:
        return 2
    return 1 if rueckschritt else 0


if __name__ == "__main__":
    sys.exit(main())
