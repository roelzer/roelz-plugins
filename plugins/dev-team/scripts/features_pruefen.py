#!/usr/bin/env python3
"""Prüft docs/features.json: gültig, jede bestandene Anforderung hat einen Beleg, Fortschritt in einer Zeile.

Grundlage: Anthropic, „Effective harnesses for long-running agents“ – Feature-Liste als JSON, alles beginnt mit
passes=false, umgeschaltet wird nur nach einem echten Ende-zu-Ende-Test, eine Anforderung je Durchgang.

  python3 features_pruefen.py [docs/features.json] [--naechstes]
Exit 0 = gültig (auch wenn noch nicht alles bestanden ist), 1 = Fehler (Beleg fehlt, kaputtes JSON, doppelte id).
--naechstes druckt die nächste offene Anforderung (für den nächsten Durchgang).
"""
import json
import sys


def pruefen(daten):
    fehler = []
    ids = set()
    for f in daten.get("features", []):
        fid = f.get("id")
        if not fid or fid in ids:
            fehler.append(f"Anforderung ohne eindeutige id: {f.get('titel', '?')}")
        ids.add(fid)
        if not isinstance(f.get("passes"), bool):
            fehler.append(f"{fid}: passes muss true oder false sein")
        if f.get("passes") and not str(f.get("beleg", "")).strip():
            fehler.append(f"{fid}: als bestanden markiert, aber ohne Beleg (Testname/Befehl und Commit)")
        if not str(f.get("abnahme", "")).strip():
            fehler.append(f"{fid}: Abnahme-Kriterium fehlt")
    return fehler


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pfad = args[0] if args else "docs/features.json"
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
    except FileNotFoundError:
        print(f"Keine Feature-Liste ({pfad}).")
        return 0
    except ValueError as e:
        print(f"FEHLER: {pfad} ist kein gültiges JSON ({e}).")
        return 1
    fehler = pruefen(daten)
    feats = daten.get("features", [])
    fertig = sum(1 for f in feats if f.get("passes"))
    if "--naechstes" in sys.argv:
        offen = next((f for f in feats if not f.get("passes")), None)
        print(json.dumps(offen, ensure_ascii=False) if offen else "ALLE BESTANDEN")
        return 1 if fehler else 0
    for x in fehler:
        print("FEHLER: " + x)
    print(f"Feature-Liste: {fertig}/{len(feats)} bestanden.")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
