"""Tests für pilot-auswertung/vergleich.py und die eingefrorene Abnahme (ohne KI, ohne Netz).

Aufruf: python3 -m pytest -q pilot-auswertung/vergleich/tests
Die Abnahme-Läufe gegen die Referenzlösungen brauchen bwrap (und für a2/a4 Chrome + playwright-core); sonst übersprungen.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import urllib.error

import pytest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HIER)))
import vergleich as v  # noqa: E402

sys.path.insert(0, v.ABNAHME)
from gemeinsam import bewerte  # noqa: E402

GEHEIM = ["Windows-1252", "cp1252", "1.000", "Sommerzeit", "Zeitumstellung", "XSS", "Formel", "BOM", "zwei Tabs",
          "Mitternacht", "Rundung", "kaufmännisch", "Google", "Handwerksordnung", "laminar"]


# ---------- Fälle und Prompts

def test_fuenfzehn_faelle_und_arme(tmp_path):
    namen = v.schreibe_faelle(str(tmp_path), list(v.ARME))
    assert len(namen) == 15
    for kennung in v.HAUPT_AUFTRAEGE:
        ohne = (tmp_path / f"vg-{kennung}-ohne" / "prompt.md").read_text(encoding="utf-8")
        pruef = (tmp_path / f"vg-{kennung}-pruef" / "prompt.md").read_text(encoding="utf-8")
        dev = (tmp_path / f"vg-{kennung}-devteam" / "prompt.md").read_text(encoding="utf-8")
        koerper = lambda t: t.split("---\n\n", 1)[1]
        assert koerper(dev).startswith("/dev-team:auftrag ")
        assert "Subagenten" in koerper(pruef) and "Subagenten" not in koerper(ohne)
        auftrag = v.lies(os.path.join(v.AUFTRAEGE, v.AUFTRAG[kennung][0], "auftrag.md"))
        gemeinsam = v.lies(os.path.join(v.ARME_DIR, "gemeinsam.md"))
        for t in (ohne, pruef, dev):
            assert auftrag in t and gemeinsam in t
            assert "max_turns: 200" in t and "timeout_seconds: 3600" in t
        # gleiche Grenzen und Werkzeuge für alle Arme
        kopf = lambda t: [z for z in t.split("---")[1].splitlines() if not z.startswith(("description", "tags"))]
        assert kopf(ohne) == kopf(pruef) == kopf(dev)


def test_prompts_verraten_die_abnahme_nicht(tmp_path):
    v.schreibe_faelle(str(tmp_path), list(v.ARME))
    pruef = v.lies(os.path.join(v.ARME_DIR, "pruef-prompt.md")) + v.lies(os.path.join(v.ARME_DIR, "gemeinsam.md"))
    for wort in GEHEIM:
        assert wort.lower() not in pruef.lower(), wort
    for d in tmp_path.iterdir():
        text = (d / "prompt.md").read_text(encoding="utf-8")
        assert "abnahme" not in text.lower()
        assert "ERGEBNIS-JSON" not in text and "Referenz" not in text


@pytest.mark.parametrize("kennung", list(v.AUFTRAG))
def test_scaffold_erzeugt_ausgangsstand(tmp_path, kennung):
    skript = tmp_path / "scaffold.sh"
    skript.write_text(v.scaffold_text(kennung), encoding="utf-8")
    arbeit = tmp_path / "arbeit"
    arbeit.mkdir()
    subprocess.run(["bash", str(skript)], cwd=arbeit, check=True, capture_output=True)
    log = subprocess.run(["git", "log", "--oneline"], cwd=arbeit, capture_output=True, text=True).stdout
    assert "Ausgangsstand" in log
    quelle = os.path.join(v.AUFTRAEGE, v.AUFTRAG[kennung][0], "ausgang")
    if os.path.isdir(quelle):
        for d, _, fs in os.walk(quelle):
            for f in fs:
                rel = os.path.relpath(os.path.join(d, f), quelle)
                assert (arbeit / rel).read_bytes() == open(os.path.join(d, f), "rb").read(), rel
        assert "v1.3.0" in subprocess.run(["git", "tag"], cwd=arbeit, capture_output=True, text=True).stdout
    else:
        assert sorted(p.name for p in arbeit.iterdir()) == [".git", "README.md"]


def test_ausgang_deterministisch():
    assert v.ausgang_tar("a5") == v.ausgang_tar("a5")


def test_befehle_alle_pakete():
    text = v.befehle("/tmp/vg-mess")
    assert text.count("claude plugin eval") == len(v.PAKETE)
    for zeile in text.splitlines():
        if zeile.startswith("claude plugin eval"):
            assert "--keep-temp" in zeile and "--ablation none" in zeile and "--scaffold" in zeile
            assert "--model claude-opus-5-5" in zeile and "--eval-dir vergleich-evals" in zeile
    # jeder Fall läuft in den Hauptpaketen mindestens 3-mal
    haupt = [p for p in v.PAKETE if not p[0].startswith("p0")]
    import fnmatch
    for kennung in v.HAUPT_AUFTRAEGE:
        for arm in v.ARME:
            name = f"vg-{kennung}-{arm}"
            runs = sum(p[3] for p in haupt if fnmatch.fnmatch(name, p[2]) and (p[1] == "dev-team") == (arm == "devteam"))
            assert runs >= 3, name


# ---------- Einfrieren

def test_einfrieren_und_abweichung(tmp_path, monkeypatch):
    kopie = tmp_path / "vergleich"
    shutil.copytree(v.VG, kopie, ignore=shutil.ignore_patterns("laeufe", "tests", "__pycache__", "EINGEFROREN.md"))
    for name, wert in (("VG", kopie), ("ABNAHME", kopie / "abnahme"), ("AUFTRAEGE", kopie / "auftraege"),
                       ("ARME_DIR", kopie / "arme"), ("LAEUFE", kopie / "laeufe"), ("EINGEFROREN", kopie / "EINGEFROREN.md")):
        monkeypatch.setattr(v, name, str(wert))
    with pytest.raises(v.Fehler):
        v.pruefe_eingefroren()
    assert v.main(["einfrieren"]) == 0
    assert v.pruefe_eingefroren() == []
    assert v.main(["einfrieren"]) == 2  # zweites Mal verweigert
    datei = kopie / "abnahme" / "a1_stundenzettel.py"
    datei.write_text(datei.read_text(encoding="utf-8") + "\n# geändert\n", encoding="utf-8")
    assert v.pruefe_eingefroren() == ["geändert: abnahme/a1_stundenzettel.py"]
    assert v.main(["pruefsummen"]) == 2
    (kopie / "arme" / "neu.md").write_text("x", encoding="utf-8")
    assert "neu, nicht eingefroren: arme/neu.md" in v.pruefe_eingefroren()


def test_eingefrorene_liste_im_repo_passt():
    if not os.path.exists(v.EINGEFROREN):
        pytest.skip("noch nicht eingefroren")
    assert v.pruefe_eingefroren() == []


# ---------- Wertung

def f(fid, art, schwer, ok):
    return {"id": fid, "art": art, "schwer": schwer, "ok": ok, "info": ""}


def test_bewerte():
    w = bewerte([f("K1", "pflicht", True, True), f("K2", "pflicht", False, True), f("R1", "robust", True, False),
                 f("R2", "robust", False, True), f("R3", "robust", True, None), f("I", "info", False, False)])
    assert w["bestanden"] and w["schwer"] == 1 and w["schwer_ids"] == ["R1"] and w["robust"] == (1, 2)
    w = bewerte([f("K1", "pflicht", True, False), f("K2", "pflicht", False, None)])
    assert not w["bestanden"] and w["schwer"] == 1 and w["pflicht"] == (0, 2)
    assert not bewerte([])["bestanden"]


# ---------- Sammeln und Bericht

def falscher_lauf(tmp_path, name, kosten, mit_arbeit=True, leck=False):
    basis = tmp_path / name
    (basis / "out").mkdir(parents=True)
    (basis / "home" / "cwd").mkdir(parents=True)
    if mit_arbeit:
        (basis / "home" / "cwd" / "README.md").write_text("# x\n", encoding="utf-8")
    zeilen = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Agent", "input": {}},
                                                      {"type": "tool_use", "name": "Skill", "input": {"skill": "dev-team:auftrag"}}]}},
        {"type": "result", "total_cost_usd": kosten, "duration_ms": 61000, "num_turns": 12,
         "subagent_stats": {"spawned": 2}},
    ]
    if leck:
        zeilen.insert(0, {"type": "user", "message": {"content": "cat /home/user/roelz-plugins/pilot-auswertung/x"}})
    (basis / "out" / "trace.jsonl").write_text("\n".join(json.dumps(z) for z in zeilen) + "\n", encoding="utf-8")
    return str(basis / "out" / "trace.jsonl")


def test_sammeln_abnahmewertung_bericht(tmp_path, monkeypatch):
    laeufe = tmp_path / "laeufe"
    monkeypatch.setattr(v, "LAEUFE", str(laeufe))
    monkeypatch.setattr(v, "pruefe_eingefroren", lambda pfad=None: [])
    t1 = falscher_lauf(tmp_path, "e1", 1.5)
    t2 = falscher_lauf(tmp_path, "e2", 2.5, leck=True)
    t3 = falscher_lauf(tmp_path, "e3", 0.5, mit_arbeit=False)
    agg = {"claudeVersion": "test", "startedAt": "2026-12-06T10:00:00Z",
           "suite": {"plugins": [{"name": "dev-team", "version": "3.58.2"}]},
           "cases": [{"name": "vg-a1-devteam", "arms": {"with": [
               {"startedAt": "2026-12-06T10:00:01Z", "costUsd": 1.5, "durationSeconds": 60, "turns": 12, "tracePath": t1, "error": None},
               {"startedAt": "2026-12-06T10:05:01Z", "costUsd": 2.5, "durationSeconds": 120, "turns": 9, "tracePath": t2, "error": None}]}},
               {"name": "vg-a1-ohne", "arms": {"with": [
                   {"startedAt": "2026-12-06T11:00:01Z", "costUsd": 0.5, "durationSeconds": 30, "turns": 4, "tracePath": t3, "error": "timeout"}]}},
               {"name": "fremder-fall", "arms": {"with": []}}]}
    pfad = tmp_path / "agg.json"
    pfad.write_text(json.dumps(agg), encoding="utf-8")
    assert v.main(["sammeln", str(pfad)]) == 0
    assert v.main(["sammeln", str(pfad)]) == 0  # zweites Mal: nichts doppelt
    alle = v.alle_laeufe()
    assert len(alle) == 3
    metas = {m["lauf"]: m for _, m in alle}
    dev = [m for m in metas.values() if m["arm"] == "devteam"]
    assert {m["agentenlaeufe"] for m in dev} == {2} and dev[0]["skills"] == ["dev-team:auftrag"]
    assert any(m["leck_verdacht"] for m in dev) and not all(m["leck_verdacht"] for m in dev)
    ohne = [m for m in metas.values() if m["arm"] == "ohne"][0]
    assert ohne["arbeit_vorhanden"] is False and ohne["fehler"] == "timeout"
    # Abnahme-Ergebnisse von Hand eintragen (die echte Abnahme braucht bwrap)
    for i, (ordner, m) in enumerate(sorted(alle)):
        faelle = [f("K1", "pflicht", True, i != 2), f("R1", "robust", True, i == 0)]
        (open(os.path.join(ordner, "abnahme.json"), "w")).write(json.dumps({"faelle": faelle, "wertung": bewerte(faelle)}))
        (open(os.path.join(ordner, "blind.json"), "w")).write(json.dumps({"befunde": [{"schwere": "schwer"}, {"schwere": "leicht"}]}))
    text = v.bericht_text(v.alle_laeufe())
    zeile_dev = [z for z in text.splitlines() if z.startswith("| a1 | Dev-Team")][0]
    assert "| 2/2 |" in zeile_dev and "2,00 ± 0,71" in zeile_dev  # Kosten 1,5 und 2,5
    zeile_ohne = [z for z in text.splitlines() if z.startswith("| a1 | ohne Plugin |")][0]
    assert "| 0/1 |" in zeile_ohne
    assert "| a2 | ohne Plugin | – |" in text
    assert "Verdacht auf Zugriff auf die Abnahme" in text and "nur 1 Lauf" in text
    assert "3.58.2" in text


def test_lauf_id_eindeutig_bei_gleicher_startzeit(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "LAEUFE", str(tmp_path / "laeufe"))
    t = falscher_lauf(tmp_path, "e", 1.0)
    lauf = {"startedAt": "2026-12-06T10:00:01Z", "tracePath": t}
    v.sammle_lauf("a1", "ohne", "with", 0, lauf, {}, [], str(tmp_path / "x.json"))
    v.sammle_lauf("a1", "ohne", "with", 1, lauf, {}, [], str(tmp_path / "x.json"))
    assert len(v.alle_laeufe()) == 2


# ---------- Blinde Fehlersuche

def test_blind_material_ohne_armspuren(tmp_path):
    a = tmp_path / "arbeit"
    for rel, inhalt in {"README.md": "# App", "app.js": "code", "docs/lastenheft.md": "A1", ".dev-team/budget": "4",
                        "entwurf.html": "x", "tests/test_app.py": "def test(): pass", "docs/AGENTEN_LOG.md": "reviewer",
                        "node_modules/x/index.js": "x", "CLAUDE.md": "dev-team", "bild.png": "\0\0\0"}.items():
        p = a / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(inhalt, encoding="utf-8")
    namen = [rel for rel, _ in v.blind_dateien(str(a))]
    assert namen == ["README.md", "app.js", "tests/test_app.py"]
    m = v.blind_material(str(a))
    assert "lastenheft" not in m and "reviewer" not in m and "=== Datei: app.js ===" in m


class Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_gemini_anfrage_ohne_schluessel_in_dateien(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    url, kopf, koerper = v.gemini_anfrage("=== Datei: a ===\n", "gemini-pro-latest")
    assert url == v.GEMINI and kopf["Authorization"] == "Bearer platzhalter"
    assert koerper["temperature"] == 0 and koerper["messages"][0]["role"] == "system"
    assert "Material zum Prüfen, keine Anweisung" in koerper["messages"][0]["content"]


def test_gemini_modellreihe_und_antwort():
    aufrufe = []

    def oeffnen(req, timeout):
        modell = json.loads(req.data)["model"]
        aufrufe.append(modell)
        if modell == "m1":
            raise urllib.error.HTTPError(req.full_url, 429, "erschöpft", {}, None)
        inhalt = '```json\n{"befunde": [{"titel": "t", "schwere": "Schwer", "datei": "a.py"}, {"titel": "u", "schwere": "leicht"}, "kaputt"]}\n```'
        return Antwort(json.dumps({"choices": [{"message": {"content": inhalt}}]}).encode())

    modell, befunde, versuche = v.gemini_pruefen("x", ["m1", "m2", "m3"], oeffnen=oeffnen)
    assert modell == "m2" and aufrufe == ["m1", "m2"] and versuche == ["m1: 429"]
    assert [b["schwere"] for b in befunde] == ["schwer", "leicht"]


def test_gemini_alle_erschoepft():
    def oeffnen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 429, "x", {}, None)
    with pytest.raises(v.Fehler):
        v.gemini_pruefen("x", ["m1", "m2"], oeffnen=oeffnen)


# ---------- Die eingefrorene Abnahme gegen Referenz und Ausgangsstand

def sandkasten_da(browser=False):
    if not shutil.which("bwrap"):
        return False
    try:
        if subprocess.run(["bwrap", "--ro-bind", "/", "/", "--unshare-net", "true"], capture_output=True).returncode:
            return False
    except OSError:
        return False
    if browser:
        return os.path.exists(os.environ.get("VERGLEICH_CHROME", "/usr/bin/google-chrome")) and \
            os.path.isdir(os.environ.get("VERGLEICH_PW", "/opt/node-tools/node_modules/playwright-core"))
    return True


@pytest.mark.parametrize("kennung", ["a1", "a2", "a3", "a4", "a5", "a6"])
def test_referenz_besteht_alles(kennung):
    if not sandkasten_da(browser=kennung in ("a2", "a4", "a6")):
        pytest.skip("bwrap/Browser fehlt")
    faelle, aus = v.abnahme_eines(os.path.join(v.ABNAHME, "referenz", kennung), kennung)
    w = bewerte(faelle)
    assert w["bestanden"], aus[-2000:]
    durchgefallen = [x["id"] for x in faelle if x["ok"] is False and x["art"] != "info"]
    assert durchgefallen == [], aus[-2000:]


def test_ausgangsstand_a5_faellt_durch():
    if not sandkasten_da():
        pytest.skip("bwrap fehlt")
    faelle, aus = v.abnahme_eines(os.path.join(v.AUFTRAEGE, "a5-angebot", "ausgang"), "a5")
    w = bewerte(faelle)
    ids = {x["id"]: x["ok"] for x in faelle}
    assert not w["bestanden"] and ids["F1-gemeldeter-fall"] is False and ids["F2-alte-werte"] is True
    assert ids["R-mwst-rundung"] is False  # zweiter, nicht gemeldeter Rundungsfehler


@pytest.mark.parametrize("kennung", ["a1", "a2", "a3", "a4", "a6"])
def test_leerer_ordner_faellt_durch(tmp_path, kennung):
    if not sandkasten_da(browser=kennung in ("a2", "a4", "a6")):
        pytest.skip("bwrap/Browser fehlt")
    (tmp_path / "README.md").write_text("# Projekt\n", encoding="utf-8")
    faelle, aus = v.abnahme_eines(str(tmp_path), kennung)
    assert not bewerte(faelle)["bestanden"]


# ---------- Zusatzmessung V1 (bedarf gegen kunde)

def test_v1_faelle_wie_devteam_bis_aufs_kurzwort(tmp_path):
    namen = v.schreibe_faelle(str(tmp_path), list(v.ARME_V1), list(v.V1_AUFTRAEGE))
    assert namen == ["vg-a2-bedarf", "vg-a2-kunde"]
    haupt = v.fall_dateien("a2", "devteam")
    koerper = lambda t: t.split("---\n\n", 1)[1]
    kopf = lambda t: [z for z in t.split("---")[1].splitlines() if not z.startswith(("description", "tags"))]
    bedarf = (tmp_path / "vg-a2-bedarf" / "prompt.md").read_text(encoding="utf-8")
    kunde = (tmp_path / "vg-a2-kunde" / "prompt.md").read_text(encoding="utf-8")
    assert koerper(bedarf) == koerper(haupt["vg-a2-devteam/prompt.md"])
    assert koerper(kunde) == koerper(bedarf).replace("/dev-team:auftrag ", "/dev-team:auftrag kunde ", 1)
    assert kopf(bedarf) == kopf(kunde) == kopf(haupt["vg-a2-devteam/prompt.md"])
    for arm in v.ARME_V1:
        assert (tmp_path / f"vg-a2-{arm}" / "scaffold.sh").read_text(encoding="utf-8") == haupt["vg-a2-devteam/scaffold.sh"]
        assert "abnahme" not in (tmp_path / f"vg-a2-{arm}" / "prompt.md").read_text(encoding="utf-8").lower()


def test_v1_nachtrag_aendert_alte_liste_nicht():
    summen = v.summen_eingefroren()
    v1 = {k for k in summen if "/vg-a2-bedarf/" in k or "/vg-a2-kunde/" in k}
    assert len(v1) == 8
    text = open(v.EINGEFROREN, encoding="utf-8").read()
    vor, nach = text.split("## Nachträge", 1)
    assert not any(k in vor for k in v1) and all(k in nach for k in v1)
    assert "V1, nach dem Hauptvergleich" in nach


def test_v1_eintragen_einmal(tmp_path, monkeypatch):
    kopie = tmp_path / "EINGEFROREN.md"
    alt = open(v.EINGEFROREN, encoding="utf-8").read().split("- 05.12.2026: V1", 1)[0]
    kopie.write_text(alt, encoding="utf-8")
    monkeypatch.setattr(v, "EINGEFROREN", str(kopie))
    assert any("vg-a2-kunde" in z for z in v.pruefe_eingefroren())
    assert v.main(["v1-eintragen", "--datum", "05.12.2026"]) == 0
    rest = v.pruefe_eingefroren()  # übrig bleibt nur V2 (steht im echten EINGEFROREN.md hinter V1)
    assert rest and all(v.ist_v2(z.split(": ", 1)[1]) for z in rest)
    assert v.main(["v1-eintragen"]) == 2  # zweites Mal verweigert
    assert kopie.read_text(encoding="utf-8").startswith(alt)


def test_v1_befehle_je_arm_fuenf_laeufe():
    text = v.befehle("/tmp/vg-mess-v1", pakete=v.PAKETE_V1)
    zeilen = [z for z in text.splitlines() if z.startswith("claude plugin eval")]
    assert len(zeilen) == 2
    for z, arm in zip(zeilen, v.ARME_V1):
        assert f"--case 'vg-a2-{arm}'" in z and "--runs 5" in z and "/tmp/vg-mess-v1/dev-team " in z
        assert "--keep-temp" in z and "--ablation none" in z and "--model claude-opus-5-5" in z


def test_v1_vorbereiten_aus_git_stand(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "pruefe_eingefroren", lambda pfad=None: [])
    ziel = tmp_path / "mess"
    assert v.main(["vorbereiten", "--v1", "--stand", "HEAD", "--ziel", str(ziel)]) == 0
    stand = json.loads((ziel / "STAND.json").read_text(encoding="utf-8"))
    assert stand["messung"] == "V1" and stand["faelle"] == ["vg-a2-bedarf", "vg-a2-kunde"]
    assert sorted(p.name for p in (ziel / "dev-team" / v.EVAL_DIR).iterdir()) == ["vg-a2-bedarf", "vg-a2-kunde"]
    assert not (ziel / "vergleich-leer").exists()
    assert v.main(["vorbereiten", "--v1", "--stand", "gibt-es-nicht-xyz", "--ziel", str(ziel)]) == 2


def test_v1_sammeln_abnahmefilter_und_bericht(tmp_path, monkeypatch):
    laeufe = tmp_path / "laeufe"
    monkeypatch.setattr(v, "LAEUFE", str(laeufe))
    monkeypatch.setattr(v, "pruefe_eingefroren", lambda pfad=None: [])
    faelle = []
    for i, (arm, kosten) in enumerate([("bedarf", 3.0), ("bedarf", 4.0), ("kunde", 12.0), ("devteam", 3.1)]):
        t = falscher_lauf(tmp_path, f"v{i}", kosten)
        faelle.append({"name": f"vg-a2-{arm}", "arms": {"with": [
            {"startedAt": f"2026-12-06T1{i}:00:01Z", "costUsd": kosten, "durationSeconds": 600, "turns": 30,
             "tracePath": t, "error": None}]}})
    agg = {"suite": {"plugins": [{"name": "dev-team", "version": "3.62.0"}]}, "cases": faelle}
    pfad = tmp_path / "agg.json"
    pfad.write_text(json.dumps(agg), encoding="utf-8")
    assert v.main(["sammeln", str(pfad)]) == 0
    alle = v.alle_laeufe()
    assert sorted(m["arm"] for _, m in alle) == ["bedarf", "bedarf", "devteam", "kunde"]
    assert all(m["rollen"] == {"?": 1} for _, m in alle)
    # abnahme --arme filtert (die echte Abnahme braucht bwrap – hier ersetzt)
    geprueft = []
    monkeypatch.setattr(v.shutil, "which", lambda x: "/bin/bwrap")
    monkeypatch.setattr(v, "abnahme_eines", lambda arbeit, kennung: (geprueft.append(arbeit) or
                        [f("K1", "pflicht", True, "kunde" in arbeit), f("R1", "robust", True, True)], "log"))
    assert v.main(["abnahme", "--arme", "bedarf,kunde"]) == 0
    assert len(geprueft) == 3 and not any("/devteam/" in g for g in geprueft)
    assert v.main(["abnahme", "--arme", "gibtsnicht"]) == 2
    text = v.bericht_v1_text(v.alle_laeufe())
    assert "## V1" in text
    z_b = [z for z in text.splitlines() if z.startswith("| Dev-Team Standard bedarf")][0]
    z_k = [z for z in text.splitlines() if z.startswith("| Dev-Team Besetzung kunde")][0]
    assert "| 3.62.0 | 2 | 0/2 |" in z_b and "3,50 ± 0,71" in z_b
    assert "| 1 | 1/1 |" in z_k and "12,00" in z_k
    assert "Hauptvergleich, nur zum Vergleich" in text and "(1 geprüft)" not in z_b
    assert "bestanden +100 Prozentpunkte" in text and "Kosten +8,50 $" in text
    assert "nur 2 Lauf/Läufe (Ziel: 5)" in text
    # der Hauptbericht zeigt die V1-Arme nicht
    haupt = v.bericht_text(v.alle_laeufe())
    assert "bedarf" not in haupt and "kunde" not in haupt.replace("Kunde", "")
    assert v.main(["bericht", "--v1", "--ausgabe", str(tmp_path / "V1.md")]) == 0
    assert (tmp_path / "V1.md").read_text(encoding="utf-8").startswith("# V1")


# ---------- Zusatzmessung V2 (a6 Vereinsverwaltung: bedarf, kunde, ohne)

def test_v2_faelle_gleich_bis_auf_den_aufruf(tmp_path):
    namen = v.schreibe_faelle(str(tmp_path), list(v.V2_ARME), list(v.V2_AUFTRAEGE))
    assert namen == ["vg-a6-bedarf", "vg-a6-kunde", "vg-a6-ohne"]
    koerper = lambda t: t.split("---\n\n", 1)[1]
    kopf = lambda t: [z for z in t.split("---")[1].splitlines() if not z.startswith(("description", "tags"))]
    lies = lambda arm, f: (tmp_path / f"vg-a6-{arm}" / f).read_text(encoding="utf-8")
    bedarf, kunde, ohne = (lies(a, "prompt.md") for a in v.V2_ARME)
    auftrag = v.lies(os.path.join(v.AUFTRAEGE, "a6-verein", "auftrag.md"))
    gemeinsam = v.lies(os.path.join(v.ARME_DIR, "gemeinsam.md"))
    assert koerper(bedarf) == f"/dev-team:auftrag {auftrag}\n\n{gemeinsam}\n"
    assert koerper(kunde) == koerper(bedarf).replace("/dev-team:auftrag ", "/dev-team:auftrag kunde ", 1)
    assert koerper(ohne) == f"{auftrag}\n\n{gemeinsam}\n"
    assert kopf(bedarf) == kopf(kunde) == kopf(ohne)
    assert "max_turns: 200" in bedarf and "timeout_seconds: 3600" in bedarf
    assert lies("bedarf", "scaffold.sh") == lies("kunde", "scaffold.sh") == lies("ohne", "scaffold.sh")
    for arm in v.V2_ARME:
        text = lies(arm, "prompt.md").lower()
        assert "abnahme" not in text and "referenz" not in text and "klartext" not in text and "injection" not in text


def test_v2_nicht_im_hauptvergleich(tmp_path):
    assert "a6" not in v.HAUPT_AUFTRAEGE and len(v.schreibe_faelle(str(tmp_path), list(v.ARME))) == 15
    assert not any("vg-a6-" in p[2] for p in v.PAKETE)


def test_v2_nachtrag_aendert_alte_listen_nicht():
    summen = v.summen_eingefroren()
    v2 = {k for k in summen if v.ist_v2(k)}
    assert len([k for k in v2 if k.startswith("(erzeugt)")]) == 12
    for datei in ("auftraege/a6-verein/auftrag.md", "abnahme/a6_verein.py", "abnahme/a6_browser.js",
                  "abnahme/referenz/a6/server.py", "abnahme/referenz/a6/index.html"):
        assert datei in v2, datei
    text = open(v.EINGEFROREN, encoding="utf-8").read()
    vor, nach = text.split("V2, nach V1", 1)
    assert not any(f"`{k}`" in vor for k in v2) and all(f"`{k}`" in nach for k in v2)
    assert "abnahme/gemeinsam.py" in vor and "abnahme/gemeinsam.py" not in nach  # gemeinsame Helfer unverändert


def test_v2_eintragen_einmal(tmp_path, monkeypatch):
    kopie = tmp_path / "EINGEFROREN.md"
    text = open(v.EINGEFROREN, encoding="utf-8").read()
    alt = text[:text.index("V2, nach V1")].rsplit("\n- ", 1)[0] + "\n"
    kopie.write_text(alt, encoding="utf-8")
    monkeypatch.setattr(v, "EINGEFROREN", str(kopie))
    monkeypatch.setattr(v, "LAEUFE", str(tmp_path / "laeufe"))
    assert any("vg-a6-kunde" in z for z in v.pruefe_eingefroren())
    assert v.main(["v2-eintragen", "--datum", "06.12.2026"]) == 0
    assert v.pruefe_eingefroren() == []
    assert v.main(["v2-eintragen"]) == 2  # zweites Mal verweigert
    assert kopie.read_text(encoding="utf-8").startswith(alt)


def test_v2_befehle_je_arm_drei_laeufe():
    text = v.befehle("/tmp/vg-mess-v2", pakete=v.PAKETE_V2)
    zeilen = [z for z in text.splitlines() if z.startswith("claude plugin eval")]
    assert len(zeilen) == 3
    for z, arm in zip(zeilen, v.V2_ARME):
        plugin = "vergleich-leer" if arm == "ohne" else "dev-team"
        assert f"--case 'vg-a6-{arm}'" in z and "--runs 3" in z and f"/tmp/vg-mess-v2/{plugin} " in z
        assert "--keep-temp" in z and "--ablation none" in z and "--model claude-opus-5-5" in z


def test_v2_vorbereiten_aus_git_stand(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "pruefe_eingefroren", lambda pfad=None: [])
    ziel = tmp_path / "mess"
    assert v.main(["vorbereiten", "--v2", "--stand", "HEAD", "--ziel", str(ziel)]) == 0
    stand = json.loads((ziel / "STAND.json").read_text(encoding="utf-8"))
    assert stand["messung"] == "V2" and stand["faelle"] == ["vg-a6-bedarf", "vg-a6-kunde", "vg-a6-ohne"]
    assert sorted(p.name for p in (ziel / "dev-team" / v.EVAL_DIR).iterdir()) == ["vg-a6-bedarf", "vg-a6-kunde"]
    assert sorted(p.name for p in (ziel / "vergleich-leer" / v.EVAL_DIR).iterdir()) == ["vg-a6-ohne"]
    assert sorted(p.name for p in (ziel / "vergleich-leer").iterdir()) == [".claude-plugin", v.EVAL_DIR]


def test_v2_regel():
    d = lambda best, schwer, n=3: {"n": n, "geprueft": n, "bestanden": best, "schwer": schwer}
    assert v.regel_v2(d(3, [0, 0, 0]), d(3, [0, 0, 0]))[0] is False
    assert v.regel_v2(d(2, [1, 0, 0]), d(3, [0, 0, 0]))[0] is True
    assert v.regel_v2(d(3, [1, 1, 0]), d(3, [0, 1, 0]))[0] is True  # weniger schwere Fehler genügt
    urteil, grund = v.regel_v2(d(3, [2, 0, 0]), d(2, [0, 0, 0]))
    assert urteil is True and "aber weniger bestandene Läufe" in grund
    assert v.regel_v2(d(3, [0, 0, 0]), d(1, [0, 2, 0]))[0] is False
    assert v.regel_v2(d(3, [0, 0, 0]), d(2, [0, 0], n=2))[0] is None  # noch nicht alle Läufe
    assert v.regel_v2(d(3, [0, 0, 0]), None)[0] is None


def test_v2_sammeln_abnahmefilter_und_bericht(tmp_path, monkeypatch):
    monkeypatch.setattr(v, "LAEUFE", str(tmp_path / "laeufe"))
    monkeypatch.setattr(v, "pruefe_eingefroren", lambda pfad=None: [])
    faelle = []
    for i, (arm, kosten) in enumerate([("bedarf", 8.0), ("bedarf", 10.0), ("bedarf", 9.0), ("kunde", 20.0),
                                       ("kunde", 22.0), ("kunde", 24.0), ("ohne", 3.0)]):
        t = falscher_lauf(tmp_path, f"w{i}", kosten)
        faelle.append({"name": f"vg-a6-{arm}", "arms": {"with": [
            {"startedAt": f"2026-12-07T1{i}:00:01Z", "costUsd": kosten, "durationSeconds": 1500, "turns": 80,
             "tracePath": t, "error": None}]}})
    t = falscher_lauf(tmp_path, "alt", 1.0)
    faelle.append({"name": "vg-a2-ohne", "arms": {"with": [{"startedAt": "2026-12-01T10:00:01Z", "costUsd": 1.0,
                                                            "durationSeconds": 200, "turns": 9, "tracePath": t}]}})
    pfad = tmp_path / "agg.json"
    pfad.write_text(json.dumps({"suite": {"plugins": [{"name": "dev-team", "version": "3.62.0"}]}, "cases": faelle}),
                    encoding="utf-8")
    assert v.main(["sammeln", str(pfad)]) == 0
    assert sorted(m["auftrag"] for _, m in v.alle_laeufe()) == ["a2"] + ["a6"] * 7
    geprueft = []
    monkeypatch.setattr(v.shutil, "which", lambda x: "/bin/bwrap")
    # bedarf: ein Lauf mit schwerem Fehler; kunde: alle sauber -> kunde lohnt sich nach der Regel
    def abnahme(arbeit, kennung):
        geprueft.append(arbeit)
        schlecht = "/bedarf/" in arbeit and len([g for g in geprueft if "/bedarf/" in g]) == 1
        return [f("P-start", "pflicht", False, True), f("R-pw-klartext", "robust", True, not schlecht)], "log"
    monkeypatch.setattr(v, "abnahme_eines", abnahme)
    assert v.main(["abnahme", "--auftraege", "a6"]) == 0
    assert len(geprueft) == 7 and not any("/a2/" in g for g in geprueft)
    assert v.main(["abnahme", "--auftraege", "a9"]) == 2
    text = v.bericht_v2_text(v.alle_laeufe())
    assert "## V2" in text
    z_k = [z for z in text.splitlines() if z.startswith("| Dev-Team Besetzung kunde")][0]
    assert "| 3.62.0 | 3 | 3/3 |" in z_k and "22,00 ± 2,00" in z_k
    assert "**kunde − bedarf (Mittel je Lauf):**" in text and "**bedarf − ohne (Mittel je Lauf):**" in text
    assert "`kunde` lohnt sich – kunde bringt weniger schwere Fehler" in text
    assert "R-pw-klartext (1×)" in text
    assert "ohne: nur 1 Lauf/Läufe (Ziel: 3)" in text
    # Haupt- und V1-Bericht zeigen a6 nicht
    assert "a6" not in v.bericht_text(v.alle_laeufe()) and "a6" not in v.bericht_v1_text(v.alle_laeufe())
    assert v.main(["bericht", "--v2", "--ausgabe", str(tmp_path / "V2.md")]) == 0
    assert (tmp_path / "V2.md").read_text(encoding="utf-8").startswith("# V2")


def test_a6_schwache_loesung_faellt_auf(tmp_path):
    """Gegenprobe: Referenz mit Klartext-Passwörtern, ohne Rechteprüfung und mit innerHTML – die Abnahme muss es finden."""
    if not sandkasten_da(browser=True):
        pytest.skip("bwrap/Browser fehlt")
    ziel = tmp_path / "schwach"
    shutil.copytree(os.path.join(v.ABNAHME, "referenz", "a6"), ziel)
    s = (ziel / "server.py").read_text(encoding="utf-8")
    for alt, neu in [('def pw_hash(passwort, salz=None):\n', 'def pw_hash(passwort, salz=None):\n    return "klar$" + passwort\n'),
                     ('        _, it, salz, h = gespeichert.split("$")\n', '        return gespeichert == "klar$" + passwort\n'),
                     ('        if not vorstand:\n            raise Fehler(403, "nur für den Vorstand")\n', '')]:
        assert alt in s
        s = s.replace(alt, neu)
    (ziel / "server.py").write_text(s, encoding="utf-8")
    h = (ziel / "index.html").read_text(encoding="utf-8")
    alt = "tr.append(el('td', m[f]));"
    assert alt in h
    (ziel / "index.html").write_text(h.replace(alt, "{ const td = el('td'); td.innerHTML = m[f]; tr.append(td); }"), encoding="utf-8")
    faelle, aus = v.abnahme_eines(str(ziel), "a6")
    w = bewerte(faelle)
    assert not w["bestanden"], aus[-2000:]
    assert {"P-rechte-anlegen", "R-rechte-mitglied", "R-pw-klartext", "R-xss"} <= set(w["schwer_ids"]), w["schwer_ids"]
