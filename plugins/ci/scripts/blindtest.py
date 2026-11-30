#!/usr/bin/env python3
"""Blindtest des CI-Bauers (Kritik Runde 3: Route C las sich bei 32 px als Haus mit Dach, das Prüfskript meldete nichts,
weil auf seine Heuristik hin gebaut wurde). Ein Fremder ohne Kontext (Agent ci-blindtest) sagt, was er sieht; dieses
Skript bereitet die neutralen Bilder vor und vergleicht seine Antworten mit Sperrliste und Verwechslungsfallen.

  python3 blindtest.py vorbereiten <arbeit/routen> <arbeit/blindtest> [--auch-quer]
      Je Route jedes logo/logo-zeichen*.svg (mit --auch-quer auch logo-quer.svg) → bilder/zeichen-<n>-32.png und
      -64.png auf Weiß, Reihenfolge gemischt, Namen neutral. Zuordnung (nur für den Skill) in zuordnung.md und .json.
  python3 blindtest.py auswerten <arbeit/blindtest/antworten-<n>.md> [--klischees wissen/klischees.md]
      Liest die Antworten des Agenten, sucht Wörter aus Sperrliste und Verwechslungsfallen, schreibt ergebnis.json.
      Jeder Treffer ist P0 – kein Skriptergebnis (logo_pruefen.py) und keine „Wendung“ in routen.md hebt ihn auf.
      Beginnt die Datei mit „Blindtest ausstehend“ (Unteragent ohne Agent-Werkzeug), wird nichts ausgewertet.

Exit: 0 = keine Treffer, 1 = Treffer (P0) oder ausstehend, 2 = Aufruf falsch.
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

# Gepflegte Fallen: Muster (Wortanfang, klein) → Regel in klischees.md (Suchwort für das wörtliche Zitat)
FALLEN = [
    (r"haus|häus|dach|giebel|hütte|huette|scheune|zelt", "Haus mit Dach"),
    (r"warndreieck|warnschild|warnzeichen|gefahr|achtung|vorfahrt|verkehrszeichen|verkehrsschild", "Warndreieck"),
    (r"pyramide", "Pyramide"),
    (r"sportmarke|adidas|drei streifen", "Sportmarken"),
    (r"länderkennzeichen|laenderkennzeichen|nationalitätszeichen|autokennzeichen|kennzeichen", "Länderkennzeichen"),
    (r"einfahrt|durchfahrt verboten|verbotsschild", "Verbot der Einfahrt"),
    (r"sprechblase|chat|schreibt gerade", "Sprechblase"),
    (r"minus|minuszeichen|gleichheitszeichen|ist-gleich", "Minus"),
    (r"ordner|datei-?icon|dateisymbol|karteireiter|registerkarte", "Ordner"),
    (r"avatar|profilbild|schachfigur|schneemann|männchen", "Figur-Avatar"),
    (r"tetris|balkendiagramm|diagramm|wachstumskurve|aktienkurs", "Pixel-Klötzchen"),
    (r"badge|plakette|preisschild", "Pill-Plakette"),
    (r"glühbirne|gluehbirne|zahnrad|weltkugel|globus|swoosh|häkchen|haekchen|puzzle|handschlag|strichmännchen|"
     r"pfeil nach oben|unendlich|hammer|schraubenschlüssel|hobel|säge|saege|baum|tanne", "Sperrliste"),
    (r"blatt|sonne|blitz|welle|tropfen|windrad|kreuz|herz|puls|schaltkreis|schutzschild|wolke|schloss|monitor|"
     r"cursor|mauszeiger|kochmütze|ähre|wappen", "Sperrliste"),
]


def regeln(klischees_pfad):
    """Sperrlisten-Begriffe aus der Tabelle und alle Regelzeilen für Zitate."""
    text = open(klischees_pfad, encoding="utf-8").read() if klischees_pfad and os.path.exists(klischees_pfad) else ""
    zeilen = [z.strip() for z in text.splitlines() if z.strip().startswith(("|", "-"))]
    begriffe = []
    teil = text.split("## Sperrliste", 1)[-1].split("\n## ", 1)[0] if "## Sperrliste" in text else ""
    for z in teil.splitlines():
        spalten = [s.strip() for s in z.strip().strip("|").split("|")]
        if len(spalten) < 3 or spalten[0] in ("Branche", "---") or set(spalten[1]) <= set("-"):
            continue
        for b in re.split(r",| plus | und ", re.sub(r"\(.*?\)|`.*?`", "", spalten[1])):
            b = re.sub(r"\b(als Strichzeichnung|gekreuzt|mit Bewegungslinien|mit 12 Details)\b", "", b).strip().lower()
            b = b.split("/")[0].strip()
            if len(b) >= 4:
                begriffe.append((re.escape(b.split()[0]), "Sperrliste"))
    return begriffe, zeilen


def zitat(zeilen, stichwort):
    for z in zeilen:
        if stichwort.lower() in z.lower():
            return z
    return ""


def bloecke(text):
    """## zeichen-<n> … bis zum nächsten ## → {zeichen: text}"""
    out = {}
    for m in re.finditer(r"^##\s*(zeichen-\d+)\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S):
        out[m.group(1)] = m.group(2)
    # Auch Einzeilen-Form: „zeichen-1: Was ist das? … | Erinnert an: …“
    for m in re.finditer(r"^\s*(zeichen-\d+)\s*:\s*(.+)$", text, re.M):
        out.setdefault(m.group(1), m.group(2).replace("|", "\n"))
    return out


def auswerten(antworten_pfad, klischees_pfad):
    text = open(antworten_pfad, encoding="utf-8").read()
    ordner = os.path.dirname(os.path.abspath(antworten_pfad))
    if re.match(r"\s*Blindtest ausstehend", text):
        return {"ausstehend": True, "ok": False, "treffer": []}
    zuordnung = {}
    zj = os.path.join(ordner, "zuordnung.json")
    if os.path.exists(zj):
        zuordnung = {z["zeichen"]: z for z in json.load(open(zj, encoding="utf-8"))}
    begriffe, zeilen = regeln(klischees_pfad)
    muster = FALLEN + begriffe
    treffer = []
    for zeichen, block in bloecke(text).items():
        # Nur die Antwortzeilen, nicht „Sicher:“/„Kontext“
        inhalt = " ".join(re.findall(r"^(?:Was ist das|Erinnert an|Bei 64 px anders)\s*:\s*(.*)$", block, re.M)) or block
        klein = inhalt.lower()
        gesehen = set()
        for re_, regel in muster:
            for m in re.finditer(r"(?<![a-zäöüß])(?:%s)" % re_, klein):
                # Verneinung direkt davor („kein Haus“) zählt nicht
                vor = klein[max(0, m.start() - 12):m.start()]
                if re.search(r"\b(kein|keine|nicht|ohne)\s+$", vor):
                    continue
                wort = re.match(r"[\wäöüß-]+", klein[m.start():]).group(0)
                if (wort, regel) in gesehen:
                    continue
                gesehen.add((wort, regel))
                z = zuordnung.get(zeichen, {})
                treffer.append({"zeichen": zeichen, "route": z.get("route"), "datei": z.get("datei"), "wort": wort,
                                "regel": regel, "zitat": zitat(zeilen, regel if regel != "Sperrliste" else wort) or regel,
                                "schwere": "P0"})
    gelesen = sorted(bloecke(text))
    if not gelesen:
        # Nichts gelesen ist kein Bestehen (Fehler aus Runde 4: falsches Format → „keine Treffer“)
        return {"ausstehend": False, "ok": False, "treffer": [], "zeichen": [], "fehler": "keine Antworten erkannt (Format: ## zeichen-<n> oder zeichen-<n>: …)"}
    return {"ausstehend": False, "ok": not treffer, "treffer": treffer, "zeichen": gelesen}


def vorbereiten(routen, ziel, auch_quer=False, seed=None):
    from PIL import Image
    import cairosvg
    logos = []
    for r in sorted(os.listdir(routen)):
        lo = os.path.join(routen, r, "logo")
        if not os.path.isdir(lo):
            continue
        for n in sorted(os.listdir(lo)):
            if n.endswith(".svg") and (n.startswith("logo-zeichen") or (auch_quer and n.startswith("logo-quer"))):
                logos.append((r, os.path.join(lo, n)))
    rnd = random.Random(seed)
    rnd.shuffle(logos)
    bilder = os.path.join(ziel, "bilder")
    os.makedirs(bilder, exist_ok=True)
    for alt in os.listdir(bilder):
        if alt.startswith("zeichen-"):
            os.remove(os.path.join(bilder, alt))
    zuordnung = []
    for i, (r, svg) in enumerate(logos, 1):
        roh = open(svg, "rb").read()
        for px in (32, 64):
            png = cairosvg.svg2png(bytestring=roh, output_height=px * 4)
            im = Image.open(io.BytesIO(png)).convert("RGBA")
            k = min(px / im.width, px / im.height)   # in ein Quadrat px × px einpassen (breite Logos: Höhe kleiner)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            grund = Image.new("RGBA", (px, px), "white")
            grund.alpha_composite(im, ((px - im.width) // 2, (px - im.height) // 2))
            grund.convert("RGB").save(os.path.join(bilder, "zeichen-%d-%d.png" % (i, px)))
        zuordnung.append({"zeichen": "zeichen-%d" % i, "route": r, "datei": os.path.relpath(svg, ziel)})
    json.dump(zuordnung, open(os.path.join(ziel, "zuordnung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(ziel, "zuordnung.md"), "w", encoding="utf-8") as f:
        f.write("# Zuordnung Blindtest (nicht an den Agenten geben)\n\n| Bild | Route | Datei |\n|---|---|---|\n")
        for z in zuordnung:
            f.write("| %s | %s | %s |\n" % (z["zeichen"], z["route"], z["datei"]))
        f.write("\nDem Agenten ci-blindtest nur den Ordner `bilder/` nennen, ohne Namen, Branche oder Idee.\n")
    return zuordnung


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("vorbereiten")
    v.add_argument("routen")
    v.add_argument("ziel")
    v.add_argument("--auch-quer", action="store_true")
    v.add_argument("--seed", type=int)
    a = sub.add_parser("auswerten")
    a.add_argument("antworten")
    a.add_argument("--klischees", default=os.path.join(PLUGIN, "wissen", "klischees.md"))
    a.add_argument("--json")
    arg = ap.parse_args()
    if arg.cmd == "vorbereiten":
        z = vorbereiten(arg.routen, arg.ziel, arg.auch_quer, arg.seed)
        print("%d Zeichen → %s/bilder (Zuordnung in zuordnung.md)" % (len(z), arg.ziel))
        return 0
    e = auswerten(arg.antworten, arg.klischees)
    e["zeit"] = time.time()
    e["antworten"] = os.path.abspath(arg.antworten)
    ziel = arg.json or os.path.join(os.path.dirname(os.path.abspath(arg.antworten)), "ergebnis.json")
    json.dump(e, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if e["ausstehend"]:
        print("Blindtest ausstehend – die Hauptsitzung startet den Agenten ci-blindtest mit dem Ordner bilder/.")
        return 1
    if e.get("fehler"):
        print("FEHLER Blindtest: " + e["fehler"])
        return 1
    for t in e["treffer"]:
        print("P0 Blindtest %s (Route %s): „%s“ – %s" % (t["zeichen"], t["route"] or "?", t["wort"], t["zitat"]))
    if not e["treffer"]:
        print("Blindtest: keine Treffer aus Sperrliste und Verwechslungsfallen (%d Zeichen)." % len(e["zeichen"]))
    return 1 if e["treffer"] else 0


if __name__ == "__main__":
    sys.exit(main())
