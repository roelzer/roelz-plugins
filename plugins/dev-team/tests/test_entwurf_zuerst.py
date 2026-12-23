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
        self.assertIn("entwurf.html", ez.hinweis("/dev-team:auftrag Bau mir eine kleine App für die Urlaubsplanung im Team", self.tmp))

    def test_andere_eingaben_nicht(self):
        self.assertNotIn("entwurf.html", ez.hinweis("Bau mir ein Skript für die Rechnungen", self.tmp) or "")
        self.assertIsNone(ez.hinweis("/dev-team:auftrag Skript, das CSV zusammenführt", self.tmp))
        self.assertIsNone(ez.hinweis("/dev-team:auftrag ohne Entwurf: Login reparieren", self.tmp))

    def test_laufender_auftrag_nicht(self):
        os.makedirs(os.path.join(self.tmp, "docs"))
        open(os.path.join(self.tmp, "docs", "STATUS.md"), "w").close()
        self.assertIsNone(ez.hinweis("/dev-team:auftrag Bau mir eine App", self.tmp))


class BauwunschOhneBefehl(unittest.TestCase):
    """Seit 3.68: „bau mir ein Programm …“ ohne /dev-team:auftrag → Skill auftrag laden; Fragen nicht."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_bauwunsch_laedt_auftrag(self):
        for text in ["Bau mir ein kleines Programm, das die Kaffeekosten im Büro aufteilt",
                     "Kannst du mir ein Tool bauen, das PDFs zusammenfügt?",
                     "Füg in meinem Kaffee-Tool einen CSV-Export hinzu",
                     "Mach mir eine App für die Urlaubsplanung"]:
            self.assertIn("dev-team:auftrag", ez.hinweis(text, self.tmp) or "", text)

    def test_fragen_und_schnipsel_nicht(self):
        for text in ["Wie baue ich ein Python-Programm?",
                     "Was ist der Unterschied zwischen einer Liste und einem Tupel in Python?",
                     "Schreib mir eine Python-Funktion, die Duplikate findet. Nur den Code im Chat, keine Dateien.",
                     "Mach den Login-Clip-Button in der App blau",
                     "Erklär mir, wie ein Programm Rechnungen prüft"]:
            self.assertIsNone(ez.hinweis(text, self.tmp), text)

    def test_laufender_durchlauf_nicht(self):
        os.makedirs(os.path.join(self.tmp, ".dev-team"))
        open(os.path.join(self.tmp, ".dev-team", "durchlauf"), "w").close()
        self.assertIsNone(ez.hinweis("Bau mir noch ein Skript für die Rechnungen", self.tmp))

    def test_skill_auftrag_fuer_das_modell_aufrufbar(self):
        kopf = open(os.path.join(os.path.dirname(__file__), "..", "skills", "auftrag", "SKILL.md"),
                    encoding="utf-8").read().split("---")[1]
        self.assertNotIn("disable-model-invocation", kopf)
        self.assertIn("auch ohne /dev-team:auftrag", kopf)
        self.assertIn("Nicht bei reinen Fragen", kopf)


class FachWeiche(unittest.TestCase):
    """Seit 3.58: Fach-Aufträge laufen über den Fach-Skill und seinen Prüfer, nie über das volle Team."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def weiche(self, text):
        h = ez.hinweis("/dev-team:auftrag " + text, self.tmp) or ""
        return h.split("`")[1] if h.startswith("FACH-WEICHE") else None

    def test_fach_auftraege(self):
        faelle = {
            "Unsere Schreinerei braucht einen Internetauftritt": "dev-team:website",
            "Mach die Vereinsseite schöner, mit Spielplan": "dev-team:website",
            "Bau uns ein kleines Elfmeter-Spiel für die Vereinsseite": "dev-team:spiel",
            "Was zum Zocken für den Kindergeburtstag, ein Kegelspiel in 3D": "dev-team:spiel",
            "Mach mir ein Logo und Visitenkarten für die Bäckerei": "dev-team:ci",
            "Neues Erscheinungsbild für den Hofladen": "dev-team:ci",
            "Schneid aus dem Material einen Trailer für mein Spiel": "dev-team:video",
            "Ein Reel für LinkedIn": "dev-team:video",
        }
        for text, skill in faelle.items():
            self.assertEqual(self.weiche(text), skill, text)

    def test_video_dateien_ohne_wort_video(self):
        # Messlauf 06.12.2026 (v4, v8): ohne Hinweis lief der Schnitt ohne Skill, das Original wurde überschrieben
        for text in ["Schneid die langen Pausen aus material/interview.mp4.",
                     "Mach aus material/vfr_ohne_ton.mp4 einen sauberen Clip für YouTube"]:
            self.assertIn("dev-team:video", ez.hinweis(text, self.tmp) or "", text)
        self.assertIsNone(ez.hinweis("Mach den Login-Clip-Button in der App blau", self.tmp))

    def test_software_bleibt_beim_team(self):
        for text in ["Eine Web-App für unseren Verein: Mitgliederliste mit Suche und CSV-Export",
                     "Skript, das CSV zusammenführt", "Login für die Website reparieren",
                     "Video-Upload in meiner App einbauen", "Ein Beispiel-Dashboard für Umsätze",
                     "Rechenhilfe für Rohrdurchmesser"]:
            self.assertIsNone(self.weiche(text), text)

    def test_pruefer_und_video_hinweis(self):
        h = ez.hinweis("/dev-team:auftrag Bau eine Website für den Tennisverein", self.tmp)
        self.assertIn("website-kritiker", h)
        self.assertNotIn("entwurf.html", h)
        self.assertIn("schwacher Hardware", ez.hinweis("/dev-team:auftrag Erklärvideo zur Wärmepumpe", self.tmp))

    def test_spiel_hinweis_bei_vorhandenem_spiel(self):
        os.makedirs(os.path.join(self.tmp, "spiele", "funken"))
        self.assertIn("dev-team:spiel", ez.hinweis("Das Spiel in spiele/funken ruckelt auf meinem Handy", self.tmp))
        self.assertNotIn("dev-team:spiel", ez.hinweis("Mach die Vereinsseite fertig", self.tmp))
        self.assertIsNone(ez.hinweis("Das Spiel ruckelt", tempfile.mkdtemp()))

    def test_fach_hinweis_ohne_auftrag(self):
        # seit 3.58: Bitte um einen Fach-Bau ohne /dev-team:auftrag → kurzer Hinweis auf den Fach-Skill
        self.assertIn("dev-team:website", ez.hinweis("Bau mir schnell eine einfache Landingpage für meinen Kumpel", self.tmp))
        self.assertIn("dev-team:spiel", ez.hinweis("Bau mir ein Spiel", self.tmp))
        self.assertIn("dev-team:ci", ez.hinweis("Mach mir ein Logo für die Bäckerei", self.tmp))
        for text in ["Recherchiere, was auf der Website von X steht", "Was kostet ein Logo?", "Wie geht es dir?"]:
            self.assertIsNone(ez.hinweis(text, self.tmp), text)
        for text in ["Bau mir eine Landingpage für meine App", "Mach eine Web-App mit Login"]:
            self.assertNotIn("dev-team:website", ez.hinweis(text, self.tmp) or "", text)  # Software: seit 3.68 auftrag

    def test_fach_hinweis_verlangt_entwurf(self):
        # Simon, 10.12.2026: erst Entwürfe zeigen, dann bauen – auch Website und Logo, auch bei „mach einfach“
        self.assertIn("arbeit/richtungen/", ez.hinweis("Bau mir eine Website für den Tennisverein, mach einfach", self.tmp))
        self.assertIn("Routen-Seite", ez.hinweis("Mach mir ein Logo für die Bäckerei", self.tmp))
        self.assertIn("ideen.html", ez.hinweis("Bau mir ein Spiel", self.tmp))
        self.assertIn("arbeit/richtungen/", ez.hinweis("/dev-team:auftrag Bau eine Website für den Tennisverein", self.tmp))

    def test_video_weiche_film_animation_und_tool(self):
        # Simon, 11.12.2026: Video-Skill griff „entweder nicht oder sehr schlecht“
        for text in ["Bau mir einen Erklärfilm zur KI-Ausrichtung", "Mach eine 3D-Animation für die Präsentation", "Wir brauchen einen Imagefilm",
                     "Wir brauchen ein Erklärvideo für die Firmen-KI, mit Tool-Übersicht",
                     "/dev-team:auftrag Erklärfilm über unseren Pufferspeicher"]:
            h = ez.hinweis(text, self.tmp) or ""
            self.assertIn("dev-team:video", h, text)
            self.assertIn("3d-modelle.md", h, text)
        for text in ["Bau mir ein Programm, das Videos schneidet", "Der Filmabend war schön, bau mir eine Website dafür",
                     "Ich will eine Website mit animierten Übergängen", "Mach ein Spiel mit Animationen",
                     "Baue ein Skript, das meine Filme umbenennt"]:
            self.assertNotIn("dev-team:video", ez.hinweis(text, self.tmp) or "", text)

    def test_neues_spiel_mini_entwurf(self):
        self.assertIn("ideen.html", ez.hinweis("/dev-team:auftrag Neues Projekt: Bau mir ein kleines Browserspiel", self.tmp))
        schnell = ez.hinweis("/dev-team:auftrag Bau mir ein Browserspiel mit Äpfeln, mach einfach fertig", self.tmp)
        self.assertIn("spiel.mjs neu", schnell)
        self.assertNotIn("Mini-Entwurf", schnell)
