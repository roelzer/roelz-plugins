"""Tests für scripts/repo_anlegen.py (ohne Netz: gh wird ersetzt)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import repo_anlegen as ra  # noqa: E402

WORKFLOW = os.path.join(os.path.dirname(__file__), "..", "..", "..", ".github", "workflows", "repo-anlegen.yml")


def test_namen():
    for gut in ["mein-projekt", "Projekt_2", "a", "x.y"]:
        assert ra.name_gueltig(gut), gut
    for schlecht in ["", "-start", ".versteckt", "mit leerzeichen", "a/b", "x" * 101, "ende.git", "ä", "a;rm", "abc\n", "ok\n;;bad"]:
        assert not ra.name_gueltig(schlecht), schlecht


def test_ungueltiger_name_startet_nichts(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(ra, "gh", lambda *a, **k: aufrufe.append(a) or ({}, ""))
    assert ra.main(["a/b"]) == 2
    assert aufrufe == []


def test_lauf_finden_nimmt_neuesten_passenden():
    laeufe = [
        {"id": 1, "display_title": "Repo anlegen: x", "created_at": "2026-12-16T09:00:00Z"},
        {"id": 2, "display_title": "Repo anlegen: x", "created_at": "2026-12-16T10:00:05Z"},
        {"id": 3, "display_title": "Repo anlegen: y", "created_at": "2026-12-16T10:00:09Z"},
    ]
    assert ra.lauf_finden(laeufe, "x", "2026-12-16T10:00:00Z")["id"] == 2
    assert ra.lauf_finden(laeufe, "x", "2026-12-16T11:00:00Z") is None
    # gleichnamiger Lauf, der schon vor dem Start da war, zählt nicht
    assert ra.lauf_finden(laeufe, "x", "2026-12-16T10:00:00Z", alte_ids={2}) is None


def test_gruende():
    assert ra.grund_einordnen(["Geheimnis REPO_ANLEGEN_TOKEN fehlt – …"])[0] == 3
    assert ra.grund_einordnen(["Repo roelzer/x gibt es schon – nichts geändert."])[0] == 4
    assert ra.grund_einordnen(["Bad credentials"])[0] == 3
    assert ra.grund_einordnen(["irgendwas"])[0] == 1


def test_ablauf_erfolg(monkeypatch):
    monkeypatch.setattr(ra.time, "sleep", lambda s: None)
    gestartet = []

    def gh(*args, **k):
        if "-X" in args:
            assert any(a == "inputs[name]=neu" for a in args)
            gestartet.append(1)
            return {}, ""
        if not gestartet:
            return {"workflow_runs": []}, ""
        return {"workflow_runs": [{"id": 9, "display_title": "Repo anlegen: neu", "created_at": "2999-01-01T00:00:00Z",
                                   "status": "completed", "conclusion": "success"}]}, ""
    monkeypatch.setattr(ra, "gh", gh)
    assert ra.main(["neu", "--ueber-workflow", "--warten", "5"]) == 0


def test_workflow_nicht_erreichbar(monkeypatch):
    monkeypatch.setattr(ra, "gh", lambda *a, **k: (None, "HTTP 403"))
    assert ra.main(["neu", "--ueber-workflow"]) == 5


def test_workflow_grenzen():
    text = open(WORKFLOW, encoding="utf-8").read()
    assert "private=true" in text
    assert "=~" in text  # ganze Eingabe prüfen, nicht zeilenweise wie grep
    assert "environment: repo-anlegen" in text
    # Eingaben nur über env, nie direkt ins Skript (Einschleusen von Befehlen)
    lauf = text.split("run: |", 1)[1]
    assert "${{" not in lauf
    for verboten in ["DELETE", "-X PATCH", "-X PUT"]:
        assert verboten not in text


def _lauf_gh(lauf, notizen):
    def gh(*args, **k):
        if "-X" in args:
            return {}, ""
        pfad = args[1]
        if pfad.endswith("/jobs"):
            return {"jobs": [{"id": 7}]}, ""
        if pfad.endswith("/annotations"):
            return [{"message": n} for n in notizen], ""
        return {"workflow_runs": [lauf] if gh.gestartet else []}, ""
    gh.gestartet = False
    return gh


def test_fehlerpfad_schluessel_fehlt(monkeypatch):
    monkeypatch.setattr(ra.time, "sleep", lambda s: None)
    lauf = {"id": 9, "display_title": "Repo anlegen: neu", "created_at": "2999-01-01T00:00:00Z",
            "status": "completed", "conclusion": "failure"}
    gh = _lauf_gh(lauf, ["Geheimnis REPO_ANLEGEN_TOKEN fehlt – Simon muss es einmal eintragen"])
    original = gh

    def mit_start(*args, **k):
        if "-X" in args:
            original.gestartet = True
        return original(*args, **k)
    monkeypatch.setattr(ra, "gh", mit_start)
    assert ra.main(["neu", "--ueber-workflow", "--warten", "5"]) == 3


def test_zeitablauf(monkeypatch):
    uhr = iter(range(0, 10000, 10))
    monkeypatch.setattr(ra.time, "time", lambda: next(uhr))
    monkeypatch.setattr(ra.time, "sleep", lambda s: None)
    monkeypatch.setattr(ra, "gh", lambda *a, **k: ({"workflow_runs": []}, ""))
    assert ra.main(["neu", "--ueber-workflow", "--warten", "30"]) == 1


def _direkt(monkeypatch, antwort):
    aufrufe = []
    monkeypatch.setattr(ra.time, "sleep", lambda s: (_ for _ in ()).throw(AssertionError("direkter Weg wartet nicht")))
    monkeypatch.setattr(ra, "gh", lambda *a, **k: aufrufe.append(a) or antwort)
    return aufrufe


def test_direkt_ist_standard_und_immer_privat(monkeypatch, capsys):
    aufrufe = _direkt(monkeypatch, ({"full_name": "roelzer/neu", "private": True}, ""))
    assert ra.main(["neu"]) == 0
    assert aufrufe == [("api", "-X", "POST", "user/repos", "-f", "name=neu", "-F", "private=true")]
    assert "Angelegt: roelzer/neu" in capsys.readouterr().out


def test_direkt_startet_nie_den_workflow(monkeypatch):
    aufrufe = _direkt(monkeypatch, (None, "gh: not permitted (HTTP 403)"))
    assert ra.main(["neu"]) == 3
    assert len(aufrufe) == 1 and not any("dispatches" in teil for teil in aufrufe[0])


def test_direkt_fehler(monkeypatch):
    for fehler, code in [("name already exists on this account (HTTP 422)", 4), ("No linked GitHub account", 3),
                         ("Bad credentials (HTTP 401)", 3), ("Command timed out after 30 seconds", 1),
                         ("Server Error (HTTP 502)", 1),
                         ("To get started with GitHub CLI, please run:  gh auth login", 3),
                         ('Post "https://api.github.com/user/repos": unexpected EOF', 1), ("No such file or directory: 'gh'", 5)]:
        _direkt(monkeypatch, (None, fehler))
        assert ra.main(["neu"]) == code, fehler


def test_direkt_falscher_besitzer_oder_oeffentlich_ist_kein_erfolg(monkeypatch):
    for daten in [{"full_name": "fremd/neu", "private": True}, {"full_name": "roelzer/neu", "private": False}, {}, "text"]:
        _direkt(monkeypatch, (daten, ""))
        assert ra.main(["neu"]) == 1, daten


def test_workflow_schalter_ohne_workflow_wird_gemeldet(monkeypatch, capsys):
    _direkt(monkeypatch, ({"full_name": "roelzer/neu", "private": True}, ""))
    assert ra.main(["neu", "--beschreibung", "x"]) == 0
    assert "--ueber-workflow" in capsys.readouterr().out


def test_trocken_ruft_nichts_auf(monkeypatch):
    aufrufe = _direkt(monkeypatch, ({}, ""))
    assert ra.main(["neu", "--trocken"]) == 0
    assert ra.main(["neu", "--ueber-workflow", "--trocken"]) == 0
    assert aufrufe == []
