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
      Falschtreffer-Regel (0.5.1, nach Kritik Runde 5 – die Fassung 0.5.0 war an den Antworten geeicht, die sie
      bewerten sollte, und senkte echte Lesarten):
      - Ein Fallen-Stamm zählt als erstes Glied („Ordnerrücken“, „Hausnummer“), als Grundwort („Textcursor“,
        „Hochhaus“) und mitten im Wort ab 5 Buchstaben („Aktenordnerrücken“). Ausnahme nur die kurze Liste HARMLOS
        („Pfeilspitzen“ nur, wenn im selben Satz Maß/Bemaßung steht; „Pfeiler“).
      - Senkung P0 → P1 nur für eine Falle in Assoziation 2/3 oder „Bei 64 px anders“/„Auffällig“, und nur wenn das
        `soll` in „Was ist das“ oder Assoziation 1 als ganzes Wort getroffen ist. Eine Falle in „Was ist das“ oder
        Assoziation 1 wird nie gesenkt, ein Wort der Sperrliste nirgends.
      - Soll-Treffer: ganzes Wort (mit Endung) oder Kompositum mit dem Soll als letztem Glied („Küchenschrank“), nicht
        als Bestimmungswort („Maßband“ ≠ „Maß“) und nicht, wenn das Kompositum selbst eine Falle ist oder in
        SOLL_AUSSCHLUSS steht („Aktenschrank“ ist die Büro-Lesart, kein „Schrank“).
      - Unlesbar klein: „Sicher: niedrig“ oder Wörter wie „Gekritzel“, „kaum erkennbar“, „Klötze“, „Fleck“ → P1;
        beides zusammen → P0.
      ergebnis.json enthält `roh` (alle Treffer ohne Senkung) und `regelversion` (Hash dieses Skripts und der
      Abschnitte „Sperrliste Symbole“ und „Blindtest-Wörter“ aus klischees.md). Regeländerungen während eines Auftrags
      gelten erst für die nächste Runde; einbetten.py warnt bei abweichender Regelversion.
  python3 blindtest.py regelversion [--klischees wissen/klischees.md]
      Gibt die aktuelle Regelversion aus.
      Kein Skriptergebnis (logo_pruefen.py) und keine „Wendung“ in routen.md hebt einen P0 auf.
      Beginnt die Datei mit „Blindtest ausstehend“ (Unteragent ohne Agent-Werkzeug), wird nichts ausgewertet.

Exit: 0 = kein P0 (P1 werden gemeldet), 1 = P0, ausstehend oder nichts gelesen, 2 = Aufruf falsch.
"""

import argparse
import hashlib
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
    (r"ordner|datei-?icon|dateisymbol|karteireiter|karteikarte|registerkarte", "Ordner", "P0"),
    (r"avatar|profilbild|schachfigur|schneemann|männchen", "Figur-Avatar", "P0"),
    (r"tetris|balkendiagramm|diagramm|stufenfunktion|treppenfunktion|signal|pegel|wachstumskurve|aktienkurs|statistik|zickzack",
     "Stufenfunktion", "P0"),
    (r"pfeil|play|abspiel|vorspul|weiter-|weitersymbol|vorwärts|navigation", "Pfeil, Play", "P0"),
    (r"menü|menu|hamburger", "Menü-Symbol", "P0"),
    (r"badge|plakette|preisschild", "Pill-Plakette", "P0"),
    (r"aktenschrank|aktenschränk|büroschrank|karteischrank|registratur|server-?rack|serverschrank", "Aktenschrank", "P1"),
    (r"hufeisen|magnet", "Hufeisen", "P1"),
    (r"download|herunterlad|upload|ablage|posteingang|inbox", "Ablage-/Download", "P1"),
    (r"glocke", "Glocke", "P1"),
]
# Sperrliste als Wortstämme, immer dabei; dazu die Begriffe der Tabelle „Sperrliste Symbole“ aus klischees.md
SPERRLISTE = [
    (r"glühbirne|gluehbirne|zahnrad|weltkugel|globus|swoosh|häkchen|haekchen|puzzle|handschlag|strichmännchen|"
     r"unendlich|hammer|schraubenschlüssel|hobel|säge|saege|baum|tanne", "Sperrliste", "P0"),
    (r"blatt|sonne|blitz|welle|tropfen|windrad|kreuz|herz|puls|schaltkreis|schutzschild|wolke|schloss|monitor|"
     r"cursor|mauszeiger|i-balken|kochmütze|ähre|wappen", "Sperrliste", "P0"),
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
# Endungen, mit denen ein Grundwort noch „das Ding selbst“ ist („Warndreieck“, „Textcursor-Symbol“)
ENDUNG = r"(?:e|en|er|es|n|s|chen|symbol|zeichen|icon|ikone|form|artig|ähnlich|aehnlich)?"
# Gepflegte Liste echter Fehlalarme: Fallen-Stamm als erstes Glied, der hier etwas anderes meint. (Wortmuster, Kontext
# im selben Satz oder None). Kurz halten – jeder Eintrag braucht einen belegten Fall. Kritik Runde 5: „Ordnerrücken“,
# „Hausnummer“ sind echte Treffer und gehören NICHT hierher.
HARMLOS = [
    (r"pfeilspitzen?", r"maß|mass|bemaß|bemass"),   # Runde 5, B: „rote Maßlinie mit Pfeilspitzen“
    (r"pfeiler\w*", None),                          # Stütze/Pfosten, kein Pfeil
]
# Komposita mit einem Soll-Wort als letztem Glied, die eine fremde Gattung nennen – kein Soll-Treffer (Kritik Runde 5:
# „Aktenschrank“ ist die Büro-/Ordner-Lesart, nicht „Schrank“ im Sinn einer Küchenfront). Dazu zählt jedes Kompositum,
# das selbst ein Fallen- oder Sperrlisten-Wort ist.
SOLL_AUSSCHLUSS = {"aktenschrank", "büroschrank", "karteischrank", "serverschrank", "schaltschrank", "sicherungsschrank",
                   "giftschrank", "waffenschrank", "panzerschrank", "stahlschrank", "aktenschublade", "karteischublade",
                   "stufenfunktion", "treppenfunktion"}
SOLL_ENDUNG = r"(?:e|en|er|ern|es|n|s|t|ung|ungen|ungs)?"
# Unlesbar klein (Kritik Runde 5: „bei 32 px nur Gekritzel“, „kaum erkennbar, eher dunkle Klötze“, „Sicher: niedrig“)
UNLESBAR = (r"gekritzel|kritzel(?:ei)?|kaum (?:zu )?erkennbar|nicht (?:zu )?erkennbar|schwer (?:zu )?erkennen|"
            r"unkenntlich|unleserlich|klötze|matschig|kein erkennbares motiv|kein motiv|fleck|flecken|brei|matsch|verschwommen")
SICHER_NIEDRIG = r"^\s*Sicher(?:heit)?\s*:?\s*(niedrig|gering|unsicher|sehr niedrig)"
ZITAT_ALIAS = {"i-balken": "Cursor", "textcursor": "Cursor"}   # Sperrlisten-Stamm → Suchwort der Regelzeile
WORT = r"[\wäöüß]+(?:-[\wäöüß]+)*"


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


def _orte(felder):
    return [("was", felder["was"])] + [("assoz1" if i == 0 else "assoz", a) for i, a in enumerate(felder["assoz"])] + \
           [("neben", felder["neben"])]


def _verneint(klein, start):
    return bool(re.search(r"\b(kein|keine|keinen|nicht|ohne)\s+$", klein[max(0, start - 12):start]))


def _satz(klein, start, ende):
    a = max(klein.rfind(z, 0, start) for z in ".;!?\n") + 1
    b = min([i for i in (klein.find(z, ende) for z in ".;!?\n") if i >= 0] or [len(klein)])
    return klein[a:b]


def _stamm_in(st, teil):
    """Stamm als erstes Glied (beliebig weiter), als Grundwort (mit Endung) oder mitten im Wort (ab 5 Buchstaben)."""
    if re.match(r"(?:%s)" % st, teil):
        return True
    if re.fullmatch(r"[\wäöüß]{3,}(?:%s)%s" % (st, ENDUNG), teil):
        return True
    m = re.search(r"(?<=[\wäöüß]{3})(?:%s)" % st, teil)
    return bool(m and len(m.group(0)) >= 5)


def _harmlos(wort, satz):
    for muster, kontext in HARMLOS:
        if re.fullmatch(muster, wort) and (kontext is None or re.search(kontext, satz)):
            return True
    return False


def fallen_finden(muster, felder):
    """Fallen-Treffer als (ort, wort, stamm). Verneinung direkt davor („kein Haus“) zählt nicht, HARMLOS auch nicht."""
    stämme = [x for x in muster.split("|") if x]
    out = []
    for ort, text in _orte(felder):
        klein = text.lower()
        for m in re.finditer(WORT, klein):
            if _verneint(klein, m.start()):
                continue
            wort = m.group(0)
            kandidaten = [wort] + (wort.split("-") if "-" in wort else [])
            treffer = None
            for teil in kandidaten:
                if not teil or _harmlos(teil, _satz(klein, m.start(), m.end())):
                    continue
                treffer = next((st for st in stämme if " " not in st and _stamm_in(st, teil)), None)
                if treffer:
                    break
            if treffer:
                out.append((ort, wort, treffer.replace("\\", "")))
        for st in stämme:   # Muster aus mehreren Wörtern („drei streifen“) als Folge
            if " " in st:
                for m in re.finditer(r"(?<![a-zäöüß])%s" % st, klein):
                    out.append((ort, m.group(0), st))
    return out


def ist_falle(muster, wort):
    return any(_stamm_in(st, wort) for re_, _r, _s in muster for st in re_.split("|") if st and " " not in st)


def soll_treffer(soll, text, muster=()):
    """Soll-Stichwort als ganzes Wort (mit Endung) oder als letztes Glied eines Kompositums – nicht als Bestimmungswort,
    nicht in SOLL_AUSSCHLUSS, nicht wenn das Kompositum selbst eine Falle ist. → gefundenes Wort oder None."""
    klein = _klein(text)
    for m in re.finditer(WORT, klein):
        wort = m.group(0)
        for teil in [wort] + (wort.split("-") if "-" in wort else []):
            for s in soll:
                s_ = re.escape(_klein(s))
                if re.fullmatch(r"%s%s" % (s_, SOLL_ENDUNG), teil):
                    return teil
                if re.fullmatch(r"[\wäöüß]{3,}%s%s" % (s_, SOLL_ENDUNG), teil):
                    if teil in SOLL_AUSSCHLUSS or (muster and ist_falle(muster, teil)):
                        continue
                    return teil
    return None


def unlesbar(block):
    """→ (Wörter, sicher_niedrig)"""
    klein = block.lower()
    woerter = []
    for m in re.finditer(r"(?<![\wäöüß])(?:%s)(?![\wäöüß])" % UNLESBAR, klein):
        if m.group(0).split()[0] not in ("kaum", "nicht", "kein", "schwer") and _verneint(klein, m.start()):
            continue
        if m.group(0) not in woerter:
            woerter.append(m.group(0))
    return woerter, bool(re.search(SICHER_NIEDRIG, block, re.M | re.I))


def regelversion(klischees_pfad=None):
    """Hash von blindtest.py und den Abschnitten „Sperrliste Symbole“ und „Blindtest-Wörter“ aus klischees.md."""
    klischees_pfad = klischees_pfad or os.path.join(PLUGIN, "wissen", "klischees.md")
    h = hashlib.sha256(open(os.path.abspath(__file__), "rb").read())
    text = open(klischees_pfad, encoding="utf-8").read() if os.path.exists(klischees_pfad) else ""
    for titel in ("Sperrliste Symbole", "Blindtest-Wörter"):
        teil = text.split("## " + titel, 1)[1].split("\n## ", 1)[0] if "## " + titel in text else ""
        h.update(("\0" + titel + "\0" + teil.strip()).encode("utf-8"))
    return h.hexdigest()[:16]


def auswerten(antworten_pfad, klischees_pfad):
    text = open(antworten_pfad, encoding="utf-8").read()
    ordner = os.path.dirname(os.path.abspath(antworten_pfad))
    version = regelversion(klischees_pfad)
    if re.match(r"\s*Blindtest ausstehend", text):
        return {"ausstehend": True, "ok": False, "treffer": [], "roh": [], "regelversion": version}
    zuordnung = {}
    zj = os.path.join(ordner, "zuordnung.json")
    if os.path.exists(zj):
        zuordnung = {z.get("bild") or z["zeichen"]: z for z in json.load(open(zj, encoding="utf-8"))}
    muster, zeilen = regeln(klischees_pfad)
    treffer = []
    gelesen = bloecke(text)

    def neu(kennung, wort, regel, schwere, text_=None, ort=None):
        z = zuordnung.get(kennung, {})
        treffer.append({"zeichen": kennung, "route": z.get("route"), "datei": z.get("datei"), "wort": wort, "regel": regel,
                        "zitat": text_ or zitat(zeilen, regel if regel != "Sperrliste" else wort) or regel,
                        "schwere": schwere, "schwere_roh": schwere, "ort": ort})

    for kennung, block in gelesen.items():
        z = zuordnung.get(kennung, {})
        felder = felder_lesen(block)
        inhalt = " ".join([felder["was"]] + felder["assoz"] + [felder["neben"]])
        soll = soll_liste(z.get("soll")) or [x for y in zuordnung.values() if y.get("route") == z.get("route")
                                             for x in soll_liste(y.get("soll"))]   # Wortmarke: Soll der Route
        # Soll vorn getroffen („Was ist das“ oder Assoziation 1, ganzes Wort) → Fallen in Assoziation 2/3 oder bei 64 px
        # sind Nebenlesarten (P1). Fallen in „Was ist das“/Assoziation 1 und Sperrliste werden nie gesenkt.
        vorn = soll_treffer(soll, felder["was"] + " . " + (felder["assoz"][0] if felder["assoz"] else ""), muster)
        sperr = [m_ for m_ in muster if m_[1] == "Sperrliste"]
        gesehen = set()
        for re_, regel, schwere in muster:
            for ort, wort, stamm in fallen_finden(re_, felder):
                if wort in gesehen:   # ein Wort nur einmal (Falle vor Sperrliste)
                    continue
                gesehen.add(wort)
                such = regel if regel != "Sperrliste" else ZITAT_ALIAS.get(stamm, stamm)
                neu(kennung, wort, regel, schwere, text_=zitat(zeilen, such) or None, ort=ort)
                gesperrt = regel == "Sperrliste" or any(ist_falle([m_], t_) for m_ in sperr
                                                        for t_ in [wort] + wort.split("-"))
                if schwere == "P0" and vorn and not gesperrt and ort in ("assoz", "neben"):
                    treffer[-1]["schwere"] = "P1"
                    treffer[-1]["herabgestuft"] = ("Soll „%s“ vorn getroffen, Falle nur in %s – Nebenlesart, prüfen"
                                                   % (vorn, "Assoziation 2/3" if ort == "assoz" else "„Bei 64 px anders“"))
        woerter, niedrig = unlesbar(block)
        if woerter or niedrig:
            anzeige = ", ".join(woerter + (["Sicher: niedrig"] if niedrig else []))
            neu(kennung, anzeige, "Unlesbar klein", "P0" if woerter and niedrig else "P1",
                text_="Unlesbar klein: %s – das Zeichen versagt klein (Kritik Runde 5: „bei 32 px nur Gekritzel“, "
                      "„kaum erkennbar, eher dunkle Klötze“, „Sicher: niedrig“). Beides zusammen = P0." % anzeige)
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
            if soll and not soll_treffer(soll, inhalt, muster):
                neu(kennung, "/".join(soll), "Idee kommt nicht an", "P1",
                    text_="Keins der Soll-Stichworte (%s) als eigenes Wort genannt – die beabsichtigte Idee kommt ohne "
                          "Erklärung nicht an (Kritik Runde 4: im kleinen Zeichen von B sah niemand das Maß)" % ", ".join(soll))
    roh = [dict({k: v for k, v in t.items() if k not in ("herabgestuft", "schwere_roh")}, schwere=t["schwere_roh"])
           for t in treffer]
    if not gelesen:
        # Nichts gelesen ist kein Bestehen (Fehler aus Runde 4: falsches Format → „keine Treffer“)
        return {"ausstehend": False, "ok": False, "treffer": [], "roh": [], "zeichen": [], "regelversion": version,
                "fehler": "keine Antworten erkannt (Format: ## zeichen-<n> / ## wort-<n> oder zeichen-<n>: …)"}
    fehlt = sorted(k for k in zuordnung if k not in gelesen)
    p0 = [t for t in treffer if t["schwere"] == "P0"]
    e = {"ausstehend": False, "ok": not p0 and not fehlt, "treffer": treffer, "roh": roh, "zeichen": sorted(gelesen),
         "p0": len(p0), "p1": len(treffer) - len(p0), "p0_roh": sum(1 for t in roh if t["schwere"] == "P0"),
         "regelversion": version}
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
    rv = sub.add_parser("regelversion")
    rv.add_argument("--klischees", default=os.path.join(PLUGIN, "wissen", "klischees.md"))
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
    if arg.cmd == "regelversion":
        print(regelversion(arg.klischees))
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
        print("%s Blindtest %s (Route %s): „%s“ – %s%s" % (t["schwere"], t["zeichen"], t["route"] or "?", t["wort"], t["zitat"],
                                                       " [roh %s: %s]" % (t["schwere_roh"], t["herabgestuft"])
                                                       if t.get("herabgestuft") else ""))
    if e.get("fehler"):
        print("FEHLER Blindtest: " + e["fehler"])
    print("Regelversion %s (Änderungen an blindtest.py/klischees.md gelten erst ab der nächsten Runde)." % e["regelversion"])
    if not e["treffer"]:
        print("Blindtest: keine Treffer (%d Bilder)." % len(e["zeichen"]))
    elif not e.get("p0"):
        print("Kein P0. P1 in routen.md beantworten: „Blindtest P1: <Wort> – <Entscheidung>“.")
    return 0 if e["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
