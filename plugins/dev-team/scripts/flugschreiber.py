#!/usr/bin/env python3
"""Flugschreiber: eine lesbare Datei je Auftrag – wer hat wann was entschieden und warum, welche Agenten und
Schranken liefen, was es verbraucht hat.

Kein neues Protokollieren: das Skript führt nur zusammen, was ohnehin geschrieben wird:
  .dev-team/kennzahlen.jsonl   Agentenstarts und -enden (agenten-log.sh), Grundlage des Kostenwächters
  docs/AGENTEN_LOG.md          Agenten-Protokoll (Hooks)
  docs/ENTSCHEIDUNGEN.md       Entscheidungen des Projektleiters und Beschlüsse des Rats
  .claude/freigaben.md         Freigaben (Simons Ja im Chat steht wörtlich im Grund)
  docs/rat/*-beschluss.md      Rat-Protokolle
  docs/TESTNACHWEIS.md         Ergebnisse der Test-Schranke
  git log <basis>..HEAD        Commits des Arbeitszweigs

Aufruf (im Projektordner):
  flugschreiber.py [--projekt P] [--seit "JJJJ-MM-TT[ HH:MM]"] [--basis REF] [--kosten "11 $"] [--ausgabe PFAD|-]
Standard: seit Auftragsbeginn (Zeitpunkt von .dev-team/budget, sonst alles), Basis = Abzweig von main/master,
Ausgabe docs/FLUGSCHREIBER.md. Fehlende oder kaputte Quellen gelten als leer; nie ein Absturz.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import budget as _budget
except Exception:  # pragma: no cover - Flugschreiber läuft auch ohne Kostenwächter
    _budget = None

MAX_ZEITLEISTE = 300


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def zelle(text, laenge=200):
    t = re.sub(r"\s+", " ", str(text or "").replace("|", "/")).strip()
    return t if len(t) <= laenge else t[: laenge - 1] + "…"


def datum_norm(text):
    """'2026-12-05', '2026-12-05 14:03' oder '05.12.2026' -> 'JJJJ-MM-TT[ HH:MM]' oder ''."""
    text = (text or "").strip()
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?", text)
    if m:
        return m.group(1) + (" " + m.group(2) if m.group(2) else "")
    m = re.match(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text)
    if m:
        return "%s-%02d-%02d" % (m.group(3), int(m.group(2)), int(m.group(1)))
    return ""


def dauer_text(sek):
    sek = int(sek or 0)
    if sek < 60:
        return "%d s" % sek
    m = sek // 60
    return "%d min" % m if m < 60 else "%d h %02d min" % (m // 60, m % 60)


# ---------- Quellen ----------

def kennzahlen(projekt, ab_ts):
    """-> dict mit starts, enden, rollen {agent: {laeufe, dauer, modelle, ampeln}}, erster, letzter, kosten."""
    e = {"starts": 0, "enden": 0, "rollen": {}, "erster": None, "letzter": None, "kosten": 0.0, "mit_kosten": False}
    offen = {}
    for zeile in lies(os.path.join(projekt, ".dev-team", "kennzahlen.jsonl")).splitlines():
        try:
            d = json.loads(zeile)
            ts = int(d.get("ts", 0))
        except (ValueError, TypeError, AttributeError):
            continue
        if ts < ab_ts:
            continue
        agent = str(d.get("agent") or "?")
        r = e["rollen"].setdefault(agent, {"laeufe": 0, "dauer": 0, "modelle": set(), "ampeln": ""})
        e["erster"] = ts if e["erster"] is None else min(e["erster"], ts)
        e["letzter"] = ts if e["letzter"] is None else max(e["letzter"], ts)
        if d.get("ereignis") == "start":
            e["starts"] += 1
            r["laeufe"] += 1
            offen.setdefault(agent, []).append(ts)
        elif d.get("ereignis") == "ende":
            e["enden"] += 1
            if offen.get(agent):
                r["dauer"] += max(0, ts - offen[agent].pop(0))
            if d.get("modell"):
                r["modelle"].add(str(d["modell"]))
            r["ampeln"] += str(d.get("ampel") or "")
            for feld in ("kosten_usd", "kosten"):
                try:
                    if d.get(feld) is not None:
                        e["kosten"] += float(d[feld])
                        e["mit_kosten"] = True
                        break
                except (TypeError, ValueError):
                    pass
    return e


def tabellenzeilen(text):
    """Markdown-Tabellenzeilen -> Liste von Feldlisten (ohne Kopf-Trennzeile)."""
    zeilen = []
    for z in text.splitlines():
        z = z.strip()
        if not z.startswith("|") or re.match(r"^\|[\s\-:|]+\|$", z):
            continue
        zeilen.append([f.strip() for f in z.strip("|").split("|")])
    return zeilen


def agentenlog(projekt, ab):
    ereignisse = []
    for f in tabellenzeilen(lies(os.path.join(projekt, "docs", "AGENTEN_LOG.md"))):
        if len(f) < 4 or not datum_norm(f[0]):
            continue
        zeit = datum_norm(f[0])
        if zeit < ab:
            continue
        zeichen, agent, text = f[1], f[2], " | ".join(f[3:])
        art = "⛔ gesperrt" if "⛔" in zeichen else ("▶ Start" if "▶" in zeichen else "■ Ende " + zeichen.replace("■", "").strip())
        ereignisse.append((zeit, "Agent", "%s %s: %s" % (art.strip(), agent, zelle(text, 160))))
    return ereignisse


def entscheidungen(projekt, ab):
    """-> Liste (datum, wer, was, warum, kosten, quelle)."""
    liste = []
    for z in lies(os.path.join(projekt, "docs", "ENTSCHEIDUNGEN.md")).splitlines():
        z = z.strip()
        if z.startswith(("- ", "* ")):
            z = z[2:]
        z = z.strip("|").strip()
        felder = [f.strip() for f in z.split("|")]
        datum = datum_norm(felder[0]) if felder else ""
        if len(felder) < 2 or not datum or datum[:10] < ab[:10]:
            continue
        rest = felder[1:]
        zeile = " | ".join(rest)
        if re.search(r"\(\d+:\d+\)", zeile) or len(rest) >= 5 or "Rat" in rest[0]:
            wer = "Rat"
        elif "von Simon" in zeile or rest[0].lower().startswith("simon"):
            wer = "Simon"
        else:
            wer = "Projektleiter"
        if rest[0].startswith("Rat statt Simon"):   # Datum | Rat statt Simon | gewählt | Alternativen | Sicherheit
            wer, was = "Rat (statt Simon)", rest[1] if len(rest) > 1 else ""
            warum = "Alternativen: %s" % (rest[2] if len(rest) > 2 else "–")
            kosten = "Sicherheit: %s" % rest[3] if len(rest) > 3 else ""
            if len(rest) > 4:
                warum += " – " + " | ".join(rest[4:])
        elif wer == "Rat" and len(rest) >= 4:   # Datum | Frage | Beschluss (4:1) | warum | Kosten | Gegenstimme
            was = "%s → %s" % (rest[0], rest[1])
            warum, kosten = rest[2], rest[3]
            if len(rest) >= 5 and rest[4]:
                warum += " (Gegenstimme: %s)" % rest[4]
        else:
            was = rest[0]
            warum = rest[1] if len(rest) > 1 else ""
            kosten = rest[2] if len(rest) > 2 else ""
        liste.append((datum, wer, was, warum, kosten, "docs/ENTSCHEIDUNGEN.md"))
    for z in lies(os.path.join(projekt, ".claude", "freigaben.md")).splitlines():
        if z.strip().startswith("#"):
            continue
        felder = [f.strip() for f in z.split("|")]
        datum = datum_norm(felder[0]) if felder else ""
        if len(felder) < 4 or not datum or datum[:10] < ab[:10]:
            continue
        grund = " | ".join(felder[3:])
        wer = "Simon (Freigabe)" if "simon" in grund.lower() else "Projektleiter (technische Freigabe)"
        liste.append((datum, wer, "Freigabe „%s“ für %s" % (felder[1], felder[2]), grund, "", ".claude/freigaben.md"))
    return sorted(liste, key=lambda x: x[0])


def rat_protokolle(projekt, ab):
    liste = []
    for pfad in sorted(glob.glob(os.path.join(projekt, "docs", "rat", "*.md"))):
        name = os.path.basename(pfad)
        if "beschluss" not in name and "protokoll" not in name:
            continue
        datum = datum_norm(name) or datetime.fromtimestamp(os.path.getmtime(pfad)).strftime("%Y-%m-%d %H:%M")
        if datum[:10] < ab[:10]:
            continue
        text = lies(pfad)
        titel = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("#")), name)
        kern = next((l.strip(" -*") for l in text.splitlines()
                     if re.search(r"empfehlung|beschluss", l, re.I) and not l.startswith("#")), "")
        liste.append((datum, "Rat", "%s – %s ([Protokoll](rat/%s))" % (zelle(titel, 80), zelle(kern, 160), name)))
    return liste


def schranke(projekt, ab):
    ereignisse = []
    for f in tabellenzeilen(lies(os.path.join(projekt, "docs", "TESTNACHWEIS.md"))):
        if len(f) < 6 or not datum_norm(f[0]) or datum_norm(f[0]) < ab:
            continue
        frei = f[6] if len(f) > 6 and f[6] not in ("", "–", "-") else ""
        ereignisse.append((datum_norm(f[0]), "Schranke",
                           "%s Rolle %s, Stand %s: %s Tests bestanden, %s Fehler%s" % (
                               f[3], f[2], f[1], f[4], f[5], (", Freigabe " + zelle(frei, 60)) if frei else "")))
    return ereignisse


def git(projekt, *args):
    try:
        r = subprocess.run(["git", "-C", projekt] + list(args), capture_output=True, text=True, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def basis_finden(projekt):
    kopf = git(projekt, "rev-parse", "HEAD")
    for ref in ("origin/main", "main", "origin/master", "master"):
        mb = git(projekt, "merge-base", "HEAD", ref)
        if mb and mb != kopf:
            return mb, ref
    return "", ""


def commits(projekt, basis, ab):
    bereich = [basis + "..HEAD"] if basis else ["-n", "50"]
    aus = git(projekt, "log", "--date=format:%Y-%m-%d %H:%M", "--format=%ad\t%h\t%s", *bereich)
    liste = []
    for z in aus.splitlines():
        teile = z.split("\t", 2)
        if len(teile) == 3 and teile[0] >= ab:
            liste.append((teile[0], "Commit", "%s %s" % (teile[1], zelle(teile[2], 140))))
    return liste


# ---------- Bericht ----------

def bericht(projekt, seit="", basis=None, kosten=""):
    ab_ts, ab, quelle_seit = 0, "", "alles Vorhandene"
    if seit:
        ab = datum_norm(seit)
        if ab:
            ab_ts = int(datetime.strptime(ab if len(ab) > 10 else ab + " 00:00", "%Y-%m-%d %H:%M").timestamp())
            quelle_seit = "ab " + ab
    else:
        b = os.path.join(projekt, ".dev-team", "budget")
        if os.path.isfile(b):
            ab_ts = int(os.path.getmtime(b))
            ab = datetime.fromtimestamp(ab_ts).strftime("%Y-%m-%d %H:%M")
            quelle_seit = "ab Auftragsbeginn %s (.dev-team/budget)" % ab
    if basis is None:
        basis, ref = basis_finden(projekt)
        basis_text = ("Abzweig von %s (%s)" % (ref, basis[:7])) if basis else "letzte 50 Commits"
    else:
        basis_text = basis

    k = kennzahlen(projekt, ab_ts)
    ents = entscheidungen(projekt, ab)
    rat = rat_protokolle(projekt, ab)
    zeitleiste = sorted(agentenlog(projekt, ab) + schranke(projekt, ab) + commits(projekt, basis, ab) + rat,
                        key=lambda x: x[0])
    log_text = lies(os.path.join(projekt, "docs", "AGENTEN_LOG.md"))
    gesperrt = sum(1 for e in agentenlog(projekt, ab) if e[2].startswith("⛔"))
    zweig = git(projekt, "rev-parse", "--abbrev-ref", "HEAD") or "?"
    schranken = [e for e in zeitleiste if e[1] == "Schranke"]

    o = ["# Flugschreiber", "",
         "Automatisch erzeugt von `scripts/flugschreiber.py` am %s – nicht von Hand bearbeiten, neu erzeugen." %
         datetime.now().strftime("%Y-%m-%d %H:%M"), "",
         "- **Projekt:** %s · **Zweig:** %s · **Zeitraum:** %s · **Commits:** %s" % (
             os.path.basename(os.path.abspath(projekt)), zweig, quelle_seit, basis_text),
         "- **Quellen:** `.dev-team/kennzahlen.jsonl`, `docs/AGENTEN_LOG.md`, `docs/ENTSCHEIDUNGEN.md`, "
         "`.claude/freigaben.md`, `docs/rat/`, `docs/TESTNACHWEIS.md`, git log", ""]

    # Verbrauch
    o += ["## Verbrauch", ""]
    dauer = sum(r["dauer"] for r in k["rollen"].values())
    wanduhr = (k["letzter"] - k["erster"]) if k["erster"] is not None else 0
    zeile = "- **Agentenläufe:** %d gestartet, %d beendet" % (k["starts"], k["enden"])
    if gesperrt:
        zeile += ", %d vom Kostenwächter gesperrt" % gesperrt
    if _budget is not None and k["starts"]:
        try:
            maximum, quelle, _ = _budget.budget(projekt)
            zeile += " – Budget %d (%s)" % (maximum, quelle)
        except Exception:
            pass
    o.append(zeile)
    o.append("- **Agentenzeit:** %s · **erster bis letzter Lauf:** %s" % (dauer_text(dauer), dauer_text(wanduhr)))
    if k["mit_kosten"]:
        o.append("- **Kosten:** %.2f $ (aus den Kennzahlen)" % k["kosten"])
    elif kosten:
        o.append("- **Kosten:** %s (angegeben, z. B. aus `/cost`)" % zelle(kosten, 60))
    else:
        o.append("- **Kosten:** nicht erfasst (Wert aus `/cost` mit `--kosten` übergeben)")
    if schranken:
        gruen = sum(1 for e in schranken if "🟢" in e[2])
        o.append("- **Test-Schranke:** %d Läufe, %d grün, %d rot; letzter: %s" % (
            len(schranken), gruen, len(schranken) - gruen, schranken[-1][2]))
    o.append("")
    if k["rollen"]:
        o += ["| Agent | Läufe | Agentenzeit | Modell | Ampeln |", "|---|---|---|---|---|"]
        for agent, r in sorted(k["rollen"].items(), key=lambda x: (-x[1]["laeufe"], x[0])):
            o.append("| %s | %d | %s | %s | %s |" % (zelle(agent, 40), r["laeufe"], dauer_text(r["dauer"]),
                                                   zelle(", ".join(sorted(r["modelle"])) or "–", 60),
                                                   r["ampeln"] or "–"))
        o.append("")
    elif not log_text:
        o += ["Keine Agentenläufe erfasst.", ""]

    # Entscheidungen
    o += ["## Entscheidungen – wer, wann, was, warum", ""]
    if ents:
        o += ["| Datum | Wer | Was | Warum | Kosten, wenn falsch | Quelle |", "|---|---|---|---|---|---|"]
        for d in ents:
            o.append("| %s |" % " | ".join(zelle(x) for x in d))
    else:
        o.append("Keine Entscheidungen festgehalten.")
    o.append("")
    if rat:
        o += ["### Rat-Protokolle", ""] + ["- %s %s" % (d, t) for d, _, t in rat] + [""]

    # Zeitleiste
    o += ["## Zeitleiste", ""]
    if zeitleiste:
        if len(zeitleiste) > MAX_ZEITLEISTE:
            o += ["(gekürzt: die letzten %d von %d Ereignissen)" % (MAX_ZEITLEISTE, len(zeitleiste)), ""]
            zeitleiste = zeitleiste[-MAX_ZEITLEISTE:]
        o += ["| Zeit | Art | Was |", "|---|---|---|"]
        o += ["| %s | %s | %s |" % (z, art, zelle(t, 260)) for z, art, t in zeitleiste]
    else:
        o.append("Keine Ereignisse gefunden.")
    o.append("")
    kurz = "%d Agentenläufe, %d Entscheidungen, %d Schranken-Läufe, %d Commits" % (
        k["starts"], len(ents), len(schranken), sum(1 for e in zeitleiste if e[1] == "Commit"))
    return "\n".join(o), kurz


def main(argv=None):
    p = argparse.ArgumentParser(description="Flugschreiber je Auftrag erzeugen (docs/FLUGSCHREIBER.md).")
    p.add_argument("--projekt", default=os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    p.add_argument("--seit", default="", help="JJJJ-MM-TT[ HH:MM]; Standard: Auftragsbeginn (.dev-team/budget)")
    p.add_argument("--basis", default=None, help="git-Basis für die Commits; Standard: Abzweig von main/master")
    p.add_argument("--kosten", default="", help="Kosten, falls bekannt (z. B. aus /cost)")
    p.add_argument("--ausgabe", default=None, help="Zieldatei oder - für die Ausgabe hier; Standard docs/FLUGSCHREIBER.md")
    a = p.parse_args(argv)
    text, kurz = bericht(a.projekt, a.seit, a.basis, a.kosten)
    if a.ausgabe == "-":
        print(text)
        return 0
    ziel = a.ausgabe or os.path.join(a.projekt, "docs", "FLUGSCHREIBER.md")
    try:
        os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
        with open(ziel, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as fehler:
        print("Flugschreiber nicht geschrieben: %s" % fehler, file=sys.stderr)
        return 1
    print("Flugschreiber: %s – %s" % (os.path.relpath(ziel, a.projekt), kurz))
    return 0


if __name__ == "__main__":
    sys.exit(main())
