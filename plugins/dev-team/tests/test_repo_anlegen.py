"""Tests für scripts/repo_anlegen.py (ohne Netz: gh wird ersetzt)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import repo_anlegen as ra  # noqa: E402

WORKFLOW = os.path.join(os.path.dirname(__file__), "..", "..", "..", ".github", "workflows", "repo-anlegen.yml")


def test_namen():
    for gut in ["mein-projekt", "Projekt_2", "a", "x.y"]:
        assert ra.name_gueltig(gut), gut
    for schlecht in ["", "-start", ".versteckt", "mit leerzeichen", "a/b", "x" * 101, "ende.git", "ä", "a;rm"]:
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


def test_gruende():
    assert ra.grund_einordnen(["Geheimnis REPO_ANLEGEN_TOKEN fehlt – …"])[0] == 3
    assert ra.grund_einordnen(["Repo roelzer/x gibt es schon – nichts geändert."])[0] == 4
    assert ra.grund_einordnen(["Bad credentials"])[0] == 3
    assert ra.grund_einordnen(["irgendwas"])[0] == 1


def test_ablauf_erfolg(monkeypatch):
    monkeypatch.setattr(ra.time, "sleep", lambda s: None)

    def gh(*args, **k):
        if "-X" in args:
            assert any(a == "inputs[name]=neu" for a in args)
            return {}, ""
        return {"workflow_runs": [{"id": 9, "display_title": "Repo anlegen: neu", "created_at": "2999-01-01T00:00:00Z",
                                   "status": "completed", "conclusion": "success"}]}, ""
    monkeypatch.setattr(ra, "gh", gh)
    assert ra.main(["neu"]) == 0


def test_workflow_nicht_erreichbar(monkeypatch):
    monkeypatch.setattr(ra, "gh", lambda *a, **k: (None, "HTTP 403"))
    assert ra.main(["neu"]) == 5


def test_workflow_grenzen():
    text = open(WORKFLOW, encoding="utf-8").read()
    assert "private=true" in text
    assert "environment: repo-anlegen" in text
    # Eingaben nur über env, nie direkt ins Skript (Einschleusen von Befehlen)
    lauf = text.split("run: |", 1)[1]
    assert "${{" not in lauf
    for verboten in ["DELETE", "-X PATCH", "-X PUT"]:
        assert verboten not in text
