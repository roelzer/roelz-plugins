import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import angebot  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
BEISPIEL = os.path.join(HIER, "..", "beispiel.csv")


def test_euro_format():
    assert angebot.euro(angebot.Decimal('1234.5')) == "1.234,50 €"
    assert angebot.euro(angebot.Decimal(0)) == "0,00 €"


def test_beispiel_summen():
    _, _, netto, mwst, brutto = angebot.rechne(angebot.lies_positionen(BEISPIEL))
    assert netto == angebot.Decimal('962.20')
    assert mwst == angebot.Decimal('182.82')
    assert brutto == angebot.Decimal('1145.02')


def test_druck_enthaelt_summen():
    text = angebot.druck(angebot.lies_positionen(BEISPIEL))
    assert "Netto:" in text and "962,20 €" in text
    assert "Brutto:" in text and "1.145,02 €" in text


def test_halbe_stunde():
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, dir=HIER) as f:
        f.write("Pos;Beschreibung;Menge;Einheit;Einzelpreis\n1;Anfahrt;0,5;Std.;45,05\n")
    try:
        assert angebot.lies_positionen(f.name)[0]["betrag"] == angebot.Decimal("22.53")
    finally:
        os.unlink(f.name)
