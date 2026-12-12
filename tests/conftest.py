import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402

from engine.kanon import Kanon  # noqa: E402
from engine.spiel import Spiel  # noqa: E402
from narrator.erzaehler import Erzaehler  # noqa: E402
from narrator.llm import MockModell  # noqa: E402

ABENDE = ROOT / "canon/examples/abende_kolmsfurt.json"


@pytest.fixture
def kanon():
    return Kanon.laden(ABENDE)


@pytest.fixture
def spiel(kanon):
    return Spiel(kanon, Erzaehler(MockModell()), seed=1)
