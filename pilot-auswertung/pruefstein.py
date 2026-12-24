#!/usr/bin/env python3
"""Prüfstein ohne Nachbessern: drei neue Aufgaben, geschrieben von einem anderen Modell (Gemini), vorher eingefroren.

Antwort auf das Audit vom 06.12.2026 (`docs/AUDIT-2026-12-06.md`): Die Regel für deutsche Zahlen (Dev-Team 3.64) wurde an
denselben Aufgaben nachgebessert und nachgemessen, und alle Aufgaben, Fallen und Abnahmen stammten vom selben Autor.
Hier schreibt Gemini Aufgabe und verdeckte Abnahme; Claude prüft nur Lauffähigkeit und Fairness an einer eigenen
Referenzlösung. Danach wird eingefroren (eigener Commit), erst dann laufen die Arme `pruef` und `devteam`.

Nutzt die Mechanik von `vergleich.py` (Fälle, Ausgangsstand, Sammeln, Abnahme im Sandkasten, Wertung), nur mit eigenen
Ordnern unter `pruefstein/`. Die Arm-Prompts sind dieselben wie im großen Vergleich (`vergleich/arme/`).

  python3 pilot-auswertung/pruefstein.py erzeugen p1 [--modell M]    # Gemini schreibt Aufgabe + Abnahme (Rohantwort bleibt)
  python3 pilot-auswertung/pruefstein.py referenz                    # Abnahme gegen Referenz und leeren Ordner (bwrap)
  python3 pilot-auswertung/pruefstein.py einfrieren                  # einmal, vor dem ersten Lauf
  python3 pilot-auswertung/pruefstein.py pruefsummen
  python3 pilot-auswertung/pruefstein.py vorbereiten --stand <commit> --ziel D
  python3 pilot-auswertung/pruefstein.py laufen --ziel D --arm pruef|devteam [--aufgaben p1,p2] [--runs 3]
  python3 pilot-auswertung/pruefstein.py sammeln <ergebnis.json> ...  # Limit-gestörte Läufe landen in limit-gestoert/
  python3 pilot-auswertung/pruefstein.py abnahme
  python3 pilot-auswertung/pruefstein.py tabelle

Keine Schlüssel in Dateien: Gemini bekommt nur einen Bearer-Platzhalter, den echten Schlüssel setzt der Proxy ein.
"""
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PS = os.path.join(HIER, "pruefstein")
AUFGABEN_JSON = os.path.join(PS, "aufgaben.json")
GEMINI_ROH = os.path.join(PS, "gemini")
LIMIT_DIR = os.path.join(PS, "limit-gestoert")

_spec = importlib.util.spec_from_file_location("vergleich", os.path.join(HIER, "vergleich.py"))
vg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vg)

ARME = {"pruef": vg.ARME["pruef"], "devteam": "Dev-Team (/dev-team:auftrag)"}
LAEUFE_JE_ARM = 3
LIMIT = re.compile(r"hit your .*limit|usage limit|rate limit|limit · resets|overloaded|529", re.I)


def aufgaben():
    if not os.path.exists(AUFGABEN_JSON):
        return {}
    return json.load(open(AUFGABEN_JSON, encoding="utf-8"))


def umbiegen():
    """Lenkt vergleich.py auf die Ordner des Prüfsteins um. Arm-Prompts bleiben die des großen Vergleichs."""
    vg.VG = PS
    vg.ABNAHME = os.path.join(PS, "abnahme")
    vg.AUFTRAEGE = os.path.join(PS, "auftraege")
    vg.LAEUFE = os.path.join(PS, "laeufe")
    vg.EINGEFROREN = os.path.join(PS, "EINGEFROREN.md")
    vg.AUFTRAG = {k: (a["ordner"], a["kurzname"], a["skript"], a["programm"]) for k, a in aufgaben().items()}
    vg.HAUPT_AUFTRAEGE = tuple(sorted(vg.AUFTRAG))
    vg.ALLE_ARME = dict(ARME)
    vg.fall_name = fall_name


def fall_name(name):
    m = re.fullmatch(r"vg-(p\d)-(pruef|devteam)", name or "")
    return (m.group(1), m.group(2)) if m else (None, None)


# ---------------------------------------------------------------- Gemini schreibt die Aufgaben

GEMINI_MODELLE = ["gemini-3.1-pro-preview", "gemini-pro-latest", "gemini-3.8-flash", "gemini-3.7-flash",
                  "gemini-3.6-flash", "gemini-3.5-flash", "gemini-flash-latest", "gemini-3-flash-preview",
                  "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]
# Stand 06.12.2026: Pro- und 3.5–3.8-Flash-Modelle antworten mit 429 (Tageskontingent der Gratis-Stufe durch die
# Blindprüfung vom Vortag aufgebraucht); gemini-3-flash-preview antwortet.


def gemini(nachrichten, modelle):
    versuche = []
    for modell in modelle:
        kopf = {"Content-Type": "application/json", "User-Agent": "pruefstein-aufgaben",
                "Authorization": "Bearer " + (os.environ.get("GEMINI_API_KEY", "").strip() or "platzhalter")}
        koerper = {"model": modell, "temperature": 1.0, "response_format": {"type": "json_object"}, "messages": nachrichten}
        req = urllib.request.Request(vg.GEMINI, data=json.dumps(koerper).encode(), headers=kopf)
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                antwort = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in vg.GEMINI_WEITER:
                versuche.append(f"{modell}: {e.code}")
                continue
            raise vg.Fehler(f"Gemini HTTP {e.code}: {e.read()[:300]!r}")
        return modell, antwort["choices"][0]["message"]["content"] or "", versuche
    raise vg.Fehler("Alle Gemini-Modelle erschöpft: " + ", ".join(versuche))


def cmd_erzeugen(a):
    if os.path.exists(os.path.join(PS, "EINGEFROREN.md")):
        raise vg.Fehler("schon eingefroren – keine neuen Aufgaben mehr")
    vorhanden = aufgaben()
    themen = [f"- {k}: {x['kurzname']}" for k, x in sorted(vorhanden.items()) if k != a.kennung]
    system = vg.lies(os.path.join(PS, "gemini-auftrag.md"))
    nutzer = (f"Kennung dieser Aufgabe: {a.kennung}.\n"
              + ("Schon vergebene Themen (wähle ein deutlich anderes Thema und andere Fallen):\n" + "\n".join(themen)
                 if themen else "Es ist die erste von drei Aufgaben.") + "\n")
    thema = os.path.join(PS, "themen", a.kennung + ".md")  # nur bei schwer.py: Thema vorgegeben, Fallen wählt Gemini
    if os.path.exists(thema):
        nutzer = f"Kennung dieser Aufgabe: {a.kennung}.\n{vg.lies(thema)}\n"
    nachrichten = [{"role": "system", "content": system}, {"role": "user", "content": nutzer}]
    if a.rueckmeldung:
        runde = 2
        while os.path.exists(os.path.join(GEMINI_ROH, f"{a.kennung}-runde{runde}.json")):
            runde += 1
        letzte = f"{a.kennung}-runde{runde - 1}.json" if runde > 2 else f"{a.kennung}.json"
        alt = json.load(open(os.path.join(GEMINI_ROH, letzte), encoding="utf-8"))
        nachrichten = alt["nachrichten"] + [{"role": "assistant", "content": alt["antwort"]},
                        {"role": "user", "content": vg.lies(a.rueckmeldung)}]
    modelle = [a.modell] + [m for m in GEMINI_MODELLE if m != a.modell] if a.modell else GEMINI_MODELLE
    modell, antwort, versuche = gemini(nachrichten, modelle)
    d = json.loads(re.search(r"\{.*\}", antwort, re.S).group(0))
    os.makedirs(GEMINI_ROH, exist_ok=True)
    roh_pfad = os.path.join(GEMINI_ROH, f"{a.kennung}-runde{runde}.json" if a.rueckmeldung else f"{a.kennung}.json")
    with open(roh_pfad, "w", encoding="utf-8") as f:
        json.dump({"kennung": a.kennung, "modell": modell, "versuche": versuche, "zeit": vg.jetzt_iso(),
                   "nachrichten": nachrichten, "antwort": antwort}, f, ensure_ascii=False, indent=2)
    ordner = re.sub(r"[^a-z0-9-]", "", d["ordner"].lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss"))
    if not ordner.startswith(a.kennung + "-"):
        ordner = f"{a.kennung}-{ordner}"
    programm = os.path.basename(d["programm"])
    skript = f"{a.kennung}_{ordner.split('-', 1)[1].replace('-', '_')}.py"
    os.makedirs(os.path.join(PS, "auftraege", ordner), exist_ok=True)
    with open(os.path.join(PS, "auftraege", ordner, "auftrag.md"), "w", encoding="utf-8") as f:
        f.write(d["auftrag"].strip() + "\n")
    os.makedirs(os.path.join(PS, "abnahme"), exist_ok=True)
    with open(os.path.join(PS, "abnahme", skript), "w", encoding="utf-8") as f:
        f.write(d["abnahme_py"].rstrip() + "\n")
    gem = os.path.join(PS, "abnahme", "gemeinsam.py")
    if not os.path.exists(gem):
        shutil.copy2(os.path.join(HIER, "vergleich", "abnahme", "gemeinsam.py"), gem)
    vorhanden[a.kennung] = {"ordner": ordner, "kurzname": d["kurzname"], "skript": skript, "programm": programm,
                            "fallen": d.get("fallen", []), "modell": modell}
    with open(AUFGABEN_JSON, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(vorhanden.items())), f, ensure_ascii=False, indent=2)
    print(f"{a.kennung}: {d['kurzname']} ({modell}; {', '.join(versuche) or 'erster Versuch'}) -> {ordner}, {skript}")


# ---------------------------------------------------------------- Einfrieren

def eingefrorene_dateien():
    dateien = []
    for wurzel in ("auftraege", "abnahme"):
        for d, ordner, fs in os.walk(os.path.join(PS, wurzel)):
            ordner[:] = sorted(o for o in ordner if o not in ("__pycache__", ".pytest_cache"))
            dateien += [os.path.relpath(os.path.join(d, f), PS) for f in sorted(fs) if not f.endswith(".pyc")]
    dateien.append("aufgaben.json")
    return sorted(dateien)


def summen_jetzt():
    umbiegen()
    s = {rel: vg.sha256(os.path.join(PS, rel)) for rel in eingefrorene_dateien()}
    for rel in ("pruef-prompt.md", "gemeinsam.md"):  # Arm-Prompts aus dem großen Vergleich
        s[f"(vergleich/arme) {rel}"] = vg.sha256(os.path.join(vg.ARME_DIR, rel))
    for kennung in vg.HAUPT_AUFTRAEGE:
        for arm in ARME:
            for rel, inhalt in vg.fall_dateien(kennung, arm).items():
                s["(erzeugt) faelle/" + rel] = hashlib.sha256(inhalt.encode("utf-8")).hexdigest()
    return dict(sorted(s.items()))


def pruefe_eingefroren():
    alt, neu = vg.summen_eingefroren(os.path.join(PS, "EINGEFROREN.md")), summen_jetzt()
    abw = [f"geändert: {k}" for k in sorted(alt) if k in neu and neu[k] != alt[k]]
    abw += [f"fehlt: {k}" for k in sorted(alt) if k not in neu]
    abw += [f"neu, nicht eingefroren: {k}" for k in sorted(neu) if k not in alt]
    return abw


def laeufe_vorhanden():
    return any(f == "meta.json" for _, _, fs in os.walk(os.path.join(PS, "laeufe")) for f in fs)


def cmd_einfrieren(a):
    pfad = os.path.join(PS, "EINGEFROREN.md")
    if os.path.exists(pfad):
        raise vg.Fehler("EINGEFROREN.md gibt es schon.")
    if laeufe_vorhanden():
        raise vg.Fehler("Es gibt schon Läufe – Einfrieren wäre nicht mehr „vorher“.")
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    stand = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    z = ["# Eingefroren: Prüfstein ohne Nachbessern", "",
         f"Eingefroren am **{jetzt}** (Repo-Stand vor dem Einfrieren: `{stand}`), **vor dem ersten Lauf**.",
         f"Dev-Team-Stand für den Arm `devteam`: `{a.stand}` (unverändert, `vorbereiten --stand`).",
         "Ab hier ändert sich keine Aufgabe, keine Abnahme und kein Arm-Prompt mehr. Wird ein Fehler in einer Abnahme",
         "gefunden, bleibt die alte Wertung stehen; eine Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu.",
         "`python3 pilot-auswertung/pruefstein.py pruefsummen` vergleicht mit dieser Liste; `vorbereiten` und `abnahme`",
         "brechen bei einer Abweichung ab.", "",
         "| Datei (relativ zu `pilot-auswertung/pruefstein/`) | SHA-256 |", "|---|---|"]
    z += [f"| `{k}` | `{v}` |" for k, v in summen_jetzt().items()]
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n")
    print(f"eingefroren: {len(summen_jetzt())} Dateien, {jetzt}")


def verlange_eingefroren():
    abw = pruefe_eingefroren()
    if abw:
        raise vg.Fehler("Nicht mehr im eingefrorenen Stand:\n  " + "\n  ".join(abw))


def cmd_pruefsummen(a):
    verlange_eingefroren()
    print(f"unverändert seit dem Einfrieren ({len(summen_jetzt())} Dateien)")


# ---------------------------------------------------------------- Referenz, Fälle, Läufe

def cmd_referenz(a):
    umbiegen()
    for kennung in sorted(vg.AUFTRAG):
        for name, ordner in (("Referenz", os.path.join(PS, "abnahme", "referenz", kennung)), ("leer", None)):
            faelle, aus = vg.abnahme_eines(ordner, kennung, timeout=600)
            w = vg.bewerte(faelle)
            fail = [f"{f['id']}: {f['info'][:160]}" for f in faelle if f["ok"] is False]
            print(f"{kennung} {name}: bestanden={w['bestanden']} pflicht={w['pflicht']} robust={w['robust']} "
                  f"schwer={w['schwer']}")
            if name == "Referenz" or a.voll:
                for x in fail:
                    print("   FAIL", x)


def cmd_vorbereiten(a):
    umbiegen()
    verlange_eingefroren()
    ziel = os.path.abspath(a.ziel)
    if os.path.exists(ziel):
        shutil.rmtree(ziel)
    dt_ziel = os.path.join(ziel, "dev-team")
    stand = vg.kopiere_dev_team(dt_ziel, a.stand)
    version = json.load(open(os.path.join(dt_ziel, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]
    namen = vg.schreibe_faelle(os.path.join(dt_ziel, vg.EVAL_DIR), ["devteam"])
    namen += vg.schreibe_leer(ziel, ["pruef"])
    with open(os.path.join(ziel, "STAND.json"), "w", encoding="utf-8") as f:
        json.dump({"messung": "Prüfstein", "dev_team_version": version, "repo_stand": stand, "faelle": namen,
                   "vorbereitet": vg.jetzt_iso()}, f, indent=2)
    print(f"vorbereitet unter {ziel}: dev-team {version} (Stand {stand[:7]}), Fälle {', '.join(namen)}")


def cmd_laufen(a):
    """Startet das Messwerkzeug (claude plugin eval) für einen Arm; Grenzen wie im großen Vergleich, höchstens 2 parallel."""
    umbiegen()
    verlange_eingefroren()
    ziel = os.path.abspath(a.ziel)
    plugin = "dev-team" if a.arm == "devteam" else "vergleich-leer"
    muster = f"vg-p[{''.join(k[1:] for k in a.aufgaben.split(','))}]-{a.arm}" if a.aufgaben else f"vg-p*-{a.arm}"
    roh = os.path.join(PS, "laeufe", "roh")
    os.makedirs(roh, exist_ok=True)
    name = f"{a.arm}-{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S')}"
    befehl = ["claude", "plugin", "eval", os.path.join(ziel, plugin), "--eval-dir", vg.EVAL_DIR, "--case", muster,
              "--runs", str(a.runs), "--ablation", "none", "--scaffold", "--keep-temp", "--trust-plugin",
              "--allow-tools", *vg.WERKZEUGE[3:], "--model", vg.MODELL, "-j", str(min(a.gleichzeitig, 2)),
              "--no-publish", "--threshold", "0", "--json", os.path.join(roh, name + ".json"),
              "--output-dir", os.path.join(roh, name)]
    print(" ".join(befehl), flush=True)
    rc = subprocess.run(befehl).returncode
    print(f"Messwerkzeug beendet (rc={rc}); Ergebnis {os.path.join(roh, name + '.json')}")
    if os.path.exists(os.path.join(roh, name + ".json")):
        cmd_sammeln(argparse.Namespace(json=[os.path.join(roh, name + ".json")]))


def cmd_sammeln(a):
    umbiegen()
    vg.cmd_sammeln(a)
    # Läufe mit Limit-Fehler zählen nicht: aus laeufe/ nach limit-gestoert/ (meta bleibt zur Nachvollziehbarkeit)
    for ordner, meta in vg.alle_laeufe():
        if meta.get("fehler") and LIMIT.search(str(meta["fehler"])):
            ziel = os.path.join(LIMIT_DIR, f"{meta['auftrag']}-{meta['arm']}-{meta['lauf']}")
            os.makedirs(LIMIT_DIR, exist_ok=True)
            shutil.move(ordner, ziel)
            print(f"limit-gestört, zählt nicht: {meta['auftrag']}/{meta['arm']}/{meta['lauf']} ({meta['fehler'][:80]})")


def cmd_abnahme(a):
    umbiegen()
    verlange_eingefroren()
    vg.verlange_eingefroren = lambda: None  # Prüfung oben gilt für den Prüfstein
    vg.cmd_abnahme(argparse.Namespace(neu=a.neu, arme=None, auftraege=None))


def cmd_tabelle(a):
    umbiegen()
    print(tabelle_text(vg.alle_laeufe()))


def tabelle_text(laeufe):
    z = ["| Arm | Läufe | bestanden | schwere Fehler (Summe) | Läufe mit schwerem Fehler | robust | Kosten $ je Lauf | Dauer min je Lauf |",
         "|---|---|---|---|---|---|---|---|"]
    for arm, armname in ARME.items():
        g = [(o, m) for o, m in laeufe if m["arm"] == arm]
        d = vg.zelle_daten(g)
        mit_schwer = sum(1 for s in d["schwer"] if s)
        rob = vg.mit_streuung([r * 100 for r in d["robust"]], 0, " %")
        z.append(f"| {armname} | {d['n']} | {d['bestanden']}/{d['geprueft']} | {sum(d['schwer'])} | {mit_schwer}/{d['geprueft']} "
                 f"| {rob} | {vg.mit_streuung(d['kosten'])} | {vg.mit_streuung(d['dauer'], 1)} |")
    z += ["", "| Aufgabe | Arm | bestanden | schwere Fehler je Lauf | schwere Fälle (Anzahl Läufe) | Kosten $ | Dauer min |",
          "|---|---|---|---|---|---|---|"]
    for kennung in sorted(vg.AUFTRAG):
        for arm in ARME:
            g = [(o, m) for o, m in laeufe if m["arm"] == arm and m["auftrag"] == kennung]
            d = vg.zelle_daten(g)
            ids = ", ".join(f"{i} ({n}×)" for i, n in sorted(d["schwer_ids"].items())) or "–"
            z.append(f"| {kennung} {vg.AUFTRAG[kennung][1]} | {arm} | {d['bestanden']}/{d['geprueft']} "
                     f"| {' / '.join(str(s) for s in d['schwer']) or '–'} | {ids} | {vg.mit_streuung(d['kosten'])} "
                     f"| {vg.mit_streuung(d['dauer'], 1)} |")
    return "\n".join(z)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="befehl", required=True)
    s = sub.add_parser("erzeugen")
    s.add_argument("kennung")
    s.add_argument("--modell")
    s.add_argument("--rueckmeldung", help="Datei mit Rückmeldung zur Lauffähigkeit (zweite Runde, Gemini bessert selbst)")
    s.set_defaults(fn=cmd_erzeugen)
    s = sub.add_parser("referenz")
    s.add_argument("--voll", action="store_true")
    s.set_defaults(fn=cmd_referenz)
    s = sub.add_parser("einfrieren")
    s.add_argument("--stand", required=True, help="Commit des Dev-Teams, gegen den gemessen wird")
    s.set_defaults(fn=cmd_einfrieren)
    sub.add_parser("pruefsummen").set_defaults(fn=cmd_pruefsummen)
    s = sub.add_parser("vorbereiten")
    s.add_argument("--ziel", required=True)
    s.add_argument("--stand", required=True)
    s.set_defaults(fn=cmd_vorbereiten)
    s = sub.add_parser("laufen")
    s.add_argument("--ziel", required=True)
    s.add_argument("--arm", required=True, choices=list(ARME))
    s.add_argument("--aufgaben")
    s.add_argument("--runs", type=int, default=LAEUFE_JE_ARM)
    s.add_argument("--gleichzeitig", type=int, default=2)
    s.set_defaults(fn=cmd_laufen)
    s = sub.add_parser("sammeln")
    s.add_argument("json", nargs="+")
    s.set_defaults(fn=cmd_sammeln)
    s = sub.add_parser("abnahme")
    s.add_argument("--neu", action="store_true")
    s.set_defaults(fn=cmd_abnahme)
    sub.add_parser("tabelle").set_defaults(fn=cmd_tabelle)
    a = p.parse_args(argv)
    try:
        a.fn(a)
    except vg.Fehler as e:
        print(f"Fehler: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
