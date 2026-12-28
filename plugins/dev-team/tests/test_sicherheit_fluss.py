"""Wert aus der Anfrage, der erst ein paar Zeilen später an gefährlicher Stelle landet (scripts/sicherheit_fluss.py)."""
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import pruefe_sicherheit  # noqa: E402

# (Datei, Text, f = sperrt / w = Warnung / - = still)
FAELLE = [
    ("a.py", 'd = request.args.get("datei")\nif not d:\n    abort(400)\nreturn send_file(os.path.join(ORDNER, d))', "w"),
    ("a.py", 'd = secure_filename(request.args.get("datei"))\nreturn send_file(os.path.join(ORDNER, d))', "-"),
    ("a.py", 'nr = int(request.args["nr"])\nreturn send_file(os.path.join(ORDNER, f"{nr}.pdf"))', "-"),
    ("a.js", 'const name = String(req.query.name || "");\nconst ziel = path.join(BASIS, name);', "w"),
    ("a.js", 'const name = path.basename(req.query.name);\nconst ziel = path.join(BASIS, name);', "-"),
    ("a.py", '@app.get("/v")\ndef v(url: str):\n    return requests.get(url, timeout=5).text', "w"),
    ("a.py", '@app.get("/v")\ndef v(url: str):\n    if urlparse(url).hostname not in ERLAUBT:\n        raise X\n    return requests.get(url, timeout=5).text', "-"),
    ("a.py", '@app.get("/v")\ndef v(nr: int):\n    return requests.get(nr)', "-"),
    ("a.js", 'const q = req.query.q || "";\nres.send(`\n  <h1>${q}</h1>`);', "w"),
    ("a.js", 'const q = escapeHtml(req.query.q);\nres.send(`\n  <h1>${q}</h1>`);', "-"),
    ("a.py", 'host = request.form["host"]\nos.system(f"ping {host}")', "f"),
    ("a.py", 'a = request.args.get("a")\n\ndef anders(a):\n    return open(a)', "-"),
    ("a.php", "$sql = \"SELECT id FROM m WHERE email = '\" . $email . \"'\";", "f"),
    ("a.php", "$sql = \"SELECT id FROM m WHERE email = '$email'\";", "f"),
    ("a.php", '$s = $db->prepare("SELECT id FROM m WHERE email = ?");', "-"),
    ("a.php", '$sql = "SELECT id FROM {$wpdb->posts} WHERE a = 1";', "-"),
    ("a.php", "<h2>Thema <?php echo $_GET['thema']; ?></h2>", "f"),
    ("a.php", "<h2>Thema <?= htmlspecialchars($_GET['thema']) ?></h2>", "-"),
    ("a.php", "$name = $_POST['name'];\necho \"Hallo $name\";", "w"),
    ("a.php", "$name = $_POST['name'];\necho \"Hallo \" . htmlspecialchars($name);", "-"),
    ("a.php", "$ziel = __DIR__ . '/uploads/' . $_FILES['foto']['name'];", "w"),
    (".github/workflows/x.yml", "    steps:\n      - run: |\n          echo hallo\n          echo \"${{ github.event.issue.title }}\"\n", "f"),
    (".github/workflows/x.yml", "    steps:\n      - run: |\n          echo \"$TITEL\"\n        env:\n          TITEL: ${{ github.event.issue.title }}\n", "-"),
    ("a.html", '<p>don\'t</p>\n<script>\nconst n = new URLSearchParams(location.search).get("n");\ne.innerHTML = "Hallo " + n;\n</script>', "w"),
    ("a.html", "<p>el.innerHTML = x;</p>\n<script>\ne.textContent = n;\n</script>", "-"),
    ("a.py", 'app.config["SECRET_KEY"] = "dev-secret-key"', "f"),
    ("a.py", 'app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]', "-"),
    ("a.js", 'app.use(session({ secret: "keyboard cat", resave: false }));', "f"),
    ("a.py", 'd = yaml.load(t, Loader=yaml.Loader)', "w"),
    ("a.py", 'd = yaml.load(f.read(), Loader=yaml.SafeLoader)', "-"),
    ("a.py", '    allow_origin_regex=".*",', "w"),
    ("a.py", '    allow_origin_regex=r"https://.*\\.example\\.org",', "-"),
    ("a.sql", "grant select, insert on public.buchungen to anon;", "w"),
    ("a.sql", "grant select on public.termine to anon;", "-"),
    ("a.py", 'o = request.args.get("o")\nb = "ort = \'" + o + "\'"\ndb.execute(ABFRAGE + b)', "w"),
    ("a.py", 'n = request.args.get("n")\nc.execute("SELECT a FROM k WHERE n LIKE ?", (f"%{n}%",))', "-"),
    ("a.py", 'v = request.args.get("v")\ns = """\n<h1>%s</h1>\n""" % v', "w"),
    ("a.py", '@app.post("/v")\nasync def bild_pruefen(auftrag: Auftrag):\n    return requests.get(auftrag.bild_url)', "w"),
    ("a.js", 'const { datei } = req.body;\nconst befehl = `convert ${datei} x.png`;\nexec(befehl, fertig);', "w"),
    ("a.js", 'const { stadt } = req.query;\nif (stadt) sql += ` AND stadt = \'${stadt}\'`;', "w"),
    ("a.js", 'const w = ZIELE.has(req.query.next) ? req.query.next : "/";\nres.redirect(w);', "-"),
    ("a.py", '@app.get("/p")\ndef p(datei: str):\n    ziel = (ABLAGE / datei).resolve()\n    if not ziel.is_relative_to(ABLAGE):\n        raise X', "-"),
    ("a.php", "<b><?= $e['name'] ?></b>", "w"),
    ("a.php", "<b><?= htmlspecialchars($e['name']) ?></b>", "-"),
    ("a.php", "$a = $_GET['a'];\n$sql = \"SELECT t FROM b\n  WHERE autor LIKE '%$a%'\";", "w"),
]


@pytest.mark.parametrize("pfad, text, soll", FAELLE)
def test_fall(pfad, text, soll):
    zeilen, f = text.split("\n"), []
    for z in zeilen:
        pruefe_sicherheit.zeile_pruefen(pfad, z, f)
    pruefe_sicherheit.verschluckt_pruefen(pfad, zeilen, f, zeilen)
    stufe = "f" if any(s == "f" for s, _ in f) else "w" if f else "-"
    assert stufe == soll, f


def test_nur_neue_zeilen_melden():
    alt = ['d = request.args.get("d")', "return open(d)", "x = 1"]
    f = []
    pruefe_sicherheit.verschluckt_pruefen("a.py", ["x = 1"], f, alt)
    assert f == []


def test_bleibt_schnell():
    start = time.monotonic()
    for pfad, zeile in (("a.js", "const a = req.query.a; path.join(b, c);"), ("a.php", "$a = $_GET['a'];"), ("a.py", 'a = request.args.get("a")')):
        pruefe_sicherheit.verschluckt_pruefen(pfad, [zeile] * 4000, [], [zeile] * 4000)
    assert time.monotonic() - start < 20
