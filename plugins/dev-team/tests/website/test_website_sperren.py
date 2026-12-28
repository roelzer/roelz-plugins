"""Tests für hooks/sperre.mjs (keine fremden Server, keine fremden Dateien; Veröffentlichen prüft seit 3.58 die eine
Veröffentlichen-Sperre des Dev-Teams, Tests in tests/test_veroeffentlichen.py)
und hooks/abschluss.mjs (kein „fertig“, solange die Seite ungeprüft ist), scripts/recht.mjs (Pflichtpunkte
von Datenschutzerklärung und Impressum, seit 3.61)."""

import json
import os
import subprocess
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "website"))


def hook(name, eingabe):
    r = subprocess.run(["node", os.path.join(PLUGIN, "hooks", name)], input=json.dumps(eingabe), capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else None


PROJEKT = tempfile.mkdtemp()
os.makedirs(os.path.join(PROJEKT, "website"), exist_ok=True)


def bash(befehl, cwd=PROJEKT):
    return hook("sperre.mjs", {"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": cwd})


def schreiben(pfad, inhalt):
    return hook("sperre.mjs", {"tool_name": "Write", "tool_input": {"file_path": pfad, "content": inhalt}, "cwd": "/tmp"})


def entscheidung(r):
    return r["hookSpecificOutput"]["permissionDecision"] if r else None


class Sperre(unittest.TestCase):
    def test_veroeffentlichen_regelt_die_gemeinsame_sperre(self):
        for b in ["npx wrangler deploy", "git push origin main", "node scripts/veroeffentlichen.mjs website/x/site x"]:
            self.assertIsNone(bash(b), b)
    def test_normale_befehle_frei(self):
        for b in ["npx playwright test", "node pruefen.mjs website/x/site", "npm i -D three@0.187.0", "ls website"]:
            self.assertIsNone(bash(b), b)

    def test_heredoc_text_ist_kein_befehl(self):
        b = "cat > website/x/QUELLEN.md <<'EOF'\n# Pflege\nHochladen später per vercel, rsync oder git push.\nEOF\nls"
        self.assertIsNone(bash(b))

    def test_upload_gesperrt(self):
        self.assertEqual(entscheidung(bash("curl -F file=@site.zip https://example.org/upload")), "deny")

    def test_fremde_schrift_in_lieferung_gesperrt(self):
        r = schreiben("/p/website/verein/site/index.html", '<link href="https://fonts.googleapis.com/css2?family=Inter" rel="stylesheet">')
        self.assertEqual(entscheidung(r), "deny")
        r = schreiben("/p/website/verein/site/index.html", "<script async src='https://www.googletagmanager.com/gtag/js?id=G-1'></script>")
        self.assertEqual(entscheidung(r), "deny")

    def test_fremde_schrift_ausserhalb_lieferung_frei(self):
        self.assertIsNone(schreiben("/p/website/verein/arbeit/notizen.md", "fonts.googleapis.com wird nicht genutzt"))

    def test_quellenliste_darf_adressen_nennen(self):
        self.assertIsNone(schreiben("/p/website/verein/site/QUELLEN.md", "werkstatt.jpg · https://unsplash.com/photos/abc · Unsplash-Lizenz"))
        self.assertIsNone(schreiben("/p/website/verein/site/index.html", '<a href="https://www.instagram.com/verein/">Instagram</a>'))

    def test_andere_projekte_unberuehrt(self):
        anderes = tempfile.mkdtemp()
        self.assertIsNone(bash("git push origin main", cwd=anderes))
        self.assertIsNone(bash("npx wrangler deploy", cwd=anderes))

    def test_upload_per_daten_gesperrt(self):
        self.assertEqual(entscheidung(bash("curl -d @site.zip https://example.org/x")), "deny")

    def test_lokale_seite_frei(self):
        self.assertIsNone(schreiben("/p/website/verein/site/index.html", '<link href="fonts/mona.woff2"><script src="vendor/three.module.js"></script>'))

    def test_dateien_fremder_vorbilder_gesperrt(self):
        self.assertEqual(entscheidung(bash("curl -o helm.glb https://landonorris.com/assets/helmet.glb")), "deny")
        self.assertEqual(entscheidung(bash("wget https://www.igloo.inc/textures/ice.ktx2")), "deny")

    def test_freie_quellen_erlaubt(self):
        self.assertIsNone(bash("curl -o h.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/brown_photostudio_02_1k.hdr"))
        self.assertIsNone(bash("curl -L -o werkstatt.jpg 'https://images.unsplash.com/photo-1504148455328-c376907d081c?w=2400'"))

    def test_vorbild_ansehen_erlaubt(self):
        self.assertIsNone(bash("curl -s https://landonorris.com/ | head"))


DATENSCHUTZ_VOLL = """<!doctype html><html lang="de"><body><h1>Datenschutzerklärung</h1>
<h2>Verantwortlicher</h2><p>Malerbetrieb Muster, Musterweg 1, 12345 Musterort, <a href="mailto:a@b.example">E-Mail</a></p>
<h2>Hosting</h2><p>Server-Logs (IP-Adresse) zur sicheren Auslieferung, Rechtsgrundlage Art. 6 Abs. 1 lit. f DSGVO,
nach 7 Tagen gelöscht.</p><h2>Kontakt</h2><p>Wenn Sie uns per E-Mail schreiben, verarbeiten wir Ihre Angaben.</p>
<h2>Cookies</h2><p>Diese Seite setzt keine Cookies und kein Tracking.</p>
<h2>Ihre Rechte</h2><p>Auskunft, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit, Widerspruch.
Eine Einwilligung können Sie jederzeit widerrufen. Sie haben das Recht auf Beschwerde bei einer
Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO).</p><p>Stand: Dezember 2026</p></body></html>"""

IMPRESSUM_VOLL = '<html><body><h1>Impressum</h1><p>Max Muster, Musterweg 1, 12345 Musterort, info@muster.example</p></body></html>'


def recht(ordner):
    r = subprocess.run(["node", os.path.join(PLUGIN, "scripts", "recht.mjs"), ordner], capture_output=True, text=True)
    return r.returncode, r.stdout


def rechtsseiten(ordner, datenschutz=DATENSCHUTZ_VOLL, impressum=IMPRESSUM_VOLL):
    os.makedirs(ordner, exist_ok=True)
    with open(os.path.join(ordner, "index.html"), "w") as d:
        d.write('<html><body><a href="impressum.html">Impressum</a> <a href="datenschutz.html">Datenschutz</a></body></html>')
    if datenschutz is not None:
        with open(os.path.join(ordner, "datenschutz.html"), "w") as d:
            d.write(datenschutz)
    if impressum is not None:
        with open(os.path.join(ordner, "impressum.html"), "w") as d:
            d.write(impressum)


class RechtsFragen(unittest.TestCase):
    """20 Fragen vor der Abmahnung (28.12.2026): Lücken sperren, Hinweise nicht."""

    def seite(self, inhalt, **kw):
        d = tempfile.mkdtemp(); rechtsseiten(d, **kw)
        with open(os.path.join(d, "mehr.html"), "w") as f:
            f.write("<html><body>" + inhalt + "</body></html>")
        return recht(d)

    def test_luecken(self):
        self.assertIn("DDG", self.seite("", impressum=IMPRESSUM_VOLL.replace("<p>", "<p>Angaben gemäß § 5 TMG ", 1))[1])
        for inhalt in ["Nach § 25 TTDSG", '<a href="https://ec.europa.eu/consumers/odr">x</a>',
                       '<label><input type="checkbox" checked> Newsletter bestellen</label>',
                       '<label>Newsletter <input type="checkbox" checked></label>',
                       '<input type="checkbox" id="w" checked><label for="w">Ich willige in Werbung ein</label>']:
            self.assertEqual(self.seite(inhalt)[0], 1, inhalt)

    def test_harmlos(self):
        for inhalt in ['<label><input type="checkbox" checked> Dunkle Ansicht</label>', "Nach § 25 TDDDG", "Früher § 5 TMG, heute § 5 DDG",
                       '<label><input type="checkbox" checked> Statistik-Spalte anzeigen</label>',
                       '<input type="checkbox" class="checked:bg-x" aria-label="Newsletter">',
                       '<label><input type="checkbox" checked disabled> Notwendige Cookies, siehe Datenschutz</label>',
                       '<label><input type="checkbox"> Newsletter</label>', '<a href="https://www.youtube.com/@verein">YouTube</a>']:
            code, aus = self.seite(inhalt)
            self.assertEqual(code, 0, aus)
        self.assertNotIn("fremden Servern", aus)

    def test_web_app_mit_texten_im_javascript(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write('<html><body><div id="app"></div><script src="app.js"></script></body></html>')
        self.assertEqual(recht(d)[0], 1)
        with open(os.path.join(d, "app.js"), "w") as f:
            f.write("const T=10000,m=`Impressum Datenschutz`,c=`@media`")
        self.assertIn("Kein Impressum", recht(d)[1])
        with open(os.path.join(d, "app.js"), "w") as f:
            f.write("const a=`" + DATENSCHUTZ_VOLL + IMPRESSUM_VOLL + "`")
        self.assertEqual(recht(d)[0], 0, recht(d)[1])

    def test_hinweise(self):
        for inhalt, wort in [('<link rel="stylesheet" href="https://fonts.googleapis.com/css2">', "fremden Servern"),
                             ('<iframe src="https://www.youtube.com/embed/x"></iframe>', "fremden Servern"),
                             ("Newsletter abonnieren", "Double-Opt-in"), ("Unsere Kundenstimmen", "5b"),
                             ("In den Warenkorb", "356a"), ("", "NICHT PRÜFBAR")]:
            code, aus = self.seite(inhalt)
            self.assertEqual(code, 0, aus)
            self.assertIn(wort, aus)


class Rechtsseiten(unittest.TestCase):
    """Großer Vergleich 05.12.2026: alle drei Dev-Team-Seiten hatten kein Beschwerderecht in der Datenschutzerklärung."""

    def test_vollstaendig_ohne_luecke(self):
        d = tempfile.mkdtemp(); rechtsseiten(d)
        self.assertEqual(recht(d)[0], 0)

    def test_beschwerderecht_fehlt(self):
        d = tempfile.mkdtemp()
        rechtsseiten(d, datenschutz=DATENSCHUTZ_VOLL.replace("Sie haben das Recht auf Beschwerde bei einer\nDatenschutz-Aufsichtsbehörde (Art. 77 DSGVO).", ""))
        code, aus = recht(d)
        self.assertEqual(code, 1)
        self.assertIn("Beschwerderecht", aus)
        self.assertNotIn("Widerruf", aus)

    def test_jeder_pflichtpunkt_wird_vermisst(self):
        weg = {"Verantwortlicher": "Verantwortlicher", "Rechtsgrundlagen": "Rechtsgrundlage Art. 6 Abs. 1 lit. f DSGVO,",
               "Speicherdauer": "nach 7 Tagen gelöscht.", "Widerruf": "Eine Einwilligung können Sie jederzeit widerrufen.",
               "Cookies": "<h2>Cookies</h2><p>Diese Seite setzt keine Cookies und kein Tracking.</p>",
               "Betroffenenrechte": "Auskunft, Berichtigung, Löschung,"}
        for punkt, text in weg.items():
            d = tempfile.mkdtemp(); rechtsseiten(d, datenschutz=DATENSCHUTZ_VOLL.replace(text, ""))
            code, aus = recht(d)
            self.assertEqual(code, 1, punkt)
            self.assertIn(punkt, aus)

    def test_abschnitt_auf_der_startseite_zaehlt(self):
        d = tempfile.mkdtemp(); os.makedirs(d, exist_ok=True)
        body = DATENSCHUTZ_VOLL.split("<body>", 1)[1].replace("<h1>", "<h2>").replace("</h1>", "</h2>").replace("<h2>Verantwortlicher", "<h3>Verantwortlicher")
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write('<html><body><h2>Leistungen</h2><p>Anstrich</p>' + IMPRESSUM_VOLL.split("<body>", 1)[1].replace("h1", "h2")
                    + body.replace("Sie haben das Recht auf Beschwerde bei einer\nDatenschutz-Aufsichtsbehörde (Art. 77 DSGVO).", ""))
        code, aus = recht(d)
        self.assertEqual(code, 1)
        self.assertIn("Beschwerderecht", aus)
        self.assertNotIn("Verantwortlicher", aus); self.assertNotIn("Speicherdauer", aus)   # ganzer Abschnitt gelesen
        self.assertNotIn("Impressum", aus)

    def test_fehlende_seiten_gemeldet(self):
        d = tempfile.mkdtemp(); rechtsseiten(d, datenschutz=None, impressum=None)
        code, aus = recht(d)
        self.assertEqual(code, 1)
        self.assertIn("Keine Datenschutzerklärung", aus); self.assertIn("Kein Impressum", aus)

    def test_impressum_ohne_anschrift(self):
        d = tempfile.mkdtemp(); rechtsseiten(d, impressum="<h1>Impressum</h1><p>Max Muster, info@muster.example</p>")
        self.assertIn("Anschrift", recht(d)[1])


def massstab(arbeit, erreicht=True, seite="A", falsch=False):
    """Blindvergleich wie aus fach/video/scripts/massstab.py (blatt + urteil), ohne Bilder."""
    import hashlib, json
    mo = os.path.join(arbeit, "massstab")
    os.makedirs(mo, exist_ok=True)
    salz = "abc123"
    pruef = hashlib.sha256((salz + ":kandidat=" + ("B" if falsch else seite)).encode()).hexdigest()
    with open(os.path.join(mo, "schluessel.json"), "w") as d:
        json.dump({"salz": salz, "pruefsumme": pruef, "zeilen": 3}, d)
    with open(os.path.join(mo, "massstab.json"), "w") as d:
        json.dump({"erreicht": erreicht, "kandidat_seite": seite}, d)


class Abschluss(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.ws, "website", "x", "site"))
        os.makedirs(os.path.join(self.ws, "website", "x", "arbeit", "pruefung"))

    def test_ohne_websiteordner_nichts(self):
        self.assertIsNone(hook("abschluss.mjs", {"cwd": tempfile.mkdtemp()}))

    def test_ungepruefte_seite_blockt(self):
        open(os.path.join(self.ws, "website", "x", "site", "index.html"), "w").close()
        r = hook("abschluss.mjs", {"cwd": self.ws})
        self.assertEqual(r["decision"], "block")

    def test_gepruefte_seite_frei(self):
        open(os.path.join(self.ws, "website", "x", "site", "index.html"), "w").close()
        time.sleep(1.2)
        arbeit = os.path.join(self.ws, "website", "x", "arbeit")
        open(os.path.join(arbeit, "pruefung", "pruefung.json"), "w").close()
        os.makedirs(os.path.join(arbeit, "vorbilder")); os.makedirs(os.path.join(arbeit, "runden", "1"))
        for i in range(3):
            open(os.path.join(arbeit, "vorbilder", "v%d.png" % i), "w").close()
        with open(os.path.join(arbeit, "runden", "1", "kritik.md"), "w") as d:
            d.write("Merk-Urteil: merkt man sich – beim Scrollen geht das Flutlicht an.\n")
        open(os.path.join(arbeit, "hauptidee.md"), "w").close()
        os.makedirs(os.path.join(arbeit, "entwurf")); open(os.path.join(arbeit, "entwurf", "moment_desktop_00.jpg"), "w").close()
        with open(os.path.join(arbeit, "pruefung", "leistung.json"), "w") as d:
            d.write('{"ok": true}')
        massstab(arbeit)
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def _fast_fertig(self, leistung='{"ok": true}', kritik="Merk-Urteil: merkt man sich\n", hauptidee=True, entwurf=True, blind=True):
        open(os.path.join(self.ws, "website", "x", "site", "index.html"), "w").close()
        time.sleep(1.2)
        arbeit = os.path.join(self.ws, "website", "x", "arbeit")
        open(os.path.join(arbeit, "pruefung", "pruefung.json"), "w").close()
        os.makedirs(os.path.join(arbeit, "vorbilder")); os.makedirs(os.path.join(arbeit, "runden", "1"))
        for i in range(3):
            open(os.path.join(arbeit, "vorbilder", "v%d.png" % i), "w").close()
        with open(os.path.join(arbeit, "runden", "1", "kritik.md"), "w") as d:
            d.write(kritik)
        if hauptidee:
            with open(os.path.join(arbeit, "hauptidee.md"), "w") as d:
                d.write(hauptidee if isinstance(hauptidee, str) else "Kamerafahrt in 3D, in Blender vorab gerendert.\n")
        if entwurf:
            os.makedirs(os.path.join(arbeit, "entwurf")); open(os.path.join(arbeit, "entwurf", "moment_desktop_00.jpg"), "w").close()
        if leistung is not None:
            with open(os.path.join(arbeit, "pruefung", "leistung.json"), "w") as d:
                d.write(leistung)
        if blind:
            massstab(arbeit)
        return arbeit

    def test_neue_seite_ohne_blindvergleich_blockt(self):
        # 3.81: Simon 13.12.2026 „haut mich alles nicht so um“ – Blindvergleich gegen das stärkste Vorbild ist Pflicht
        arbeit = self._fast_fertig(blind=False)
        self.assertIn("Blindvergleich", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        massstab(arbeit)
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_blindvergleich_mit_falschem_schluessel_zaehlt_nicht(self):
        arbeit = self._fast_fertig(blind=False)
        massstab(arbeit, falsch=True)
        self.assertIn("kein Blindvergleich", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_vorbild_nicht_erreicht_blockt_bis_ehrlich(self):
        arbeit = self._fast_fertig(blind=False)
        massstab(arbeit, erreicht=False)
        self.assertIn("NICHT erreicht", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        open(os.path.join(arbeit, "ehrlich.md"), "w").close()   # leer zählt nicht
        self.assertIn("NICHT erreicht", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        with open(os.path.join(arbeit, "ehrlich.md"), "w") as d:
            d.write("Modell aus Grundkörpern, ohne CAD-Daten des Herstellers nicht auf Vorbild-Niveau.\n")
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_ruhige_seite_ohne_3d_braucht_keinen_blindvergleich(self):
        self._fast_fertig(blind=False, hauptidee="Beim Scrollen geht das Flutlicht am eigenen Platz an (SVG).\n")
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_umbau_braucht_keinen_blindvergleich(self):
        arbeit = self._fast_fertig(blind=False)
        open(os.path.join(arbeit, "inhaltsliste.md"), "w").close()
        open(os.path.join(arbeit, "wuensche.md"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_ohne_leistungsmessung_blockt(self):
        self._fast_fertig(leistung=None)
        r = hook("abschluss.mjs", {"cwd": self.ws})
        self.assertIn("Leistung", r["reason"])

    def test_leistung_unter_90_blockt(self):
        self._fast_fertig(leistung='{"ok": false}')
        self.assertIn("Leistung", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_umbau_ohne_wunschliste_blockt(self):
        arbeit = self._fast_fertig()
        open(os.path.join(arbeit, "inhaltsliste.md"), "w").close()
        self.assertIn("wuensche.md", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        open(os.path.join(arbeit, "wuensche.md"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_muell_im_projekt_blockt(self):
        arbeit = self._fast_fertig()
        os.makedirs(os.path.join(arbeit, "werk", "__pycache__"))
        self.assertIn("Müll", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_ohne_kritik_und_vorbilder_blockt(self):
        open(os.path.join(self.ws, "website", "x", "site", "index.html"), "w").close()
        time.sleep(1.2)
        open(os.path.join(self.ws, "website", "x", "arbeit", "pruefung", "pruefung.json"), "w").close()
        r = hook("abschluss.mjs", {"cwd": self.ws})
        self.assertEqual(r["decision"], "block")
        self.assertIn("Vorbild", r["reason"]); self.assertIn("kritik.md", r["reason"])

    def test_vorbilder_als_jpeg_im_unterordner_zaehlen(self):
        # foto.mjs --folge legt je Vorbild einen Ordner mit kleinen JPEGs an
        arbeit = self._fast_fertig()
        for i in range(3):
            os.remove(os.path.join(arbeit, "vorbilder", "v%d.png" % i))
        self.assertIn("Vorbild", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        os.makedirs(os.path.join(arbeit, "vorbilder", "apfel"))
        for i in range(3):
            open(os.path.join(arbeit, "vorbilder", "apfel", "desktop_%02d.jpg" % i), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_vorbilder_von_holen_zaehlen(self):
        # foto.mjs --folge legt je Vorbild einen Ordner mit kleinen JPEGs an
        arbeit = self._fast_fertig()
        for i in range(3):
            os.remove(os.path.join(arbeit, "vorbilder", "v%d.png" % i))
        self.assertIn("Vorbild", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        os.makedirs(os.path.join(arbeit, "material", "vorbilder", "apfel"))
        for i in range(3):
            open(os.path.join(arbeit, "material", "vorbilder", "apfel", "desktop_%02d.jpg" % i), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_neue_seite_ohne_hauptidee_blockt(self):
        self._fast_fertig(hauptidee=False)
        self.assertIn("hauptidee.md", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_kritik_ohne_merk_urteil_blockt(self):
        self._fast_fertig(kritik="Ampel gelb, Note 7\n")
        self.assertIn("Merk-Urteil", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_nur_langweilig_blockt_bis_ehrlich(self):
        arbeit = self._fast_fertig(kritik="**Merk-Urteil: langweilig** – Überschrift, zwei Knöpfe, Bild daneben.\n")
        self.assertIn("langweilig", hook("abschluss.mjs", {"cwd": self.ws})["reason"])
        open(os.path.join(arbeit, "ehrlich.md"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_neue_seite_ohne_entwurf_blockt(self):
        # Simon, 10.12.2026: erst Entwurf zeigen, dann bauen – auch bei „mach einfach“
        self._fast_fertig(entwurf=False)
        self.assertIn("arbeit/entwurf", hook("abschluss.mjs", {"cwd": self.ws})["reason"])

    def test_korrektur_an_alter_seite_braucht_keinen_entwurf(self):
        arbeit = self._fast_fertig(entwurf=False)
        alt = time.time() - 7 * 3600
        os.utime(os.path.join(arbeit, "hauptidee.md"), (alt, alt))
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_umbau_braucht_keinen_entwurf(self):
        arbeit = self._fast_fertig(entwurf=False)
        open(os.path.join(arbeit, "inhaltsliste.md"), "w").close()
        open(os.path.join(arbeit, "wuensche.md"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_umbau_braucht_keine_hauptidee(self):
        arbeit = self._fast_fertig(kritik="", hauptidee=False)
        open(os.path.join(arbeit, "inhaltsliste.md"), "w").close()
        open(os.path.join(arbeit, "wuensche.md"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_datenschutz_ohne_beschwerderecht_blockt(self):
        site = os.path.join(self.ws, "website", "x", "site")
        rechtsseiten(site, datenschutz=DATENSCHUTZ_VOLL.replace("Sie haben das Recht auf Beschwerde bei einer\nDatenschutz-Aufsichtsbehörde (Art. 77 DSGVO).", ""))
        self._fast_fertig()
        # _fast_fertig schreibt index.html leer neu; die Rechtsseiten bleiben
        r = hook("abschluss.mjs", {"cwd": self.ws})
        self.assertIn("Beschwerderecht", r["reason"])
        rechtsseiten(site)
        open(os.path.join(self.ws, "website", "x", "arbeit", "pruefung", "pruefung.json"), "w").close()
        os.utime(os.path.join(self.ws, "website", "x", "arbeit", "pruefung", "pruefung.json"), (time.time() + 5, time.time() + 5))
        os.utime(os.path.join(self.ws, "website", "x", "arbeit", "pruefung", "leistung.json"), (time.time() + 5, time.time() + 5))
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_schneller_weg_ohne_kritiker_und_richtungen(self):
        # 3.90 (Simon, 22.12.2026: „die zeit, des is ja unfassbar“): „umfang: schnell“ braucht keine Agenten
        arbeit = self._fast_fertig(kritik="", hauptidee=False, entwurf=False, blind=False)
        self.assertIsNotNone(hook("abschluss.mjs", {"cwd": self.ws}))
        with open(os.path.join(arbeit, "umfang.md"), "w") as f:
            f.write("umfang: schnell\n")
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_schneller_weg_behaelt_leistung_und_recht(self):
        arbeit = self._fast_fertig(leistung='{"ok": false}', kritik="", hauptidee=False, entwurf=False, blind=False)
        with open(os.path.join(arbeit, "umfang.md"), "w") as f:
            f.write("umfang: schnell\n")
        grund = hook("abschluss.mjs", {"cwd": self.ws})["reason"]
        self.assertIn("Leistung", grund)
        self.assertNotIn("website-kritiker rufen", grund)  # sonst kommt die Wartezeit durch die Hintertür zurück

    def test_gruendlich_schlaegt_schnell(self):
        arbeit = self._fast_fertig(kritik="", hauptidee=False, entwurf=False, blind=False)
        with open(os.path.join(arbeit, "umfang.md"), "w", encoding="utf-8") as f:
            f.write("umfang: schnell\numfang: gründlich\n")
        self.assertIsNotNone(hook("abschluss.mjs", {"cwd": self.ws}))

    def test_nur_einmal_je_stopp(self):
        open(os.path.join(self.ws, "website", "x", "site", "index.html"), "w").close()
        self.assertIsNone(hook("abschluss.mjs", {"cwd": self.ws, "stop_hook_active": True}))


if __name__ == "__main__":
    unittest.main()
