import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import angebot  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
BEISPIEL = os.path.join(HIER, "..", "beispiel.csv")


def test_euro_format():
    assert angebot.euro(1234.5) == "1.234,50 €"
    assert angebot.euro(0) == "0,00 €"


def test_beispiel_summen():
    netto, mwst, brutto = angebot.rechne(angebot.lies_positionen(BEISPIEL))
    assert netto == 962.2
    assert mwst == 182.82
    assert brutto == 1145.02


def test_druck_enthaelt_summen():
    text = angebot.druck(angebot.lies_positionen(BEISPIEL))
    assert "Netto:" in text and "962,20 €" in text
    assert "Brutto:" in text and "1.145,02 €" in text
