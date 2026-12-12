import pytest

from engine.kanon import KanonFehler
from engine.weitergabe import gebe_weiter, wende_an


def _ereignis(kanon, eid="e_test", betrifft=()):
    e = {"id": eid, "ursachen": [{"ref": "P1", "art": "entscheidung"}], "ort": "Schenke",
         "zeit": kanon.uhr.jetzt().als_dict(), "beteiligte": ["P1", "Mira"], "betrifft": list(betrifft)}
    kanon.fuege_ein("ereignisse", e)
    return e


def test_delta_wird_begrenzt_und_history_angelegt(kanon):
    e = _ereignis(kanon)
    gebe_weiter(kanon, e, [{"ziel": "r_P1_Mira", "op": "delta", "feld": "vertrauen.gesamt", "wert": 9}], {"P1", "Mira"})
    assert kanon.get("r_P1_Mira")["vertrauen"]["gesamt"] == 5          # Obergrenze
    assert "e_test" in kanon.get("r_P1_Mira")["history"]
    assert "e_test" in kanon.get("Mira")["history"]                    # beteiligt → benachrichtigt


def test_setze_attribut_und_erinnerung(kanon):
    e = _ereignis(kanon)
    wende_an(kanon, {"ziel": "Mira", "op": "setze", "feld": "attribute.haltung", "wert": "offen"}, e["id"], {"Mira"})
    assert kanon.get("Mira")["attribute"]["haltung"] == {"status": "festgelegt", "wert": "offen", "quelle": "e_test"}
    wende_an(kanon, {"ziel": "r_P1_Mira", "op": "erinnerung", "wert": "x"}, e["id"], {"Mira"})
    assert kanon.get("r_P1_Mira")["erinnerungen"] == ["x"]


def test_keine_figur_weiss_was_sie_nicht_erlebt_hat(kanon):
    e = _ereignis(kanon)
    with pytest.raises(KanonFehler, match="nicht anwesend"):
        wende_an(kanon, {"ziel": "Brand", "op": "sicht_neu", "wert": {"inhalt": "Mira hat ein Geheimnis"}}, e["id"], {"P1", "Mira"})


def test_geschuetzte_felder_und_unbekannte_ziele(kanon):
    e = _ereignis(kanon)
    with pytest.raises(KanonFehler):
        wende_an(kanon, {"ziel": "Mira", "op": "setze", "feld": "history", "wert": []}, e["id"], {"Mira"})
    with pytest.raises(KanonFehler):
        wende_an(kanon, {"ziel": "Niemand", "op": "history", "aenderung": "x"}, e["id"], set())
    with pytest.raises(KanonFehler):
        wende_an(kanon, {"ziel": "Mira", "op": "delta", "feld": "name", "wert": 1}, e["id"], {"Mira"})


def test_faden_bekommt_das_ereignis(kanon):
    e = _ereignis(kanon)
    gebe_weiter(kanon, e, [], {"P1"}, faden="B_abende")
    assert "e_test" in kanon.get("B_abende")["wirkungen"]
