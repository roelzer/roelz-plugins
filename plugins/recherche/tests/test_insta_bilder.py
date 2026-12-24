"""Tests für scripts/insta_bilder.py ohne Netz: Seite lesen, fremde Server ablehnen, Ablauf."""
import importlib.util
import http.client
import json
import os
import urllib.error

import pytest

SKRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "insta_bilder.py")
spec = importlib.util.spec_from_file_location("insta_bilder", SKRIPT)
ib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ib)
CDN = "https://scontent-1.cdninstagram.com/v/"


def seite(medium):
    innen = json.dumps({"context": {"media": medium}})
    return f'<div class="Caption"><b>wer</b> Text &amp; mehr</div>{{"contextJSON":{json.dumps(innen)}}}'


def test_mehrere_bilder():
    k = [{"node": {"display_url": CDN + "a.jpg", "is_video": False}},
         {"node": {"display_url": CDN + "b.jpg?x=1&y=2", "is_video": True}}]
    links, videos, text = ib.beitrag_lesen(seite({"display_url": CDN + "a.jpg", "edge_sidecar_to_children": {"edges": k}}))
    assert links == [CDN + "a.jpg", CDN + "b.jpg?x=1&y=2"] and videos == 1
    assert "Text & mehr" in text


def test_einzelbild():
    assert ib.beitrag_lesen(seite({"display_url": CDN + "a.jpg"}))[0] == [CDN + "a.jpg"]


@pytest.mark.parametrize("url", ["http://169.254.169.254/x", "https://boese.example/a.jpg", "file:///etc/passwd",
                                 "https://cdninstagram.com.boese.example/a.jpg", None])
def test_fremde_server_abgelehnt(url):
    with pytest.raises(ValueError):
        ib.beitrag_lesen(seite({"display_url": url}))


def test_seite_ohne_daten():
    with pytest.raises(ValueError):
        ib.beitrag_lesen("<html>Anmelden</html>")


def test_ablauf(tmp_path, monkeypatch):
    monkeypatch.setattr(ib, "holen", lambda u, *a: seite({"display_url": CDN + "a.jpg"}).encode() if "embed" in u else b"bild")
    monkeypatch.setattr(ib, "blaetter", lambda p, z: [])
    assert ib.main(["https://www.instagram.com/p/AB-1/?x=y", str(tmp_path)]) == 0
    assert (tmp_path / "bilder" / "01.jpg").read_bytes() == b"bild"
    assert "Bilder: 1" in (tmp_path / "bericht.md").read_text(encoding="utf-8")


def test_nicht_ladbar(tmp_path, monkeypatch):
    def kaputt(*a):
        raise urllib.error.URLError("429")
    monkeypatch.setattr(ib, "holen", kaputt)
    assert ib.main(["https://www.instagram.com/p/AB/", str(tmp_path)]) == 3
    assert ib.main(["https://example.com/p/AB/", str(tmp_path)]) == 2


def test_abgebrochener_download_ist_meldung(tmp_path, monkeypatch):
    def ab(*a):
        raise http.client.IncompleteRead(b"")
    monkeypatch.setattr(ib, "holen", ab)
    assert ib.main(["https://www.instagram.com/p/AB/", str(tmp_path)]) == 3


def test_weiterleitung_nur_zu_instagram():
    with pytest.raises(ValueError):
        ib.Weiter().redirect_request(None, None, 302, "", {}, "http://169.254.169.254/")


def test_teilen_link_wird_aufgeloest(tmp_path, monkeypatch):
    monkeypatch.setattr(ib, "endadresse", lambda u: "https://www.instagram.com/p/ECHT/?x=1")
    monkeypatch.setattr(ib, "holen", lambda u, *a: seite({"display_url": CDN + "a.jpg"}).encode() if "ECHT" in u else b"b")
    monkeypatch.setattr(ib, "blaetter", lambda p, z: [])
    assert ib.main(["https://www.instagram.com/share/p/KURZ/", str(tmp_path)]) == 0
    monkeypatch.setattr(ib, "endadresse", lambda u: "https://www.instagram.com/accounts/login/")
    assert ib.main(["https://www.instagram.com/share/p/KURZ/", str(tmp_path)]) == 3
