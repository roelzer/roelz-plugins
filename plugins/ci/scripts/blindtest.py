#!/usr/bin/env python3
"""Blindtest des CI-Bauers (Kritik Runde 3: Route C las sich bei 32 px als Haus mit Dach, das Prüfskript meldete nichts,
weil auf seine Heuristik hin gebaut wurde; Kritik Runde 4: Pfeil/Play, Stufenfunktion, „Иolzmann“ und ein kleines Zeichen,
in dem niemand das Maß sah). Ein Fremder ohne Kontext (Agent ci-blindtest) sagt, was er sieht; dieses Skript bereitet die
neutralen Bilder vor und vergleicht seine Antworten mit Sperrliste, Verwechslungsfallen und der beabsichtigten Idee.
Der Blindtest läuft VOR Farbe, Mockups und Seite; einbetten.py bricht ohne gültiges Ergebnis ab.

  python3 blindtest.py vorbereiten <arbeit/routen> <arbeit/blindtest> [--ohne-wort] [--seed n]
      Je Route jedes logo/logo-zeichen*.svg → bilder/zeichen-<n>-32.png und -64.png, jedes logo-quer*.svg und
      logo-wort*.svg → bilder/wort-<n>-24.png und -48.png (Höhe; „Was steht da?“), auf Weiß, gemischt, Namen neutral.
      Zuordnung (nur für den Skill) in zuordnung.md und .json, mit `soll` (route.json: Stichworte der beabsichtigten
      Idee, z. B. ["Treppe", "Stufe"]) und `name` (route.json: wortzeichen, sonst firma).
  python3 blindtest.py auswerten <arbeit/blindtest/antworten-<n>.md> [--klischees wissen/klischees.md]
      Liest die Antworten, schreibt ergebnis.json. Treffer:
      - P0: Wort aus Sperrliste oder einer P0-Zeile der Tabelle „Blindtest-Wörter“ (Haus, Warndreieck, Pfeil/Play,
        Diagramm/Stufenfunktion, Menü …); Wortmarke liest sich anders als der Name („Иolzmann“ statt „Holzmann“).
      - P1: schwächere Falle (Hufeisen/Magnet, Ablage/Download, Glocke …); kein `soll`-Stichwort genannt
        („Idee kommt nicht an“). P1 wird in routen.md mit „Blindtest P1: <Wort> – <Entscheidung>“ beantwortet.
      Falschtreffer-Regel (Runde 5): Fallen zählen nur als eigenes Ding – ein Wort, das mit dem Stamm beginnt und nur eine
      Endung trägt („Pfeil“, „Play-Symbol“), oder das Grundwort eines Kompositums („Textcursor“); als Bestimmungswort
      („Pfeilspitzen“ einer Maßlinie) zählen sie nicht. Nur in „Bei 64 px anders“/„Auffällig“ → P1. Nennt der Agent ein
      `soll`-Stichwort in „Was ist das“ oder Assoziation 1, sind Fallen außerhalb von Assoziation 1 Nebenlesarten (P1).
      Kein Skriptergebnis (logo_pruefen.py) und keine „Wendung“ in routen.md hebt einen P0 auf.
      Beginnt die Datei mit „Blindtest ausstehend“ (Unteragent ohne Agent-Werkzeug), wird nichts ausgewertet.

Exit: 0 = kein P0 (P1 werden gemeldet), 1 = P0, ausstehend oder nichts gelesen, 2 = Aufruf falsch.
"""

import argparse
import io
import json
import os
import random
import re
import sys
import time

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Rückfall, wenn klischees.md keine Tabelle „Blindtest-Wörter“ hat: Muster (Wortanfang, klein) → Regel, Schwere
FALLEN = [
    (r"haus|häus|dach|giebel|hütte|huette|scheune|zelt", "Haus mit Dach", "P0"),
    (r"warndreieck|warnschild|warnzeichen|gefahr|achtung|vorfahrt|verkehrszeichen|verkehrsschild", "Warndreieck", "P0"),
    (r"pyramide", "Pyramide", "P0"),
    (r"sportmarke|adidas|drei streifen", "Sportmarken", "P0"),
    (r"länderkennzeichen|laenderkennzeichen|nationalitätszeichen|autokennzeichen|kennzeichen", "Länderkennzeichen", "P0"),
    (r"einfahrt|durchfahrt verboten|verbotsschild", "Verbot der Einfahrt", "P0"),
    (r"sprechblase|chat|schreibt gerade", "Sprechblase", "P0"),
    (r"minus|minuszeichen|gleichheitszeichen|ist-gleich", "Minus", "P0"),
    (r"ordner|datei-?icon|dateisymbol|karteireiter|registerkarte", "Ordner", "P0"),
    (r"avatar|profilbild|schachfigur|schneemann|männchen", "Figur-Avatar", "P0"),
    (r"tetris|balkendiagramm|diagramm|stufenfunktion|treppenfunktion|signal|pegel|wachstumskurve|aktienkurs|statistik",
     "Stufenfunktion", "P0"),
    (r"pfeil|play|abspiel|vorspul|weiter-|weitersymbol|vorwärts|navigation", "Pfeil, Play", "P0"),
    (r"menü|menu|hamburger", "Menü-Symbol", "P0"),
    (r"badge|plakette|preisschild", "Pill-Plakette", "P0"),
    (r"hufeisen|magnet", "Hufeisen", "P1"),
    (r"download|herunterlad|upload|ablage|posteingang|inbox", "Ablage-/Download", "P1"),
    (r"glocke", "Glocke", "P1"),
]
# Sperrliste als Wortstämme, immer dabei; dazu die Begriffe der Tabelle „Sperrliste Symbole“ aus klischees.md
SPERRLISTE = [
    (r"glühbirne|gluehbirne|zahnrad|weltkugel|globus|swoosh|häkchen|haekchen|puzzle|handschlag|strichmännchen|"
     r"unendlich|hammer|schraubenschlüssel|hobel|säge|saege|baum|tanne", "Sperrliste", "P0"),
    (r"blatt|sonne|blitz|welle|tropfen|windrad|kreuz|herz|puls|schaltkreis|schutzschild|wolke|schloss|monitor|"
     r"cursor|mauszeiger|kochmütze|ähre|wappen", "Sperrliste", "P0"),
]


def _tabelle(text, titel):
    """Zeilen einer Markdown-Tabelle unter „## <titel>“ → Liste von Spalten (\\| bleibt als | im Inhalt)."""
    if "## " + titel not in text:
        return []
    teil = text.split("## " + titel, 1)[1].split("\n## ", 1)[0]
    out = []
    for z in teil.splitlines():
        z = z.strip()
        if not z.startswith("|"):
            continue
        spalten = [s.strip().replace("\\|", "|") for s in re.split(r"(?<!\\)\|", z.strip("|"))]
        if not spalten or set(spalten[0]) <= set("-: ") or spalten[0] in ("Branche", "Muster"):
            continue
        out.append(spalten)
    return out


def regeln(klischees_pfad):
    """Muster (Sperrliste + Blindtest-Wörter) und alle Regelzeilen für Zitate."""
    text = open(klischees_pfad, encoding="utf-8").read() if klischees_pfad and os.path.exists(klischees_pfad) else ""
    zeilen = [z.strip() for z in text.splitlines() if z.strip().startswith(("|", "-"))]
    muster = []
    for spalten in _tabelle(text, "Blindtest-Wörter"):
        if len(spalten) >= 3 and spalten[2] in ("P0", "P1"):
            muster.append((spalten[0], spalten[1], spalten[2]))
    if not muster:
        muster = list(FALLEN)
    sperr = []
    for spalten in _tabelle(text, "Sperrliste Symbole"):
        if len(spalten) < 3:
            continue
        for b in re.split(r",| plus | und ", re.sub(r"\(.*?\)|`.*?`", "", spalten[1])):
            b = re.sub(r"\b(als Strichzeichnung|gekreuzt|mit Bewegungslinien|mit 12 Details)\b", "", b).strip().lower()
            b = b.split("/")[0].strip()
            if len(b) >= 4:
                sperr.append((re.escape(b.split()[0]), "Sperrliste", "P0"))
    return muster + sperr + SPERRLISTE, zeilen   # feste Stämme dazu („puzzle“ trifft, „puzzleteil“ allein nicht)


def zitat(zeilen, stichwort):
    # zuerst die Regelzeilen (Spiegelstriche), dann Tabellen – die Blindtest-Tabelle selbst ist kein Zitat
    for z in [z for z in zeilen if z.startswith("-")] + [z for z in zeilen if z.startswith("|")]:
        if stichwort.lower() in z.lower() and not re.search(r"\|\s*P[01]\s*\|\s*$", z):
            return z
    return ""


def bloecke(text):
    """## zeichen-<n> / ## wort-<n> … bis zum nächsten ## → {kennung: text}"""
    out = {}
    for m in re.finditer(r"^##\s*((?:zeichen|wort)-\d+)\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S):
        out[m.group(1)] = m.group(2)
    # Auch Einzeilen-Form: „zeichen-1: Was ist das? … | Erinnert an: …“
    for m in re.finditer(r"^\s*((?:zeichen|wort)-\d+)\s*:\s*(.+)$", text, re.M):
        out.setdefault(m.group(1), m.group(2).replace("|", "\n"))
    return out


def _klein(s):
    return s.lower().replace("ß", "ss")


def _norm_wort(s):
    """Buchstaben jeder Schrift, klein, ohne Leerzeichen und Satzzeichen („Иolzmann“ bleibt Иolzmann)."""
    return "".join(ch for ch in s.lower() if ch.isalpha())


def _gelesen(block):
    m = re.search(r"Was steht da\??\s*:?\s*(.+)", block)
    if not m:
        return None
    s = m.group(1).strip()
    q = re.search(r"[„\"»‚'“](.+?)[“\"«‘'”]", s)
    return (q.group(1) if q else re.split(r"\s+[–—-]\s+|\s*\(|\s*\|", s)[0]).strip()


def soll_liste(wert):
    if not wert:
        return []
    if isinstance(wert, str):
        wert = re.split(r"[,;]", wert)
    return [w.strip() for w in wert if w and w.strip()]


FELD = r"^\s*(Was ist das|Was steht da|Erinnert an|Bei \d+ px anders|Auffällig)\??\s*:?\s*(.*)$"
# Endungen, mit denen ein Fallen-Stamm noch „das Ding selbst“ ist („Pfeil“, „Pfeile“, „Play-Symbol“, „Hauszeichen“) –
# anders als ein Bestimmungswort in einem Kompositum („Pfeilspitzen“ einer Maßlinie, „Dachlatte“).
ENDUNG = r"(?:e|en|er|es|n|s|chen|symbol|zeichen|icon|ikone|form|artig|ähnlich|aehnlich)?"


def felder_lesen(block):
    """→ {"was": Text, "assoz": [1., 2., 3.], "neben": „Bei 64 px anders“ + „Auffällig“}"""
    f = {"was": "", "assoz": [], "neben": ""}
    for name, wert in re.findall(FELD, block, re.M):
        if name.startswith("Was"):
            f["was"] += " " + wert
        elif name == "Erinnert an":
            teile = [x.strip() for x in re.split(r"(?:^|\s)\d\.\s*", wert) if x.strip()]
            f["assoz"] += teile or [wert]
        else:
            f["neben"] += " " + wert
    if not any(f.values()):
        f["was"] = block
    return f


def fallen_finden(muster, felder):
    """Fallen-Treffer als (ort, wort). Zählt, wenn ein Wort (auch Teil mit Bindestrich) mit dem Stamm beginnt und nur
    eine Endung folgt, oder mit ihm endet (Grundwort: „Textcursor“, „Warndreieck“). Ein Stamm als Bestimmungswort
    („Pfeilspitzen“, „Dachrinne“) zählt nicht. Verneinung direkt davor („kein Haus“) zählt nicht."""
    stämme = [x for x in muster.split("|") if x]
    orte = [("was", felder["was"])] + [("assoz1" if i == 0 else "assoz", a) for i, a in enumerate(felder["assoz"])] + \
           [("neben", felder["neben"])]
    out = []
    for ort, text in orte:
        klein = text.lower()
        for m in re.finditer(r"[\wäöüß]+(?:-[\wäöüß]+)*", klein):
            vor = klein[max(0, m.start() - 12):m.start()]
            if re.search(r"\b(kein|keine|keinen|nicht|ohne)\s+$", vor):
                continue
            wort = m.group(0)
            for teil in wort.split("-"):
                if any(re.fullmatch(r"(?:%s)%s" % (st, ENDUNG), teil) or
                       (len(teil) > len(st) + 2 and re.fullmatch(r"[\wäöüß]+(?:%s)%s" % (st, ENDUNG), teil))
                       for st in stämme if " " not in st):
                    st_ = next(st for st in stämme if " " not in st and (re.fullmatch(r"(?:%s)%s" % (st, ENDUNG), teil) or
                               (len(teil) > len(st) + 2 and re.fullmatch(r"[\wäöüß]+(?:%s)%s" % (st, ENDUNG), teil))))
                    out.append((ort, wort, st_.replace("\\", "")))
                    break
        for st in stämme:   # Muster aus mehreren Wörtern („drei streifen“) als Folge
            if " " in st:
                for m in re.finditer(r"(?<![a-zäöüß])%s" % st, klein):
                    out.append((ort, m.group(0), st))
    return out


def auswerten(antworten_pfad, klischees_pfad):
    text = open(antworten_pfad, encoding="utf-8").read()
    ordner = os.path.dirname(os.path.abspath(antworten_pfad))
    if re.match(r"\s*Blindtest ausstehend", text):
        return {"ausstehend": True, "ok": False, "treffer": []}
    zuordnung = {}
    zj = os.path.join(ordner, "zuordnung.json")
    if os.path.exists(zj):
        zuordnung = {z.get("bild") or z["zeichen"]: z for z in json.load(open(zj, encoding="utf-8"))}
    muster, zeilen = regeln(klischees_pfad)
    treffer = []
    gelesen = bloecke(text)

    def neu(kennung, wort, regel, schwere, z=None, text_=None):
        z = zuordnung.get(kennung, {})
        treffer.append({"zeichen": kennung, "route": z.get("route"), "datei": z.get("datei"), "wort": wort, "regel": regel,
                        "zitat": text_ or zitat(zeilen, regel if regel != "Sperrliste" else wort) or regel, "schwere": schwere})

    for kennung, block in gelesen.items():
        z = zuordnung.get(kennung, {})
        felder = felder_lesen(block)
        inhalt = " ".join([felder["was"]] + felder["assoz"] + [felder["neben"]])
        soll = soll_liste(z.get("soll")) or [x for y in zuordnung.values() if y.get("route") == z.get("route")
                                             for x in soll_liste(y.get("soll"))]   # Wortmarke: Soll der Route
        # Soll vorn getroffen („Was ist das“ oder Assoziation 1) → Fallen weiter hinten sind Nebenlesarten (P1)
        primaer = _klein(felder["was"] + " " + (felder["assoz"][0] if felder["assoz"] else ""))
        soll_vorn = any(_klein(x) in primaer for x in soll)
        gesehen = set()
        for re_, regel, schwere in muster:
            for ort, wort, stamm in fallen_finden(re_, felder):
                if wort in gesehen:   # ein Wort nur einmal (Falle vor Sperrliste)
                    continue
                gesehen.add(wort)
                s_ = schwere
                notiz = None
                if s_ == "P0" and ort == "neben":
                    s_, notiz = "P1", "nur in „Bei 64 px anders“/„Auffällig“"
                elif s_ == "P0" and soll_vorn and ort != "assoz1":
                    s_, notiz = "P1", "Soll vorn getroffen, Falle als Nebenlesart – prüfen"
                neu(kennung, wort, regel, s_, text_=zitat(zeilen, regel if regel != "Sperrliste" else stamm) or None)
                if notiz:
                    treffer[-1]["herabgestuft"] = notiz
        if kennung.startswith("wort-"):
            name = z.get("name")
            lesung = _gelesen(block)
            if name and lesung is not None and _norm_wort(name) not in _norm_wort(lesung):
                neu(kennung, lesung, "Wortmarke", "P0",
                    text_="Wortmarke liest sich als „%s“ statt „%s“ – ein Buchstabe ist zum Zeichen geworden oder kippt in "
                          "eine andere Schrift (Kritik Runde 4: „Иolzmann“)" % (lesung, name))
            elif name and lesung is None:
                neu(kennung, "?", "Wortmarke", "P1", text_="Antwort ohne „Was steht da:“ – Wortmarke nicht geprüft")
        else:
            soll = soll_liste(z.get("soll"))
            if soll and not any(_klein(x) in _klein(inhalt) for x in soll):
                neu(kennung, "/".join(soll), "Idee kommt nicht an", "P1",
                    text_="Keins der Soll-Stichworte (%s) genannt – die beabsichtigte Idee kommt ohne Erklärung nicht an "
                          "(Kritik Runde 4: im kleinen Zeichen von B sah niemand das Maß)" % ", ".join(soll))
    if not gelesen:
        # Nichts gelesen ist kein Bestehen (Fehler aus Runde 4: falsches Format → „keine Treffer“)
        return {"ausstehend": False, "ok": False, "treffer": [], "zeichen": [],
                "fehler": "keine Antworten erkannt (Format: ## zeichen-<n> / ## wort-<n> oder zeichen-<n>: …)"}
    fehlt = sorted(k for k in zuordnung if k not in gelesen)
    p0 = [t for t in treffer if t["schwere"] == "P0"]
    e = {"ausstehend": False, "ok": not p0 and not fehlt, "treffer": treffer, "zeichen": sorted(gelesen),
         "p0": len(p0), "p1": len(treffer) - len(p0)}
    if fehlt:
        e["fehler"] = "keine Antwort zu %s" % ", ".join(fehlt)
    return e


def _rendern(roh, hoehe_px, quadrat=None):
    """SVG → RGB-Bild: quadrat=px passt in ein Quadrat ein, sonst Höhe hoehe_px mit Rand."""
    from PIL import Image
    import cairosvg
    png = cairosvg.svg2png(bytestring=roh, output_height=hoehe_px * 4)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    if quadrat:
        k = min(quadrat / im.width, quadrat / im.height)   # in ein Quadrat einpassen (breite Logos: Höhe kleiner)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        grund = Image.new("RGBA", (quadrat, quadrat), "white")
        grund.alpha_composite(im, ((quadrat - im.width) // 2, (quadrat - im.height) // 2))
        return grund.convert("RGB")
    k = hoehe_px / im.height
    im = im.resize((max(1, round(im.width * k)), hoehe_px), Image.LANCZOS)
    rand = max(4, hoehe_px // 2)
    grund = Image.new("RGBA", (im.width + 2 * rand, hoehe_px + 2 * rand), "white")
    grund.alpha_composite(im, (rand, rand))
    return grund.convert("RGB")


def vorbereiten(routen, ziel, mit_wort=True, seed=None, auch_quer=False):
    zeichen, worte = [], []
    for r in sorted(os.listdir(routen)):
        lo = os.path.join(routen, r, "logo")
        if not os.path.isdir(lo):
            continue
        rj = {}
        try:
            rj = json.load(open(os.path.join(routen, r, "route.json"), encoding="utf-8"))
        except (OSError, ValueError):
            pass
        info = {"route": r, "soll": soll_liste(rj.get("soll")), "name": rj.get("wortzeichen") or rj.get("firma")}
        for n in sorted(os.listdir(lo)):
            if not n.endswith(".svg"):
                continue
            if n.startswith("logo-zeichen"):
                zeichen.append((info, os.path.join(lo, n)))
            elif mit_wort and (n.startswith("logo-quer") or n.startswith("logo-wort")):
                worte.append((info, os.path.join(lo, n)))
    rnd = random.Random(seed)
    rnd.shuffle(zeichen)
    rnd.shuffle(worte)
    bilder = os.path.join(ziel, "bilder")
    os.makedirs(bilder, exist_ok=True)
    for alt in os.listdir(bilder):
        if alt.startswith(("zeichen-", "wort-")):
            os.remove(os.path.join(bilder, alt))
    zuordnung = []
    for i, (info, svg) in enumerate(zeichen, 1):
        roh = open(svg, "rb").read()
        for px in (32, 64):
            _rendern(roh, px, quadrat=px).save(os.path.join(bilder, "zeichen-%d-%d.png" % (i, px)))
        zuordnung.append({"zeichen": "zeichen-%d" % i, "art": "zeichen", "route": info["route"],
                          "datei": os.path.relpath(svg, ziel), "soll": info["soll"]})
    for i, (info, svg) in enumerate(worte, 1):
        roh = open(svg, "rb").read()
        for px in (24, 48):
            _rendern(roh, px).save(os.path.join(bilder, "wort-%d-%d.png" % (i, px)))
        zuordnung.append({"zeichen": "wort-%d" % i, "art": "wort", "route": info["route"],
                          "datei": os.path.relpath(svg, ziel), "name": info["name"], "soll": info["soll"]})
    json.dump(zuordnung, open(os.path.join(ziel, "zuordnung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(ziel, "zuordnung.md"), "w", encoding="utf-8") as f:
        f.write("# Zuordnung Blindtest (nicht an den Agenten geben)\n\n| Bild | Route | Datei | Soll / Name |\n|---|---|---|---|\n")
        for z in zuordnung:
            f.write("| %s | %s | %s | %s |\n" % (z["zeichen"], z["route"], z["datei"],
                                               ", ".join(z.get("soll") or []) if z["art"] == "zeichen" else (z.get("name") or "")))
        ohne = sorted({z["route"] for z in zuordnung if z["art"] == "zeichen" and not z.get("soll")})
        if ohne:
            f.write("\nACHTUNG: Route %s ohne `soll` in route.json – ob die Idee ankommt, wird nicht geprüft.\n" % ", ".join(ohne))
        f.write("\nDem Agenten ci-blindtest nur den Ordner `bilder/` nennen, ohne Namen, Branche oder Idee.\n")
    return zuordnung


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("vorbereiten")
    v.add_argument("routen")
    v.add_argument("ziel")
    v.add_argument("--ohne-wort", action="store_true", help="Wortmarken nicht blindtesten (nur mit Grund)")
    v.add_argument("--auch-quer", action="store_true", help=argparse.SUPPRESS)   # alt: Wortmarken sind jetzt Standard
    v.add_argument("--seed", type=int)
    a = sub.add_parser("auswerten")
    a.add_argument("antworten")
    a.add_argument("--klischees", default=os.path.join(PLUGIN, "wissen", "klischees.md"))
    a.add_argument("--json")
    arg = ap.parse_args()
    if arg.cmd == "vorbereiten":
        z = vorbereiten(arg.routen, arg.ziel, not arg.ohne_wort, arg.seed)
        nz = sum(1 for x in z if x["art"] == "zeichen")
        print("%d Zeichen und %d Wortmarken → %s/bilder (Zuordnung in zuordnung.md)" % (nz, len(z) - nz, arg.ziel))
        for r in sorted({x["route"] for x in z if x["art"] == "zeichen" and not x["soll"]}):
            print("HINWEIS: Route %s ohne „soll“ in route.json – ob die Idee ankommt, wird nicht geprüft" % r)
        return 0
    e = auswerten(arg.antworten, arg.klischees)
    e["zeit"] = time.time()
    e["antworten"] = os.path.abspath(arg.antworten)
    ziel = arg.json or os.path.join(os.path.dirname(os.path.abspath(arg.antworten)), "ergebnis.json")
    json.dump(e, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if e["ausstehend"]:
        print("Blindtest ausstehend – die Hauptsitzung startet den Agenten ci-blindtest mit dem Ordner bilder/.")
        return 1
    if e.get("fehler") and not e.get("zeichen"):
        print("FEHLER Blindtest: " + e["fehler"])
        return 1
    for t in e["treffer"]:
        print("%s Blindtest %s (Route %s): „%s“ – %s" % (t["schwere"], t["zeichen"], t["route"] or "?", t["wort"], t["zitat"]))
    if e.get("fehler"):
        print("FEHLER Blindtest: " + e["fehler"])
    if not e["treffer"]:
        print("Blindtest: keine Treffer (%d Bilder)." % len(e["zeichen"]))
    elif not e.get("p0"):
        print("Kein P0. P1 in routen.md beantworten: „Blindtest P1: <Wort> – <Entscheidung>“.")
    return 0 if e["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
