import random

from engine import karten
from engine.zeit import Zeit


def test_zieht_nur_faellige_karten_ohne_folgekarten(kanon):
    assert [k["id"] for k in karten.faellige(kanon)] == ["K_abend1"]
    k = karten.ziehe(kanon, random.Random(1))
    assert k["id"] == "K_abend1" and k["status"] == "gezogen"
    assert karten.ziehe(kanon, random.Random(1)) is None             # nichts mehr fällig: die Welt ruht


def test_unvermeidbar_geht_vor_und_verfallen_wird_markiert(kanon):
    kanon.uhr.setze_auf(Zeit(3, 3, 1, 0))
    assert karten.ziehe(kanon, random.Random(1))["id"] == "K11"
    assert kanon.get("K_abend1")["status"] == "verfallen"            # Abend 1 ist vorbei


def test_bedingung_macht_karte_unziehbar(kanon):
    kanon.uhr.setze_auf(Zeit(3, 3, 12, 2))
    assert "K_abend3" not in [k["id"] for k in karten.faellige(kanon)]        # Vertrauen < 2
    kanon.get("r_P1_Mira")["vertrauen"]["gesamt"] = 2
    assert "K_abend3" in [k["id"] for k in karten.faellige(kanon)]


def test_intervall_findet_kurze_fenster(kanon):
    kanon.get("K11")["status"] = "weitergegeben"
    treffer = karten.faellig_im_intervall(kanon, Zeit(3, 3, 2, 0), Zeit(3, 3, 5, 0))
    assert [(z.tag, k["id"]) for z, k in treffer] == [(3, "K_abend2")]
