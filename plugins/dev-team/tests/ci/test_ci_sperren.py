"""Tests für hooks/sperre.mjs (Bildgeneratoren, fremde Server, Veröffentlichen, Schriftlizenz)
und hooks/abschluss.mjs (kein „fertig“ ohne Logo-Prüfung, Vorrecherche, Kritik, Paket)."""

import json
import os
import subprocess
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))


def hook(name, eingabe):
    r = subprocess.run(["node", os.path.join(PLUGIN, "hooks", name)], input=json.dumps(eingabe), capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else None


PROJEKT = tempfile.mkdtemp()
os.makedirs(os.path.join(PROJEKT, "ci", "schreinerei", "arbeit"))


def bash(befehl, cwd=PROJEKT):
    return hook("sperre.mjs", {"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": cwd})


def schreiben(pfad, inhalt, cwd=PROJEKT):
    return hook("sperre.mjs", {"tool_name": "Write", "tool_input": {"file_path": pfad, "content": inhalt}, "cwd": cwd})


def entscheidung(r):
    return r["hookSpecificOutput"]["permissionDecision"] if r else None


class Sperre(unittest.TestCase):
    def test_veroeffentlichen_regelt_die_gemeinsame_sperre(self):
        # seit Dev-Team 3.58: scripts/deploy_sperre.py, Tests in tests/test_veroeffentlichen.py
        for b in ["npx wrangler deploy", "git push origin main"]:
            self.assertIsNone(bash(b), b)
    def test_bildgeneratoren_gesperrt(self):
        for b in ["curl https://api.openai.com/v1/images/generations -d '{}'", "replicate run stability-ai/sdxl",
                  "python3 -c 'import diffusers'", "pip install diffusers", "curl https://cloud.leonardo.ai/api/rest/v1/generations",
                  "node midjourney-bot.js", "curl https://api.ideogram.ai/generate", "curl https://fal.run/fal-ai/flux-pro"]:
            self.assertEqual(entscheidung(bash(b)), "deny", b)

    def test_generator_im_code_gesperrt(self):
        r = schreiben(os.path.join(PROJEKT, "ci/schreinerei/arbeit/werkzeug/bild.py"), "import replicate\nreplicate.run('black-forest-labs/flux-schnell')")
        self.assertEqual(entscheidung(r), "deny")

    def test_generator_in_notiz_erlaubt(self):
        self.assertIsNone(schreiben(os.path.join(PROJEKT, "ci/schreinerei/arbeit/routen.md"), "Kein Midjourney: Rechte unklar."))

    def test_mcp_bildwerkzeug_gesperrt(self):
        r = hook("sperre.mjs", {"tool_name": "mcp__bilder__generate_image", "tool_input": {}, "cwd": PROJEKT})
        self.assertEqual(entscheidung(r), "deny")
        self.assertIsNone(hook("sperre.mjs", {"tool_name": "mcp__github__get_me", "tool_input": {}, "cwd": PROJEKT}))

    def test_normale_befehle_frei(self):
        for b in ["inkscape --version", "python3 logo_pruefen.py ci/schreinerei/arbeit/routen", "ls ci", "node mockups.mjs a b"]:
            self.assertIsNone(bash(b), b)

    def test_upload_gesperrt(self):
        self.assertEqual(entscheidung(bash("curl -F file=@marke.zip https://example.org/upload")), "deny")

    def test_andere_projekte_unberuehrt(self):
        anderes = tempfile.mkdtemp()
        os.makedirs(os.path.join(anderes, "ci"))  # CI-Skripte eines Entwicklungsprojekts
        open(os.path.join(anderes, "ci", "build.sh"), "w").write("echo")
        self.assertIsNone(bash("git push origin main", cwd=anderes))
        self.assertIsNone(bash("pip install diffusers", cwd=anderes))

    def test_fremde_server_in_lieferung_gesperrt(self):
        r = schreiben("/p/ci/x/marke/brandbook.html", '<link href="https://fonts.googleapis.com/css2?family=Inter" rel="stylesheet">')
        self.assertEqual(entscheidung(r), "deny")
        r = schreiben("/p/ci/x/arbeit/routen/routen.html", "<img src='https://images.unsplash.com/photo-1'>")
        self.assertEqual(entscheidung(r), "deny")
        r = schreiben("/p/ci/x/marke/logo/digital/logo.svg", '<svg><use href="https://example.org/a.svg#x"/></svg>')
        self.assertEqual(entscheidung(r), "deny")

    def test_lokal_und_notizen_frei(self):
        self.assertIsNone(schreiben("/p/ci/x/marke/brandbook.html", '<link href="schrift/schrift.css"><img src="data:image/png;base64,AA">'))
        self.assertIsNone(schreiben("/p/ci/x/arbeit/vorbilder.md", "https://www.pentagram.com/work/x"))
        self.assertIsNone(schreiben("/p/ci/x/marke/LIESMICH.md", "fonts.googleapis.com wird nicht genutzt"))

    def test_schrift_erst_mit_lizenz(self):
        schrift = os.path.join(PROJEKT, "ci", "schreinerei", "marke", "schrift")
        os.makedirs(schrift, exist_ok=True)
        self.assertEqual(entscheidung(bash("cp /tmp/Fraunces.ttf ci/schreinerei/marke/schrift/")), "deny")
        self.assertIsNone(bash("cp /tmp/OFL.txt /tmp/Fraunces.ttf ci/schreinerei/marke/schrift/"))
        open(os.path.join(schrift, "OFL.txt"), "w").write("SIL Open Font License")
        self.assertIsNone(bash("cp /tmp/Fraunces.ttf ci/schreinerei/marke/schrift/"))

    def test_schrift_nur_aus_freien_quellen(self):
        self.assertEqual(entscheidung(bash("curl -o a.woff2 https://www.example-agentur.de/fonts/haus.woff2")), "deny")
        self.assertIsNone(bash("curl -L -o f.ttf https://github.com/undercasetype/Fraunces/raw/master/fonts/Fraunces.ttf"))

    def test_heredoc_text_ist_kein_befehl(self):
        self.assertIsNone(bash("cat > ci/schreinerei/arbeit/offen.md <<'EOF'\nSpäter per git push oder Midjourney? Nein.\nEOF"))

    def test_artifact_bei_vertraulich_gesperrt(self):
        d = tempfile.mkdtemp()
        a = os.path.join(d, "ci", "kunde", "arbeit")
        os.makedirs(os.path.join(a, "routen"))
        eingabe = {"tool_name": "Artifact", "tool_input": {"file_path": os.path.join(a, "routen", "routen.html")}, "cwd": d}
        self.assertIsNone(hook("sperre.mjs", eingabe))
        open(os.path.join(a, "VERTRAULICH"), "w").write("echter Kunde")
        self.assertEqual(entscheidung(hook("sperre.mjs", eingabe)), "deny")


class Abschluss(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.a = os.path.join(self.d, "ci", "x", "arbeit")
        self.logo = os.path.join(self.a, "routen", "a", "logo")
        os.makedirs(self.logo)
        os.makedirs(os.path.join(self.a, "pruefung"))
        self.svg = os.path.join(self.logo, "logo-zeichen.svg")
        open(self.svg, "w").write("<svg/>")

    def stopp(self):
        return hook("abschluss.mjs", {"cwd": self.d})

    def test_paket_ohne_routen_seite_blockt(self):
        # Simon, 10.12.2026: erst Entwürfe zeigen – auch bei „mach einfach“ entsteht die Routen-Seite vor dem Paket
        os.makedirs(os.path.join(self.d, "ci", "x", "marke"))
        self.assertIn("Routen-Seite", (self.stopp() or {}).get("reason", ""))

    def bericht(self, ok=True):
        time.sleep(0.02)
        json.dump({"ok": ok, "dateien": [{"datei": self.svg, "ok": ok, "befunde": []}]},
                  open(os.path.join(self.a, "pruefung", "logo-a.json"), "w"))

    def blindtest_und_wettbewerb(self, treffer=None):
        """Stopp-1-Pflichten seit 0.4.0: Blindtest (neuer als die Logos, ausgewertet) und Wettbewerber-Bildblatt."""
        bt = os.path.join(self.a, "blindtest")
        os.makedirs(bt, exist_ok=True)
        time.sleep(0.02)
        open(os.path.join(bt, "antworten-1.md"), "w").write("## zeichen-1\nWas ist das: eine Treppe\n")
        json.dump({"ok": not treffer, "treffer": treffer or []}, open(os.path.join(bt, "ergebnis.json"), "w"))
        wb = os.path.join(self.a, "wettbewerb")
        os.makedirs(wb, exist_ok=True)
        open(os.path.join(wb, "blatt.png"), "wb").write(b"x")
        open(os.path.join(wb, "wettbewerb.md"), "w").write("".join("- Schreinerei %d, Ort, Hobel, Braun\n" % i for i in range(6)))

    def test_ohne_ci_nichts(self):
        self.assertIsNone(hook("abschluss.mjs", {"cwd": tempfile.mkdtemp()}))

    def test_ungeprueftes_logo_blockt(self):
        r = self.stopp()
        self.assertEqual(r["decision"], "block")
        self.assertIn("ungeprüft", r["reason"])

    def test_p0_blockt(self):
        self.bericht(ok=False)
        self.assertIn("P0", self.stopp()["reason"])

    def test_gepruefte_logos_frei(self):
        self.bericht()
        self.assertIsNone(self.stopp())

    def test_nach_pruefung_geaendert_blockt(self):
        self.bericht()
        time.sleep(1.2)
        open(self.svg, "w").write("<svg></svg>")
        self.assertIn("ungeprüft", self.stopp()["reason"])

    def test_routenseite_braucht_vorrecherche_und_kritik(self):
        self.bericht()
        open(os.path.join(self.a, "routen", "routen.html"), "w").write("<h1>Routen</h1>")
        r = self.stopp()["reason"]
        self.assertIn("Markenvorrecherche", r)
        self.assertIn("Kritik", r)
        os.makedirs(os.path.join(self.a, "markenrecherche"))
        open(os.path.join(self.a, "markenrecherche", "a.md"), "w").write("DPMAregister … Treffer: keine auffälligen")
        self.assertIn("keine Rechtsprüfung", self.stopp()["reason"])
        open(os.path.join(self.a, "markenrecherche", "a.md"), "a").write("\nVorrecherche, keine Rechtsprüfung.")
        os.makedirs(os.path.join(self.a, "kritik"))
        open(os.path.join(self.a, "kritik", "routen.md"), "w").write("Route A: zeigen")
        r = self.stopp()["reason"]
        self.assertIn("kein Blindtest", r)
        self.assertIn("Wettbewerber-Bildblatt fehlt", r)
        self.blindtest_und_wettbewerb()
        self.assertIsNone(self.stopp())

    def _stopp1_bereit(self):
        self.bericht()
        open(os.path.join(self.a, "routen", "routen.html"), "w").write("<h1>Routen</h1>")
        os.makedirs(os.path.join(self.a, "markenrecherche"))
        open(os.path.join(self.a, "markenrecherche", "a.md"), "w").write("Vorrecherche, keine Rechtsprüfung.")
        os.makedirs(os.path.join(self.a, "kritik"))
        self.blindtest_und_wettbewerb()

    def test_blindtest_pflicht(self):
        # Kritik Runde 3: C las sich bei 32 px als Haus, das Prüfskript meldete nichts → Blindtest vor Stopp 1
        self._stopp1_bereit()
        open(os.path.join(self.a, "kritik", "k.md"), "w").write("Urteil: A nachbessern")
        self.assertIsNone(self.stopp())
        bt = os.path.join(self.a, "blindtest")
        open(os.path.join(bt, "antworten-1.md"), "w").write("Blindtest ausstehend – Unteragent ohne Agent-Werkzeug\n")
        self.assertIn("Blindtest ausstehend", self.stopp()["reason"])
        self.blindtest_und_wettbewerb(treffer=[{"zeichen": "zeichen-1", "route": "a", "wort": "haus", "regel": "Haus mit Dach"}])
        r = self.stopp()["reason"]
        self.assertIn("Blindtest-Treffer", r)
        self.assertIn("haus", r)
        self.blindtest_und_wettbewerb()
        time.sleep(1.2)
        open(os.path.join(bt, "antworten-1.md"), "a").write("neu\n")
        self.assertIn("nicht ausgewertet", self.stopp()["reason"])
        time.sleep(0.02)
        json.dump({"ok": True, "treffer": []}, open(os.path.join(bt, "ergebnis.json"), "w"))
        open(self.svg, "w").write("<svg></svg>")
        self.bericht()
        os.utime(os.path.join(bt, "antworten-1.md"), (time.time() - 5, time.time() - 5))
        os.utime(os.path.join(bt, "ergebnis.json"), (time.time() - 5, time.time() - 5))
        self.assertIn("Blindtest ist älter als die Logos", self.stopp()["reason"])

    def test_wettbewerb_braucht_fuenf_betriebe(self):
        self._stopp1_bereit()
        open(os.path.join(self.a, "kritik", "k.md"), "w").write("Urteil: A nachbessern")
        open(os.path.join(self.a, "wettbewerb", "wettbewerb.md"), "w").write("- Schreinerei A\n- Schreinerei B\n")
        self.assertIn("nennt 2 Betriebe", self.stopp()["reason"])

    def test_selbstpruefung_ist_keine_kritik(self):
        self._stopp1_bereit()
        k = os.path.join(self.a, "kritik", "routen-1.md")
        open(k, "w").write("Kritik ausstehend – Selbstprüfung, nicht der unabhängige Kritiker\nUrteil: A nachbessern")
        self.assertIn("unabhängige Kritik ausstehend", self.stopp()["reason"])
        open(k, "w").write("Selbstprüfung, nicht der unabhängige Kritiker\nUrteil: A zeigen")
        self.assertIn("höchstens „nachbessern“", self.stopp()["reason"])
        open(os.path.join(self.a, "kritik", "kritik-unabhaengig.md"), "w").write(
            "Urteil: A nachbessern\n**Unabhängiger Kritiker** (eigener Agent)\n\nDie Selbstprüfung gab A „zeigen“ – zu milde.")
        open(k, "w").write("Selbstprüfung\nUrteil: A nachbessern")
        self.assertIsNone(self.stopp())
        time.sleep(1.2)
        open(self.svg, "w").write("<svg></svg>")
        self.bericht()
        self.assertIn("älter als die Logos", self.stopp()["reason"])

    def test_routen_verschieden_und_eigene_szenen(self):
        self._stopp1_bereit()
        open(os.path.join(self.a, "kritik", "k.md"), "w").write("Urteil: A nachbessern")
        b = os.path.join(self.a, "routen", "b", "logo")
        os.makedirs(b)
        svg_b = os.path.join(b, "logo-zeichen.svg")
        open(svg_b, "w").write("<svg/>")
        time.sleep(0.02)
        json.dump({"ok": True, "dateien": [{"datei": self.svg, "ok": True}, {"datei": svg_b, "ok": True}]},
                  open(os.path.join(self.a, "pruefung", "logo-a.json"), "w"))
        open(os.path.join(self.a, "markenrecherche", "b.md"), "w").write("keine Rechtsprüfung")
        gleich = {"bauweise": "Monogramm H mit Eingriff", "quelle": "Treppenbau", "eigen": [{"name": "x"}]}
        for r in ("a", "b"):
            json.dump(gleich, open(os.path.join(self.a, "routen", r, "route.json"), "w"))
        r = self.stopp()["reason"]
        self.assertIn("dieselbe Bauweise", r)
        self.assertIn("route-eigene Szene", r)
        json.dump({"bauweise": "Bildzeichen", "quelle": "Treppenbau", "eigen": [{}, {}], "szenen": ["fahrzeug"]},
                  open(os.path.join(self.a, "routen", "a", "route.json"), "w"))
        json.dump({"bauweise": "Wortzeichen", "quelle": "Werkstoff Holz", "eigen": [{}, {}],
                   "fotos": [{"name": "fahrzeug-foto", "datei": "fotos/bus.jpg"}]},
                  open(os.path.join(self.a, "routen", "b", "route.json"), "w"))
        r = self.stopp()["reason"]
        self.assertIn("gezeichnetes Fahrzeug", r)
        self.assertIn("fremde_beschriftung", r)
        json.dump({"bauweise": "Bildzeichen", "quelle": "Treppenbau", "eigen": [{}, {}]},
                  open(os.path.join(self.a, "routen", "a", "route.json"), "w"))
        json.dump({"bauweise": "Wortzeichen", "quelle": "Werkstoff Holz", "eigen": [{}, {}],
                   "fotos": [{"name": "fahrzeug-foto", "datei": "fotos/kastenwagen.jpg", "fremde_beschriftung": False}]},
                  open(os.path.join(self.a, "routen", "b", "route.json"), "w"))
        self.assertIsNone(self.stopp())

    def test_bildzeichen_in_einer_szene(self):
        # Kritik Runde 4: Route A verkaufte ein Treppen-H, das in keiner Szene vorkam (nur die Wortmarke)
        self._stopp1_bereit()
        open(os.path.join(self.a, "kritik", "k.md"), "w").write("Urteil: A nachbessern")
        rd = os.path.join(self.a, "routen", "a")
        os.makedirs(os.path.join(rd, "szenen"))
        open(os.path.join(rd, "szenen", "s.html"), "w").write("<div>{{logo:quer}}</div>")
        rj = {"bauweise": "Bildzeichen", "quelle": "Treppenbau", "logo": {"quer": "logo/logo-quer.svg", "zeichen": "logo/logo-zeichen.svg"},
              "eigen": [{"name": "s", "html": "szenen/s.html"}],
              "fotos": [{"name": "g", "eigen": True, "flaechen": [{"logo": "quer", "art": "gravur"}]}]}
        json.dump(rj, open(os.path.join(rd, "route.json"), "w"))
        self.assertIn("Bildzeichen kommt in keiner eigenen Szene", self.stopp()["reason"])
        rj["fotos"][0]["flaechen"].append({"logo": "zeichen", "art": "brand"})
        json.dump(rj, open(os.path.join(rd, "route.json"), "w"))
        self.assertIsNone(self.stopp())
        rj["fotos"][0]["flaechen"].pop()
        open(os.path.join(rd, "szenen", "s.html"), "w").write("<div>{{logo:zeichen:#333}}</div>")
        json.dump(rj, open(os.path.join(rd, "route.json"), "w"))
        self.assertIsNone(self.stopp())
        rj["logo"] = {"quer": "logo/logo-quer.svg"}          # reine Wortmarke: keine Pflicht
        open(os.path.join(rd, "szenen", "s.html"), "w").write("<div>{{logo:quer}}</div>")
        json.dump(rj, open(os.path.join(rd, "route.json"), "w"))
        self.assertIsNone(self.stopp())

    def test_blindtest_p1_blockt_den_hook_nicht(self):
        self._stopp1_bereit()
        open(os.path.join(self.a, "kritik", "k.md"), "w").write("Urteil: A nachbessern")
        self.blindtest_und_wettbewerb(treffer=[{"zeichen": "zeichen-1", "route": "a", "wort": "hufeisen", "regel": "Hufeisen", "schwere": "P1"}])
        self.assertIsNone(self.stopp())

    def test_paket_muss_vollstaendig_sein(self):
        self.bericht()
        marke = os.path.join(self.d, "ci", "x", "marke")
        os.makedirs(marke)
        open(os.path.join(marke, "LIESMICH.md"), "w").write("x")
        self.assertIn("Paket nicht geprüft", self.stopp()["reason"])
        time.sleep(0.02)
        json.dump({"ok": False, "fehlt": ["brandbook.pdf"]}, open(os.path.join(self.a, "pruefung", "paket.json"), "w"))
        self.assertIn("brandbook.pdf", self.stopp()["reason"])
        json.dump({"ok": True, "fehlt": []}, open(os.path.join(self.a, "pruefung", "paket.json"), "w"))
        self.assertIsNone(self.stopp())                       # geprüftes Paket: Nacharbeit ohne alte Routen-Seite frei

    def test_stop_hook_active_laesst_durch(self):
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.d, "stop_hook_active": True}))


class KleinerAuftrag(unittest.TestCase):
    """3.90: Logo, Karte, Schild brauchen kein ganzes Paket (arbeit/umfang.md mit „umfang: klein“)."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.a = os.path.join(self.d, "ci", "rad", "arbeit")
        self.lege("umfang.md", "umfang: klein\n")
        self.logo = self.lege("routen/a/logo/logo-zeichen.svg", "<svg/>")
        self.lege("pruefung/logo-a.json", json.dumps({"dateien": [{"datei": self.logo, "ok": True}]}))
        self.lege("richtungen/blatt.jpg", "x")
        self.lege("blindtest/antworten-1.md", "Was ist das: ein Rad")
        self.lege("../marke/logo/logo.svg", "<svg/>")

    def lege(self, pfad, inhalt):
        p = os.path.normpath(os.path.join(self.a, pfad))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(inhalt)
        return p

    def stopp(self):
        return hook("abschluss.mjs", {"cwd": self.d})

    def test_vollstaendig_frei(self):
        self.assertIsNone(self.stopp())

    def test_jedes_stueck_wird_verlangt(self):
        for pfad, wort in [("richtungen/blatt.jpg", "drei Zeichen"), ("blindtest/antworten-1.md", "Blindtest"),
                           ("pruefung/logo-a.json", "ungeprüft")]:
            p = os.path.join(self.a, pfad)
            inhalt = open(p).read()
            os.remove(p)
            self.assertIn(wort, self.stopp()["reason"], pfad)
            self.lege(pfad, inhalt)

    def test_ausstehend_und_nicht_gemacht_zaehlen_nicht(self):
        for text in ("Blindtest ausstehend – Unteragent", "Blindtest nicht gemacht, keine Zeit"):
            self.lege("blindtest/antworten-1.md", text)
            self.assertIn("Blindtest fehlt", self.stopp()["reason"], text)

    def test_lesen_nicht_moeglich_ist_eine_antwort(self):
        self.lege("blindtest/antworten-1.md", "Bild 2: Lesen nicht möglich, Bild 1: ein Rad")
        self.assertIsNone(self.stopp())

    def test_briefpapier_ist_kein_kleiner_auftrag(self):
        self.lege("../marke/druck/briefbogen.pdf", "x")
        self.assertIn("Routen-Seite", self.stopp()["reason"])

    def test_ohne_umfang_oder_mit_brandbook_gilt_das_volle_paket(self):
        self.lege("../marke/brandbook.html", "x")
        self.assertIn("Routen-Seite", self.stopp()["reason"])
        os.remove(os.path.join(self.a, "..", "marke", "brandbook.html"))
        os.remove(os.path.join(self.a, "umfang.md"))
        self.assertIn("Routen-Seite", self.stopp()["reason"])


if __name__ == "__main__":
    unittest.main()
