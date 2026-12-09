#!/usr/bin/env python3
"""Mitglieder des Rats verwalten (nur Python-Standardbibliothek). Teil des Dev-Teams (`/dev-team:rat`).

Der Standard steht in <plugin>/wissen/rat-mitglieder.json. Eigene Einstellungen stehen in
~/.claude/rat/mitglieder.json und überschreiben den Standard, aber nur die Felder,
die dort drinstehen. Eigene neue Mitglieder sind erlaubt. Im Projekt (Git-Ordner) kann
zusätzlich <projekt>/.claude/rat-mitglieder.json im gleichen Format die Besetzung nur für
dieses Projekt ändern; sie geht der eigenen Datei vor und wird nur gelesen, nie geschrieben.
Das Feld `agent` (welcher Dev-Team-Agent ein Mitglied spielt) gibt es nur im Standard; ohne `agent` läuft ein Mitglied als `berater` mit seinem `blick`.

  python3 rat.py zeigen [--json]          aktive und inaktive Mitglieder, Herkunft, Kosten
  python3 rat.py schalten <id> an|aus     ein Mitglied an- oder ausschalten
  python3 rat.py aktiv <id> [<id> ...]    genau diese Mitglieder an, alle anderen aus
  python3 rat.py neu <id> --name "…" --blick "…" [--modell sonnet|opus|haiku] [--aus] [--wenig-kontext]
  python3 rat.py pfad                     wo Standard und eigene Datei liegen
  python3 rat.py pruefen                  gültiges JSON? mindestens 3 aktiv?
  python3 rat.py protokoll-ordner [--thema "…"] [--projekt <ordner>]
                                          wohin das Protokoll kommt (docs/rat/ im Projekt,
                                          sonst ~/rat-protokolle/)

Geschrieben wird nur die eigene Datei, und zwar sicher: erst in eine temporäre Datei
im selben Ordner, dann umbenennen. Eine kaputte eigene Datei wird nie überschrieben.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODELLE = ("", "sonnet", "opus", "haiku")
KONTEXTE = ("voll", "wenig")
FELDER = ("name", "blick", "an", "modell", "kontext")
MINDESTENS = 3
ID_MUSTER = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")


class Fehler(Exception):
    pass


# ---------- Pfade ----------

def standard_pfad():
    return os.path.join(PLUGIN, "wissen", "rat-mitglieder.json")


def eigen_pfad():
    return os.path.join(os.path.expanduser("~"), ".claude", "rat", "mitglieder.json")


def projekt_pfad(start=None):
    """<Git-Wurzel>/.claude/rat-mitglieder.json oder None außerhalb eines Projekts."""
    wurzel = projekt_wurzel(start or os.getcwd())
    return os.path.join(wurzel, ".claude", "rat-mitglieder.json") if wurzel else None


def ueberlagern(eigen, projekt):
    """Eigene Datei + Projekt-Datei → eine Abweichungs-Liste; die Projekt-Datei gewinnt je Feld."""
    if projekt is None:
        return eigen
    if eigen is None:
        return projekt
    erg = {"vorsitz": dict(eigen.get("vorsitz") or {}), "mitglieder": []}
    erg["vorsitz"].update(projekt.get("vorsitz") or {})
    nach_id = {}
    for quelle in (eigen, projekt):
        liste = quelle.get("mitglieder") or []
        if not isinstance(liste, list):
            erg["mitglieder"] = liste   # Strukturfehler bleibt sichtbar für die Prüfung
            return erg
        for e in liste:
            if isinstance(e, dict) and e.get("id") in nach_id:
                nach_id[e["id"]].update(e)
            else:
                e = dict(e) if isinstance(e, dict) else e
                erg["mitglieder"].append(e)
                if isinstance(e, dict) and "id" in e:
                    nach_id[e["id"]] = e
    return erg


def lies_abweichungen():
    """(eigene Datei, eigene + Projekt-Datei, Pfad der Projekt-Datei oder None)."""
    eigen = lies_json(eigen_pfad(), fehlt_ok=True)
    pp = projekt_pfad()
    projekt = lies_json(pp, fehlt_ok=True) if pp else None
    return eigen, ueberlagern(eigen, projekt), (pp if projekt is not None else None)


# ---------- Lesen und Schreiben ----------

def lies_json(pfad, fehlt_ok=False):
    if not os.path.exists(pfad):
        if fehlt_ok:
            return None
        raise Fehler(f"Datei fehlt: {pfad}")
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
    except ValueError as e:
        raise Fehler(f"Kein gültiges JSON in {pfad}: {e}")
    if not isinstance(daten, dict):
        raise Fehler(f"{pfad}: oben muss ein Objekt {{…}} stehen.")
    return daten


def schreibe_sicher(pfad, daten):
    """Erst temporäre Datei im selben Ordner, dann umbenennen. So ist die Datei nie halb geschrieben."""
    ordner = os.path.dirname(pfad) or "."
    os.makedirs(ordner, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".mitglieder-", suffix=".tmp", dir=ordner)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(daten, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# ---------- Zusammenführen ----------

def zusammenfuehren(standard, eigen):
    """Standard + eigene Datei → eine Liste. Jedes Mitglied bekommt 'herkunft':
    'standard' (unverändert), 'angepasst' (Standard mit eigenen Feldern) oder 'eigen' (neu angelegt)."""
    eigen = eigen or {}
    vorsitz = dict(standard.get("vorsitz") or {})
    vorsitz.update(eigen.get("vorsitz") or {})
    liste = []
    nach_id = {}
    for m in standard.get("mitglieder", []):
        neu = {"modell": "", "kontext": "voll"}
        neu.update(m)
        neu["herkunft"] = "standard"
        liste.append(neu)
        nach_id[m["id"]] = neu
    for e in eigen.get("mitglieder", []) or []:
        if not isinstance(e, dict) or "id" not in e:
            continue
        felder = {k: v for k, v in e.items() if k in FELDER}
        if e["id"] in nach_id:
            ziel = nach_id[e["id"]]
            geaendert = any(ziel.get(k) != v for k, v in felder.items())
            ziel.update(felder)
            if geaendert:
                ziel["herkunft"] = "angepasst"
        else:
            neu = {"id": e["id"], "name": e["id"], "blick": "", "an": True, "modell": "", "kontext": "voll"}
            neu.update(felder)
            neu["herkunft"] = "eigen"
            liste.append(neu)
            nach_id[e["id"]] = neu
    return {"vorsitz": vorsitz, "mitglieder": liste}


def laden():
    standard = lies_json(standard_pfad())
    eigen, gesamt, _ = lies_abweichungen()
    return standard, eigen, zusammenfuehren(standard, gesamt)


def aktive(daten):
    return [m for m in daten["mitglieder"] if m.get("an") is True]


# ---------- Prüfen ----------

def pruefe_mitglied(m, wo, voll):
    fehler = []
    mid = m.get("id")
    if not isinstance(mid, str) or not ID_MUSTER.match(mid):
        fehler.append(f"{wo}: id {mid!r} ungültig (nur a–z, 0–9 und Bindestrich, höchstens 40 Zeichen).")
        mid = "?"
    for feld in ("name", "blick"):
        if feld in m or voll:
            if not isinstance(m.get(feld), str) or not m.get(feld, "").strip():
                fehler.append(f"{wo} ({mid}): '{feld}' fehlt oder ist leer.")
    if "an" in m and not isinstance(m["an"], bool):
        fehler.append(f"{wo} ({mid}): 'an' muss true oder false sein.")
    if "modell" in m and m["modell"] not in MODELLE:
        fehler.append(f"{wo} ({mid}): 'modell' muss sonnet, opus, haiku oder leer sein.")
    if "kontext" in m and m["kontext"] not in KONTEXTE:
        fehler.append(f"{wo} ({mid}): 'kontext' muss voll oder wenig sein.")
    return fehler


def pruefe_datei(daten, wo, ist_standard, standard_ids=()):
    fehler = []
    liste = daten.get("mitglieder", [] if not ist_standard else None)
    if not isinstance(liste, list):
        return [f"{wo}: 'mitglieder' muss eine Liste sein."]
    gesehen = set()
    for i, m in enumerate(liste):
        if not isinstance(m, dict):
            fehler.append(f"{wo}: Eintrag {i + 1} ist kein Objekt.")
            continue
        voll = ist_standard or m.get("id") not in standard_ids
        fehler += pruefe_mitglied(m, wo, voll)
        if m.get("id") in gesehen:
            fehler.append(f"{wo}: id {m.get('id')!r} steht doppelt drin.")
        gesehen.add(m.get("id"))
    vorsitz = daten.get("vorsitz", {})
    if not isinstance(vorsitz, dict):
        fehler.append(f"{wo}: 'vorsitz' muss ein Objekt sein.")
    elif "modell" in vorsitz and vorsitz["modell"] not in MODELLE:
        fehler.append(f"{wo}: Vorsitz-Modell muss sonnet, opus, haiku oder leer sein.")
    return fehler


def struktur_fehler(standard, eigen):
    fehler = pruefe_datei(standard, "Standard", True)
    standard_ids = {m.get("id") for m in standard.get("mitglieder") or [] if isinstance(m, dict)}
    if eigen is not None:
        fehler += pruefe_datei(eigen, "Eigene Datei", False, standard_ids)
    return fehler


def pruefen(standard, eigen):
    """Gibt (fehler, hinweise) zurück. Fehler heißt: so kann der Rat nicht tagen."""
    fehler = struktur_fehler(standard, eigen)
    hinweise = []
    if fehler:
        return fehler, hinweise
    daten = zusammenfuehren(standard, eigen)
    n = len(aktive(daten))
    if n < MINDESTENS:
        fehler.append(f"Nur {n} Mitglieder aktiv. Der Rat braucht mindestens {MINDESTENS}.")
    elif n % 2 == 0:
        hinweise.append(f"{n} Mitglieder aktiv, also eine gerade Zahl. Gleichstand ist möglich; "
                        "dann entscheidet die Bewertung aus Runde 2. Eine ungerade Zahl ist besser.")
    return fehler, hinweise


# ---------- Ändern ----------

def eigen_oder_leer():
    eigen = lies_json(eigen_pfad(), fehlt_ok=True)   # kaputte Datei → Fehler, nie überschreiben
    return eigen if eigen is not None else {"mitglieder": []}


def setze_feld(eigen, standard, mid, feld, wert):
    """Setzt ein Feld in der eigenen Datei. Entspricht der Wert dem Standard, fliegt das Feld raus,
    damit die eigene Datei nur echte Abweichungen enthält."""
    liste = eigen.setdefault("mitglieder", [])
    eintrag = next((e for e in liste if isinstance(e, dict) and e.get("id") == mid), None)
    std = next((m for m in standard.get("mitglieder", []) if m.get("id") == mid), None)
    if eintrag is None:
        eintrag = {"id": mid}
        liste.append(eintrag)
    if std is not None and std.get(feld, "" if feld == "modell" else None) == wert:
        eintrag.pop(feld, None)
        if std is not None and set(eintrag) == {"id"}:
            liste.remove(eintrag)
    else:
        eintrag[feld] = wert


def speichern_wenn_gueltig(standard, eigen):
    fehler, hinweise = pruefen(standard, eigen)
    if fehler:
        raise Fehler("Nicht gespeichert. " + " ".join(fehler))
    schreibe_sicher(eigen_pfad(), eigen)
    return hinweise


def bekannte_ids(standard, eigen):
    return [m["id"] for m in zusammenfuehren(standard, eigen)["mitglieder"]]


def schalten(mid, an):
    standard = lies_json(standard_pfad())
    eigen = eigen_oder_leer()
    if mid not in bekannte_ids(standard, eigen):
        raise Fehler(f"Kein Mitglied mit id '{mid}'. Bekannt: {', '.join(bekannte_ids(standard, eigen))}")
    setze_feld(eigen, standard, mid, "an", bool(an))
    return speichern_wenn_gueltig(standard, eigen)


def aktiv_setzen(ids):
    standard = lies_json(standard_pfad())
    eigen = eigen_oder_leer()
    alle = bekannte_ids(standard, eigen)
    unbekannt = [i for i in ids if i not in alle]
    if unbekannt:
        raise Fehler(f"Unbekannte id: {', '.join(unbekannt)}. Bekannt: {', '.join(alle)}")
    for mid in alle:
        setze_feld(eigen, standard, mid, "an", mid in ids)
    return speichern_wenn_gueltig(standard, eigen)


def neu(mid, name, blick, modell="", an=True, kontext="voll"):
    standard = lies_json(standard_pfad())
    eigen = eigen_oder_leer()
    if mid in bekannte_ids(standard, eigen):
        raise Fehler(f"Die id '{mid}' gibt es schon.")
    eintrag = {"id": mid, "name": name, "blick": blick, "an": bool(an), "modell": modell or ""}
    if kontext != "voll":
        eintrag["kontext"] = kontext
    fehler = pruefe_mitglied(eintrag, "Neues Mitglied", True)
    if fehler:
        raise Fehler(" ".join(fehler))
    eigen.setdefault("mitglieder", []).append(eintrag)
    return speichern_wenn_gueltig(standard, eigen)


# ---------- Protokoll ----------

def kurzname(text, laenge=50):
    text = text.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:laenge].rstrip("-") or "frage"


def projekt_wurzel(start):
    try:
        r = subprocess.run(["git", "-C", start, "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def protokoll_ordner(projekt=None):
    wurzel = projekt_wurzel(projekt or os.getcwd())
    if wurzel:
        return os.path.join(wurzel, "docs", "rat")
    return os.path.join(os.path.expanduser("~"), "rat-protokolle")


def protokoll_datei(thema, projekt=None, heute=None):
    heute = heute or datetime.date.today()
    ordner = protokoll_ordner(projekt)
    basis = f"{heute.isoformat()}-{kurzname(thema)}"
    pfad = os.path.join(ordner, basis + ".md")
    n = 2
    while os.path.exists(pfad):
        pfad = os.path.join(ordner, f"{basis}-{n}.md")
        n += 1
    return pfad


# ---------- Ausgabe ----------

HERKUNFT = {"standard": "Standard", "angepasst": "angepasst", "eigen": "eigenes"}


def zeige(daten, eigen_da, projekt_datei=None):
    an = aktive(daten)
    aus = [m for m in daten["mitglieder"] if m not in an]
    zeilen = [f"Aktiv ({len(an)}):"]
    for m in an:
        zusatz = [HERKUNFT[m["herkunft"]]]
        if m.get("agent"):
            zusatz.append("Agent " + m["agent"])
        if m.get("modell"):
            zusatz.append(m["modell"])
        if m.get("kontext") == "wenig":
            zusatz.append("wenig Kontext")
        zeilen.append(f"  [x] {m['id']:<18} {m['name']}  ({', '.join(zusatz)})")
    zeilen.append(f"Aus ({len(aus)}):")
    for m in aus:
        zeilen.append(f"  [ ] {m['id']:<18} {m['name']}  ({HERKUNFT[m['herkunft']]})")
    zeilen.append(f"Vorsitz: Agent vorsitz, Modell {daten['vorsitz'].get('modell') or 'wie die Hauptsitzung'}")
    zeilen.append(f"Kosten je Rat: {len(an)} + 1 Vorsitz = {len(an) + 1} Agentenläufe, "
                  f"bei knapper Lage mit Runde 2 {len(an) * 2 + 1}")
    zeilen.append("Eigene Datei: " + (eigen_pfad() if eigen_da else "keine (es gilt der Standard)"))
    if projekt_datei:
        zeilen.append("Projekt-Datei (geht vor): " + projekt_datei)
    return "\n".join(zeilen)


def main(argv=None):
    p = argparse.ArgumentParser(description="Mitglieder des Rats verwalten.")
    sub = p.add_subparsers(dest="befehl", required=True)
    z = sub.add_parser("zeigen")
    z.add_argument("--json", action="store_true")
    s = sub.add_parser("schalten")
    s.add_argument("id")
    s.add_argument("zustand", choices=["an", "aus"])
    a = sub.add_parser("aktiv")
    a.add_argument("ids", nargs="+")
    n = sub.add_parser("neu")
    n.add_argument("id")
    n.add_argument("--name", required=True)
    n.add_argument("--blick", required=True)
    n.add_argument("--modell", default="", choices=MODELLE)
    n.add_argument("--aus", action="store_true", help="angelegt, aber ausgeschaltet")
    n.add_argument("--wenig-kontext", action="store_true", help="bekommt nur die Frage, ohne Hintergrund")
    sub.add_parser("pfad")
    sub.add_parser("pruefen")
    o = sub.add_parser("protokoll-ordner")
    o.add_argument("--thema")
    o.add_argument("--projekt")
    args = p.parse_args(argv)

    try:
        if args.befehl == "zeigen":
            standard = lies_json(standard_pfad())
            eigen, gesamt, projekt_datei = lies_abweichungen()
            struktur = struktur_fehler(standard, gesamt)
            if struktur:
                raise Fehler(" ".join(struktur))
            fehler, hinweise = pruefen(standard, gesamt)
            daten = zusammenfuehren(standard, gesamt)
            for meldung in fehler + hinweise:
                print(("Fehler: " if meldung in fehler else "Hinweis: ") + meldung, file=sys.stderr)
            if args.json:
                print(json.dumps(daten, ensure_ascii=False, indent=2))
            else:
                print(zeige(daten, eigen is not None, projekt_datei))
            return 0
        if args.befehl == "pfad":
            print(f"Standard:      {standard_pfad()}")
            print(f"Eigene Datei:  {eigen_pfad()}" + ("" if os.path.exists(eigen_pfad()) else "  (noch nicht angelegt)"))
            pp = projekt_pfad()
            if pp:
                print(f"Projekt-Datei: {pp}" + ("" if os.path.exists(pp) else "  (keine)"))
            return 0
        if args.befehl == "pruefen":
            standard = lies_json(standard_pfad())
            _, gesamt, _ = lies_abweichungen()
            fehler, hinweise = pruefen(standard, gesamt)
            for h in hinweise:
                print("Hinweis: " + h)
            for f in fehler:
                print("Fehler: " + f)
            if not fehler:
                print(f"In Ordnung: {len(aktive(zusammenfuehren(standard, gesamt)))} Mitglieder aktiv.")
            return 1 if fehler else 0
        if args.befehl == "protokoll-ordner":
            if args.thema:
                print(protokoll_datei(args.thema, args.projekt))
            else:
                print(protokoll_ordner(args.projekt))
            return 0
        if args.befehl == "schalten":
            hinweise = schalten(args.id, args.zustand == "an")
        elif args.befehl == "aktiv":
            hinweise = aktiv_setzen(args.ids)
        else:
            hinweise = neu(args.id, args.name, args.blick, args.modell, not args.aus,
                           "wenig" if args.wenig_kontext else "voll")
        _, eigen, daten = laden()
        print("Gespeichert in " + eigen_pfad())
        for h in hinweise:
            print("Hinweis: " + h)
        projekt_datei = lies_abweichungen()[2]
        if projekt_datei:
            print("Hinweis: Die Projekt-Datei geht vor: " + projekt_datei)
        print(zeige(daten, eigen is not None, projekt_datei))
        return 0
    except Fehler as e:
        print("Fehler: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
