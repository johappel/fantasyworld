import json

from narrator.erzaehler import Erzaehler
from narrator.kontext import auszug
from narrator.llm import ClaudeModell, MockModell, ModellFehler, waehle_modell


class Skript:
    """Modell, das vorgegebene Rohantworten der Reihe nach liefert."""
    name = "skript"

    def __init__(self, *antworten):
        self.antworten, self.aufrufe = list(antworten), []

    def antworte(self, system, nutzer, daten):
        self.aufrufe.append(nutzer)
        a = self.antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        return a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)


def karte(kanon, id_="K_mira1"):
    return kanon.get(id_)


def test_mock_erzaehlt_aus_der_karte(kanon):
    e = Erzaehler(MockModell()).szene(kanon, karte(kanon))
    assert e.quelle == "modell" and "Mira" in e.text and not e.verworfen


def test_auszug_enthaelt_nur_anwesende_und_keine_geschlossenen_schichten(kanon):
    text = auszug(kanon, karte(kanon))
    assert "Mira" in text and "Torwen" not in text and "Brand" not in text
    assert "ertrinkt" not in text and "ertrank" not in text          # Schicht „geheimnis“ ist zu
    kanon.get("r_P1_Mira")["schicht_offen"] = "geheimnis"
    assert "ertrinkt" in auszug(kanon, karte(kanon)) and "ertrank" in auszug(kanon, karte(kanon))


def test_verstoss_wird_einmal_korrigiert(kanon):
    m = Skript({"erzaehlung": "Brand tritt ein.", "pflicht_erfuellt": [0]},
               {"erzaehlung": "Mira fragt, ob sie fragen soll oder du erst trinkst.", "pflicht_erfuellt": [0]})
    e = Erzaehler(m).szene(kanon, karte(kanon))
    assert e.quelle == "modell" and e.text.startswith("Mira fragt")
    assert "Brand" in e.verworfen[0]["grund"] and "KORREKTUR" in m.aufrufe[1]


def test_bleibt_der_verstoss_ersetzt_der_kanon_den_text(kanon):
    schlecht = {"erzaehlung": "Brand lacht.", "pflicht_erfuellt": [0]}
    e = Erzaehler(Skript(schlecht, schlecht)).szene(kanon, karte(kanon))
    assert e.quelle == "kanon-fallback" and "Brand" not in e.text and len(e.verworfen) == 2


def test_fehlender_pflichtpunkt_ist_ein_verstoss(kanon):
    m = Skript({"erzaehlung": "Mira schaut.", "pflicht_erfuellt": []},
               {"erzaehlung": "Mira schaut und fragt.", "pflicht_erfuellt": [0]})
    assert Erzaehler(m).szene(kanon, karte(kanon)).quelle == "modell"


def test_modellfehler_und_unlesbare_antwort_fallen_auf_den_kanon_zurueck(kanon):
    assert Erzaehler(Skript(ModellFehler("netz"), ModellFehler("netz"))).szene(kanon, karte(kanon)).quelle == "kanon-fallback"
    e = Erzaehler(Skript("kein json", "<<>>")).szene(kanon, karte(kanon))
    assert e.quelle == "kanon-fallback" and e.verworfen


def test_vorschlaege_werden_gefiltert(kanon):
    m = Skript({"erzaehlung": "Mira fragt.", "pflicht_erfuellt": [0], "vorschlaege": [
        {"ziel": "r_P1_Mira", "op": "erinnerung", "wert": "Er sah sich um"},
        {"ziel": "Mira", "op": "setze", "feld": "status", "wert": "tot"}]})
    e = Erzaehler(m).szene(kanon, karte(kanon))
    assert len(e.vorschlaege) == 1 and len(e.verworfen) == 1


def test_json_in_umgebendem_text_wird_gelesen(kanon):
    m = Skript('Hier:\n```json\n{"erzaehlung": "Mira fragt.", "pflicht_erfuellt": [0]}\n```')
    assert Erzaehler(m).szene(kanon, karte(kanon)).text == "Mira fragt."


def test_modellwahl(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("FANTASY_LLM", "auto")
    assert isinstance(waehle_modell(), MockModell)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    m = waehle_modell()
    assert isinstance(m, ClaudeModell) and m.modell == "claude-sonnet-5-5"
    monkeypatch.setenv("FANTASY_LLM", "mock")
    assert isinstance(waehle_modell(), MockModell)
    monkeypatch.setenv("FANTASY_LLM", "claude")
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    try:
        waehle_modell()
        assert False
    except ModellFehler:
        pass
