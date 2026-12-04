"""Test-Schranke: Testbefehl ausführen, Testzahl vergleichen, übersprungene Tests, Zusatzbefehle, Schnelltest."""

import json
import os
import re

from .grundlagen import PLUGIN, sh


UEBERSPRUNGEN_STANDARD = [r"(\d+)\s+skipped", r"#\s*skipped\s+(\d+)", r"skipped[=:]\s*(\d+)",
                          r"(\d+)\s+(?:todo|pending)\b", r"#\s*todo\s+(\d+)", r"(\d+)\s+xfailed"]


def letzter_lauf_pfad(hauptordner):
    return os.path.join(hauptordner, ".dev-team", "letzter-gruener-lauf.json")


def lauf(e, wurzel, hauptordner, konfig, ist_worktree, fg, rolle):
    befehl = (konfig or {}).get("testbefehl")
    if not befehl:
        e.f("Kein Testbefehl in .claude/dev-team.json (Feld 'testbefehl'). Ohne Tests ist nichts grün.")
        return None
    print("→ Testbefehl: %s" % befehl, flush=True)
    r = sh(befehl, wurzel)
    ausgabe = (r.stdout or "") + "\n" + (r.stderr or "")
    ende = "\n".join(ausgabe.strip().splitlines()[-15:])
    if r.returncode != 0:
        e.f("Testbefehl fehlgeschlagen (Exit %d). Letzte Zeilen:\n%s" % (r.returncode, ende))
    else:
        e.o("Testbefehl grün (Exit 0).")
    zahl = None
    muster = (konfig or {}).get("testzahl_muster")
    if muster:
        treffer = re.findall(muster, ausgabe)
        if treffer:
            letzter = treffer[-1]
            zahl = int(letzter[0] if isinstance(letzter, tuple) else letzter)
            e.o("Bestandene Tests: %d" % zahl)
            if zahl == 0:
                e.f("Es wurden 0 Tests ausgeführt. Ein leerer Testlauf ist nicht grün.")
            try:
                with open(letzter_lauf_pfad(hauptordner), encoding="utf-8") as f:
                    gemerkt = json.load(f)
                vorher = gemerkt.get("bestanden")
                # Nur gegen einen Vorgänger des geprüften Stands vergleichen. Ein paralleles Paket, das auf einem
                # älteren Stand gestartet ist, hat die Tests des inzwischen gemergten Nachbarn noch nicht – das
                # ist kein Testverlust (im Pilot blockierte so M3-1 das Paket M3-2).
                stand = str(gemerkt.get("commit") or "")
                if stand and sh(["git", "merge-base", "--is-ancestor", stand, "HEAD"], wurzel).returncode != 0:
                    vorher = None
                if vorher is not None and zahl < vorher:
                    (e.w if fg.deckt("testzahl") else e.f)(
                        "Weniger bestandene Tests als beim letzten grünen Lauf (%d statt %d)%s." % (
                            zahl, vorher, fg.text("testzahl")))
            except (OSError, ValueError):
                pass
        else:
            e.f("Zählmuster '%s' passt nicht auf die Testausgabe – Anzahl unbekannt." % muster)
    else:
        e.w("Kein 'testzahl_muster' in .claude/dev-team.json: Es wird nicht geprüft, ob Tests verschwunden sind.")
    uebersprungen = 0
    for m in [(konfig or {}).get("uebersprungen_muster")] + UEBERSPRUNGEN_STANDARD:
        if not m:
            continue
        for wert in re.findall(m, ausgabe, re.IGNORECASE):
            try:
                uebersprungen = max(uebersprungen, int(wert[0] if isinstance(wert, tuple) else wert))
            except ValueError:
                pass
    if uebersprungen:
        (e.w if fg.deckt("uebersprungen") else e.f)("Der Testlauf meldet %d übersprungene/offene Tests%s." % (
            uebersprungen, fg.text("uebersprungen") or " (übersprungene Tests sind nicht grün)"))
    befehle = list((konfig or {}).get("zusatzbefehle", []))
    if rolle == "projektleiter":
        befehle += list((konfig or {}).get("meilensteinbefehle", []))
    for zusatz in befehle:
        zusatz = str(zusatz).replace("${DEV_TEAM_PLUGIN}", PLUGIN).replace("$DEV_TEAM_PLUGIN", PLUGIN)
        print("→ Zusatzbefehl: %s" % zusatz, flush=True)
        z = sh(zusatz, wurzel)
        if z.returncode != 0:
            letzte = "\n".join(((z.stdout or "") + (z.stderr or "")).strip().splitlines()[-10:])
            e.f("Zusatzbefehl '%s' fehlgeschlagen (Exit %d):\n%s" % (zusatz, z.returncode, letzte))
        else:
            e.o("Zusatzbefehl '%s' grün." % zusatz)
    return zahl


def schnelllauf(e, wurzel, konfig):
    """Aufbau-Phase: nur der schnelle Testbefehl (z. B. die Tests zur Änderung), kein Zählvergleich."""
    befehl = str((konfig or {}).get("schnelltestbefehl") or "").strip()
    if not befehl:
        e.w("Kein 'schnelltestbefehl' in .claude/dev-team.json – in der Schnellprüfung liefen keine Tests, nur "
            "Diff-, Sicherheits- und Abhängigkeitsprüfung.")
        return
    befehl = befehl.replace("${DEV_TEAM_PLUGIN}", PLUGIN).replace("$DEV_TEAM_PLUGIN", PLUGIN)
    print("→ Schnelltest: %s" % befehl, flush=True)
    r = sh(befehl, wurzel)
    if r.returncode != 0:
        ende = "\n".join(((r.stdout or "") + "\n" + (r.stderr or "")).strip().splitlines()[-15:])
        e.f("Schnelltest fehlgeschlagen (Exit %d). Letzte Zeilen:\n%s" % (r.returncode, ende))
    else:
        e.o("Schnelltest grün (Exit 0).")
