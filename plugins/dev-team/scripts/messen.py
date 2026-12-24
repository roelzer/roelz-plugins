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
  python3 plugins/dev-team/scripts/messen.py --ohne --faelle werkzeug-schnell,entwurf-zuerst --runs 3
      # gleicher Fall mit und ohne Plugin, gleichzeitig: Quote, Dauer, Kosten je mit Streuung und ein Urteil.
      # „hilft“ heißt nur: die Prüfung wird mit Plugin öfter bestanden. Prüft ein Fall eine eigene Rolle oder Regel, ist
      # 0 % ohne Plugin zu erwarten; Ergebnisgüte misst pilot-auswertung/wege.py. Prüfungen mit `with_only` zählen nicht; ohne --faelle laufen die Kern-Fälle.

Exit 0 = kein Rückschritt, 1 = Rückschritt, 2 = Messung nicht möglich (z. B. bubblewrap/socat fehlen).
Rückschritt heißt: Ein Fall, der im Stand mindestens 75 % bestand, scheitert jetzt zweimal hintereinander.
Kostet Abo-Kontingent (etwa 0,20–0,60 $ je Lauf).
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

SCHWELLE = 0.75
# Fehler vom Nutzungslimit: Der Lauf sagt nichts über das Plugin, auch wenn er schon einige Züge gemacht hat.
LIMIT = re.compile(r"hit your .*limit|usage limit|rate limit|limit · resets|overloaded|529", re.I)
MIN_LAEUFE = 3      # --ohne: darunter kein Urteil
MEHRKOSTEN = 0.10   # --ohne: gleiche Quote und mehr als 10 % teurer oder langsamer = kein Gewinn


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


def abgebrochen(fall_daten):
    """True, wenn ein Lauf mit Fehler endete, ohne dass Claude einen Zug machte (Sandbox fehlt, Limit, Anmeldung).
    Solche Läufe meldet `claude plugin eval` als „nicht bestanden“ (22.12.2026: 0 % in 5 Sekunden)."""
    laeufe = [r for arm in (fall_daten.get("arms") or {}).values() for r in arm]
    return any(r.get("error") and not r.get("turns") for r in laeufe)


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
            if abgebrochen(fall_daten):
                return None  # Lauf kam nie zustande: kein Ergebnis, nicht „0 %“
            agg = fall_daten["aggregates"]
            dauer = daten.get("durationSeconds")
            kosten = daten.get("costUsd")
            return float(agg["passRate"]), dauer, kosten
        except (OSError, ValueError, KeyError, IndexError):
            return None


def kennzahlen(laeufe):
    """Läufe eines Arms (aus `claude plugin eval`) -> Quote, Dauer und Kosten als (Mittel, Streuung).
    Limit-gestörte Läufe zählen nicht; fehlen dadurch zu viele, gibt es kein Urteil."""
    laeufe = [r for r in laeufe if not LIMIT.search(str(r.get("error") or ""))]
    def mittel(feld):
        werte = [float(r[feld]) for r in laeufe if r.get(feld) is not None]
        if not werte:
            return None
        return statistics.mean(werte), statistics.stdev(werte) if len(werte) > 1 else 0.0
    return {"n": len(laeufe), "quote": sum(1 for r in laeufe if r.get("passed")) / len(laeufe) if laeufe else None,
            "dauer": mittel("durationSeconds"), "kosten": mittel("costUsd")}


def urteil_ohne(mit, ohne):
    """Gewinnt der Fall mit Plugin gegen „ohne Plugin“? Zuerst zählt die Quote, bei Gleichstand Kosten und Dauer."""
    if min(mit["n"], ohne["n"]) < MIN_LAEUFE:
        return "zu wenig Läufe"
    if mit["quote"] > ohne["quote"]:
        return "hilft"
    if mit["quote"] < ohne["quote"]:
        return "SCHADET"
    for feld in ("kosten", "dauer"):
        if mit[feld] and ohne[feld] and mit[feld][0] > ohne[feld][0] * (1 + MEHRKOSTEN):
            return "KEIN GEWINN (gleiche Quote, mehr Aufwand)"
    return "gleichwertig"


def laufen_ohne(plugin, fall, runs):
    """Misst einen Fall mit und ohne Plugin gleichzeitig; liefert {"mit": …, "ohne": …} oder None."""
    with tempfile.TemporaryDirectory() as tmp:
        ziel = os.path.join(tmp, "ergebnis.json")
        befehl = ["claude", "plugin", "eval", plugin, "--allow-tools", "Bash", "Write", "Edit", "Skill",
                  "Agent", "--scaffold", "--trust-plugin", "--case", fall, "--runs", str(runs),
                  "--ablation", "with-without", "-j", "2", "--no-publish", "--threshold", "0",
                  "--json", ziel, "--output-dir", os.path.join(tmp, "aus")]
        try:
            subprocess.run(befehl, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600 * runs)
            fall_daten = json.load(open(ziel, encoding="utf-8"))["cases"][0]
            if abgebrochen(fall_daten):
                return None
            return {"mit": kennzahlen(fall_daten["arms"]["with"]), "ohne": kennzahlen(fall_daten["arms"]["without"])}
        except (OSError, ValueError, KeyError, IndexError, subprocess.TimeoutExpired):
            return None


def zeile_ohne(fall, r):
    def z(wert, form):
        return "–" if wert is None else (form + " ± " + form) % wert
    m, o = r["mit"], r["ohne"]
    def q(k):
        return "–" if k["quote"] is None else "%d %%" % round(k["quote"] * 100)
    return "| %s | %d/%d | %s | %s | %s | %s | %s | %s | %s |" % (
        fall, m["n"], o["n"], q(m), q(o), z(m["dauer"], "%.0f"),
        z(o["dauer"], "%.0f"), z(m["kosten"], "%.2f"), z(o["kosten"], "%.2f"), urteil_ohne(m, o))


def messen_ohne(plugin, liste, runs, gleichzeitig, json_ziel=None):
    with concurrent.futures.ThreadPoolExecutor(gleichzeitig) as pool:
        ergebnisse = dict(zip(liste, pool.map(lambda f: laufen_ohne(plugin, f, runs), liste)))
    print("| Fall | Läufe mit/ohne | Quote mit | Quote ohne | Dauer s mit | Dauer s ohne | Kosten $ mit | Kosten $ ohne | Urteil |")
    print("|---|---|---|---|---|---|---|---|---|")
    for fall, r in ergebnisse.items():
        print(zeile_ohne(fall, r) if r else "| %s | – | – | – | – | – | – | – | Messung fehlgeschlagen |" % fall)
    if json_ziel:
        json.dump(ergebnisse, open(json_ziel, "w", encoding="utf-8"), indent=2, sort_keys=True)
    return 0 if any(ergebnisse.values()) else 2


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
    ap.add_argument("--ohne", action="store_true", help="mit gegen ohne Plugin messen (mindestens --runs 3 für ein Urteil)")
    ap.add_argument("--faelle", help="nur diese Fälle, durch Komma getrennt")
    ap.add_argument("--gleichzeitig", type=int, default=2, help="bei --ohne: so viele Fälle zugleich (je 2 Läufe)")
    a = ap.parse_args()
    evals = os.path.join(a.plugin, "evals")
    standdatei = os.path.join(evals, "stand.json")
    stand = json.load(open(standdatei, encoding="utf-8")) if os.path.exists(standdatei) else {}
    liste = faelle(evals, a.alle)
    nur_regel = [f for f in regel_faelle(a.plugin) if f not in liste] if a.regeln else []
    liste += nur_regel
    if a.faelle:
        liste = [f.strip() for f in a.faelle.split(",") if f.strip()]
        fehlt = [f for f in liste if not os.path.isfile(os.path.join(evals, f, "prompt.md"))]
        if fehlt:
            print("Unbekannte Messfälle: %s" % ", ".join(fehlt))
            return 2
    if a.trocken:
        print("Würde messen (%d Fälle, je %d Lauf): %s" % (len(liste), a.runs, ", ".join(liste)))
        return 0
    if not (shutil.which("bwrap") and shutil.which("socat")):
        print("Messung nicht möglich: bubblewrap und socat fehlen (apt-get install -y bubblewrap socat).")
        return 2
    if a.ohne:
        return messen_ohne(a.plugin, liste, a.runs, a.gleichzeitig, a.json)
    neu, tempo, ausfall = {}, {}, []
    for fall in liste:
        runs = a.regel_runs if fall in nur_regel else a.runs
        r = laufen(a.plugin, fall, runs)
        if r is None:
            print("Messung von %s fehlgeschlagen (Limit, Fehler im Fall?)" % fall)
            ausfall.append(fall)
            continue
        q, dauer, kosten = r
        neu[fall] = [q]
        tempo[fall] = (dauer, kosten)
        if q < SCHWELLE and ((stand.get(fall) or 0) >= SCHWELLE or fall in nur_regel):
            r2 = laufen(a.plugin, fall, runs)  # zweiter Versuch gegen Zufall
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
    if a.json:
        # null = Messung fehlgeschlagen; der Wächter zeigt dann nicht den alten Wert als grün
        json.dump({**{f: q[-1] for f, q in neu.items()}, **{f: None for f in ausfall}}, open(a.json, "w", encoding="utf-8"), indent=2, sort_keys=True)
    if a.speichern and not rueckschritt:
        stand.update({f: q[-1] for f, q in neu.items()})
        json.dump(stand, open(standdatei, "w", encoding="utf-8"), indent=2, ensure_ascii=False, sort_keys=True)
        print("Stand gespeichert: %s" % standdatei)
    if not neu:
        return 2
    return 1 if rueckschritt else 0


if __name__ == "__main__":
    sys.exit(main())
