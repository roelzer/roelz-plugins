"""Tests für scripts/video_ansehen.py: Zeitpunkte, Zeitachse, Satz-Teilung und ein Lauf mit erzeugtem Video."""
import importlib.util
import os
import shutil
import subprocess
import sys
import types

import pytest

HIER = os.path.dirname(__file__)
SKRIPT = os.path.join(HIER, "..", "scripts", "video_ansehen.py")
spec = importlib.util.spec_from_file_location("video_ansehen", SKRIPT)
va = importlib.util.module_from_spec(spec)
spec.loader.exec_module(va)


def test_zeitpunkte_begrenzt_und_sortiert():
    z = va.zeitpunkte_waehlen(60.0, [5.0, 5.2, 30.0, 59.9], 10)
    assert 1 <= len(z) <= 10
    assert z == sorted(z)
    assert all(0 <= t < 60 for t in z)


def test_zeitpunkte_kurzes_video():
    assert va.zeitpunkte_waehlen(0, [], 24) == [0.0]


def test_zeitachse_satzmitte():
    zeiten = [0.3, 2.0, 4.7]
    saetze = [(0.0, 1.7, "Eins."), (1.9, 3.7, "Zwei."), (4.3, 5.8, "Drei.")]
    achse = va.zeitachse(zeiten, saetze)
    assert achse == [(0.3, "Eins."), (2.0, "Zwei."), (4.7, "Drei.")]


def test_saetze_aus_woertern():
    W = lambda w, a, e: types.SimpleNamespace(word=w, start=a, end=e)
    sg = types.SimpleNamespace(start=0, end=3, text="Hallo Welt. Wie geht's?",
                               words=[W("Hallo", 0, .5), W(" Welt.", .5, 1), W(" Wie", 1.2, 1.5), W(" geht's?", 1.5, 2)])
    assert va.saetze_aus_segmenten([sg]) == [(0, 1, "Hallo Welt."), (1.2, 2, "Wie geht's?")]


def test_youtube_wird_abgelehnt(tmp_path):
    with pytest.raises(RuntimeError, match="youtube"):
        va.laden("https://www.youtube.com/watch?v=abc", str(tmp_path))


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg fehlt")
def test_lauf_mit_erzeugtem_video(tmp_path):
    video = tmp_path / "t.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=duration=3:size=320x180:rate=10", "-f", "lavfi", "-i", "color=c=red:duration=3:size=320x180:rate=10",
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]", str(video)], check=True)
    ziel = tmp_path / "aus"
    erg = subprocess.run([sys.executable, SKRIPT, str(video), str(ziel), "--bilder", "5", "--ohne-ton"],
                         capture_output=True, text=True, timeout=120)
    assert erg.returncode == 0, erg.stdout + erg.stderr
    bericht = (ziel / "bericht.md").read_text(encoding="utf-8")
    assert "## Zeitachse" in bericht
    assert len(os.listdir(ziel / "bilder")) >= 3
