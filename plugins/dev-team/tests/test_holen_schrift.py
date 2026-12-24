"""holen.py: Schriften bringen Zeichen für Namen wie Kovač mit und sagen es, wenn sie fehlen."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import holen  # noqa: E402

INFO = {"family": "Barlow", "variable": False, "weights": [400, 700], "subsets": ["latin", "latin-ext"], "license": "OFL-1.1"}


class Schrift(unittest.TestCase):
    def hole(self, lade):
        fehler = io.StringIO()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(holen, "daten", lambda u: INFO), \
                mock.patch.object(holen, "lade", lade), contextlib.redirect_stderr(fehler):
            return "\n".join(holen.schrift("Barlow", Path(d))["css"]), fehler.getvalue()

    def test_erweiterte_zeichen_sind_dabei(self):
        css, fehler = self.hole(lambda u, *a: b"x")
        self.assertEqual(css.count("unicode-range"), 2)
        self.assertEqual(fehler, "")

    def test_fehlende_zeichen_werden_gemeldet(self):
        def lade(u, *a):
            if "latin-ext" in u:
                raise OSError("weg")
            return b"x"
        css, fehler = self.hole(lade)
        self.assertIn("barlow-400.woff2", css)
        self.assertNotIn("unicode-range", css)
        self.assertIn("Hinweis: Barlow", fehler)


if __name__ == "__main__":
    unittest.main()
