"""Tests für scripts/video_stapel.py: Links finden, Export-ZIP, Fortsetzen, Bremse. Ohne Netz."""
import importlib.util
import json
import os
import types
import zipfile

import pytest

SKRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "video_stapel.py")
spec = importlib.util.spec_from_file_location("video_stapel", SKRIPT)
vs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vs)

A, B, C = (f"https://www.instagram.com/reel/{n}/" for n in ("AAA", "B-b_1", "CCC"))


def stand(ziel):
    return {k: e["stand"] for k, e in json.loads((ziel / "stapel.json").read_text(encoding="utf-8")).items()}


def ersatz(monkeypatch, antworten):
    rufe = []

    def f(link, ordner, schalter):
        rufe.append(link)
        os.makedirs(ordner, exist_ok=True)
        for n in ("video.mp4", "bericht.md"):
            open(os.path.join(ordner, n), "w").close()
        return antworten.pop(0) if antworten else ("fertig", "")
    monkeypatch.setattr(vs, "ansehen", f)
    return rufe


def test_links_sauber_und_ohne_doppelte():
    text = ("schau https://www.instagram.com/reel/AAA/?igsh=geheim und https://instagram.com/name/reel/AAA "
            r'"href": "https:\/\/www.instagram.com\/p\/PPP\/" https://www.tiktok.com/@wer/video/123?x=1 '
            "https://www.instagram.com/share/reel/SSS https://www.instagram.com/simon/ https://example.com/reel/XXX")
    assert vs.links_aus_text(text) == [
        ("ig-AAA", A), ("ig-PPP", "https://www.instagram.com/p/PPP/"),
        ("tt-123", "https://www.tiktok.com/@wer/video/123"),
        ("igs-SSS", "https://www.instagram.com/share/reel/SSS/")]


def test_zip_liest_nur_gespeicherte(tmp_path):
    z = tmp_path / "export.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("your_instagram_activity/saved/saved_posts.json", json.dumps({"href": A}))
        f.writestr("your_instagram_activity/messages/inbox/message_1.json", json.dumps({"share": B}))
    assert vs.main([str(tmp_path / "z"), str(z), "--nur-liste"]) == 4
    assert stand(tmp_path / "z") == {"ig-AAA": "offen"}


def test_zip_ohne_gespeicherte_meldet_fehler(tmp_path, capsys):
    z = tmp_path / "export.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("messages/message_1.json", B)
    assert vs.main([str(tmp_path / "z"), str(z)]) == 2
    assert "Gespeichert" in capsys.readouterr().out


def test_weitermachen_ohne_wiederholung(tmp_path, monkeypatch):
    rufe = ersatz(monkeypatch, [])
    pausen = []
    assert vs.main([str(tmp_path), A, B, C, "--max", "2"], pausen.append) == 4
    assert rufe == [A, B] and pausen == [20]
    assert vs.main([str(tmp_path)], pausen.append) == 0
    assert rufe == [A, B, C]
    assert not (tmp_path / "ig-AAA" / "video.mp4").exists() and (tmp_path / "ig-AAA" / "bericht.md").exists()


def test_bremse_stoppt_beim_zweiten_link(tmp_path, monkeypatch):
    rufe = ersatz(monkeypatch, [("bremse", "")] * 6)
    pausen = []
    assert vs.main([str(tmp_path), A, B, C], pausen.append) == 4
    assert rufe == [A] * 3 + [B] * 3 and pausen == [60, 180, 20, 60, 180]
    assert list(stand(tmp_path)) == ["ig-CCC", "ig-AAA", "ig-B-b_1"]
    assert set(stand(tmp_path).values()) == {"offen"}


def test_ein_gebremster_link_haelt_andere_nicht_auf(tmp_path, monkeypatch):
    ersatz(monkeypatch, [("bremse", "")] * 3 + [("fertig", "")] + [("bremse", "")] * 6)
    assert vs.main([str(tmp_path), A, B], lambda s: None) == 4
    assert stand(tmp_path) == {"ig-B-b_1": "fertig", "ig-AAA": "offen"}
    assert vs.main([str(tmp_path)], lambda s: None) == 4
    assert vs.main([str(tmp_path)], lambda s: None) == 0
    assert stand(tmp_path)["ig-AAA"] == "fehler"


def test_umgebung_bricht_ab_und_laesst_offen(tmp_path, monkeypatch):
    ersatz(monkeypatch, [("umgebung", "ffmpeg fehlt")])
    assert vs.main([str(tmp_path), A, B], lambda s: None) == 3
    assert set(stand(tmp_path).values()) == {"offen"}


def test_fehler_nochmal(tmp_path, monkeypatch):
    ersatz(monkeypatch, [("fehler", "x")])
    assert vs.main([str(tmp_path), A], lambda s: None) == 0
    assert vs.main([str(tmp_path), "--fehler-nochmal"], lambda s: None) == 0
    assert stand(tmp_path) == {"ig-AAA": "fertig"}


@pytest.mark.parametrize("code, aus, erwartet", [
    (0, "OK", "fertig"),
    (3, "FEHLER: HTTP Error 429: Too Many Requests", "bremse"),
    (2, "FEHLER: ffmpeg fehlt", "umgebung"),
    (3, "FEHLER: yt-dlp fehlt: `pip install yt-dlp`", "umgebung"),
    (3, "FEHLER: Failed to resolve 'www.instagram.com'", "umgebung"),
    (3, "FEHLER: This video is private", "fehler")])
def test_einordnung(monkeypatch, code, aus, erwartet):
    monkeypatch.setattr(vs.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=code, stdout=aus, stderr=""))
    assert vs.ansehen(A, "x", [])[0] == erwartet


def test_pause_nur_ganze_sekunden(tmp_path):
    with pytest.raises(SystemExit):
        vs.main([str(tmp_path), A, "--pause", "1.000"])


def test_nicht_ladbares_haelt_nicht_an(tmp_path, monkeypatch):
    ersatz(monkeypatch, [("fehler", "privat"), ("kein_video", "Bild")])
    assert vs.main([str(tmp_path), A, B, C], lambda s: None) == 0
    assert list(stand(tmp_path).values()) == ["fehler", "kein_video", "fertig"]
    assert "privat" in (tmp_path / "uebersicht.md").read_text(encoding="utf-8")


def test_keine_links(tmp_path):
    q = tmp_path / "leer.txt"
    q.write_text("nichts", encoding="utf-8")
    assert vs.main([str(tmp_path / "z"), str(q)]) == 2


@pytest.mark.parametrize("code, aus, erwartet", [
    (0, "OK: 3 Bilder", "fertig"), (3, "FEHLER: HTTP Error 429", "bremse"), (3, "FEHLER: nicht öffentlich", "kein_video"),
    (3, "FEHLER: Bilder nicht ladbar: <urlopen error [Errno -3] Temporary failure in name resolution>", "umgebung")])
def test_beitrag_ohne_video_holt_bilder(monkeypatch, code, aus, erwartet):
    def run(befehl, **k):
        if befehl[1] == vs.BILDER:
            return types.SimpleNamespace(returncode=code, stdout=aus, stderr="")
        return types.SimpleNamespace(returncode=3, stdout="FEHLER: There is no video in this post", stderr="")
    monkeypatch.setattr(vs.subprocess, "run", run)
    assert vs.ansehen(A, "x", [])[0] == erwartet
    assert vs.ansehen("https://vm.tiktok.com/x/", "x", [])[0] == "kein_video"
