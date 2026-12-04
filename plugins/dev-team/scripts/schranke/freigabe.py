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
