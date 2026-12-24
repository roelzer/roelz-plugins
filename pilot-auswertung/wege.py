#!/usr/bin/env python3
"""Vier Wege im Vergleich (Dev-Team 4.0): gleiche eingefrorene Aufgaben, gleiches Modell, gleichzeitig.

Nutzt Aufgaben und verdeckte Abnahme von `vergleich.py` (a1–a6), `pruefstein.py` (p1–p3), `schwer.py` (s1–s4) und `kurz.py` (k1–k4) unverändert; neu sind nur die
Wege (Arme). Ein Weg ist ein Plugin-Ordner plus ein Vorsatz vor dem Auftrag. Ergebnisse liegen getrennt unter
`wege/laeufe/<aufgabe>/<weg>/`, die alten Messungen bleiben unberührt.

  python3 pilot-auswertung/wege.py laufen --weg ohne --aufgaben p1,p2,p3,a3,a5 --runs 3
  python3 pilot-auswertung/wege.py laufen --weg stand --plugin <Ordner dev-team> --name dt-3.94.0
  python3 pilot-auswertung/wege.py laufen --weg fremd --plugin <Ordner superpowers> --name superpowers
  python3 pilot-auswertung/wege.py abnahme
  python3 pilot-auswertung/wege.py tabelle

Fremder Code läuft nur in bwrap ohne Netz (claude plugin eval und Abnahme). Limit-gestörte Läufe zählen nicht.
"""
import argparse
import datetime as dt
import importlib.util
import json
import os
import shutil
import statistics
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WEGE_DIR = os.path.join(HIER, "wege")
LAEUFE = os.path.join(WEGE_DIR, "laeufe")
MODELL = "claude-opus-5-6"
EVAL_DIR = "wege-evals"
with open(os.path.join(HIER, "..", "plugins", "dev-team", "wissen", "fallen.md"), encoding="utf-8") as _f:
    FALLEN = _f.read().rstrip()
# Weg: (Vorlage aus vergleich.py, Vorsatz vor dem Auftrag, braucht --plugin)
WEGE = {
    "ohne": ("ohne", "", False),
    "pruef": ("pruef", "", False),
    "stand": ("ohne", "/dev-team:auftrag ", True),
    "voll": ("ohne", "/dev-team:auftrag voll ", True),
    "fremd": ("ohne", "", True),
    # Gegenprobe: nur der eine Fachsatz aus grundgesetz/pruefen.md, ohne Ablauf und ohne Prüfer
    # nur der Text der Fallenliste, kein Ablauf und kein Agent
    "fallen": ("ohne", FALLEN + "\n\n---\n\n", False),
    "wissen": ("ohne", "Fachregel: Deutsche Zahlen sind Pflicht bei jeder Zahleneingabe (Kommandozeile, Formular, Datei): "
               "Dezimalkomma und Tausenderpunkt (`0,05`, `1.250,5`) werden richtig gelesen, nicht abgelehnt und nie still "
               "falsch (`1.250` ist 1250, nicht 1,25; `1.000` ist tausend). Je Eingabeweg ein Test mit diesen Werten; "
               "Mehrdeutiges wie `1,250` mit Meldung statt Raten.\n\nAuftrag: ", False),
}


def _lade(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HIER, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


vg = _lade("vergleich")
ps = _lade("pruefstein")  # eigene Kopie von vergleich.py, auf den Prüfstein umgelenkt
ps.umbiegen()
sw = _lade("schwer").ps  # schwerere Aufgaben s1–s4, ebenfalls mit eigener Kopie
sw.umbiegen()
kz = _lade("kurz").ps  # kurze Laien-Aufträge k1–k4, ebenfalls mit eigener Kopie
kz.umbiegen()


def modul(kennung):
    m = {"p": ps.vg, "s": sw.vg, "k": kz.vg}.get(kennung[0], vg)
    if kennung not in m.AUFTRAG:
        raise vg.Fehler("unbekannte Aufgabe " + kennung)
    m.ALLE_ARME = {**m.ALLE_ARME, "ohne": vg.ARME["ohne"]}  # der Prüfstein kennt nur pruef und devteam
    return m


def fall_dateien(kennung, weg):
    """Messfall wg-<aufgabe>: Ausgangsstand, Grenzen und Werkzeuge wie im großen Vergleich, nur der Vorsatz wechselt."""
    vorlage, vorsatz, _ = WEGE[weg]
    alt, neu = "vg-%s-%s" % (kennung, vorlage), "wg-" + kennung
    erg = {}
    for rel, inhalt in modul(kennung).fall_dateien(kennung, vorlage).items():
        if rel.endswith("/case.yaml"):
            inhalt = inhalt.replace(alt, neu)
        if rel.endswith("/prompt.md"):
            kopf, trenner, text = inhalt.partition("\n---\n\n")
            inhalt = kopf + trenner + vorsatz + text
        erg[rel.replace(alt, neu, 1)] = inhalt
    return erg


def vorbereiten(ziel, weg, aufgaben, plugin=None):
    if WEGE[weg][2]:
        if not plugin:
            raise vg.Fehler("--plugin fehlt für Weg " + weg)
        shutil.copytree(plugin, ziel, symlinks=True, ignore=shutil.ignore_patterns(".git", "results", "__pycache__"))
    else:
        os.makedirs(os.path.join(ziel, ".claude-plugin"))
        with open(os.path.join(ziel, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
            json.dump({"name": "vergleich-leer", "version": "1.0.0", "description": "Leeres Mess-Plugin"}, f)
    for k in aufgaben:
        for rel, inhalt in fall_dateien(k, weg).items():
            pfad = os.path.join(ziel, EVAL_DIR, rel)
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(inhalt)
            if rel.endswith(".sh"):
                os.chmod(pfad, 0o755)


def benutzte_modelle(trace):
    modelle = set()
    if trace and os.path.exists(trace):
        for zeile in open(trace, encoding="utf-8", errors="replace"):
            if '"modelUsage"' in zeile:
                try:
                    modelle |= set((json.loads(zeile).get("modelUsage") or {}))
                except ValueError:
                    pass
    return sorted(modelle)


def cmd_laufen(a):
    for m in (ps, vg, sw, kz):
        m.verlange_eingefroren()
    aufgaben = a.aufgaben.split(",")
    name = a.name or a.weg
    stempel = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S")
    roh = os.path.abspath(os.path.join(a.roh, "%s-%s" % (name, stempel)))
    ziel = os.path.join(roh, "plugin")
    os.makedirs(roh)
    vorbereiten(ziel, a.weg, aufgaben, a.plugin)
    ergebnis = os.path.join(roh, "ergebnis.json")
    befehl = ["claude", "plugin", "eval", ziel, "--eval-dir", EVAL_DIR, "--case", "wg-*", "--runs", str(a.runs),
              "--ablation", "none", "--scaffold", "--keep-temp", "--trust-plugin", "--allow-tools", *vg.WERKZEUGE[3:],
              "--model", a.modell, "-j", str(a.gleichzeitig), "--no-publish", "--threshold", "0",
              "--json", ergebnis, "--output-dir", os.path.join(roh, "aus")]
    print(" ".join(befehl), flush=True)
    with open(os.path.join(roh, "log.txt"), "w") as log:
        rc = subprocess.run(befehl, stdout=log, stderr=log).returncode
    print("Messwerkzeug beendet (rc=%d): %s" % (rc, roh))
    if os.path.exists(ergebnis):
        sammeln(ergebnis, name, a.modell)
    return 0


def sammeln(ergebnis, name, modell, laeufe=None):
    daten = json.load(open(ergebnis, encoding="utf-8"))
    plugins = (daten.get("suite") or {}).get("plugins") or []
    for fall in daten.get("cases", []):
        k = fall["name"][len("wg-"):]
        m = modul(k)
        m.LAEUFE = laeufe or LAEUFE
        for armname, ls in (fall.get("arms") or {}).items():
            for i, lauf in enumerate(ls):
                if lauf.get("error") and (not lauf.get("turns") or ps.LIMIT.search(str(lauf["error"]))):
                    print("zählt nicht (Limit oder nie gestartet): %s/%s %s" % (k, name, str(lauf["error"])[:100]))
                    continue
                m.sammle_lauf(k, name, armname, i, lauf, daten, plugins, ergebnis)
    for ordner, meta in alle(laeufe):
        if "modell" not in meta and meta["arm"] == name:
            meta["modell"] = modell
            meta["modelle_benutzt"] = benutzte_modelle(os.path.join(ordner, "trace.jsonl"))
            json.dump(meta, open(os.path.join(ordner, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def alle(laeufe=None):
    basis, erg = laeufe or LAEUFE, []
    for d, _, fs in sorted(os.walk(basis)):
        if "meta.json" in fs and os.path.relpath(d, basis).count(os.sep) == 2:
            erg.append((d, json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))))
    return erg


def cmd_abnahme(a):
    for m in (ps, vg, sw, kz):
        m.verlange_eingefroren()
    for ordner, meta in alle():
        ziel = os.path.join(ordner, "abnahme.json")
        if os.path.exists(ziel) and not a.neu:
            continue
        m = modul(meta["auftrag"])
        faelle, aus = m.abnahme_eines(os.path.join(ordner, "arbeit"), meta["auftrag"])
        w = m.bewerte(faelle)
        json.dump({"faelle": faelle, "wertung": w}, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        with open(os.path.join(ordner, "abnahme.log"), "w", encoding="utf-8") as f:
            f.write(aus)
        print("%s/%s bestanden=%s schwer=%s robust=%s" % (meta["auftrag"], meta["arm"], w["bestanden"], w["schwer"], w["robust"]))


def auswerten(laeufe):
    """[(meta, wertung)] -> {(aufgabe, weg): Kennzahlen}; dazu je Weg die Zeile „alle“."""
    gruppen = {}
    for meta, w in laeufe:
        for schluessel in ((meta["auftrag"], meta["arm"]), ("alle", meta["arm"])):
            gruppen.setdefault(schluessel, []).append((meta, w))
    erg = {}
    for s, g in gruppen.items():
        kosten = [m["kosten_usd"] for m, _ in g if m.get("kosten_usd") is not None]
        dauer = [m["dauer_s"] / 60 for m, _ in g if m.get("dauer_s") is not None]
        rob = [w["robust"][0] / w["robust"][1] for _, w in g if w["robust"][1]]
        erg[s] = {"n": len(g), "bestanden": sum(1 for _, w in g if w["bestanden"]),
                  "mit_schwer": sum(1 for _, w in g if w["schwer"]),
                  "robust": statistics.mean(rob) if rob else None,
                  "kosten": statistics.mean(kosten) if kosten else None,
                  "kosten_streu": statistics.stdev(kosten) if len(kosten) > 1 else 0.0,
                  "dauer": statistics.mean(dauer) if dauer else None,
                  "dauer_streu": statistics.stdev(dauer) if len(dauer) > 1 else 0.0,
                  "agenten": statistics.mean([m.get("agent_aufrufe") or 0 for m, _ in g])}
    return erg


def cmd_tabelle(a):
    ls = [(m, json.load(open(os.path.join(o, "abnahme.json"), encoding="utf-8"))["wertung"]) for o, m in alle()
          if os.path.exists(os.path.join(o, "abnahme.json"))]
    erg = auswerten(ls)
    print("| Aufgabe | Weg | Läufe | bestanden | mit schwerem Fehler | robust | Kosten $ | Dauer min | Agenten |\n|---|---|---|---|---|---|---|---|---|")
    for (k, weg), z in sorted(erg.items()):
        print("| %s | %s | %d | %d | %d | %s | %.2f ± %.2f | %.1f ± %.1f | %.1f |" % (
            k, weg, z["n"], z["bestanden"], z["mit_schwer"], "–" if z["robust"] is None else "%d %%" % round(100 * z["robust"]),
            z["kosten"] or 0, z["kosten_streu"], z["dauer"] or 0, z["dauer_streu"], z["agenten"]))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="befehl", required=True)
    s = sub.add_parser("laufen")
    s.add_argument("--weg", required=True, choices=list(WEGE))
    s.add_argument("--name", help="Name des Wegs in der Auswertung (Standard: --weg)")
    s.add_argument("--plugin", help="Plugin-Ordner (Dev-Team-Stand oder fremdes Plugin)")
    s.add_argument("--aufgaben", default="p1,p2,p3,a3,a5")
    s.add_argument("--runs", type=int, default=3)
    s.add_argument("--gleichzeitig", type=int, default=2)
    s.add_argument("--modell", default=MODELL)
    s.add_argument("--roh", default="/tmp/wege-roh", help="Rohdaten, kommen nicht ins Repo")
    s.set_defaults(fn=cmd_laufen)
    s = sub.add_parser("abnahme")
    s.add_argument("--neu", action="store_true")
    s.set_defaults(fn=cmd_abnahme)
    sub.add_parser("tabelle").set_defaults(fn=cmd_tabelle)
    a = p.parse_args(argv)
    try:
        return a.fn(a) or 0
    except vg.Fehler as e:
        print("Fehler: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
