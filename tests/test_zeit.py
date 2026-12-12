import pytest

from engine.zeit import Weltuhr, Zeit


def test_rechnen_ueber_monats_und_jahresgrenzen():
    z = Zeit(3, 12, 30, 3)
    assert z.plus(tageszeiten=1) == Zeit(4, 1, 1, 0)
    assert Zeit.aus_ordinal(z.ordinal) == z
    assert Zeit(3, 2, 14, 2).plus(tageszeiten=2) == Zeit(3, 2, 15, 0)


def test_von_dict_ohne_tageszeit_ist_tagesanfang_oder_ende():
    d = {"jahr": 3, "monat": 3, "tag": 1}
    assert Zeit.von_dict(d).tz == 0
    assert Zeit.von_dict(d, ende=True).tz == 3


def test_uhr_laeuft_nie_rueckwaerts():
    uhr = Weltuhr({"jetzt": {"jahr": 3, "monat": 2, "tag": 14, "tageszeit": "abend"}})
    uhr.vorruecken(tageszeiten=2)
    assert uhr.jetzt() == Zeit(3, 2, 15, 0)
    with pytest.raises(ValueError):
        uhr.vorruecken(tage=-1)
    with pytest.raises(ValueError):
        uhr.setze_auf(Zeit(3, 2, 1, 0))
