"""Trefferquote der Sicherheits-Schranke an typischen Lücken KI-gebauter Web-Apps (4.4.0; davor 8 von 42)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import pruefe_sicherheit  # noqa: E402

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
            if not unsicher:
                self.assertFalse([x for x in f if x[0] == "f"], name)


if __name__ == "__main__":
    unittest.main()
