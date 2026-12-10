"""Tests für scripts/ki_lesbar.py (Standard wissen/ki-lesbar.md) und den Schalter ki_lesbar."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "ki_lesbar.py")
sys.path.insert(0, os.path.join(PLUGIN, "scripts", "schranke"))
import teamkonfig  # noqa: E402


def lauf(*args, cwd=None):
    r = subprocess.run([sys.executable, SKRIPT] + list(args), capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


def schreibe(ordner, pfad, inhalt):
    p = os.path.join(ordner, pfad)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(inhalt if isinstance(inhalt, str) else json.dumps(inhalt, ensure_ascii=False))


def gutes_projekt(name="Rohrrechner"):
    d = tempfile.mkdtemp()
    schreibe(d, "AGENTS.md", "# %s\n\nAnleitung.\n" % name)
    schreibe(d, "docs/lastenheft.md", "# Lastenheft\n")
    schreibe(d, "llms.txt", "# %s\n\n> Rechnet Rohre.\n\n- [Projektkarte](docs/ki/projekt.json)\n"
                            "- [Lastenheft](docs/lastenheft.md)\n- [Norm](https://example.org/norm)\n" % name)
    schreibe(d, "docs/ki/projekt.json", {
        "schema": "ki-projektkarte/1", "name": name, "kurzbeschreibung": "Rechnet Rohre.",
        "zweck": "Dimensionierung", "status": "in arbeit", "stand": "2026-12-10",
        "dokumente": ["AGENTS.md", "llms.txt", "docs/lastenheft.md"], "schnittstellen": []})
    return d


class Anlegen(unittest.TestCase):
    def test_legt_an_ueberschreibt_nicht_und_vorlage_ist_noch_nicht_lesbar(self):
        d = tempfile.mkdtemp()
        schreibe(d, "AGENTS.md", "# Eigenes\n")
        code, aus = lauf("--anlegen", "--ordner", d)
        self.assertEqual(code, 0)
        self.assertIn("VORHANDEN: AGENTS.md", aus)
        with open(os.path.join(d, "AGENTS.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "# Eigenes\n")
        self.assertTrue(os.path.isfile(os.path.join(d, "docs", "ki", "projekt.json")))
        self.assertTrue(os.path.isfile(os.path.join(d, "llms.txt")))
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("Platzhalter", aus)

    def test_vorlage_projektkarte_ist_gueltiges_json_mit_schema(self):
        with open(os.path.join(PLUGIN, "vorlagen", "ki-lesbar", "projekt.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["schema"], "ki-projektkarte/1")


class Pruefen(unittest.TestCase):
    def test_vollstaendiges_projekt_ist_gruen(self):
        code, aus = lauf("--pruefen", "--ordner", gutes_projekt())
        self.assertEqual(code, 0, aus)

    def test_fehlende_datei_ist_rot(self):
        d = gutes_projekt()
        os.remove(os.path.join(d, "AGENTS.md"))
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("AGENTS.md fehlt", aus)

    def test_toter_link_und_fehlende_karte_in_llms_txt(self):
        d = gutes_projekt()
        schreibe(d, "llms.txt", "# X\n\n- [Weg](docs/gibtsnicht.md)\n")
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("docs/gibtsnicht.md zeigt ins Leere", aus)
        self.assertIn("verlinkt die Projektkarte", aus)

    def test_pflichtfeld_status_und_datum(self):
        d = gutes_projekt()
        k = json.load(open(os.path.join(d, "docs/ki/projekt.json"), encoding="utf-8"))
        k.update({"zweck": "", "status": "fertig", "stand": "10.12.2026"})
        schreibe(d, "docs/ki/projekt.json", k)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("Pflichtfeld zweck", aus)
        self.assertIn("status muss", aus)
        self.assertIn("JJJJ-MM-TT", aus)

    def test_schnittstelle_nur_lesend_mit_beschreibung(self):
        d = gutes_projekt()
        k = json.load(open(os.path.join(d, "docs/ki/projekt.json"), encoding="utf-8"))
        k["schnittstellen"] = [{"art": "mcp", "beschreibung": "Projekte abfragen"},
                               {"art": "rest", "beschreibung": "API", "beschreibung_datei": "docs/ki/openapi.json",
                                "nur_lesen": True},
                               {"art": "fax", "beschreibung": "?"}]
        schreibe(d, "docs/ki/projekt.json", k)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("schnittstellen[0]: nur_lesen", aus)
        self.assertIn("schnittstellen[0]: beschreibung_datei fehlt", aus)
        self.assertIn("openapi.json gibt es nicht", aus)
        self.assertIn("schnittstellen[2]: art muss", aus)
        schreibe(d, "docs/ki/openapi.json", "{}")
        k["schnittstellen"] = [k["schnittstellen"][1],
                               {"art": "export", "beschreibung": "CSV", "nur_lesen": False,
                                "schreiben_begruendung": "Rückmeldung der Baustelle"}]
        schreibe(d, "docs/ki/projekt.json", k)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 0, aus)

    def test_kaputtes_json(self):
        d = gutes_projekt()
        schreibe(d, "docs/ki/projekt.json", "{kaputt")
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("kein gültiges JSON", aus)


class Randfaelle(unittest.TestCase):
    def test_bom_cpp_und_grosse_https_sind_gruen(self):
        d = gutes_projekt()
        schreibe(d, "AGENTS.md", "\ufeff# Rohrrechner\n\n`std::cout << x;`\n")
        with open(os.path.join(d, "llms.txt"), "a", encoding="utf-8") as f:
            f.write("- [Norm](HTTPS://example.org/x)\n")
        with open(os.path.join(d, "llms.txt"), encoding="utf-8") as f:
            text = f.read()
        schreibe(d, "llms.txt", "\ufeff" + text)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 0, aus)

    def test_windows_kodierung_klare_meldung(self):
        d = gutes_projekt()
        with open(os.path.join(d, "AGENTS.md"), "wb") as f:
            f.write("# Übersicht\n".encode("cp1252"))
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("AGENTS.md: nicht in UTF-8", aus)
        self.assertNotIn("Traceback", aus)

    def test_dokumente_als_text_und_unmoegliches_datum(self):
        d = gutes_projekt()
        k = json.load(open(os.path.join(d, "docs/ki/projekt.json"), encoding="utf-8"))
        k.update({"dokumente": "AGENTS.md", "stand": "2026-13-45", "schnittstellen": {}})
        schreibe(d, "docs/ki/projekt.json", k)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("dokumente muss eine Liste", aus)
        self.assertIn("gültiges Datum", aus)
        self.assertNotIn("Dokument A gibt es nicht", aus)


class Volltext(unittest.TestCase):
    def test_volltext_sammelt_dokumente_und_veraltet_wird_rot(self):
        d = gutes_projekt()
        code, aus = lauf("--volltext", "--ordner", d)
        self.assertEqual(code, 0, aus)
        text = open(os.path.join(d, "llms-full.txt"), encoding="utf-8").read()
        self.assertIn("## Datei: docs/lastenheft.md", text)
        self.assertIn("# Lastenheft", text)
        self.assertEqual(lauf("--pruefen", "--ordner", d)[0], 0)
        schreibe(d, "docs/lastenheft.md", "# Lastenheft\n\nA1 neu\n")
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("llms-full.txt ist veraltet", aus)
        lauf("--volltext", "--ordner", d)
        self.assertEqual(lauf("--pruefen", "--ordner", d)[0], 0)

    def test_pdf_nur_mit_markdown_daneben(self):
        d = gutes_projekt()
        schreibe(d, "docs/handbuch.pdf", "%PDF")
        k = json.load(open(os.path.join(d, "docs/ki/projekt.json"), encoding="utf-8"))
        k["dokumente"].append("docs/handbuch.pdf")
        schreibe(d, "docs/ki/projekt.json", k)
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("kein Textformat", aus)
        schreibe(d, "docs/handbuch.md", "# Handbuch\n")
        self.assertEqual(lauf("--pruefen", "--ordner", d)[0], 0)

    def test_review_randfaelle_volltext(self):
        d = gutes_projekt()
        # Markdown neben PDF kommt in den Volltext, Ordner und HTML sind erlaubt
        schreibe(d, "docs/handbuch.pdf", "%PDF")
        schreibe(d, "docs/handbuch.md", "# Handbuch\nInhalt H\n")
        schreibe(d, "docs/seite.html", "<h1>Seite</h1>")
        os.makedirs(os.path.join(d, "docs", "bilder"))
        k = json.load(open(os.path.join(d, "docs/ki/projekt.json"), encoding="utf-8"))
        k["dokumente"] += ["docs/handbuch.pdf", "docs/seite.html", "docs/bilder"]
        schreibe(d, "docs/ki/projekt.json", k)
        self.assertEqual(lauf("--volltext", "--ordner", d)[0], 0)
        roh = open(os.path.join(d, "llms-full.txt"), "rb").read()
        self.assertIn(b"Inhalt H", roh)
        self.assertNotIn(b"\r\n", roh)
        self.assertEqual(lauf("--pruefen", "--ordner", d)[0], 0)
        # Windows-Zeilenenden nach dem Auschecken sind kein "veraltet"
        with open(os.path.join(d, "llms-full.txt"), "wb") as f:
            f.write(roh.replace(b"\n", b"\r\n"))
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 0, aus)
        # Dokument nicht in UTF-8: pruefen rot, volltext bricht ab statt still wegzulassen
        with open(os.path.join(d, "docs/lastenheft.md"), "wb") as f:
            f.write("# Übersicht\n".encode("cp1252"))
        code, aus = lauf("--pruefen", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("lastenheft.md ist nicht in UTF-8", aus)
        code, aus = lauf("--volltext", "--ordner", d)
        self.assertEqual(code, 1)
        self.assertIn("FEHLER", aus)

    def test_volltext_ohne_karte_klare_meldung(self):
        code, aus = lauf("--volltext", "--ordner", tempfile.mkdtemp())
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", aus)


class Katalog(unittest.TestCase):
    def test_sammelt_projekte_aus_oberordner(self):
        wurzel = tempfile.mkdtemp()
        for n in ("b-projekt", "a-projekt"):
            d = gutes_projekt(n.upper())
            os.rename(d, os.path.join(wurzel, n))
        os.makedirs(os.path.join(wurzel, "ohne-karte"))
        ausgabe = os.path.join(tempfile.mkdtemp(), "PROJEKTE.md")
        code, aus = lauf("--katalog", wurzel, "--ausgabe", ausgabe)
        self.assertEqual(code, 0, aus)
        text = open(ausgabe, encoding="utf-8").read()
        self.assertLess(text.index("## A-PROJEKT"), text.index("## B-PROJEKT"))
        self.assertIn("a-projekt/docs/ki/projekt.json", text)
        daten = json.load(open(ausgabe[:-3] + ".json", encoding="utf-8"))
        self.assertEqual(len(daten["projekte"]), 2)

    def test_links_relativ_zur_ausgabe_und_listenkarte_wird_uebersprungen(self):
        ausgabe = os.path.join(tempfile.mkdtemp(), "PROJEKTE.md")
        p1, p2 = gutes_projekt("Eins"), gutes_projekt("Zwei")
        kaputt = gutes_projekt("Liste")
        schreibe(kaputt, "docs/ki/projekt.json", "[1, 2]")
        code, aus = lauf("--katalog", p1, p2, kaputt, "--ausgabe", ausgabe)
        self.assertEqual(code, 0, aus)
        self.assertIn("WARNUNG", aus)
        self.assertNotIn("Traceback", aus)
        text = open(ausgabe, encoding="utf-8").read()
        basis = os.path.dirname(ausgabe)
        import re
        for ziel in re.findall(r"\]\(([^)]+projekt\.json)\)", text):
            self.assertTrue(os.path.isfile(os.path.join(basis, ziel)), ziel)
        self.assertEqual(len(re.findall(r"projekt\.json\)", text)), 2)

    def test_leer_ist_rot(self):
        code, _ = lauf("--katalog", tempfile.mkdtemp(), "--ausgabe", os.path.join(tempfile.mkdtemp(), "P.md"))
        self.assertEqual(code, 1)


class Schalter(unittest.TestCase):
    def test_einstellungen_traegt_schalter_und_pruefung_ein(self):
        d = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "einstellungen.py"), "--anlegen",
                            "--ki-lesbar", "--ordner", d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        k = json.load(open(os.path.join(d, ".claude", "dev-team.json"), encoding="utf-8"))
        self.assertIs(k["ki_lesbar"], True)
        self.assertIn("python3 ${DEV_TEAM_PLUGIN}/scripts/ki_lesbar.py --pruefen", k["zusatzbefehle"])

    def test_einschalten_ist_verschaerfung_ausschalten_nicht(self):
        alt = json.dumps({"ki_lesbar": False, "zusatzbefehle": []})
        neu = json.dumps({"ki_lesbar": True, "zusatzbefehle": ["python3 x/ki_lesbar.py --pruefen"]})
        self.assertTrue(teamkonfig.nur_verschaerft(alt, neu))
        self.assertFalse(teamkonfig.nur_verschaerft(neu, alt))


if __name__ == "__main__":
    unittest.main()
