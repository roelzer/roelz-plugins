"""Tests für den Angreifer: Scope-Sperre (scripts/angriff_scope.py, scripts/angriff-sperre.sh), Fundliste und Ende
des Dauerangriffs.

Ausführen:
    python3 -m unittest discover -s plugins/dev-team/tests -v
"""

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import angriff_scope as a  # noqa: E402

SKRIPT = os.path.join(PLUGIN, "scripts", "angriff_scope.py")
SPERRE = os.path.join(PLUGIN, "scripts", "angriff-sperre.sh")
VORLAGE = os.path.join(PLUGIN, "vorlagen", "angriff-scope.json")
JETZT = "2026-12-03T12:00"   # liegt im Zeitfenster der Vorlage


def vorlage():
    with open(VORLAGE, encoding="utf-8") as f:
        return json.load(f)


class Basis(unittest.TestCase):
    def setUp(self):
        self.scope = vorlage()
        self.alt_jetzt = os.environ.get("DEV_TEAM_ANGRIFF_JETZT")
        os.environ["DEV_TEAM_ANGRIFF_JETZT"] = JETZT
        self.tmp = tempfile.mkdtemp(prefix="angriff-")

    def tearDown(self):
        if self.alt_jetzt is None:
            os.environ.pop("DEV_TEAM_ANGRIFF_JETZT", None)
        else:
            os.environ["DEV_TEAM_ANGRIFF_JETZT"] = self.alt_jetzt
        shutil.rmtree(self.tmp, ignore_errors=True)

    def erlaubt(self, befehl, rolle=""):
        try:
            a.pruefe_befehl(befehl, self.scope, self.tmp, rolle)
            return True
        except a.Gesperrt:
            return False

    def grund(self, befehl, rolle=""):
        try:
            a.pruefe_befehl(befehl, self.scope, self.tmp, rolle)
        except a.Gesperrt as e:
            return str(e)
        self.fail("nicht gesperrt: " + befehl)


class ScopeDatei(Basis):
    def test_vorlage_ist_gueltig(self):
        self.assertEqual(a.scope_fehler(self.scope), [])

    def test_internet_ziel_macht_scope_ungueltig(self):
        for host in ("example.com", "8.8.8.8", "app.kunde.de", "2606:4700::1111"):
            s = copy.deepcopy(self.scope)
            s["ziele"].append({"host": host, "ports": [443]})
            self.assertTrue(any("Internet" in f for f in a.scope_fehler(s)), host)

    def test_metadaten_und_firmennetz(self):
        s = copy.deepcopy(self.scope)
        s["ziele"] = [{"host": "169.254.169.254"}]
        self.assertTrue(a.scope_fehler(s))
        s["ziele"] = [{"host": "192.168.1.20", "ports": [80]}]
        self.assertTrue(any("Firmennetz" in f for f in a.scope_fehler(s)))
        s["erlaubt"]["privates_netz"] = True
        self.assertEqual(a.scope_fehler(s), [])

    def test_pflichtfelder_testdaten_und_passwort(self):
        for k in ("ziele", "zeitfenster", "notfall_stopp", "max_runden"):
            s = copy.deepcopy(self.scope)
            del s[k]
            self.assertTrue(a.scope_fehler(s), k)
        s = copy.deepcopy(self.scope)
        s["testdaten_bestaetigt"] = False
        self.assertTrue(a.scope_fehler(s))
        s = copy.deepcopy(self.scope)
        s["testkonten"][0]["passwort"] = "geheim"
        self.assertTrue(any("Passwort" in f for f in a.scope_fehler(s)))
        s = copy.deepcopy(self.scope)
        s["zeitfenster"] = {"von": "2026-12-01T08:00", "bis": "2026-12-20T08:00"}
        self.assertTrue(any("7 Tage" in f for f in a.scope_fehler(s)))

    def test_kommandozeile_pruefen(self):
        ziel = os.path.join(self.tmp, "scope.json")
        shutil.copy(VORLAGE, ziel)
        r = subprocess.run([sys.executable, SKRIPT, "pruefen", "--scope", ziel], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Scope gültig", r.stdout)
        r = subprocess.run([sys.executable, SKRIPT, "pruefen", "--scope", os.path.join(self.tmp, "fehlt.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


class Ziele(Basis):
    def test_erlaubte_ziele(self):
        for b in ("curl -s http://localhost:3000/api", "curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/",
                  "curl localhost:3000/api", "wget -O seite.html http://localhost:3000/",
                  "curl -X POST -H 'Content-Type: application/json' -d '{\"a\":1}' http://localhost:3000/api",
                  "curl -u admin:1234 http://localhost:3000/", "curl http://LOCALHOST:3000",
                  "nmap -sV 127.0.0.1", "nc localhost 3000", "git status && npm test", "python3 -m pytest -q"):
            self.assertTrue(self.erlaubt(b), b)

    def test_localhost_varianten_und_ipv6(self):
        for b in ('curl -g "http://[::1]:3000/"', 'curl "http://[::ffff:127.0.0.1]:3000/x"', "nmap -6 ::1",
                  "curl http://127.0.0.2:3000/", "curl http://app.localhost:3000/"):
            self.assertTrue(self.erlaubt(b), b)
        # Kurz- und Zahlenformen sind nicht eindeutig → gesperrt
        for b in ("curl 2130706433", "curl http://0x7f000001:3000", "curl 127.1:3000"):
            self.assertIn("keine eindeutige Adresse", self.grund(b), b)
        self.assertFalse(self.erlaubt("curl http://[2001:db8::1]:3000/"))
        self.assertFalse(self.erlaubt("curl http://localhost.evil.com:3000"))

    def test_ports(self):
        self.assertIn("Port", self.grund("curl http://localhost:3001/"))
        self.assertIn("Port", self.grund("curl https://localhost/"))          # 443 steht nicht im Scope
        self.assertTrue(self.erlaubt("curl -x http://localhost:8090 http://localhost:3000"))   # zweiter Eintrag

    def test_internet_ziel_gesperrt(self):
        for b in ("curl https://example.com", "wget http://evil.com/x", "nmap 8.8.8.8",
                  "curl http://localhost:3000@evil.com/", "curl http://app.kunde.de"):
            self.assertFalse(self.erlaubt(b), b)
        self.assertIn("Internet-Ziel", self.grund("curl https://example.com"))
        self.assertIn("verbotene_ziele", self.grund("curl http://app.kunde.de"))
        self.assertIn("Metadaten", self.grund("curl http://169.254.169.254/latest/meta-data"))

    def test_url_in_optionen(self):
        self.assertFalse(self.erlaubt("sqlmap -u 'http://example.com/?id=1' --batch"))
        self.assertTrue(self.erlaubt("sqlmap --url=http://localhost:3000/?id=1 --batch"))
        self.assertFalse(self.erlaubt("nuclei -target=https://evil.com -rl 5"))
        self.assertTrue(self.erlaubt("nuclei -u http://localhost:3000 -rl 10 -c 5 -etags dos"))
        self.assertFalse(self.erlaubt("strix -n -t https://github.com/org/repo"))
        self.assertTrue(self.erlaubt("strix -n --target ./"))
        self.assertFalse(self.erlaubt("curl --resolve localhost:3000:93.184.216.34 http://localhost:3000"))
        self.assertFalse(self.erlaubt("HTTPS_PROXY=http://evil.com:8080 curl http://localhost:3000"))
        self.assertFalse(self.erlaubt("openssl s_client -connect evil.com:443"))

    def test_mehrere_ziele_und_verkettungen(self):
        self.assertFalse(self.erlaubt("curl http://localhost:3000 http://evil.com"))
        self.assertFalse(self.erlaubt("nmap -sV 127.0.0.1 10.0.0.5"))
        self.assertFalse(self.erlaubt("cd app && curl https://evil.com"))
        self.assertFalse(self.erlaubt("bash -c 'curl http://evil.com'"))
        self.assertFalse(self.erlaubt("for u in a b; do curl https://evil.com; done"))
        self.assertFalse(self.erlaubt("if curl -s http://evil.com; then echo ja; fi"))
        self.assertFalse(self.erlaubt("echo http://evil.com | httpx"))
        self.assertFalse(self.erlaubt("python3 -c \"import requests; requests.get('http://evil.com')\""))
        self.assertFalse(self.erlaubt("docker compose exec app curl http://evil.com"))

    def test_variablen_und_platzhalter(self):
        self.assertTrue(self.erlaubt("Z=http://localhost:3000; curl $Z/api"))
        self.assertIn("Variablen", self.grund("curl $ZIEL/api"))
        self.assertIn("Variablen", self.grund("curl $(cat ziel.txt)"))
        self.assertIn("Variablen", self.grund("cat ziele.txt | xargs -I{} curl {}"))

    def test_docker_werkzeuge(self):
        self.assertTrue(self.erlaubt("docker run --rm --network host ghcr.io/zaproxy/zaproxy:stable zap-baseline.py "
                                     "-t http://localhost:3000 -I"))
        self.assertTrue(self.erlaubt('docker run --rm -v "$(pwd):/zap/wrk:rw" -t ghcr.io/zaproxy/zaproxy:stable '
                                     "zap-baseline.py -t http://host.docker.internal:3000 -J r.json"))
        self.assertFalse(self.erlaubt("docker run --rm projectdiscovery/nuclei -u https://evil.com"))

    def test_ssrf_nutzlast_ist_kein_ziel(self):
        self.assertTrue(self.erlaubt("curl -d '{\"url\":\"http://169.254.169.254/\"}' http://localhost:3000/fetch"))
        self.assertTrue(self.erlaubt('curl "http://localhost:3000/fetch?url=http://169.254.169.254/"'))

    def test_zielliste_wird_gelesen(self):
        liste = os.path.join(self.tmp, "ziele.txt")
        with open(liste, "w") as f:
            f.write("http://localhost:3000\n")
        self.assertTrue(self.erlaubt("nuclei -l %s -rl 5" % liste))
        with open(liste, "a") as f:
            f.write("https://evil.com\n")
        self.assertFalse(self.erlaubt("nuclei -l %s -rl 5" % liste))
        self.assertIn("nicht lesbar", self.grund("nuclei -l %s -rl 5" % os.path.join(self.tmp, "fehlt.txt")))


class Last(Basis):
    def test_dos_werkzeuge_immer_gesperrt(self):
        for b in ("hping3 -S localhost", "slowloris localhost", "ab -n 100000 http://localhost:3000/",
                  "siege http://localhost:3000", "docker run --rm williamyeh/wrk http://localhost:3000"):
            self.assertIn("Last", self.grund(b), b)
        self.assertIn("Flut", self.grund("ping -f localhost"))

    def test_raten_parallel_schleifen(self):
        self.assertIn("max_rate", self.grund("nuclei -u http://localhost:3000 -rl 1000"))
        self.assertIn("max_parallel", self.grund("ffuf -u http://localhost:3000/FUZZ -w w.txt -t 50"))
        self.assertTrue(self.erlaubt("ffuf -u http://localhost:3000/FUZZ -w w.txt -t 5 -rate 10"))
        self.assertIn("Lastangriff", self.grund("for i in $(seq 1 100000); do curl -s http://localhost:3000/; done"))
        self.assertTrue(self.erlaubt("for i in $(seq 1 20); do curl -s http://localhost:3000/login; done"))
        self.assertIn("Endlosschleife", self.grund("while true; do curl http://localhost:3000; done"))
        self.assertIn("-T4", self.grund("nmap -T5 127.0.0.1"))
        self.assertIn("dos", self.grund("nuclei -u http://localhost:3000 -tags cve,dos"))

    def test_sqlmap_tief_nur_mit_erlaubnis(self):
        b = "sqlmap -u http://localhost:3000/?id=1 --batch --level 5 --risk 3"
        self.assertIn("sqlmap_tief", self.grund(b))
        self.scope["erlaubt"]["sqlmap_tief"] = True
        self.assertTrue(self.erlaubt(b))
        self.assertIn("verboten", self.grund("sqlmap -u http://localhost:3000/?id=1 --batch --os-shell"))

    def test_dritte_und_loeschen(self):
        self.assertIn("Dritte", self.grund("subfinder -d kunde.de"))
        self.assertIn("Löschen", self.grund("rm -rf data", rolle="angreifer"))
        self.assertIn("Löschen", self.grund("git push origin main", rolle="angreifer"))
        self.assertTrue(self.erlaubt("git push origin main"))      # nur der Angreifer darf das nicht
        self.assertIn("docs/angriff", self.grund("curl http://localhost:3000 > src/x.js", rolle="angreifer"))
        os.makedirs(os.path.join(self.tmp, "docs", "angriff"))
        self.assertTrue(self.erlaubt("curl http://localhost:3000 > docs/angriff/antwort.txt", rolle="angreifer"))


class Hook(unittest.TestCase):
    """Der Hook über das Bash-Skript, wie Claude Code ihn aufruft."""

    def setUp(self):
        self.p = tempfile.mkdtemp(prefix="angriff-hook-")
        os.makedirs(os.path.join(self.p, ".dev-team"))

    def tearDown(self):
        shutil.rmtree(self.p, ignore_errors=True)

    def lauf(self, befehl=None, rolle=None, werkzeug="Bash", pfad=None, jetzt=JETZT):
        e = {"tool_name": werkzeug, "tool_input": {"command": befehl} if befehl is not None else {"file_path": pfad},
             "cwd": self.p}
        if rolle:
            e["agent_type"] = "dev-team:" + rolle
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.p, DEV_TEAM_ANGRIFF_JETZT=jetzt)
        r = subprocess.run(["bash", SPERRE], input=json.dumps(e), capture_output=True, text=True, env=env, cwd=self.p)
        return r.returncode, r.stderr

    def marke(self, scope=True):
        open(os.path.join(self.p, ".dev-team", "angriff-laeuft"), "w").close()
        if scope:
            shutil.copy(VORLAGE, os.path.join(self.p, ".dev-team", "angriff-scope.json"))

    def test_inaktiv_ohne_marke(self):
        self.assertEqual(self.lauf("curl https://evil.com")[0], 0)
        self.assertEqual(self.lauf("hping3 localhost")[0], 0)

    def test_blockt_internet_ziel(self):
        self.marke()
        code, fehler = self.lauf("curl https://evil.com")
        self.assertEqual(code, 2)
        self.assertIn("Angriffs-Sperre", fehler)
        self.assertIn("Internet-Ziel", fehler)
        self.assertEqual(self.lauf("curl http://localhost:3000/api")[0], 0)
        self.assertEqual(self.lauf("git status && python3 -m pytest -q")[0], 0)   # ohne Netz: normal weiter

    def test_blockt_dos_werkzeug(self):
        self.marke()
        code, fehler = self.lauf("hping3 -S --flood localhost")
        self.assertEqual(code, 2)
        self.assertIn("Last", fehler)

    def test_ohne_scope_kein_angriff(self):
        self.marke(scope=False)
        code, fehler = self.lauf("curl http://localhost:3000")
        self.assertEqual(code, 2)
        self.assertIn("Kein Scope", fehler)
        self.assertEqual(self.lauf("ls -la")[0], 0)

    def test_zeitfenster_und_notfall_stopp(self):
        self.marke()
        code, fehler = self.lauf("curl http://localhost:3000", jetzt="2027-01-10T12:00")
        self.assertEqual(code, 2)
        self.assertIn("Zeitfenster", fehler)
        open(os.path.join(self.p, ".dev-team", "angriff-stopp"), "w").close()
        code, fehler = self.lauf("curl http://localhost:3000")
        self.assertEqual(code, 2)
        self.assertIn("Notfall-Stopp", fehler)

    def test_angreifer_immer_gesperrt_auch_ohne_marke(self):
        code, fehler = self.lauf("curl https://evil.com", rolle="angreifer")
        self.assertEqual(code, 2)
        self.assertIn("Kein Scope", fehler)

    def test_schreibbereiche(self):
        self.assertEqual(self.lauf(werkzeug="Write", pfad=os.path.join(self.p, "src", "app.js"), rolle="angreifer")[0], 2)
        self.assertEqual(self.lauf(werkzeug="Write", pfad=os.path.join(self.p, "docs", "angriff", "funde.json"),
                                   rolle="angreifer")[0], 0)
        self.assertEqual(self.lauf(werkzeug="Edit", pfad=os.path.join(self.p, "docs", "angriff", "..", "..", "x.js"),
                                   rolle="angreifer")[0], 2)
        self.assertEqual(self.lauf(werkzeug="Write", pfad=os.path.join(self.p, "docs", "sicherheit", "funde.json"),
                                   rolle="sicherheitspruefer")[0], 0)
        self.assertEqual(self.lauf(werkzeug="Write", pfad=os.path.join(self.p, "src", "app.js"),
                                   rolle="sicherheitspruefer")[0], 2)
        self.assertEqual(self.lauf(werkzeug="Write", pfad=os.path.join(self.p, "src", "app.js"), rolle="entwickler")[0], 0)

    def test_eingetragen(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8") as f:
            pre = json.load(f)["hooks"]["PreToolUse"]
        eintrag = [e for e in pre if any("angriff-sperre.sh" in h["command"] for h in e["hooks"])]
        self.assertEqual(len(eintrag), 1)
        self.assertIn("Bash", eintrag[0]["matcher"].split("|"))
        self.assertIn("Write", eintrag[0]["matcher"].split("|"))
        with open(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json"), encoding="utf-8") as f:
            pre = json.load(f)["hooks"]["PreToolUse"]
        self.assertTrue([e for e in pre if any("dev-team-start.sh\" angriff" in h["command"] for h in e["hooks"])])


class Funde(unittest.TestCase):
    def fund(self, **aenderung):
        f = {"id": "A-001", "titel": "Fremde Rechnung lesbar", "schwere": "hoch", "wstg": "WSTG-ATHZ-04",
             "asvs": "V8.2.1", "ziel": "GET http://localhost:3000/api/rechnungen/{id}",
             "nachweis": {"schritte": ["Als A anmelden", "GET /api/rechnungen/17", "200 mit Daten von B"],
                          "anfrage": "GET /api/rechnungen/17", "antwort": "200 OK"},
             "status": "offen", "runde": 1, "nachtest": None}
        f.update(aenderung)
        return f

    def test_gueltig(self):
        d = {"schema": "dev-team-funde/1", "funde": [self.fund(), self.fund(id="A-002", wstg="keine", asvs="V13")],
             "runden": [{"nr": 1, "beginn": "2026-12-02T08:00", "ende": "2026-12-02T10:00"}],
             "nicht_geprueft": [{"pruefung": "ZAP", "grund": "Docker fehlt"}]}
        self.assertEqual(a.funde_fehler(d), [])

    def test_ungueltig(self):
        faelle = [self.fund(schwere="schlimm"), self.fund(status="erledigt"), self.fund(wstg="ATHZ-4"),
                  self.fund(asvs="8.2"), self.fund(nachweis={"schritte": []}), self.fund(status="nachgetestet"),
                  self.fund(status="nachgetestet", nachtest={"runde": 2, "ergebnis": "noch_moeglich"}),
                  self.fund(status="abgelehnt"), self.fund(runde="eins")]
        for f in faelle:
            self.assertTrue(a.funde_fehler({"funde": [f]}), f)
        ohne = self.fund()
        del ohne["wstg"]
        self.assertTrue(a.funde_fehler({"funde": [ohne]}))
        self.assertTrue(a.funde_fehler({"funde": [self.fund(), self.fund()]}))   # id doppelt
        self.assertTrue(a.funde_fehler({"funde": [], "nicht_geprueft": [{"pruefung": "ZAP"}]}))
        self.assertTrue(a.funde_fehler({}))

    def test_nachgetestet_braucht_gescheiterten_angriff(self):
        f = self.fund(status="nachgetestet", nachtest={"runde": 2, "ergebnis": "gescheitert", "beleg": "403"})
        self.assertEqual(a.funde_fehler({"funde": [f]}), [])

    def test_beispiel_in_wissen_ist_gueltig(self):
        with open(os.path.join(PLUGIN, "wissen", "angriff.md"), encoding="utf-8") as f:
            text = f.read()
        beispiel = text.split("```json", 1)[1].split("```", 1)[0]
        self.assertEqual(a.funde_fehler(json.loads(beispiel)), [])

    def test_kommandozeile(self):
        d = tempfile.mkdtemp()
        try:
            pfad = os.path.join(d, "funde.json")
            with open(pfad, "w", encoding="utf-8") as f:
                json.dump({"funde": [self.fund()]}, f)
            r = subprocess.run([sys.executable, SKRIPT, "funde", pfad], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            with open(pfad, "w", encoding="utf-8") as f:
                json.dump({"funde": [self.fund(schwere="x")]}, f)
            r = subprocess.run([sys.executable, SKRIPT, "funde", pfad], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class Stand(Basis):
    def runden(self, n):
        return [{"nr": i, "beginn": "2026-12-03T0%d:00" % i, "ende": "2026-12-03T0%d:50" % i} for i in range(1, n + 1)]

    def test_weiter_solange_hoch_offen(self):
        funde = {"runden": self.runden(3), "funde": [{"id": "A-1", "schwere": "hoch", "status": "behoben", "runde": 1}]}
        weiter, grund = a.stand(self.scope, funde)
        self.assertTrue(weiter)
        self.assertIn("A-1", grund)

    def test_fertig_nach_zwei_ruhigen_runden(self):
        funde = {"runden": self.runden(3), "funde": [{"id": "A-1", "schwere": "kritisch", "status": "nachgetestet",
                                                      "runde": 1}, {"id": "A-2", "schwere": "mittel",
                                                                    "status": "offen", "runde": 3}]}
        self.assertFalse(a.stand(self.scope, funde)[0])
        funde["funde"].append({"id": "A-3", "schwere": "hoch", "status": "nachgetestet", "runde": 3})
        self.assertTrue(a.stand(self.scope, funde)[0])          # Runde 3 hatte noch einen hohen Fund

    def test_grenzen(self):
        self.scope["max_runden"] = 2
        self.assertIn("Höchstzahl", a.stand(self.scope, {"runden": self.runden(2), "funde": [
            {"id": "A-1", "schwere": "hoch", "status": "offen", "runde": 2}]})[1])
        self.scope["max_runden"] = 10
        self.scope["zeitbudget_stunden"] = 1
        self.assertIn("Zeitbudget", a.stand(self.scope, {"runden": self.runden(1), "funde": []})[1])
        self.assertIn("Notfall", a.stand(self.scope, {"funde": []}, stopp=True)[1])


class Team(unittest.TestCase):
    def test_angreifer_im_team(self):
        with open(os.path.join(PLUGIN, "team.json"), encoding="utf-8") as f:
            team = json.load(f)
        self.assertIn("angreifer", team["agenten"])
        self.assertEqual(team["agenten"]["angreifer"]["schreibt"], ["angriff"])
        self.assertIn("docs/angriff/**", team["bereiche"]["angriff"])
        with open(os.path.join(PLUGIN, "agents", "angreifer.md"), encoding="utf-8") as f:
            kopf = f.read().split("---")[1]
        self.assertIn("tools: Read, Grep, Glob, Bash, Write", kopf)
        self.assertIn("model: opus", kopf)


if __name__ == "__main__":
    unittest.main()
