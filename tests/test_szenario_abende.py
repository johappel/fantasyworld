"""Goldenes Szenario: die Abende in Kolmsfurt mit Mira und Torwen (Szene 7 und 7b der Beispielsitzung)."""
import pytest

from engine.spiel import Spiel, SpielFehler
from engine.zeit import Zeit
from narrator.erzaehler import Erzaehler
from narrator.llm import MockModell


def vertrauen(spiel, rid):
    return spiel.kanon.get(rid)["vertrauen"]["gesamt"]


def abend_eins(spiel, weg=("o_torwen", "o_schuld", "o_trinken", "o_komm")):
    assert spiel.naechste_szene()["karte"] == "K_abend1"
    for o in weg:
        spiel.waehle(o)


def test_erster_abend_schreibt_haltungen_in_den_kanon(spiel):
    abend_eins(spiel)
    k = spiel.kanon
    assert vertrauen(spiel, "r_P1_Torwen") == 2 and vertrauen(spiel, "r_P1_Mira") == 1
    assert "Ein Fluss ist ein Schuldschein" in k.get("r_P1_Torwen")["erinnerungen"]
    haltung = [s for s in k.daten["sichten"] if s["traeger"] == "P1" and "Schuld" in s["inhalt"]]
    assert haltung and haltung[0]["art"] == "glaube"                 # Haltung, kein Kanon-Faktum
    # „Komm mit mir“: Mira sagt Noch nicht, mit Begründung; Mira bleibt ortsgebunden
    assert k.get("Mira")["status"] == "ortsgebunden"
    assert any("noch nicht" in e for e in k.get("r_P1_Mira")["erinnerungen"])
    assert spiel.sitzung["ausgang"]["hinweis"].startswith("Noch nicht")
    # Weltuhr: Abend → Nacht → Morgen
    assert k.uhr.jetzt() == Zeit(3, 2, 15, 0)
    assert k.pruefen() == []
    assert [c["id"] for c in k.chronik()][-4:] == ["e_K_abend1", "e_K_torwen1", "e_K_mira1", "e_K_abschied1"]


def test_geheimnis_bleibt_zu_bis_die_schicht_offen_ist(spiel):
    abend_eins(spiel)
    assert spiel.kanon.get("r_P1_Mira")["schicht_offen"] == "oberflaeche"
    assert not [s for s in spiel.kanon.daten["sichten"] if s["traeger"] == "P1" and "Mann" in s["inhalt"]]


def test_pause_und_rueckkehr_halten_vor_unvermeidbarem(spiel):
    abend_eins(spiel)
    assert spiel.naechste_szene() is None                        # die Welt ruht
    spiel.pausieren()
    with pytest.raises(SpielFehler):
        spiel.naechste_szene()                                   # pausiert: erst zurückkehren
    r = spiel.rueckkehr(20)
    assert r["stopp_karte"] == "K11" and spiel.kanon.uhr.jetzt() == Zeit(3, 3, 1, 0)
    s = spiel.naechste_szene()
    assert s["karte"] == "K11" and s["optionen"][0]["id"] == "weiter"
    spiel.waehle()
    assert spiel.kanon.get("Kolmsfurt")["zustand"]["zoll"] == "Frist abgelaufen"
    assert spiel.kanon.get("a_brand_zorn")["staerke"] == pytest.approx(0.8)
    assert "e_K11" in spiel.kanon.get("Brand")["history"]


def test_rueckkehr_fuehrt_karten_ohne_spieler_grob_aus(spiel):
    abend_eins(spiel)
    spiel.kanon.get("K11")["unvermeidbar"] = False           # K11 hat keine Optionen: braucht den Spieler nicht
    spiel.pausieren()
    r = spiel.rueckkehr(16)
    assert r["ereignisse"] == ["e_K11"] and r["stopp_karte"] is None
    assert spiel.kanon.get("K11")["status"] == "weitergegeben"
    assert "Inzwischen" in r["text"] or "Frist" in r["text"]
    assert spiel.kanon.uhr.jetzt() == Zeit(3, 2, 15, 0).plus(tage=16)
    assert spiel.kanon.pruefen() == []


def test_rueckkehr_ist_gedeckelt(spiel):
    abend_eins(spiel)
    for card in spiel.kanon.alle("karten"):
        card["status"] = "weitergegeben"
    spiel.pausieren()
    r = spiel.rueckkehr(400)
    assert r["tage"] == 30 and r["gekuerzt"] is True
    with pytest.raises(SpielFehler):
        spiel.rueckkehr(1)                                      # nicht pausiert


def test_voller_verlauf_bis_zur_wegmarke(spiel):
    abend_eins(spiel)
    spiel.pausieren(); spiel.rueckkehr(20); spiel.naechste_szene(); spiel.waehle()
    spiel.pausieren(); assert spiel.rueckkehr(5)["stopp_karte"] == "K_abend2"
    assert spiel.naechste_szene()["karte"] == "K_abend2"
    spiel.waehle("o_bluten")
    assert vertrauen(spiel, "r_P1_Mira") == 2
    spiel.pausieren(); assert spiel.rueckkehr(15)["stopp_karte"] == "K_abend3"
    s = spiel.naechste_szene()
    assert s["art"] == "wegmarke" and s["dauer_bis_auto_sek"] == 30
    spiel.waehle("o_faehre")
    k = spiel.kanon
    assert k.get("r_P1_Mira")["schicht_offen"] == "geheimnis" and vertrauen(spiel, "r_P1_Mira") == 3
    # Jetzt, mit offener Schicht, bekommt der Erzähler Miras Geschichte zu sehen
    from narrator.kontext import auszug
    assert "ertrank" in auszug(k, {"id": "t", "art": "ereignis", "ort": "Schenke", "beteiligte": ["Mira"]})
    wahl = k.get("e_K_abend3")
    assert wahl["wahl"] == "Von der Fähre erzählen" and {"ref": "P1", "art": "entscheidung"} in wahl["ursachen"]
    assert "e_K_abend3" in k.get("B_abende")["wirkungen"]
    assert k.pruefen() == []


def test_fehlende_faehigkeit_entfernt_die_option(spiel):
    abend_eins(spiel)
    spiel.kanon.daten["vermoegen"].clear(); spiel.kanon.neu_indexieren()
    spiel.kanon.get("K11")["status"] = "weitergegeben"
    spiel.pausieren(); spiel.rueckkehr(20)
    s = spiel.naechste_szene()
    assert [o["id"] for o in s["optionen"]] == ["o_leer"]


def test_auto_waehlt_nie_bei_unumkehrbarem(spiel):
    abend_eins(spiel)
    spiel.kanon.get("K11")["status"] = "weitergegeben"
    spiel.kanon.get("r_P1_Mira")["vertrauen"]["gesamt"] = 2
    spiel.kanon.uhr.setze_auf(Zeit(3, 3, 12, 2))
    k = spiel.kanon.get("K_abend3")
    k["unumkehrbar"] = True
    s = spiel.naechste_szene()
    assert s["unumkehrbar"] and s["dauer_bis_auto_sek"] is None
    with pytest.raises(SpielFehler, match="nie automatisch"):
        spiel.waehle(auto=True)
    # eine unumkehrbare Karte erzeugt nur mit Entscheidung des Spielers ein Ereignis
    spiel.waehle("o_schweigen")
    e = spiel.kanon.get("e_K_abend3")
    assert e["unumkehrbar"] and any(u["art"] == "entscheidung" for u in e["ursachen"])


def test_auto_waehlt_die_standardoption(spiel):
    abend_eins(spiel)
    spiel.kanon.get("K11")["status"] = "weitergegeben"
    spiel.kanon.get("r_P1_Mira")["vertrauen"]["gesamt"] = 2
    spiel.kanon.uhr.setze_auf(Zeit(3, 3, 12, 2))
    spiel.naechste_szene()
    spiel.waehle(auto=True)
    assert spiel.kanon.get("e_K_abend3")["wahl"] == "Schweigen"


def test_fehlgeschlagene_aenderung_wird_zurueckgenommen(spiel):
    spiel.naechste_szene()
    spiel.kanon.get("K_abend1")["optionen"][0]["wirkung"] = [{"ziel": "Brand", "op": "sicht_neu", "wert": {"inhalt": "x"}}]
    vorher = spiel.kanon.momentaufnahme()
    from engine.kanon import KanonFehler
    with pytest.raises(KanonFehler):
        spiel.waehle("o_torwen")
    assert spiel.kanon.daten == vorher and spiel.sitzung["phase"] == "szene"


def test_speichern_und_weiterspielen(spiel, tmp_path):
    spiel.pfad = tmp_path / "stand.json"
    abend_eins(spiel, ("o_mira", "o_trinken"))
    geladen = Spiel.laden(spiel.pfad, Erzaehler(MockModell()))
    assert geladen.sitzung == spiel.sitzung and geladen.kanon.daten == spiel.kanon.daten
    assert geladen.zustand()["szene"]["karte"] == "K_abschied1"
    geladen.waehle("o_nacht")
    assert geladen.kanon.uhr.jetzt() == Zeit(3, 2, 15, 0)


def test_gleicher_seed_gleiche_karten(kanon):
    def lauf():
        s = Spiel(kanon.kopie(), Erzaehler(MockModell()), seed=7)
        return s.naechste_szene()["karte"]
    assert lauf() == lauf()
