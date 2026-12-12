from engine.plausibilitaet import (anwesende_ids, bedingung_erfuellt, pruefe_gelegenheit, pruefe_pflicht,
                                   pruefe_text, pruefe_vorschlaege)

ANW = {"P1", "Mira", "Torwen"}


def test_bedingungen(kanon):
    assert bedingung_erfuellt(kanon, {"ziel": "r_P1_Mira", "feld": "vertrauen.gesamt", "max": 0})
    assert not bedingung_erfuellt(kanon, {"ziel": "r_P1_Mira", "feld": "vertrauen.gesamt", "min": 1})
    assert bedingung_erfuellt(kanon, {"ziel": "v_schilf", "feld": "stufe", "min": 1})
    assert not bedingung_erfuellt(kanon, {"ziel": "gibtsnicht", "feld": "x", "min": 0})
    assert bedingung_erfuellt(kanon, {"ziel": "Asche", "feld": "zustand.gesundheit", "gleich": "lahmt"})


def test_text_mit_abwesendem_wesen_ist_ein_verstoss(kanon):
    assert pruefe_text(kanon, "Mira stellt ein Glas hin, Torwen schnitzt.", ANW) == []
    befunde = pruefe_text(kanon, "Plötzlich steht Brand in der Tür.", ANW)
    assert [b.code for b in befunde] == ["wesen_nicht_anwesend"]
    assert pruefe_text(kanon, "Das Brandmal am Holz.", ANW) == []       # Wortgrenze, kein Treffer


def test_pflichtpunkte(kanon):
    k = kanon.get("K_abend1")
    assert pruefe_pflicht(k, [0, 1, 2]) == []
    assert len(pruefe_pflicht(k, [0])) == 2


def test_gelegenheit_figur_am_falschen_ort(kanon):
    karte = {"id": "x", "art": "ereignis", "ort": "Wrack", "beteiligte": ["Mira"]}
    kanon.fuege_ein("wesen", {"id": "Wrack", "typ": "ort", "name": "Wrack", "tiefe": 1, "eltern": "Schilfland"})
    assert [b.code for b in pruefe_gelegenheit(kanon, karte)] == ["nicht_am_ort"]
    assert pruefe_gelegenheit(kanon, {"id": "y", "art": "ereignis", "ort": "Schenke", "beteiligte": ["Mira"]}) == []


def test_vorschlaege_nur_erlaubtes_fuer_anwesende(kanon):
    ok, nein = pruefe_vorschlaege(kanon, [
        {"ziel": "r_P1_Mira", "op": "erinnerung", "wert": "Er blieb sitzen"},
        {"ziel": "Torwen", "op": "sicht_neu", "wert": {"art": "glaube", "inhalt": "P1 hört zu", "ueber": "P1"}},
        {"ziel": "Mira", "op": "setze", "feld": "status", "wert": "tot"},                       # nicht erlaubt
        {"ziel": "Brand", "op": "sicht_neu", "wert": {"art": "glaube", "inhalt": "x"}},         # nicht anwesend
        {"ziel": "Torwen", "op": "sicht_neu", "wert": {"art": "wahrheit", "inhalt": "x"}},     # Wahrheit nur Kanon
        {"ziel": "r_P1_Brand", "op": "erinnerung", "wert": "x"},                                # Beziehung ohne Brand
    ], ANW)
    assert len(ok) == 2 and len(nein) == 4
    assert all(v["quelle"] == "erzaehler" for v in ok)


def test_anwesende(kanon):
    assert anwesende_ids(kanon, kanon.get("K_mira1")) == {"P1", "Mira", "Schenke"}
