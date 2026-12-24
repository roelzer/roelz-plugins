"""Tests für scripts/video_stapel.py: Links finden, Export-ZIP, Fortsetzen, Bremse. Ohne Netz."""
import importlib.util
import json
import os
import zipfile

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


def test_bremse_wartet_und_laesst_offen(tmp_path, monkeypatch):
    rufe = ersatz(monkeypatch, [("bremse", "")] * 3)
    pausen = []
    assert vs.main([str(tmp_path), A, B], pausen.append) == 4
    assert rufe == [A] * 3 and pausen == [60, 180]
    assert stand(tmp_path) == {"ig-AAA": "offen", "ig-B-b_1": "offen"}


def test_nicht_ladbares_haelt_nicht_an(tmp_path, monkeypatch):
    ersatz(monkeypatch, [("fehler", "privat"), ("kein_video", "Bild")])
    assert vs.main([str(tmp_path), A, B, C], lambda s: None) == 0
    assert list(stand(tmp_path).values()) == ["fehler", "kein_video", "fertig"]
    assert "privat" in (tmp_path / "uebersicht.md").read_text(encoding="utf-8")


def test_keine_links(tmp_path):
    q = tmp_path / "leer.txt"
    q.write_text("nichts", encoding="utf-8")
    assert vs.main([str(tmp_path / "z"), str(q)]) == 2
