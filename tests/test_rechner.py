import math
import unittest

from druckverlust import berechne, reibungszahl, stoffwerte_wasser
from druckverlust.__main__ import main
from druckverlust.rechner import colebrook


class StoffwerteTest(unittest.TestCase):
    def test_tabellenpunkt(self):
        rho, eta = stoffwerte_wasser(20)
        self.assertAlmostEqual(rho, 998.21)
        self.assertAlmostEqual(eta, 1.002e-3)

    def test_interpolation(self):
        rho, eta = stoffwerte_wasser(12.5)
        self.assertAlmostEqual(rho, (999.70 + 999.10) / 2)
        self.assertAlmostEqual(eta, (1.307 + 1.138) / 2 * 1e-3)

    def test_grenzen(self):
        stoffwerte_wasser(0)
        stoffwerte_wasser(100)
        with self.assertRaises(ValueError):
            stoffwerte_wasser(-1)
        with self.assertRaises(ValueError):
            stoffwerte_wasser(101)


class ReibungszahlTest(unittest.TestCase):
    def test_laminar(self):
        lam, bereich = reibungszahl(1000, 0.001)
        self.assertEqual(bereich, "laminar")
        self.assertAlmostEqual(lam, 0.064)

    def test_colebrook_erfuellt_gleichung(self):
        for re in (5e3, 1e5, 1e7):
            for eps in (0, 1e-5, 1e-3, 1e-2):
                lam = colebrook(re, eps)
                rechts = -2 * math.log10(eps / 3.71 + 2.51 / (re * math.sqrt(lam)))
                self.assertAlmostEqual(1 / math.sqrt(lam), rechts, places=9)

    def test_moody_referenzwerte(self):
        # Glattes Rohr Re=1e5: lambda ≈ 0,0180 (Moody-Diagramm / Prandtl-Kármán)
        self.assertAlmostEqual(reibungszahl(1e5, 0)[0], 0.0180, delta=0.0002)
        # Vollrau k/d=0,01, Re=1e7: lambda ≈ 0,0380 (Nikuradse 0,25/log10(3,71/0,01)^2)
        self.assertAlmostEqual(reibungszahl(1e7, 0.01)[0], 0.25 / math.log10(371) ** 2, delta=0.0003)

    def test_swamee_jain_nahe_colebrook(self):
        for re in (1e4, 1e5, 1e6):
            for eps in (1e-5, 1e-4, 1e-3):
                cw = reibungszahl(re, eps, "colebrook")[0]
                sj = reibungszahl(re, eps, "swamee-jain")[0]
                self.assertLess(abs(sj - cw) / cw, 0.03)

    def test_uebergang_stetig(self):
        eps = 1e-3
        unten = reibungszahl(2299.999, eps)[0]
        bei_2300 = reibungszahl(2300, eps)[0]
        bei_4000 = reibungszahl(4000, eps)[0]
        oben = reibungszahl(4000.001, eps)[0]
        self.assertAlmostEqual(unten, bei_2300, places=5)
        self.assertAlmostEqual(bei_4000, oben, places=5)
        self.assertEqual(reibungszahl(3000, eps)[1], "Übergang")


class BerechneTest(unittest.TestCase):
    def test_referenzfall(self):
        # 10 m³/h, DN50 (d=50 mm), 100 m, k=0,05 mm, 20 °C – Handrechnung
        e = berechne(10, 50, 100, 0.05, 20)
        v = 10 / 3600 / (math.pi * 0.05**2 / 4)
        self.assertAlmostEqual(e.geschwindigkeit_m_s, v)
        self.assertAlmostEqual(e.geschwindigkeit_m_s, 1.4147, places=4)
        self.assertAlmostEqual(e.reynolds, 998.21 * v * 0.05 / 1.002e-3)
        self.assertEqual(e.stroemung, "turbulent")
        self.assertAlmostEqual(e.reibungszahl, 0.0230, delta=0.0001)
        self.assertAlmostEqual(e.druckverlust_pa, e.reibungszahl * 100 / 0.05 * 998.21 * v**2 / 2)
        self.assertAlmostEqual(e.druckverlust_mbar, e.druckverlust_pa / 100)
        self.assertAlmostEqual(e.druckverlust_mbar, 459.4, delta=0.5)

    def test_laminar_hagen_poiseuille(self):
        # Laminar muss exakt Hagen-Poiseuille ergeben: dp = 128 eta L Q / (pi d^4)
        e = berechne(0.05, 50, 100, 0.05, 60)
        _, eta = stoffwerte_wasser(60)
        q = 0.05 / 3600
        self.assertAlmostEqual(e.druckverlust_pa, 128 * eta * 100 * q / (math.pi * 0.05**4))

    def test_laenge_null(self):
        self.assertEqual(berechne(10, 50, 0, 0.05, 20).druckverlust_pa, 0)

    def test_ungueltige_eingaben(self):
        for args in [(0, 50, 100, 0.05, 20), (10, 0, 100, 0.05, 20), (10, 50, -1, 0.05, 20),
                     (10, 50, 100, -0.1, 20), (10, 50, 100, 0.05, 120)]:
            with self.assertRaises(ValueError):
                berechne(*args)
        with self.assertRaises(ValueError):
            berechne(10, 50, 100, 0.05, 20, methode="haaland")

    def test_hinweis_uebergang(self):
        self.assertTrue(berechne(0.5, 50, 10, 0.05, 10).hinweise)


class CliTest(unittest.TestCase):
    def test_cli_ok_und_fehler(self):
        self.assertEqual(main(["-q", "10", "-d", "50", "-l", "100", "-k", "0.05"]), 0)
        self.assertEqual(main(["-q", "10", "-d", "50", "-l", "100", "-k", "0.05", "-t", "150"]), 2)


if __name__ == "__main__":
    unittest.main()
