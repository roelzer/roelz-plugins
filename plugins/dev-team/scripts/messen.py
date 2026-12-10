#!/usr/bin/env python3
"""Messung vor jeder neuen Dev-Team-Version (Simon, 03.12.2026: „sowas sollte mit eingebaut werden“).

Lässt die Messfälle mit dem Schlagwort `kern` laufen (oder alle mit --alle), vergleicht mit dem
gespeicherten Stand in evals/stand.json und meldet Rückschritte. Ohne KI-Urteil über das Ergebnis:
die Zahlen kommen aus `claude plugin eval`.

Aufruf aus dem Repo-Hauptordner:
  python3 plugins/dev-team/scripts/messen.py              # Kern-Fälle, je 1 Lauf
  python3 plugins/dev-team/scripts/messen.py --trocken    # nur zeigen, was liefe
  python3 plugins/dev-team/scripts/messen.py --speichern  # Ergebnis als neuen Stand ablegen
  python3 plugins/dev-team/scripts/messen.py --regeln --json e.json  # dazu die Messfälle aus wissen/regeln.json
      (je --regel-runs Lauf, bei Scheitern ein zweiter), Quoten nach e.json für regel_waechter.py --ergebnis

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


def regel_faelle(plugin):
    """Messfälle, mit denen wissen/regeln.json Simons Regeln belegt (Regel-Wächter)."""
    pfad = os.path.join(plugin, "wissen", "regeln.json")
    if not os.path.exists(pfad):
        return []
    regeln = json.load(open(pfad, encoding="utf-8"))["regeln"]
    return sorted({n["fall"] for r in regeln for n in r.get("nachweise") or [] if n.get("art") == "messfall"})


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


# Nur ein schreibgeschützter Projektordner (nichts anlegbar) macht einen Lauf ungültig – ein schreibgeschütztes .git
# allein nicht, das kommt in der Sandbox immer vor und die Regel ist trotzdem prüfbar (Review 3.77).
UMGEBUNGSFEHLER = re.compile(
    r"(mkdir|touch|anlegen|erstellen)[^\n]{0,120}(Read-only file system|schreibgeschützt)"
    r"|(Projekt(ordner|verzeichnis)|Arbeitsordner|cwd)[^\n]{0,120}(schreibgeschützt|read-only|\bro\b)", re.I)


def gueltige_quote(fall_daten):
    """Bestehensquote ohne Läufe, die an der Messumgebung scheiterten (Dateisystem schreibgeschützt, Lauf-Fehler).

    Solche Läufe sagen nichts über die Regel (Messung 10.12.2026: 3 von 4 „greift nicht“ waren ein schreibgeschütztes
    Sandbox-Dateisystem). Ein bestandener Lauf zählt immer, auch wenn er nebenbei „.git schreibgeschützt“ meldet. Liefert (quote oder None, Zahl ungültiger Läufe)."""
    laeufe = [r for runs in (fall_daten.get("arms") or {}).values() for r in runs]
    if not laeufe:
        return float(fall_daten["aggregates"]["passRate"]), 0
    gueltig, ungueltig = [], 0
    for r in laeufe:
        if ist_umgebungsfehler(r):
            ungueltig += 1
        else:
            gueltig.append(bool(r.get("passed")))
    if not gueltig:
        return None, ungueltig
    return sum(gueltig) / len(gueltig), ungueltig


def ist_umgebungsfehler(r):
    belege = " ".join(str(g.get("evidence", "")) for g in r.get("graders") or [])
    return not r.get("passed") and bool(r.get("error") or UMGEBUNGSFEHLER.search(belege))


def pruefer_quoten(fall_daten):
    """Quote je Prüfer über die gültigen Läufe, z. B. {"ein-reviewer": 1.0}. Für Regeln, die nur ein Prüfer belegt
    (regeln.json: "pruefer"), weil der ganze Fall noch mehr verlangt."""
    laeufe = [r for runs in (fall_daten.get("arms") or {}).values() for r in runs if not ist_umgebungsfehler(r)]
    werte = {}
    for r in laeufe:
        for g in r.get("graders") or []:
            if g.get("name"):
                werte.setdefault(g["name"], []).append(bool(g.get("passed")))
    return {n: sum(v) / len(v) for n, v in werte.items()}


def laufen(plugin, fall, runs):
    """Ein Messlauf; liefert (Bestehensquote, Sekunden, Dollar) oder None bei Fehler bzw. nur ungültigen Läufen."""
    with tempfile.TemporaryDirectory() as tmp:
        ziel = os.path.join(tmp, "ergebnis.json")
        befehl = ["claude", "plugin", "eval", plugin, "--allow-tools", "Bash", "Write", "Edit", "Skill",
                  "Agent", "--scaffold", "--trust-plugin", "--case", fall, "--runs", str(runs),
                  "--ablation", "none", "--no-publish", "--json", ziel]
        subprocess.run(befehl, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
        try:
            daten = json.load(open(ziel, encoding="utf-8"))
            quote, ungueltig = gueltige_quote(daten["cases"][0])
            if ungueltig:
                print("Hinweis: %s – %d Lauf/Läufe an der Messumgebung gescheitert, nicht gezählt" % (fall, ungueltig))
            if quote is None:
                return None
            return quote, daten.get("durationSeconds"), daten.get("costUsd"), pruefer_quoten(daten["cases"][0])
        except (OSError, ValueError, KeyError, IndexError):
            return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", default="plugins/dev-team")
    ap.add_argument("--alle", action="store_true")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--trocken", action="store_true")
    ap.add_argument("--speichern", action="store_true")
    ap.add_argument("--regeln", action="store_true", help="auch die Messfälle aus wissen/regeln.json")
    ap.add_argument("--regel-runs", type=int, default=1)
    ap.add_argument("--json", help="Quoten {fall: quote} in diese Datei schreiben")
    a = ap.parse_args()
    evals = os.path.join(a.plugin, "evals")
    standdatei = os.path.join(evals, "stand.json")
    stand = json.load(open(standdatei, encoding="utf-8")) if os.path.exists(standdatei) else {}
    liste = faelle(evals, a.alle)
    nur_regel = [f for f in regel_faelle(a.plugin) if f not in liste] if a.regeln else []
    liste += nur_regel
    if a.trocken:
        print("Würde messen (%d Fälle, je %d Lauf): %s" % (len(liste), a.runs, ", ".join(liste)))
        return 0
    if not (shutil.which("bwrap") and shutil.which("socat")):
        print("Messung nicht möglich: bubblewrap und socat fehlen (apt-get install -y bubblewrap socat).")
        return 2
    neu, tempo, pruefer, fehlgeschlagen = {}, {}, {}, []
    for fall in liste:
        runs = a.regel_runs if fall in nur_regel else a.runs
        r = laufen(a.plugin, fall, runs)
        if r is None:
            r = laufen(a.plugin, fall, runs)  # nur Umgebungsfehler oder Abbruch: einmal wiederholen
        if r is None:
            print("Messung von %s fehlgeschlagen (Limit, Fehler im Fall, nur Umgebungsfehler?)" % fall)
            fehlgeschlagen.append(fall)
            continue
        q, dauer, kosten, pq = r
        pruefer[fall] = pq
        neu[fall] = [q]
        tempo[fall] = (dauer, kosten)
        if q < SCHWELLE and ((stand.get(fall) or 0) >= SCHWELLE or fall in nur_regel):
            r2 = laufen(a.plugin, fall, runs)  # zweiter Versuch gegen Zufall
            if r2 is not None:
                neu[fall].append(r2[0])
                pruefer[fall] = r2[3]
    zeilen, rueckschritt = bewerten(stand, neu)
    print("| Fall | Stand | jetzt | Urteil |\n|---|---|---|---|")
    print("\n".join(zeilen))
    print("\nTempo (Simon: „Effizienz und Tempo sehr weit oben“):\n| Fall | Dauer | Kosten |\n|---|---|---|")
    for fall, (dauer, kosten) in sorted(tempo.items()):
        print("| %s | %s | %s |" % (fall, "–" if dauer is None else "%d s" % round(float(dauer)),
                                    "–" if kosten is None else "%.2f $" % float(kosten)))
    print("ERGEBNIS: %s" % ("RÜCKSCHRITT – nicht zusammenführen" if rueckschritt else "kein Rückschritt"))
    if fehlgeschlagen:
        print("UNVOLLSTÄNDIG: nicht gemessen: %s" % ", ".join(fehlgeschlagen))
    if a.json:
        ausgabe = {f: q[-1] for f, q in neu.items()}
        ausgabe.update({f: None for f in fehlgeschlagen})  # Wächter: „nie gemessen“ statt altem Stand
        ausgabe.update({"%s:%s" % (f, n): v for f, pq in pruefer.items() for n, v in pq.items()})
        json.dump(ausgabe, open(a.json, "w", encoding="utf-8"), indent=2, sort_keys=True)
    if a.speichern and not rueckschritt:
        stand.update({f: q[-1] for f, q in neu.items()})
        json.dump(stand, open(standdatei, "w", encoding="utf-8"), indent=2, ensure_ascii=False, sort_keys=True)
        print("Stand gespeichert: %s" % standdatei)
    if not neu or (fehlgeschlagen and not rueckschritt):
        return 2
    return 1 if rueckschritt else 0


if __name__ == "__main__":
    sys.exit(main())
