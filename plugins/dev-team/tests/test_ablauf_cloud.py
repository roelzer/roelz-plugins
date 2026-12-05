"""Übergabe im Ablauf aufrufbar, Versionskopf des Protokolls, Laden des Dev-Teams in Cloud-Sitzungen."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUR_SIMON = {"lektion", "projekt-aufnehmen"}  # wie in scripts/pruefe-plugin.sh, Abschnitt 4b


def lesen(*teile):
    with open(os.path.join(PLUGIN, *teile), encoding="utf-8") as f:
        return f.read()


def gesperrt(skill):
    return bool(re.search(r"^disable-model-invocation:\s*true", lesen("skills", skill, "SKILL.md"), re.M))


class UebergabeImAblauf(unittest.TestCase):
    def test_uebergabe_fuer_projektleiter_aufrufbar(self):
        self.assertFalse(gesperrt("uebergabe"), "Projektleiter ruft /dev-team:uebergabe in Phase 9 selbst auf")
        kopf = lesen("skills", "uebergabe", "SKILL.md").split("---")[1]
        self.assertIn("Projektleiter", kopf)
        self.assertIn("Simon", kopf)
        self.assertNotIn("user-invocable: false", kopf, "Simon muss ihn weiter selbst aufrufen können")

    def test_jeder_im_ablauf_genutzte_skill_ist_aufrufbar(self):
        texte = []
        for wurzel, _, dateien in os.walk(os.path.join(PLUGIN, "skills", "auftrag")):
            texte += [open(os.path.join(wurzel, d), encoding="utf-8").read() for d in dateien if d.endswith(".md")]
        genutzt = set(re.findall(r"/dev-team:([a-z-]+)", "\n".join(texte)))
        self.assertIn("uebergabe", genutzt)
        self.assertEqual([s for s in sorted(genutzt - NUR_SIMON) if gesperrt(s)], [])


class SelbstpruefungFindetFehler(unittest.TestCase):
    def lauf(self, aendern=None):
        with tempfile.TemporaryDirectory() as tmp:
            pl = os.path.join(tmp, "dev-team")
            shutil.copytree(PLUGIN, pl, ignore=shutil.ignore_patterns("__pycache__", "tests"))
            os.makedirs(os.path.join(pl, "tests"))
            if aendern:
                aendern(pl)
            env = dict(os.environ, PRUEFE_PLUGIN_OHNE_TESTS="1")
            return subprocess.run(["bash", os.path.join(pl, "scripts", "pruefe-plugin.sh"), pl],
                                  cwd=tmp, env=env, capture_output=True, text=True, timeout=120)

    @staticmethod
    def ersetze(pfad, alt, neu):
        with open(pfad, encoding="utf-8") as f:
            t = f.read()
        assert alt in t, alt
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(t.replace(alt, neu, 1))

    def test_unveraendert_ok(self):
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_veralteter_protokollkopf_faellt_auf(self):
        def alt(pl):
            p = os.path.join(pl, "TEAM-PROTOKOLL.md")
            with open(p, encoding="utf-8") as f:
                erste = f.readline()
            self.ersetze(p, erste, re.sub(r"\(Version [0-9.]+\)", "(Version 3.8)", erste))
        r = self.lauf(alt)
        self.assertEqual(r.returncode, 1)
        self.assertIn("TEAM-PROTOKOLL.md nennt im Kopf nicht Version", r.stdout)

    def test_gesperrte_uebergabe_faellt_auf(self):
        r = self.lauf(lambda pl: self.ersetze(os.path.join(pl, "skills", "uebergabe", "SKILL.md"),
                                              "name: uebergabe\n", "name: uebergabe\ndisable-model-invocation: true\n"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Skill uebergabe wird im Ablauf", r.stdout)


class CloudSetupSkript(unittest.TestCase):
    SKRIPT = os.path.join(PLUGIN, "vorlagen", "cloud-setup.sh")

    def lauf(self, claude_inhalt):
        with tempfile.TemporaryDirectory() as tmp:
            bin_ = os.path.join(tmp, "bin")
            os.makedirs(bin_)
            log = os.path.join(tmp, "aufrufe.txt")
            for werkzeug in ("bash", "timeout", "dirname", "env"):
                ziel = shutil.which(werkzeug)
                if ziel:
                    os.symlink(ziel, os.path.join(bin_, werkzeug))
            if claude_inhalt is not None:
                p = os.path.join(bin_, "claude")
                with open(p, "w") as f:
                    f.write("#!/bin/bash\necho \"$*\" >> %s\n%s\n" % (log, claude_inhalt))
                os.chmod(p, 0o755)
            r = subprocess.run([shutil.which("bash"), self.SKRIPT], env={"PATH": bin_, "HOME": tmp},
                               capture_output=True, text=True, timeout=60)
            aufrufe = open(log).read() if os.path.exists(log) else ""
            return r, aufrufe

    def test_installiert_dev_team_aus_dem_marktplatz(self):
        r, aufrufe = self.lauf("exit 0")
        self.assertEqual(r.returncode, 0)
        self.assertIn("plugin install dev-team --marketplace roelzer/roelz-plugins", aufrufe)
        self.assertIn("dev-team installiert", r.stdout)

    def test_fehler_blockiert_die_sitzung_nie(self):
        r, _ = self.lauf("exit 3")
        self.assertEqual(r.returncode, 0)
        self.assertIn("nicht installiert", r.stdout)
        r, _ = self.lauf(None)
        self.assertEqual(r.returncode, 0)


class StartskriptMitKontoPlugin(unittest.TestCase):
    SKRIPT = os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh")

    def lauf(self, vorbereiten):
        with tempfile.TemporaryDirectory() as tmp:
            home, projekt = os.path.join(tmp, "home"), os.path.join(tmp, "projekt")
            os.makedirs(os.path.join(home, ".claude", "plugins"))
            os.makedirs(projekt)
            vorbereiten(home)
            env = dict(os.environ, HOME=home, CLAUDE_PROJECT_DIR=projekt, XDG_CACHE_HOME=os.path.join(tmp, "cache"),
                       DEV_TEAM_REPO=os.path.join(tmp, "gibt-es-nicht"), GIT_TERMINAL_PROMPT="0")
            r = subprocess.run(["bash", self.SKRIPT, "start"], input="{}", env=env, capture_output=True, text=True,
                               timeout=60)
            return r, os.path.isdir(os.path.join(projekt, ".claude", "skills"))

    def test_ohne_plugin_versucht_es_den_rueckfall(self):
        r, _ = self.lauf(lambda home: None)
        self.assertIn("konnte in dieser Cloud-Sitzung nicht geladen werden", r.stdout)

    def test_plugin_aus_dem_konto_kein_doppeltes_kopieren(self):
        def synced(home):
            os.makedirs(os.path.join(home, ".claude", "plugins", "synced", "abc", "dev-team"))
        r, kopiert = self.lauf(synced)
        self.assertEqual((r.returncode, r.stdout, kopiert), (0, "", False))

    def test_plugin_aus_setup_skript_kein_doppeltes_kopieren(self):
        def installiert(home):
            with open(os.path.join(home, ".claude", "plugins", "installed_plugins.json"), "w") as f:
                f.write('{"plugins": {"dev-team@roelz-plugins": [{"scope": "user"}]}}')
        r, kopiert = self.lauf(installiert)
        self.assertEqual((r.returncode, r.stdout, kopiert), (0, "", False))


class CloudWegInDenSkills(unittest.TestCase):
    def test_skills_nennen_den_belegten_ladeweg(self):
        for skill in ("projekt-aufnehmen", "neues-projekt"):
            text = lesen("skills", skill, "SKILL.md")
            self.assertIn("wissen/cloud-laden.md", text, skill)
            self.assertIn("vorlagen/cloud-setup.sh", text, skill)
        wissen = lesen("wissen", "cloud-laden.md")
        for stichwort in ("claude.ai/customize/plugins", "claude plugin install dev-team --marketplace roelzer/roelz-plugins",
                          "dev-team-start.sh", "Projekt-Threads", "/dev-team:auftrag"):
            self.assertIn(stichwort, wissen)


if __name__ == "__main__":
    unittest.main()
