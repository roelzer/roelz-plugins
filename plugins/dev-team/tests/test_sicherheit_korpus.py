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
    ("wrangler vars Secret","wrangler.toml",'STRIPE_SECRET = "a8f3k2l9d0s8f7g6h5j4"', True),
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
]


class Korpus(unittest.TestCase):
    def test_luecken_gefunden_harmloses_still(self):
        for name, pfad, zeile, unsicher in KORPUS:
            funde = []
            pruefe_sicherheit.zeile_pruefen(pfad, zeile, funde)
            with self.subTest(name):
                self.assertEqual(bool(funde), unsicher, funde)


if __name__ == "__main__":
    unittest.main()
