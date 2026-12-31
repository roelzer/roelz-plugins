"""Mitgelieferte Geräusche: im Drehbuch genügt der Name, jede Datei hat eine freie Lizenz, der Klang sitzt an der richtigen Stelle."""
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest

np = pytest.importorskip("numpy"); Image = pytest.importorskip("PIL.Image"); pytest.importorskip("scipy")
VIDEO = Path(__file__).resolve().parents[2] / "fach" / "video"
spec = importlib.util.spec_from_file_location("schnitt", VIDEO / "scripts" / "schnitt.py"); schnitt = importlib.util.module_from_spec(spec); spec.loader.exec_module(schnitt)


def test_jede_datei_hat_freie_lizenz_und_steht_im_wissen():
    zeilen = (VIDEO / "geraeusche" / "LIZENZEN.md").read_text(encoding="utf-8").splitlines(); ton = (VIDEO / "wissen" / "ton.md").read_text(encoding="utf-8")
    dateien = sorted((VIDEO / "geraeusche").glob("*.wav")); assert len(dateien) == 7
    for d in dateien:
        assert any(z.startswith(f"| {d.name} |") and z.rstrip().endswith("| CC0 |") for z in zeilen), d.name
        assert f"`{d.stem}`" in ton, d.stem


def test_unbekannter_name_nennt_die_auswahl(tmp_path):
    with pytest.raises(SystemExit) as e:
        schnitt.tondatei(tmp_path, {"geraeusch": "vine-boom"})
    assert "klick" in str(e.value) and "schalter" in str(e.value)
    assert schnitt.tondatei(tmp_path, {"datei": "ton/a.wav"}) == tmp_path / "ton/a.wav"


def test_sprecher_mit_geraeusch_wird_weiter_angeglichen():
    klick, sprecher = {"geraeusch": "klick"}, {"datei": "sprecher.wav"}
    assert "loudnorm" in schnitt.tonende([klick, sprecher]) and "loudnorm" in schnitt.tonende([sprecher])
    assert "loudnorm" not in schnitt.tonende([klick, klick])


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg fehlt")
def test_klick_sitzt_im_film(tmp_path):
    arbeit = tmp_path / "video" / "probe" / "arbeit"; (arbeit / "bilder" / "grob").mkdir(parents=True)
    for z in ("aus", "an"):
        Image.new("RGB", (320, 180), "#dddddd").save(arbeit / "bilder" / "grob" / f"1-a-{z}.png")
    schriften = sorted((VIDEO.parents[1]).rglob("*.ttf")) or sorted(Path("/usr/share/fonts").rglob("*.ttf"))
    if not schriften:
        pytest.skip("keine Schrift da")
    (arbeit / "drehbuch.json").write_text(json.dumps({"name": "probe", "groesse": [640, 360], "fps": 10, "schrift": str(schriften[0]), "schrift_text": str(schriften[0]),
        "farben": {"text": "#222222", "leise": "#555555", "akzent": "#bb5522"}, "stationen": [{"bild": "1-a", "dauer": 3, "titel": "Probe"}],
        "ton": [{"geraeusch": "klick", "ab": 1.5, "laut": 0.4}]}), encoding="utf-8")
    r = subprocess.run(["python3", str(VIDEO / "scripts" / "schnitt.py"), "film", str(arbeit / "drehbuch.json")], capture_output=True, text=True); assert r.returncode == 0, r.stderr + r.stdout
    roh = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arbeit / "probe-grob.mp4"), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.abs(np.frombuffer(roh, "<i2").astype("f4")); laut = np.flatnonzero(x > x.max() * .3) / 48000
    assert 300 < x.max() < 16000   # leise genug: nicht auf Sprecher-Lautheit hochgezogen
    assert 1.4 < laut[0] < 1.75 and laut[-1] < 2.1
    for schalter, sauber in ((["--nur-geraeusche"], True), ([], False)):
        subprocess.run(["python3", str(VIDEO / "scripts" / "messen.py"), str(arbeit / "probe-grob.mp4"), "--art", "schnitt", "--json", str(tmp_path / "m.json"), *schalter], capture_output=True)
        assert ("F5: Lautheit" not in (tmp_path / "m.json").read_text(encoding="utf-8")) == sauber
