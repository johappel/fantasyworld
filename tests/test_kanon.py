import json

import pytest

from engine.kanon import Kanon, KanonFehler
from engine.pruefung import pruefe_invarianten


def test_beispielkanons_sind_gueltig(kanon):
    assert kanon.pruefen() == []
    assert Kanon.laden("canon/examples/kolmsfurt.json").pruefen() == []


def test_schema_und_invarianten_schlagen_an(kanon):
    d = kanon.momentaufnahme()
    d["ereignisse"][0]["ursachen"] = []
    assert Kanon(d).pruefen()                      # Schema: mindestens eine Ursache
    d = kanon.momentaufnahme()
    d["ereignisse"][0]["ort"] = "Nirgendwo"
    assert any("unbekannte id" in f for f in pruefe_invarianten(d))
    d = kanon.momentaufnahme()
    d["ereignisse"][0]["zeit"] = {"jahr": 9}
    assert any("nach der Weltuhr" in f for f in pruefe_invarianten(d))
    d = kanon.momentaufnahme()
    d["ereignisse"][0]["unumkehrbar"] = True        # ohne Entscheidung als Ursache
    assert any("unumkehrbar" in f for f in pruefe_invarianten(d))


def test_speichern_prueft_und_laedt_wieder(kanon, tmp_path):
    p = tmp_path / "k.json"
    kanon.speichern(p)
    assert Kanon.laden(p).daten == kanon.daten
    kanon.daten["ereignisse"][0]["ursachen"] = []
    with pytest.raises(KanonFehler):
        kanon.speichern(tmp_path / "kaputt.json")
    assert not (tmp_path / "kaputt.json").exists()


def test_chronik_ist_die_ereignisliste(kanon):
    c = kanon.chronik()
    assert [e["id"] for e in c] == ["e_asche_lenkt_ab"]
    assert c[0]["ort"] == "Kolmsfurt" and "Brand" in c[0]["beteiligte"]


def test_ort_kette_und_namen(kanon):
    assert kanon.ort_kette("Schenke") == ["Schenke", "Kolmsfurt", "Schilfland"]
    assert kanon.kurzname("Mira") == "Mira"
    assert kanon.name("r_P1_Mira") == "P1 → Mira"


def test_momentaufnahme_stellt_wieder_her(kanon):
    snap = kanon.momentaufnahme()
    kanon.uhr.vorruecken(tage=3)
    kanon.wiederherstellen(snap)
    assert kanon.uhr.jetzt().tag == 14 and kanon.get("Mira")["name"].startswith("Mira")
