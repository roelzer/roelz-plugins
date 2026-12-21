"""Test-Schranke: Freigaben aus .claude/freigaben.md (gelten nur für ihre Pfade bzw. Prüfungen)."""

import os

from .grundlagen import bereiche


class Freigabe:
    """Eine oder mehrere Freigaben aus .claude/freigaben.md: gelten nur für die genannten Pfade bzw. Prüfungen.
    Ein Ordner in der Geltung („tests/referenz/x/“ oder „tests/referenz/x“) deckt alle Dateien darin."""

    def __init__(self, zeile="", geltung=()):
        self.zeile = zeile
        self.geltung = [bereiche.norm(g).strip() for g in geltung if g and g.strip()]

    def deckt(self, ziel):
        if not self.zeile:
            return False
        z = bereiche.norm(ziel)
        for g in self.geltung:
            ordner = g.rstrip("/")
            if g.lower() == z.lower() or bereiche.passt(z, [g]):
                return True
            if not any(c in g for c in "*?") and z.lower().startswith(ordner.lower() + "/"):
                return True
        return False

    def dazu(self, andere):
        if not andere.zeile:
            return self
        if not self.zeile:
            return andere
        return Freigabe(self.zeile + " ; " + andere.zeile, self.geltung + andere.geltung)

    def text(self, ziel):
        return " – Freigabe: " + self.zeile if self.deckt(ziel) else ""


def pruefe_freigabe(e, hauptordner, stichwort):
    """Freigaben zählen nur, wenn sie in .claude/freigaben.md stehen (technische: Projektleiter mit Grund, Reviewer prüft mit,
    fachliche: Projektleiter nach Simons Ja im Chat, wörtlich im Grund).
    Zeilenformat: Datum | Stichwort | Geltung (Pfade/Muster oder testzahl, uebersprungen, durch Komma) | Grund
    Das Stichwort muss genau der zweiten Spalte entsprechen."""
    datei = os.path.join(hauptordner, ".claude", "freigaben.md")
    try:
        with open(datei, encoding="utf-8") as f:
            zeilen = [z.strip() for z in f if z.strip() and not z.lstrip().startswith("#")]
    except OSError:
        zeilen = []
    for z in zeilen:
        teile = [t.strip() for t in z.strip("|").split("|")]
        if len(teile) >= 2 and teile[1].lower() == stichwort.strip().lower():
            if len(teile) < 4 or not teile[2]:
                e.f("Freigabe '%s' hat keine Geltung (Spalte 3: welche Pfade oder Prüfungen)." % stichwort)
                return Freigabe()
            geltung = [g.strip() for g in teile[2].split(",")]
            e.w("Freigabe verwendet: %s (gilt für: %s)" % (z, ", ".join(geltung)))
            return Freigabe(z, geltung)
    e.f("Freigabe '%s' steht nicht in .claude/freigaben.md. Technische Freigaben trägt der Projektleiter mit Grund ein (Reviewer prüft sie mit), fachliche nach Simons Ja im Chat "
        "(Datum | Stichwort | Geltung | Grund, Grund mit Simons Antwort wörtlich). Simon tippt keine Zeilen." % stichwort)
    return Freigabe()


# --- Freigaben im Pull Request (3.88) ---------------------------------------------------------------------------
# Der GitHub-Lauf (--rolle merge) sieht weder .dev-team/vorarbeit/ noch ein --freigabe. Eine gewollte Änderung an
# bestehenden Tests oder Fachunterlagen erkennt er nur an, wenn derselbe Pull Request eine Zeile an
# .claude/freigaben.md ANHÄNGT, die genau diese Pfade nennt. Alte Zeilen auf main zählen nicht (kein Freibrief auf
# Dauer), bestehende Zeilen dürfen nicht geändert werden, Fachunterlagen brauchen Simons Wortlaut, und jede
# anerkannte Änderung erscheint im Bericht und bei GitHub als sichtbare Warnung (nie still). Idee: CODEOWNERS-artige
# Pfadfreigabe, aber im Diff nachweisbar.

import re as _re

FREIGABEN_PFAD = ".claude/freigaben.md"
PR_BEREICHE = ("tests", "abnahme", "referenz", "regeln", "lastenheft", "architektur")
FACHLICH = ("abnahme", "referenz", "regeln", "lastenheft")
PRUEFSUMMEN = "docs/ABNAHME_PRUEFSUMMEN.txt"
_DATUM = _re.compile(r"^\d{4}-\d{2}-\d{2}$")
_WORTLAUT = _re.compile(r"Simon[^|]*?[„\"“»]([^|„\"“”»«]{3,})[“\"”«]")


class PrFreigabe(Freigabe):
    """Freigaben aus Zeilen, die der Pull Request an .claude/freigaben.md angehängt hat."""

    def __init__(self, zeile="", geltung=(), nur_angehaengt=False):
        super().__init__(zeile, geltung)
        self.nur_angehaengt = nur_angehaengt
        self.zeilen = {}

    def zeile_fuer(self, ziel, bereich=None):
        """Die Zeile, die ziel deckt. Liegt ziel in einem fachlichen Bereich (Abnahme, Referenz, Fachregeln,
        Lastenheft), zählt nur eine Zeile mit Simons Wortlaut – auch wenn die Geltung ein Ordner ist."""
        for z, (geltung, wortlaut) in self.zeilen.items():
            if Freigabe(z, geltung).deckt(ziel) and (wortlaut or bereich not in FACHLICH):
                return z
        return ""

    def deckt_pfad(self, ziel, bereich):
        return bool(self.zeile_fuer(ziel, bereich))


def _zu_breit(g):
    teile = [t for t in g.strip("/").split("/") if t]
    if not teile or "**" in g:
        return True
    if len(teile) < 2 or (len(teile) == 2 and any(c in teile[1] for c in "*?[")):
        return True
    return any(c in t for t in teile[:-1] for c in "*?[") or any(c in teile[0] for c in "*?[")


def im_github_lauf():
    return os.environ.get("GITHUB_ACTIONS") == "true"


def sichtbar(e, text):
    """Anerkannte Änderung: Warnung im Bericht und als GitHub-Anmerkung am Pull Request."""
    e.w(text)
    if im_github_lauf():
        print("::warning title=Teständerung mit Freigabe::%s" % text.replace("\n", " "))


def pr_freigaben(e, wurzel, basis, team):
    from .grundlagen import datei_text, git_datei_text
    vorher = (git_datei_text(wurzel, basis, FREIGABEN_PFAD) or "").lstrip("\ufeff")
    jetzt = datei_text(wurzel, FREIGABEN_PFAD)
    if jetzt is None:
        return PrFreigabe()
    jetzt = jetzt.lstrip("\ufeff")
    alt = vorher.rstrip("\n").splitlines() if vorher.strip() else []
    neu = jetzt.splitlines()
    if neu[:len(alt)] != alt:
        e.f("%s: bestehende Freigaben geändert oder gelöscht. Ein Pull Request darf Freigaben nur unten anhängen."
            % FREIGABEN_PFAD)
        return PrFreigabe()
    pf = PrFreigabe(nur_angehaengt=True)
    for z in neu[len(alt):]:
        z = z.strip()
        if not z or z.startswith("#"):
            continue
        teile = [t.strip() for t in z.strip("|").split("|")]
        if len(teile) < 4 or not _DATUM.match(teile[0]) or not teile[1] or not teile[2] or not teile[3]:
            e.f("Freigabe im Pull Request ungültig (Datum JJJJ-MM-TT | Stichwort | Pfade | Grund): %s" % z[:120])
            continue
        geltung = [g.strip() for g in teile[2].split(",") if g.strip()]
        gut = True
        fachlich = False
        for g in geltung:
            gn = bereiche.norm(g)
            if _zu_breit(gn):
                e.f("Freigabe '%s' ist zu breit (%s): nur einzelne Dateien oder ein Unterordner, nie ganze "
                    "Testordner." % (teile[1], g))
                gut = False
                continue
            b = bereiche.bereich_von(gn, team)
            b_inhalt = bereiche.bereich_von(gn.rstrip("/") + "/x", team)  # Ordner-Geltung: was darin liegt
            if gn == PRUEFSUMMEN:
                fachlich = True
            elif b not in PR_BEREICHE or (b_inhalt not in PR_BEREICHE and b_inhalt != "code"):
                e.f("Freigabe '%s' nennt %s (Bereich %s): Freigaben im Pull Request gelten nur Tests und "
                    "Fachunterlagen, nie Einstellungen, Prüfregeln oder Code." % (teile[1], g, b))
                gut = False
            elif b in FACHLICH or b_inhalt in FACHLICH:
                fachlich = True
        wortlaut = bool(_WORTLAUT.search(teile[3]))
        if fachlich and not wortlaut:
            e.f("Freigabe '%s' ändert Abnahmetests, Referenzfälle, Fachregeln oder Lastenheft – dafür muss im Grund "
                "Simons Wortlaut stehen (Simon: „…“)." % teile[1])
            gut = False
        if gut:
            pf.zeilen[z] = (geltung, wortlaut)
            pf.geltung += [bereiche.norm(g) for g in geltung]
            pf.zeile = (pf.zeile + " ; " if pf.zeile else "") + z
    return pf
