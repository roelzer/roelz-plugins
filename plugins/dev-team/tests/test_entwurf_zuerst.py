# Hook „Entwurf zuerst“ (ohne Netz).
import importlib.util
import os
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("ez", os.path.join(os.path.dirname(__file__), "..", "scripts", "entwurf_zuerst.py"))
ez = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ez)


class EntwurfZuerst(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_neuer_auftrag_bekommt_hinweis(self):
        self.assertIn("entwurf.html", ez.hinweis("/dev-team:auftrag Bau mir ein kleines Browserspiel", self.tmp))

    def test_andere_eingaben_nicht(self):
        self.assertIsNone(ez.hinweis("Bau mir ein Spiel", self.tmp))
        self.assertIsNone(ez.hinweis("/dev-team:auftrag Skript, das CSV zusammenführt", self.tmp))
        self.assertIsNone(ez.hinweis("/dev-team:auftrag ohne Entwurf: Login reparieren", self.tmp))

    def test_laufender_auftrag_nicht(self):
        os.makedirs(os.path.join(self.tmp, "docs"))
        open(os.path.join(self.tmp, "docs", "STATUS.md"), "w").close()
        self.assertIsNone(ez.hinweis("/dev-team:auftrag Bau mir ein Spiel", self.tmp))
