"""Trefferquote der Sicherheits-Schranke an typischen Lücken KI-gebauter Web-Apps (4.4.0; davor 8 von 42)."""
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import pruefe_sicherheit  # noqa: E402
import sicherheit_einsatz  # noqa: E402

KORPUS = [  # (Name, Datei, Zeile, unsicher?)
    ("Rückfallwert kurz","src/a.js",'const s = process.env.JWT_SECRET || "secret";', True),
    ("Rückfall py","app/a.py",'SECRET_KEY = os.environ.get("SECRET_KEY", "changeme")', True),
    ("Hono Pfad SQL","src/b.ts",'await c.env.DB.prepare(`SELECT * FROM kunden WHERE id=${id}`).all()', True),
    ("SQL f-string var","app/b.py",'cur.execute(f"SELECT name FROM kunden WHERE id={kid}")', True),
    ("SQL DELETE ohne WHERE param","src/b2.ts",'db.exec("DELETE FROM kunden WHERE id=" + id)', True),
    ("SQL ORDER BY","src/b3.ts",'db.prepare(`SELECT id FROM kunden ORDER BY ${sort}`)', True),
    ("SQL ohne WHERE Ende","src/b4.ts",'db.prepare(`SELECT id, name FROM ${tabelle}`)', True),
    ("Hono SSRF","src/c.ts",'const r = await fetch(c.req.query("url"))', True),
    ("Hono Redirect","src/c2.ts",'return c.redirect(c.req.query("next"))', True),
    ("Worker SSRF","src/c3.ts",'return fetch(url.searchParams.get("ziel"))', True),
    ("CORS spiegelt","src/d.js",'res.setHeader("Access-Control-Allow-Origin", req.headers.origin)', True),
    ("CORS origin true","src/d2.js",'app.use(cors({ origin: true, credentials: true }))', True),
    ("cors()","src/d3.js",'app.use(cors())', True),
    ("Cookie ohne HttpOnly","src/e.js",'res.cookie("session", id, { httpOnly: false })', True),
    ("Cookie secure false","src/e2.js",'cookie: { secure: false }', True),
    ("Cookie py","app/e.py",'resp.set_cookie("session", sid, httponly=False)', True),
    ("SESSION_COOKIE_SECURE","app/e2.py",'SESSION_COOKIE_SECURE = False', True),
    ("dangerouslyAllowBrowser","src/f.ts",'const a = new Anthropic({ apiKey, dangerouslyAllowBrowser: true })', True),
    ("postMessage *","src/g.js",'parent.postMessage(daten, "*")', True),
    ("zip extractall","app/h.py",'zipfile.ZipFile(pfad).extractall(ziel)', True),
    ("tar extractall","app/h2.py",'tarfile.open(pfad).extractall(ziel)', True),
    ("electron node","src/i.js",'webPreferences: { nodeIntegration: true }', True),
    ("electron isolation","src/i2.js",'webPreferences: { contextIsolation: false }', True),
    ("csrf_exempt","app/j.py",'@csrf_exempt', True),
    ("ALLOWED_HOSTS","app/j2.py",'ALLOWED_HOSTS = ["*"]', True),
    ("Upload Dateiname","app/k.py",'datei.save(os.path.join(ORDNER, datei.filename))', True),
    ("Upload multer","src/k.js",'fs.writeFileSync(path.join(dir, file.originalname), buf)', True),
    ("RLS aus","supabase/migrations/1.sql",'ALTER TABLE kunden DISABLE ROW LEVEL SECURITY;', True),
    ("RLS true","supabase/migrations/2.sql",'CREATE POLICY p ON kunden FOR ALL USING (true);', True),
    ("Firebase offen","firestore.rules",'allow read, write: if true;', True),
    ("GH pull_request_target",".github/workflows/a.yml",'on: pull_request_target', True),
    ("GH Titel in run",".github/workflows/b.yml",'run: echo "${{ github.event.issue.title }}"', True),
    ("wrangler vars Secret","wrangler.toml",'STRIPE_SECRET = "a8f3k2l9d0s8f7g6h5j4"', True),  # geheimnis-pruefung: erlaubt – erfundener Testwert
    ("Passwort im Log","src/l.js",'console.log("login", email, password)', True),
    ("Passwort Log py","app/l.py",'logger.info("Login %s %s", user, passwort)', True),
    ("Vergleich ==","src/m.js",'if (passwort === user.passwort) {', True),
    ("Token localStorage","src/n.js",'localStorage.setItem("token", t)', True),
    ("innerHTML","src/o.js",'el.innerHTML = kunde.name;', True),
    ("innerHTML tpl","src/o2.js",'el.innerHTML = `<b>${kunde.name}</b>`;', True),
    ("XXE","app/p.py",'etree.XMLParser(resolve_entities=True)', True),
    ("LLM exec","app/q.py",'exec(antwort)', True),
    ("0.0.0.0 debug","app/r.py",'app.run(host="0.0.0.0", debug=True)', True),
    ("Regex Dos ok","src/s.js",'const re = /^[a-z]+$/;', False),
    ("SQL param","src/t.ts",'await c.env.DB.prepare("SELECT * FROM kunden WHERE id=?").bind(id).all()', False),
    ("env streng","src/t2.js",'const s = process.env.JWT_SECRET; if (!s) throw new Error("fehlt");', False),
    ("Rückfall Farbe","src/t3.js",'const farbe = process.env.FARBE || "blau";', False),
    ("fetch fest","src/t4.js",'const r = await fetch("/api/kunden")', False),
    ("cors fest","src/t5.js",'app.use(cors({ origin: "https://app.example.de", credentials: true }))', False),
    ("cookie gut","src/t6.js",'res.cookie("session", id, { httpOnly: true, secure: true, sameSite: "lax" })', False),
    ("log ok","src/t7.js",'console.log("Passwort geändert für Nutzer", userId)', False),
    ("passwort leer","src/t8.js",'if (passwort === "") {', False),
    ("passwort wdh","src/t9.js",'if (passwort !== passwortWiederholung) {', False),
    ("RLS an","supabase/migrations/3.sql",'ALTER TABLE kunden ENABLE ROW LEVEL SECURITY;', False),
    ("Workflow pr",".github/workflows/c.yml",'on: pull_request', False),
    ("postMessage fest","src/t10.js",'parent.postMessage(daten, "https://app.example.de")', False),
    ("KEY Rückfall harmlos","src/t11.js",'const key = params.sortKey || "name";', False),
    ("Token count","src/t12.js",'console.log("tokens", tokenCount)', False),
    ("redirect fest","src/t13.ts",'return c.redirect("/anmelden")', False),
    ("Secret Name vergleich","src/t14.js",'if (sort_key === reihe.sort_key) {', False),
    # Nach dem Review: andere Schreibweisen und harmlose Doppelgänger
    ("Ersatzwert Klammer","src/u1.js",'const s = process.env["JWT_SECRET"] || "geheim";',True),
    ("Ersatzwert or","app/u2.py",'key = os.getenv("API_KEY") or "abc"',True),
    ("Policy 1=1","db/u3.sql",'CREATE POLICY offen ON kunden USING (1=1);',True),
    ("Passwort Anfrage im Log","src/u4.js",'console.log(req.body.password);',True),
    ("Passwort in Vorlage","src/u4b.js",'console.log(`Login ${email} ${password}`);',True),
    ("Klartext andersherum","src/u5.js",'if (user.password === req.body.password) {',True),
    ("Workflow unter run",".github/workflows/u6.yml",'          gh issue comment --body "Danke für ${{ github.event.issue.title }}"',True),
    ("Express redirect","src/u7.js",'res.redirect(req.query.next);',True),
    ("fetch new URL","src/u8.ts",'const r = await fetch(new URL(c.req.query("u")));',True),
    ("Upload pathlib","app/u9.py",'ziel = ORDNER / upload.filename',True),
    ("Token Zuweisung","src/u10.js",'localStorage.token = antwort.token;',True),
    ("Flask-CORS","app/u11.py",'CORS(app)',True),
    ("shutil","app/u12.py",'shutil.unpack_archive(pfad, ziel)',True),
    ("Mindestlänge","src/v1.js",'const min = process.env.PASSWORD_MIN_LENGTH || "8";',False),
    ("Hasher","app/v2.py",'h = os.getenv("PASSWORD_HASHER", "argon2")',False),
    ("Secret-Name","src/v3.js",'const n = process.env.SECRET_NAME ?? "prod/db";',False),
    ("fester Sprung","src/v4.ts",'return redirect(searchParams.get("next") ? "/a" : "/b")',False),
    ("Zwischenspeicher","src/v5.ts",'const k = await cache.fetch(c.req.param("id"))',False),
    ("Kommentar","src/v6.js",'// dangerouslyAllowBrowser: true niemals setzen',False),
    ("Kommentar hinten","src/v7.js",'const c = neu(); // nie dangerouslyAllowBrowser: true',False),
    ("Workflow env",".github/workflows/v8.yml",'          TITEL: ${{ github.event.issue.title }}',False),
    ("SMTP secure","src/v9.js",'nodemailer.createTransport({ host, port: 587, secure: false })',False),
    ("Upload sicher","app/v10.py",'ziel = os.path.join(ORDNER, secure_filename(f.filename))',False),
    ("eigene Schnittstelle","src/v11.ts",'const r = await fetch(`/api/kunden/${c.req.param("id")}`)',False),
    ("Log Text","app/v12.py",'logger.info("Passwort zurückgesetzt für %s", user_id)',False),
    ("FastAPI-Sprung", "app/v14.py", 'return RedirectResponse(request.query_params.get("next"))', True),
    ("Passwort leer?", "src/v15.js", 'if (user.password === null) {', False),
    ("Passwort-Typ", "src/v16.js", 'if (typeof user.password !== "string") {', False),
    ("eigener Client", "src/v17.js", 'await apiClient.fetch(req.body.id);', False),
    ("Workflow-Gruppe", ".github/workflows/v18.yml", 'concurrency: ci-${{ github.head_ref }}', False),
    ("Policy eigene","db/v13.sql",'CREATE POLICY p ON kunden USING (nutzer_id = auth.uid());',False),
]


class Korpus(unittest.TestCase):
    def test_luecken_gefunden_harmloses_still(self):
        for name, pfad, zeile, unsicher in KORPUS:
            funde = []
            pruefe_sicherheit.zeile_pruefen(pfad, zeile, funde)
            pruefe_sicherheit.html_pruefen(pfad, zeile, funde)
            with self.subTest(name):
                self.assertEqual(bool(funde), unsicher, funde)

    def test_ueber_mehrere_zeilen(self):
        def funde(pfad, text):
            f = []
            pruefe_sicherheit.verschluckt_pruefen(pfad, text.split("\n"), f)
            return f
        self.assertTrue(funde("src/a.ts", 'const u = c.req.query("u");\npruefe();\nreturn fetch(u);'))
        self.assertTrue(funde("app/a.py", 'ziel = request.args["next"]\nreturn redirect(ziel)'))
        self.assertTrue(funde("src/c.ts", 'const u = c.req.query("u"); await fetch(u)'))
        self.assertTrue(funde("src/d.ts", 'const { url } = req.query;\nconst r = await axios.get(url);'))
        self.assertFalse(funde("src/b.ts", 'const id = c.req.query("id");\nreturn fetch("/api/" + id);'))

    def test_nur_eindeutiges_sperrt(self):
        for name, pfad, zeile, unsicher in KORPUS:
            f = []
            pruefe_sicherheit.zeile_pruefen(pfad, zeile, f)
            pruefe_sicherheit.html_pruefen(pfad, zeile, f)
            if not unsicher:
                self.assertFalse([x for x in f if x[0] == "f"], name)


def stufen(pfad, text):
    f = []
    for z in text.split("\n"):
        pruefe_sicherheit.zeile_pruefen(pfad, z, f)
    pruefe_sicherheit.verschluckt_pruefen(pfad, text.split("\n"), f)
    return "".join(sorted({s for s, _ in f})) or "-"


# 4.4.1: Baumuster der 47 Fehlalarme aus 17 echten Projekten (nachgestellt) und echte Lücken gleicher Bauart.
# f = sperrt, w = Warnung, - = still
EINSATZ = [
    ("Liste maskiert", "a.js", 'liste.innerHTML = daten\n  .map((p) => `<li data-i="${p.index}">${escapeHtml(p.name)}</li>`)\n  .join("");', "-"),
    ("Text mit Bedingung", "a.js", "el.innerHTML = erstesMal ? '<i></i>' + 'Lade' : '';", "-"),
    ("Zahlen", "a.js", "const tage = Math.floor(rest / 24);\nel.innerHTML = `<b>${tage}</b>${tage === 1 ? 'Tag' : 'Tage'} ${min % 60}`;", "w"),
    ("vorher maskiert", "a.js", 'const z = liste.map((o) => `<p>${esc(o)}</p>`).join("");\nziel.innerHTML = z || "<p>leer</p>";', "w"),
    ("eigene Funktion", "a.js", "el.innerHTML = `<b>${fmtZahl(k.summe)}</b>`;", "w"),
    ("Kommentar", "a.js", "// el.innerHTML = nutzer.name", "-"),
    ("feste Spalten", "a.py", 'con.execute(f"SELECT {SPALTEN} FROM t WHERE nr IN ({platz}) ORDER BY nr", nummern)', "w"),
    ("SET aus Feldliste", "a.py", """d.execute(f"UPDATE t SET {', '.join(k + ' = ?' for k in s)} WHERE id = ?", w)""", "w"),
    ("INSERT aus Feldliste", "a.py", """d.execute(f"INSERT INTO {tab} ({', '.join(c)}) VALUES ({', '.join('?' * len(c))})", w)""", "w"),
    ("Adresse als Vorgabe", "a.js", 'const u = process.env.API_URL ?? "http://localhost:3000/v1/x2";', "-"),
    ("Bibliothek als Vorgabe", "a.js", 'laden(window.URL_X || "https://cdn.example.org/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js");', "-"),
    # echte Lücken: dürfen durch die Lockerung nicht verschwinden
    ("Liste ungeschützt", "b.js", 'liste.innerHTML = daten\n  .map((p) => `<li>${p.name}</li>`)\n  .join("");', "f"),
    ("Rückgabe im Block", "b.js", "ul.innerHTML = xs.map(x => { const n = 1; return '<li>' + x.titel + '</li>'; }).join('');", "f"),
    ("Antwort des Servers", "b.js", "el.innerHTML = await antwort.text();", "f"),
    ("über Variable", "b.js", "const t = daten.titel;\nel.innerHTML = `<h1>${t}</h1>`;", "f"),
    ("nur umgeformt", "b.js", "el.innerHTML = nutzer.name.trim().toUpperCase();", "f"),
    ("Rückfall", "b.js", "el.innerHTML = fehler || 'Unbekannt';", "f"),
    ("Bedingung", "b.js", "el.innerHTML = ok ? '<b>gut</b>' : meldung;", "f"),
    ("angehängt", "b.js", "el.innerHTML += '<p>' + kommentar + '</p>';", "f"),
    ("insertAdjacentHTML", "b.js", "el.insertAdjacentHTML('beforeend', `<p>${k.text}</p>`);", "f"),
    ("ein Feld vergessen", "b.js", "el.innerHTML = `<b>${esc(k.name)}</b><i>${k.notiz}</i>`;", "w"),
    # vom Reviewer gefunden (erste Fassung ließ sie durch)
    ("in Schleife gesammelt", "b.js", "let h = '';\nfor (const u of xs) h += u.name;\nel.innerHTML = h;", "f"),
    ("im forEach gesammelt", "b.js", "let h = '';\nxs.forEach(i => h += i.t);\nel.innerHTML = h;", "f"),
    ("Parameter wie fester Text", "b.js", "const html = '<b>x</b>';\nladen().then(html => el.innerHTML = html);", "f"),
    ("Funktionsparameter", "b.js", "const t = 'x';\nfunction zeig(t) { el.innerHTML = t; }", "f"),
    ("zerlegt", "b.js", "let msg = '';\n({ msg } = daten);\nel.innerHTML = msg;", "f"),
    ("Liste zerlegt", "b.js", "let out = '';\n[out] = await lade();\nel.innerHTML = out;", "f"),
    ("nur Umbruch ersetzt", "b.js", "el.innerHTML = msg.replace(/<br>/g, ' ');", "f"),
    ("nur erstes Zeichen", "b.js", "el.innerHTML = msg.replace(/</, '&lt;');", "f"),
    ("nur Und ersetzt", "b.js", "el.innerHTML = msg.replace(/&/g, '&amp;');", "f"),
    ("Kennung aus der Adresse", "b.js", "el.innerHTML = params.id;", "f"),
    ("Großbuchstaben", "b.js", "el.innerHTML = USER.name;", "w"),
    ("aufsummiert", "b.js", "el.innerHTML = rows.reduce((s, r) => s + r.name, '');", "f"),
    ("Liste gefüllt", "b.js", "const p = [];\np.push('<li>' + u.name);\nel.innerHTML = p.join('');", "f"),
    ("Liste per Platz gefüllt", "b.js", "const l = ['<ul>'];\nl[1] = u.bio;\nel.innerHTML = l.join('');", "f"),
    ("Platzhalter ersetzt", "b.js", "const v = '<p>{n}</p>';\nel.innerHTML = v.replace('{n}', u.name);", "f"),
    ("Trenner aus Adresse", "b.js", "el.innerHTML = ['a', 'b'].join(location.hash);", "f"),
    ("aufsummiert aus Daten", "b.js", "const k = ['a'];\nel.innerHTML = k.reduce((s, x) => s + daten[x], '');", "f"),
    ("wieder entmaskiert", "b.js", "el.innerHTML = _.unescape(x);", "f"),
    ("Parameter mit Typ", "b.ts", "const t = 'ok';\nfunction f(t: string) { el.innerHTML = t; }", "f"),
    ("tief zerlegt", "b.js", "let name = 'x';\nconst { user: { name } } = daten;\nel.innerHTML = name;", "f"),
    ("SQL Cloud-Anfrage", "b.js", "db.query(`SELECT * FROM ${event.queryStringParameters.t} WHERE a = 1`)", "fw"),
    ("SQL Vorgabe Fragezeichen", "b.js", "db.query(`SELECT * FROM t WHERE a = ${req.query.x || '?'}`)", "f"),
    ("SQL Fragezeichen in Text", "b.js", "db.query(`SELECT * FROM t WHERE a = ${n ? `'${n}'` : '?'}`)", "f"),
    ("SQL Feld aus Anfrage", "b.js", "db.query(`UPDATE t SET ${req.body.field} = 1 WHERE id = 2`)", "f"),
    ("SQL Vorgabe py", "b.py", """cur.execute(f"SELECT * FROM t WHERE a = {args.get('id', '?')}")""", "f"),
    ("Werte im IN", "b.py", """cur.execute(f"SELECT * FROM t WHERE id IN ({','.join(ids)}) ORDER BY id")""", "f"),
    ("Wert neben fester Liste", "b.py", """cur.execute(f"SELECT {SPALTEN} FROM t WHERE name = '{name}'")""", "f"),
    ("Wert im SET", "b.py", """cur.execute(f"UPDATE t SET name = '{name}' WHERE id = 1")""", "f"),
    ("Sortierung", "b.js", "db.prepare(`SELECT * FROM t ORDER BY ${sort}`)", "f"),
    ("Zugang in Adresse", "b.js", 'const d = process.env.DB || "https://hooks.example.com/services/T0A1B2C3D/x9K2mP4qR7sT1vW3yZ5a";', "f"),  # geheimnis-pruefung: erlaubt – erfundener Testwert
]


class Einsatz(unittest.TestCase):
    def test_einsatzstellen(self):
        for name, pfad, text, soll in EINSATZ:
            with self.subTest(name):
                self.assertEqual(stufen("src/" + pfad, text), soll)

    def test_bleibt_schnell_und_stuerzt_nicht_ab(self):
        start = time.monotonic()
        for text in ("el.innerHTML=a;\n" * 12000, "el.innerHTML=" + "a+" * 90000 + "a;",
                     "el.innerHTML=" + "`${" * 3000 + "a" + "}`" * 3000 + ";", "el.innerHTML = (a;\n" * 5000):
            self.assertTrue(sicherheit_einsatz.html_stellen(text))
        self.assertLess(time.monotonic() - start, 60)

    def test_nur_geaenderte_anweisung(self):
        ganz = ["el.innerHTML = `", "  <b>${k.alt}</b>", "  <i>${k.neu}</i>`;", "x.innerHTML = k.fremd;"]
        f = []
        pruefe_sicherheit.verschluckt_pruefen("src/a.js", [ganz[2]], f, ganz)
        self.assertEqual([s for s, _ in f], ["f"])
        self.assertIn("k.neu", f[0][1])

    def test_mitkopierte_bibliothek(self):
        with tempfile.TemporaryDirectory() as o:
            for v, soll in (("0.18.5", 1), ("0.20.3", 0)):
                with open(os.path.join(o, "xlsx.full.min.js"), "w", encoding="utf-8") as d:
                    d.write('/*! xlsx.js */var XLSX={};XLSX.version="%s";' % v)
                f = []
                pruefe_sicherheit.kopie_pruefen(o, "xlsx.full.min.js", f)
                self.assertEqual(len(f), soll, v)


if __name__ == "__main__":
    unittest.main()
