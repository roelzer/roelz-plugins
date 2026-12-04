import io
import math
import os
import subprocess
import sys
import unittest
from pathlib import Path
from contextlib import redirect_stderr, redirect_stdout

from druckverlust import berechne, reibungszahl_colebrook, reibungszahl_swamee_jain, wasser_eigenschaften
from druckverlust.cli import main, zahl
from druckverlust.rechner import Eingabefehler


class StoffwerteTest(unittest.TestCase):
    def test_tabellenpunkt(self):
        rho, mu = wasser_eigenschaften(20)
        self.assertAlmostEqual(rho, 998.21)
        self.assertAlmostEqual(mu, 1.0016e-3)

    def test_interpolation(self):
        rho, mu = wasser_eigenschaften(22.5)
        self.assertAlmostEqual(rho, (998.21 + 997.05) / 2)
        self.assertAlmostEqual(mu, (1.0016 + 0.8900) / 2 * 1e-3)

    def test_grenzen(self):
        wasser_eigenschaften(0)
        wasser_eigenschaften(100)
        for t in (-0.1, 100.1, math.nan, math.inf):
            with self.assertRaises(Eingabefehler):
                wasser_eigenschaften(t)


class ReibungszahlTest(unittest.TestCase):
    def test_colebrook_erfuellt_gleichung(self):
        for re, e in [(4000, 0), (1e5, 1e-4), (1e6, 1e-3), (1e8, 0.05)]:
            lam = reibungszahl_colebrook(re, e)
            rechts = -2 * math.log10(e / 3.7 + 2.51 / (re * math.sqrt(lam)))
            self.assertAlmostEqual(1 / math.sqrt(lam), rechts, places=9)

    def test_moody_referenz(self):
        # Glattes Rohr, Re = 1e5: λ ≈ 0,0180 (Moody-Diagramm)
        self.assertAlmostEqual(reibungszahl_colebrook(1e5, 0), 0.0180, places=3)
        # Vollrau, ε/D = 0,01: λ → 0,0379 (von Kármán)
        self.assertAlmostEqual(reibungszahl_colebrook(1e8, 0.01), 0.0379, places=3)

    def test_swamee_jain_nahe_colebrook(self):
        for re in (5e3, 1e5, 1e7):
            for e in (1e-6, 1e-4, 1e-2):
                sj, cw = reibungszahl_swamee_jain(re, e), reibungszahl_colebrook(re, e)
                self.assertLess(abs(sj - cw) / cw, 0.03)


class BerechneTest(unittest.TestCase):
    def test_beispiel(self):
        e = berechne(10, 50, 100, 0.05, 20)
        v = (10 / 3600) / (math.pi * 0.05**2 / 4)
        self.assertAlmostEqual(e.geschwindigkeit, v)
        self.assertAlmostEqual(e.reynolds, 998.21 * v * 0.05 / 1.0016e-3)
        self.assertEqual(e.stroemung, "turbulent")
        dp = e.reibungszahl * (100 / 0.05) * 998.21 * v * v / 2
        self.assertAlmostEqual(e.druckverlust_pa, dp)
        self.assertAlmostEqual(e.druckverlust_mbar, dp / 100)
        self.assertAlmostEqual(e.reibungszahl, 0.0230, places=3)

    def test_laminar(self):
        e = berechne(0.01, 50, 10, 0.05, 20)
        self.assertEqual(e.stroemung, "laminar")
        self.assertAlmostEqual(e.reibungszahl, 64 / e.reynolds)
        # Hagen-Poiseuille: Δp = 128 μ L Q / (π d⁴)
        hp = 128 * 1.0016e-3 * 10 * (0.01 / 3600) / (math.pi * 0.05**4)
        self.assertAlmostEqual(e.druckverlust_pa, hp)

    def test_uebergang(self):
        e = berechne(0.5, 50, 10, 0.05, 20)
        self.assertEqual(e.stroemung, "Übergang")

    def test_null_durchfluss(self):
        e = berechne(0, 50, 10, 0.05, 20)
        self.assertEqual(e.druckverlust_pa, 0)

    def test_swamee_jain_verfahren(self):
        e = berechne(10, 50, 100, 0.05, 20, "swamee-jain")
        self.assertEqual(e.verfahren, "Swamee-Jain")

    def test_ungueltige_eingaben(self):
        faelle = [
            (-1, 50, 10, 0.05, 20), (1, 0, 10, 0.05, 20), (1, -5, 10, 0.05, 20),
            (1, 50, -1, 0.05, 20), (1, 50, 10, -0.1, 20), (1, 50, 10, 50, 20),
            (math.nan, 50, 10, 0.05, 20), (1, math.inf, 10, 0.05, 20), (1, 50, 10, 0.05, 150),
            ("abc", 50, 10, 0.05, 20), (1e308, 1e-300, 10, 0, 20),
        ]
        for f in faelle:
            with self.subTest(f=f), self.assertRaises(Eingabefehler):
                berechne(*f)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = main(list(args))
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_komma(self):
        self.assertEqual(zahl("0,05"), 0.05)
        self.assertEqual(zahl(" 1.5 "), 1.5)

    def test_ausgabe(self):
        code, out, _ = self.run_cli("--q", "10", "--d", "50", "--l", "100", "--k", "0,05")
        self.assertEqual(code, 0)
        self.assertIn("mbar", out)
        self.assertIn("459,56", out)

    def test_fehler(self):
        code, _, err = self.run_cli("--q", "10", "--d", "0", "--l", "100", "--k", "0")
        self.assertEqual(code, 2)
        self.assertIn("Fehler", err)

    def test_keine_zahl(self):
        code, _, _ = self.run_cli("--q", "zehn", "--d", "50", "--l", "100", "--k", "0")
        self.assertEqual(code, 2)

    def test_steuerzeichen_in_fehlermeldung_entschaerft(self):
        code, _, err = self.run_cli("--q", "1", "--d", "50", "--l", "1", "--k", "0", "\x1b[2J\x1b]0;x\x07X")
        self.assertEqual(code, 2)
        self.assertNotIn("\x1b", err)
        self.assertIn("\\x1b[2J", err)

    def test_mehrdeutige_tausender_abgelehnt(self):
        import argparse
        for t in ("1.000", "1,000", "250.000", "-1.000"):
            with self.subTest(t=t), self.assertRaises(argparse.ArgumentTypeError):
                zahl(t)
        self.assertEqual(zahl("0,050"), 0.05)
        self.assertEqual(zahl("1,00"), 1.0)
        self.assertEqual(zahl("1000"), 1000.0)

    def test_negative_mit_komma_oder_exponent(self):
        code, _, err = self.run_cli("--q", "10", "--d", "50", "--l", "1", "--k", "0", "--t", "-0,5")
        self.assertEqual(code, 2)
        self.assertIn("außerhalb der Tabelle", err)
        code, _, err = self.run_cli("--q", "-1e3", "--d", "50", "--l", "1", "--k", "0")
        self.assertIn("nicht negativ", err)

    def test_kleine_werte_nicht_als_null(self):
        _, out, _ = self.run_cli("--q", "0.01", "--d", "50", "--l", "10", "--k", "0.05")
        self.assertIn("0,0018137 mbar", out)
        _, out, _ = self.run_cli("--q", "1e-300", "--d", "50", "--l", "1", "--k", "0")
        self.assertTrue(all(len(z) < 80 for z in out.splitlines()))

    def test_rauheitshinweis(self):
        _, out, _ = self.run_cli("--q", "10", "--d", "50", "--l", "1", "--k", "3")
        self.assertIn("k/d > 0,05", out)


class KodierungTest(unittest.TestCase):
    ROOT = Path(__file__).resolve().parent.parent

    def run_enc(self, enc, *args):
        env = dict(os.environ, PYTHONIOENCODING=enc)
        return subprocess.run([sys.executable, "-m", "druckverlust", *args], cwd=self.ROOT,
                              env=env, capture_output=True)

    def test_nicht_utf8_terminals(self):
        for enc in ("ascii", "latin-1", "cp1252", "cp850"):
            with self.subTest(enc=enc):
                r = self.run_enc(enc, "--q", "0.5", "--d", "50", "--l", "100", "--k", "0,05")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(b"mbar", r.stdout)
                self.assertNotIn(b"Traceback", r.stderr)
                r = self.run_enc(enc, "--help")
                self.assertEqual(r.returncode, 0, r.stderr)
                r = self.run_enc(enc, "--q", "1", "--d", "0", "--l", "1", "--k", "0")
                self.assertEqual(r.returncode, 2)
                self.assertNotIn(b"Traceback", r.stderr)


class BibliothekSicherheitTest(unittest.TestCase):
    def test_verfahren_meldung_entschaerft(self):
        with self.assertRaises(Eingabefehler) as ctx:
            berechne(1, 50, 1, 0, 20, "\x1b[31mx")
        self.assertNotIn("\x1b", str(ctx.exception))

    def test_typpruefung(self):
        with self.assertRaises(Eingabefehler):
            berechne(10, 50, 100, 0.05, 20, None)
        with self.assertRaises(Eingabefehler):
            berechne(True, 50, 100, 0.05, 20)

    def test_riesiger_durchmesser_keine_falsche_nullstroemung(self):
        with self.assertRaises(Eingabefehler):
            berechne(10, 1e300, 1, 0, 20)


if __name__ == "__main__":
    unittest.main()
