"""Tests für pilot-auswertung/regelkreis.py (ohne KI, ohne Netz).

Aufruf: python3 -m pytest -q pilot-auswertung/vergleich/tests/test_regelkreis.py
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HIER)))
import regelkreis as r  # noqa: E402


def k(n, quote, kosten):
    return {"n": n, "fehlerquote": quote, "kosten": kosten}


def test_zu_wenig_laeufe():
    assert r.urteil(k(2, 0, 1.0), k(3, 0, 1.0))[0] == "zu wenig Läufe"


def test_fehlende_kosten_sind_kein_gruenes_urteil():
    assert r.urteil(k(3, 0, None), k(3, 0, 1.0))[0] == "zu wenig Läufe"
    assert r.kennzahlen([("p1", "devteam", "3.70", None, 0), ("p1", "devteam", "3.70", 1.0, 0)])["kosten"] is None


def test_schwerer_fehler_ist_immer_zu_wenig_pruefung():
    assert r.urteil(k(3, 1 / 3, 1.0), k(3, 0, 1.0))[0] == "zu wenig Prüfung"
    # auch wenn der Vergleich noch schlechter ist: Ziel ist kein schwerer Fehler
    assert r.urteil(k(3, 1 / 3, 1.0), k(3, 1.0, 1.0))[0] == "zu wenig Prüfung"


def test_kostenziel_bei_gleicher_qualitaet_zehn_prozent():
    assert r.urteil(k(3, 0, 1.10), k(3, 0, 1.0))[0] == "passt"
    assert r.urteil(k(3, 0, 1.11), k(3, 0, 1.0))[0] == "zu viel Aufwand"


def test_wer_fehler_verhindert_darf_mehr_kosten():
    assert r.urteil(k(3, 0, 1.5), k(3, 2 / 3, 1.0))[0] == "passt"
    assert r.urteil(k(3, 0, 1.51), k(3, 2 / 3, 1.0))[0] == "zu viel Aufwand"


def test_gesamt_nimmt_das_schlechteste():
    z = [{"urteil": "passt"}, {"urteil": "zu viel Aufwand"}]
    assert r.gesamt(z) == "zu viel Aufwand"
    assert r.gesamt(z + [{"urteil": "zu wenig Prüfung"}]) == "zu wenig Prüfung"
    assert r.gesamt([]) == "zu wenig Läufe"


def test_version_passt_nur_auf_ganze_teile():
    assert r.passt_version("3.69.0", "3.69")
    assert r.passt_version("3.69.1+ohne-tester", "3.69.1+ohne-tester")
    assert not r.passt_version("3.69.1+ohne-tester", "3.69.1")  # Variante mischt sich nicht in den Stand
    assert not r.passt_version("3.690.0", "3.69")


def _lauf(basis, aufgabe, arm, nr, version, kosten, schwer):
    o = basis / aufgabe / arm / str(nr)
    o.mkdir(parents=True)
    plugins = [{"name": "dev-team", "version": version}] if version else []
    (o / "meta.json").write_text(json.dumps({"kosten_usd": kosten, "plugins": plugins}))
    (o / "abnahme.json").write_text(json.dumps({"wertung": {"schwer": schwer}}))


def test_auswerten_aus_laufordnern(tmp_path):
    for i in range(3):
        _lauf(tmp_path, "p1", "devteam", i, "3.70.0", 1.0, 0)
        _lauf(tmp_path, "p1", "devteam", 10 + i, "3.69.0", 1.0, 0)
        _lauf(tmp_path, "p1", "pruef", i, None, 0.8, 0)
    (tmp_path / "p1" / "devteam" / "kaputt").mkdir()
    (tmp_path / "roh").mkdir()
    (tmp_path / "roh" / "lauf.json").write_text("{}")  # Rohdaten neben den Läufen: werden übersprungen  # ohne meta.json: wird übersprungen
    alle = r.laeufe([str(tmp_path)])
    z = r.auswerten(alle, "3.70")
    assert [x["urteil"] for x in z] == ["zu viel Aufwand"]  # +25 % gegen den Prüf-Prompt
    assert r.auswerten(alle, "3.70", gegen="3.69")[0]["urteil"] == "passt"
