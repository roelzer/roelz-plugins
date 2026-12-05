"""Tests für scripts/rat.py (Rat im Dev-Team, `/dev-team:rat`): zusammenführen, schalten, prüfen,
neu, Projekt-Datei, sicheres Schreiben. HOME und Arbeitsordner werden auf einen Temp-Ordner
umgeleitet, die echte eigene Datei bleibt unberührt."""

import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys

try:
    import pytest
except ImportError:  # pruefe-plugin.sh nutzt unittest ohne pytest; der Job „Tests (dev-team)“ führt diese Datei mit pytest aus
    import unittest
    raise unittest.SkipTest("pytest fehlt")

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "rat.py")
SPEC = importlib.util.spec_from_file_location("rat", SKRIPT)
rat = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rat)


@pytest.fixture(autouse=True)
def heim(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.chdir(tmp_path)   # kein Git-Ordner → keine Projekt-Datei
    return tmp_path


def eigen_schreiben(daten):
    os.makedirs(os.path.dirname(rat.eigen_pfad()), exist_ok=True)
    with open(rat.eigen_pfad(), "w", encoding="utf-8") as f:
        f.write(daten if isinstance(daten, str) else json.dumps(daten))


def eigen_lesen():
    with open(rat.eigen_pfad(), encoding="utf-8") as f:
        return json.load(f)


def aktive_ids():
    return [m["id"] for m in rat.aktive(rat.laden()[2])]


# ---------- Standard ----------

def test_standard_ist_gueltig():
    standard = rat.lies_json(rat.standard_pfad())
    fehler, hinweise = rat.pruefen(standard, None)
    assert fehler == [] and hinweise == []
    assert aktive_ids() == ["fach", "einfach", "langfrist", "nutzer", "risiko"]
    aus = [m["id"] for m in standard["mitglieder"] if not m["an"]]
    assert aus == ["advocatus", "erste-prinzipien", "aussenseiter", "chancen"]
    assert standard["vorsitz"] == {"modell": "opus"}
    for m in standard["mitglieder"]:
        assert set(m) >= {"id", "name", "blick", "an", "modell"}
        assert 2 <= len(re.findall(r"[.?!](\s|$)", m["blick"])) <= 3, m["id"]


def test_standard_mitglieder_sind_dev_team_agenten():
    """Ein einziger Rat: die fünf Standard-Berater sind die Dev-Team-Agenten aus wissen/rat.md."""
    standard = rat.lies_json(rat.standard_pfad())
    karte = {m["id"]: m.get("agent") for m in standard["mitglieder"]}
    assert karte == {"fach": "fachexperte", "einfach": "pragmatiker", "langfrist": "langfrist-architekt",
                     "nutzer": "produktpruefer", "risiko": "sicherheitspruefer", "advocatus": None,
                     "erste-prinzipien": None, "aussenseiter": None, "chancen": None}
    for agent in filter(None, karte.values()):
        assert os.path.exists(os.path.join(PLUGIN, "agents", agent + ".md")), agent
    with open(os.path.join(PLUGIN, "wissen", "rat.md"), encoding="utf-8") as f:
        regeln = f.read()
    for agent in filter(None, karte.values()):
        assert "`%s`" % agent in regeln, agent


def test_eigene_datei_kann_keinen_agenten_setzen():
    eigen_schreiben({"mitglieder": [{"id": "advocatus", "an": True, "agent": "entwickler"},
                                    {"id": "fach", "agent": "entwickler"}]})
    daten = rat.laden()[2]
    nach_id = {m["id"]: m for m in daten["mitglieder"]}
    assert "agent" not in nach_id["advocatus"]
    assert nach_id["fach"]["agent"] == "fachexperte"


def projekt_anlegen(tmp_path, daten):
    projekt = tmp_path / "projekt"
    (projekt / ".claude").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(projekt)], check=True)
    (projekt / ".claude" / "rat-mitglieder.json").write_text(json.dumps(daten), encoding="utf-8")
    return projekt


def test_projekt_datei_schaltet_mitglied_zu(tmp_path, monkeypatch):
    projekt = projekt_anlegen(tmp_path, {"mitglieder": [{"id": "advocatus", "an": True}]})
    monkeypatch.chdir(projekt)
    assert aktive_ids() == ["fach", "einfach", "langfrist", "nutzer", "risiko", "advocatus"]
    assert not os.path.exists(rat.eigen_pfad()), "Projekt-Datei wird nur gelesen"
    standard = rat.lies_json(rat.standard_pfad())
    fehler, hinweise = rat.pruefen(standard, rat.lies_abweichungen()[1])
    assert fehler == [] and "gerade Zahl" in hinweise[0]


def test_projekt_datei_geht_der_eigenen_vor(tmp_path, monkeypatch):
    eigen_schreiben({"mitglieder": [{"id": "chancen", "an": True}, {"id": "risiko", "an": False}]})
    projekt = projekt_anlegen(tmp_path, {"mitglieder": [{"id": "chancen", "an": False},
                                                        {"id": "jurist", "name": "Jurist", "blick": "Du prüfst das Recht."}]})
    monkeypatch.chdir(projekt)
    assert aktive_ids() == ["fach", "einfach", "langfrist", "nutzer", "jurist"]
    monkeypatch.chdir(tmp_path)
    assert aktive_ids() == ["fach", "einfach", "langfrist", "nutzer", "chancen"]


def test_zeigen_nennt_projekt_datei_und_agenten(tmp_path, monkeypatch, capsys):
    projekt = projekt_anlegen(tmp_path, {"mitglieder": [{"id": "advocatus", "an": True}]})
    monkeypatch.chdir(projekt)
    assert rat.main(["zeigen"]) == 0
    aus = capsys.readouterr().out
    assert "Projekt-Datei (geht vor)" in aus and "Agent fachexperte" in aus
    assert "6 + 1 Vorsitz = 7 Agentenläufe" in aus


def test_kaputte_projekt_datei_meldet_fehler(tmp_path, monkeypatch, capsys):
    projekt = projekt_anlegen(tmp_path, {})
    (projekt / ".claude" / "rat-mitglieder.json").write_text("{kaputt", encoding="utf-8")
    monkeypatch.chdir(projekt)
    assert rat.main(["pruefen"]) == 1


def test_eigene_datei_liegt_unter_home(heim):
    assert rat.eigen_pfad() == os.path.join(str(heim), ".claude", "rat", "mitglieder.json")


# ---------- Zusammenführen ----------

def test_zusammenfuehren_nur_vorhandene_felder():
    standard = rat.lies_json(rat.standard_pfad())
    eigen = {"vorsitz": {"modell": "sonnet"},
             "mitglieder": [{"id": "risiko", "an": False},
                            {"id": "fach", "blick": "Neuer Blick. Zweiter Satz."},
                            {"id": "jurist", "name": "Jurist", "blick": "Recht. Verträge."}]}
    d = rat.zusammenfuehren(standard, eigen)
    nach = {m["id"]: m for m in d["mitglieder"]}
    assert d["vorsitz"]["modell"] == "sonnet"
    assert nach["risiko"]["an"] is False
    assert nach["risiko"]["name"] == "Risiko"              # nicht überschrieben
    assert nach["risiko"]["herkunft"] == "angepasst"
    assert nach["fach"]["blick"] == "Neuer Blick. Zweiter Satz."
    assert nach["fach"]["an"] is True
    assert nach["nutzer"]["herkunft"] == "standard"
    assert nach["jurist"]["herkunft"] == "eigen"
    assert nach["jurist"]["an"] is True and nach["jurist"]["modell"] == ""
    assert [m["id"] for m in d["mitglieder"]][-1] == "jurist"   # eigene hinten
    # Standard selbst bleibt unverändert
    assert rat.lies_json(rat.standard_pfad())["mitglieder"][4]["an"] is True


def test_gleicher_wert_ist_nicht_angepasst():
    standard = rat.lies_json(rat.standard_pfad())
    d = rat.zusammenfuehren(standard, {"mitglieder": [{"id": "fach", "an": True}]})
    assert d["mitglieder"][0]["herkunft"] == "standard"


def test_laden_mit_eigener_datei():
    eigen_schreiben({"mitglieder": [{"id": "chancen", "an": True}, {"id": "nutzer", "an": False}]})
    assert aktive_ids() == ["fach", "einfach", "langfrist", "risiko", "chancen"]


# ---------- Prüfen ----------

def test_weniger_als_drei_aktiv_ist_fehler():
    standard = rat.lies_json(rat.standard_pfad())
    eigen = {"mitglieder": [{"id": i, "an": False} for i in ("fach", "einfach", "langfrist")]}
    fehler, _ = rat.pruefen(standard, eigen)
    assert any("mindestens 3" in f for f in fehler)


def test_gerade_zahl_gibt_hinweis():
    standard = rat.lies_json(rat.standard_pfad())
    fehler, hinweise = rat.pruefen(standard, {"mitglieder": [{"id": "fach", "an": False}]})
    assert fehler == []
    assert any("gerade" in h for h in hinweise)


@pytest.mark.parametrize("eigen, stichwort", [
    ({"mitglieder": [{"id": "fach", "an": "ja"}]}, "true oder false"),
    ({"mitglieder": [{"id": "fach", "modell": "gpt"}]}, "modell"),
    ({"mitglieder": [{"id": "Neu Mitglied", "name": "x", "blick": "y"}]}, "ungültig"),
    ({"mitglieder": [{"id": "neu"}]}, "'name' fehlt"),
    ({"mitglieder": [{"id": "fach", "an": False}, {"id": "fach", "an": True}]}, "doppelt"),
    ({"mitglieder": {"fach": {}}}, "Liste"),
    ({"vorsitz": {"modell": "gross"}}, "Vorsitz"),
])
def test_pruefen_findet_kaputte_eintraege(eigen, stichwort):
    standard = rat.lies_json(rat.standard_pfad())
    fehler, _ = rat.pruefen(standard, eigen)
    assert any(stichwort in f for f in fehler), fehler


def test_pruefen_befehl_bei_kaputtem_json():
    eigen_schreiben("{ kaputt")
    r = subprocess.run([sys.executable, SKRIPT, "pruefen"], capture_output=True, text=True,
                       env={**os.environ})
    assert r.returncode == 1
    assert "Kein gültiges JSON" in r.stderr


def test_pruefen_befehl_ok():
    r = subprocess.run([sys.executable, SKRIPT, "pruefen"], capture_output=True, text=True, env={**os.environ})
    assert r.returncode == 0, r.stderr
    assert "5 Mitglieder aktiv" in r.stdout


# ---------- Schalten ----------

def test_schalten_an_und_aus():
    rat.schalten("advocatus", True)
    assert eigen_lesen() == {"mitglieder": [{"id": "advocatus", "an": True}]}
    assert "advocatus" in aktive_ids()
    rat.schalten("advocatus", False)                 # zurück auf Standard → Eintrag fällt weg
    assert eigen_lesen() == {"mitglieder": []}
    assert "advocatus" not in aktive_ids()


def test_schalten_unter_drei_wird_verweigert():
    rat.schalten("fach", False)
    rat.schalten("einfach", False)
    vorher = eigen_lesen()
    with pytest.raises(rat.Fehler, match="mindestens 3"):
        rat.schalten("langfrist", False)
    assert eigen_lesen() == vorher                   # nichts geschrieben
    assert len(aktive_ids()) == 3


def test_schalten_unbekannte_id():
    with pytest.raises(rat.Fehler, match="Kein Mitglied"):
        rat.schalten("gibtsnicht", True)


def test_schalten_behaelt_fremde_felder():
    eigen_schreiben({"vorsitz": {"modell": "sonnet"}, "mitglieder": [{"id": "fach", "blick": "Eigen. Blick."}]})
    rat.schalten("chancen", True)
    e = eigen_lesen()
    assert e["vorsitz"] == {"modell": "sonnet"}
    assert {"id": "fach", "blick": "Eigen. Blick."} in e["mitglieder"]
    assert {"id": "chancen", "an": True} in e["mitglieder"]


def test_kaputte_eigene_datei_wird_nie_ueberschrieben():
    eigen_schreiben("{ kaputt")
    with pytest.raises(rat.Fehler, match="Kein gültiges JSON"):
        rat.schalten("chancen", True)
    with open(rat.eigen_pfad()) as f:
        assert f.read() == "{ kaputt"


def test_aktiv_setzen():
    rat.aktiv_setzen(["fach", "risiko", "advocatus"])
    assert aktive_ids() == ["fach", "risiko", "advocatus"]
    with pytest.raises(rat.Fehler, match="mindestens 3"):
        rat.aktiv_setzen(["fach", "risiko"])
    with pytest.raises(rat.Fehler, match="Unbekannte"):
        rat.aktiv_setzen(["fach", "risiko", "xyz"])
    assert aktive_ids() == ["fach", "risiko", "advocatus"]


def test_schalten_ueber_befehlszeile():
    r = subprocess.run([sys.executable, SKRIPT, "schalten", "chancen", "an"],
                       capture_output=True, text=True, env={**os.environ})
    assert r.returncode == 0, r.stderr
    assert "Gespeichert" in r.stdout and "gerade Zahl" in r.stdout
    assert "Kosten je Rat: 6 + 1 Vorsitz = 7 Agentenläufe, bei knapper Lage mit Runde 2 13" in r.stdout


# ---------- Neu ----------

def test_neues_mitglied():
    rat.neu("jurist", "Jurist", "Du prüfst Verträge. Du kennst das Recht.", modell="opus")
    nach = {m["id"]: m for m in rat.laden()[2]["mitglieder"]}
    assert nach["jurist"]["an"] is True
    assert nach["jurist"]["modell"] == "opus"
    assert nach["jurist"]["herkunft"] == "eigen"
    # ein eigenes Mitglied lässt sich schalten, ohne dass es verschwindet
    rat.schalten("jurist", False)
    assert {"id": "jurist", "name": "Jurist", "blick": "Du prüfst Verträge. Du kennst das Recht.",
            "an": False, "modell": "opus"} in eigen_lesen()["mitglieder"]


def test_neu_mit_wenig_kontext_ueber_befehlszeile():
    r = subprocess.run([sys.executable, SKRIPT, "neu", "kind", "--name", "Kind", "--blick", "Frag warum. Immer.",
                        "--wenig-kontext", "--aus"], capture_output=True, text=True, env={**os.environ})
    assert r.returncode == 0, r.stderr
    e = eigen_lesen()["mitglieder"][0]
    assert e["kontext"] == "wenig" and e["an"] is False


@pytest.mark.parametrize("mid, name, blick, muster", [
    ("fach", "Fach2", "x", "gibt es schon"),
    ("Mit Leerzeichen", "X", "y", "ungültig"),
    ("leer", "Leer", "  ", "'blick' fehlt"),
])
def test_neu_fehler(mid, name, blick, muster):
    with pytest.raises(rat.Fehler, match=muster):
        rat.neu(mid, name, blick)
    assert not os.path.exists(rat.eigen_pfad())


# ---------- Sicheres Schreiben ----------

def test_schreibe_sicher_legt_ordner_an_und_hinterlaesst_nichts(tmp_path):
    ziel = tmp_path / "a" / "b" / "mitglieder.json"
    rat.schreibe_sicher(str(ziel), {"mitglieder": [{"id": "ä"}]})
    assert json.loads(ziel.read_text(encoding="utf-8")) == {"mitglieder": [{"id": "ä"}]}
    assert os.listdir(ziel.parent) == ["mitglieder.json"]


def test_schreibe_sicher_bei_fehler_bleibt_alte_datei(tmp_path):
    ziel = tmp_path / "mitglieder.json"
    ziel.write_text('{"alt": true}', encoding="utf-8")
    with pytest.raises(TypeError):
        rat.schreibe_sicher(str(ziel), {"kaputt": object()})   # nicht als JSON speicherbar
    assert ziel.read_text(encoding="utf-8") == '{"alt": true}'
    assert os.listdir(tmp_path) == ["mitglieder.json"]


def test_schreibe_sicher_benennt_um(tmp_path, monkeypatch):
    ziel = tmp_path / "mitglieder.json"
    aufrufe = []
    echt = os.replace
    monkeypatch.setattr(rat.os, "replace", lambda a, b: (aufrufe.append((a, b)), echt(a, b)))
    rat.schreibe_sicher(str(ziel), {"x": 1})
    assert len(aufrufe) == 1
    tmp, ende = aufrufe[0]
    assert ende == str(ziel) and os.path.dirname(tmp) == str(tmp_path) and tmp != str(ziel)


# ---------- Protokoll ----------

def test_protokoll_im_projekt(tmp_path):
    projekt = tmp_path / "projekt"
    (projekt / "unter").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(projekt)], check=True)
    pfad = rat.protokoll_datei("Welche Datenbank für Kunden?", str(projekt / "unter"), datetime.date(2026, 12, 2))
    assert pfad == os.path.join(os.path.realpath(projekt), "docs", "rat", "2026-12-02-welche-datenbank-fuer-kunden.md")


def test_protokoll_ohne_projekt(heim, tmp_path):
    ohne = tmp_path / "kein-projekt"
    ohne.mkdir()
    assert rat.protokoll_ordner(str(ohne)) == os.path.join(str(heim), "rat-protokolle")


def test_protokoll_name_kollision(heim, tmp_path):
    ohne = tmp_path / "kein-projekt"
    ohne.mkdir()
    erster = rat.protokoll_datei("Thema", str(ohne), datetime.date(2026, 1, 5))
    os.makedirs(os.path.dirname(erster))
    open(erster, "w").close()
    assert rat.protokoll_datei("Thema", str(ohne), datetime.date(2026, 1, 5)).endswith("2026-01-05-thema-2.md")


# ---------- Oberfläche ----------

def test_oberflaeche_enthaelt_den_aktuellen_standard():
    with open(os.path.join(PLUGIN, "oberflaeche", "rat-einstellungen.html"), encoding="utf-8") as f:
        html = f.read()
    m = re.search(r'<script type="application/json" id="standard">(.*?)</script>', html, re.S)
    assert m, "eingebetteter Standard fehlt"
    assert json.loads(m.group(1)) == rat.lies_json(rat.standard_pfad())
    assert not re.search(r'(src|href)="https?://', html), "keine fremden Server"
