# Hilfsfunktionen von gh_suche.py (ohne Netz).
import datetime as dt
import importlib.util
import os
import unittest

SPEC = importlib.util.spec_from_file_location("gh_suche", os.path.join(os.path.dirname(__file__), "..", "scripts", "gh_suche.py"))
gs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gs)

REA = "Reverse engineer anything with agents, from app behavior down to native binaries."


def repo(name, sterne, besch):
    return {"full_name": name, "stargazers_count": sterne, "description": besch}


class SterneProTag(unittest.TestCase):
    def test_alter(self):
        heute = dt.date(2026, 12, 4)
        self.assertAlmostEqual(gs.sterne_pro_tag(1000, "2026-11-24T10:00:00Z", heute), 100.0)

    def test_heute_erstellt_kein_teilen_durch_null(self):
        heute = dt.date(2026, 12, 4)
        self.assertEqual(gs.sterne_pro_tag(50, "2026-12-04T01:00:00Z", heute), 50.0)

    def test_ohne_datum(self):
        self.assertEqual(gs.sterne_pro_tag(5, None), 0.0)


class Kopie(unittest.TestCase):
    def setUp(self):
        self.original = repo("morluto/rea", 489000, REA)
        self.kopie = repo("NabilRFG12/Reverse-Engineer-anything", 1400, REA)
        self.fast = repo("x/fast", 10, REA.replace("native binaries.", "native binaries!!") + " ")
        self.lean = repo("aicodeking/leanrea", 5355, "One 8 KB skill that replaces REA (Reverse Engineer Anything): plain CLI tools, no MCP.")
        self.pool = [self.original, self.kopie, self.fast, self.lean]

    def test_gleiche_beschreibung(self):
        self.assertEqual(gs.kopie_von(self.kopie, self.pool), "morluto/rea")

    def test_fast_gleich(self):
        self.assertEqual(gs.kopie_von(self.fast, self.pool), "morluto/rea")

    def test_original_ist_keine_kopie(self):
        self.assertIsNone(gs.kopie_von(self.original, self.pool))

    def test_andere_beschreibung(self):
        self.assertIsNone(gs.kopie_von(self.lean, self.pool))

    def test_kaum_mehr_sterne_reicht_nicht(self):
        a, b = repo("a/a", 100, REA), repo("b/b", 120, REA)
        self.assertIsNone(gs.kopie_von(a, [a, b]))

    def test_kurze_beschreibung_zaehlt_nicht(self):
        a, b = repo("a/a", 1, "MCP server"), repo("b/b", 9999, "MCP server")
        self.assertIsNone(gs.kopie_von(a, [a, b]))

    def test_selbst_angegeben(self):
        self.assertEqual(gs.selbst_kopie("one MCP for reverse engineering (mirror of morluto/rea)"), "morluto/rea")
        self.assertEqual(gs.selbst_kopie("curated list, based on AIshihzong/awesome-x."), "AIshihzong/awesome-x")
        self.assertIsNone(gs.selbst_kopie("eigenes Projekt"))


class Art(unittest.TestCase):
    def test_rea(self):
        art = gs.art_schaetzen("rea", REA, ["agent-skills", "claude-code", "cli", "mcp"], ["README.md", "skills"])
        self.assertEqual(art, "Skill/MCP/CLI")

    def test_verneinung(self):
        art = gs.art_schaetzen("leanrea", "One 8 KB skill that replaces REA: plain CLI tools, no MCP.")
        self.assertEqual(art, "Skill/CLI")

    def test_liste(self):
        self.assertTrue(gs.art_schaetzen("awesome-rea", "A curated list", ["awesome-list"]).startswith("Liste"))

    def test_dateien(self):
        self.assertEqual(gs.art_schaetzen("x", "", [], [".claude-plugin", "SKILL.md"]), "Skill/Plugin")
        self.assertEqual(gs.art_schaetzen("x", "", [], [".mcp.json"]), "MCP")

    def test_app(self):
        self.assertEqual(gs.art_schaetzen("x", "Windows desktop frontend"), "App")
        self.assertEqual(gs.art_schaetzen("x", "from app behavior down to binaries"), "Code")


class Sonstiges(unittest.TestCase):
    def test_saeubern(self):
        self.assertEqual(gs.saeubern("a|b\n c​"), "a\\|b c")
        self.assertEqual(len(gs.saeubern("x" * 500, 20)), 20)

    def test_slug(self):
        self.assertEqual(gs.themen_slug("Reverse Engineer Anything!"), "reverse-engineer-anything")

    def test_spam(self):
        self.assertTrue(gs.ist_spam({"description": "bee " * 300}))
        self.assertFalse(gs.ist_spam({"description": None}))


if __name__ == "__main__":
    unittest.main()
