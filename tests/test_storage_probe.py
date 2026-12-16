"""Isolierte Speicherprobe für den hypothetischen Fall vor Stufe B."""

import hashlib
import json
from copy import deepcopy

import pytest


WARNING = 1440 + 17 * 60
DEPARTURE = WARNING + 60
START = DEPARTURE - 1
RUN = "probe"
VOLUNTEERS = ("person-1", "person-2")
SEED = {"id": "probe", "edition": 1, "minute": WARNING, "group": VOLUNTEERS}


def checksum(value):
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def header(seed):
    return {
        "seed": seed["id"],
        "edition": seed["edition"],
        "checksum": checksum(seed),
        "save": 1,
        "schema": 1,
        "rules": 1,
    }


def initial_state(seed):
    return {
        "minute": seed["minute"],
        "knowledge": {},
        "pending": {},
        "pledges": {},
        "bound": (),
        "departures": [],
        "events": {},
    }


def apply_event(state, seed, event):
    kind, identifier, minute, causes, *details = event
    events = state["events"]
    if identifier in events or minute < state["minute"]:
        raise ValueError("Ereignis-ID oder Zeitfolge")
    if any(cause not in events for cause in causes):
        raise ValueError("Ursache fehlt")

    if kind == "warning":
        actor, = details
        state["knowledge"][actor] = identifier
    elif kind == "report":
        speaker, = details
        if causes != [state["knowledge"].get(speaker)] or minute != state["minute"] + 1:
            raise ValueError("Bericht ohne Wissen oder Berichtsdauer")
    elif kind == "receipt":
        actor, delivery = details
        report, = causes
        if (
            events[report][0] != "report"
            or minute != events[report][2]
            or identifier != receipt_id(report, actor, delivery)
            or actor not in seed["group"]
        ):
            raise ValueError("Empfang ohne belegten Bericht oder Empfänger")
        state["knowledge"][actor] = identifier
        state["pending"][actor] = identifier
    elif kind == "decision":
        actor, agrees = details
        if causes != [state["pending"].get(actor)] or minute != events[causes[0]][2]:
            raise ValueError("Entscheidung ohne offenen Empfang zur selben Minute")
        del state["pending"][actor]
        if agrees:
            state["pledges"][actor] = identifier
    elif kind == "departure":
        required = seed["group"]
        if (
            minute > DEPARTURE
            or state["bound"]
            or set(state["pledges"]) != set(required)
            or causes != [state["pledges"][actor] for actor in required]
        ):
            raise ValueError("Aufbruch ohne rechtzeitig verfügbare Gruppe")
        state["bound"] = required
        state["departures"].append(identifier)
    elif kind != "advance":
        raise ValueError("Unbekannter Schritt")

    state["minute"] = minute
    events[identifier] = event


def receipt_id(report, actor, delivery):
    return "/".join((RUN, report, actor, delivery))


class Probe:
    def __init__(self, seed=SEED):
        self.seed = seed
        self.state = initial_state(seed)
        self.steps = []
        self.orders = {}
        self.end = checksum(header(seed))

    def submit(self, order, event):
        kind, identifier, *_ = event
        if order in self.orders:
            recorded = self.orders[order]
            if recorded != event:
                raise ValueError("Auftrag mit abweichendem Inhalt")
            return recorded
        if kind == "receipt" and identifier in self.state["events"]:
            recorded = self.state["events"][identifier]
            if recorded != event:
                raise ValueError("Empfang mit abweichendem Inhalt")
            return recorded
        apply_event(self.state, self.seed, event)
        step = {
            "run": RUN,
            "sequence": len(self.steps) + 1,
            "previous": self.end,
            "order": order,
            "event": event,
        }
        self.steps.append(step)
        self.orders[order] = event
        self.end = checksum(step)
        return event

    def save(self):
        return json.dumps({
            "header": header(self.seed),
            "steps": self.steps,
            "confirmed": len(self.steps),
            "end": self.end,
        })

    @classmethod
    def load(cls, seed, encoded):
        save = json.loads(encoded)
        if save["header"] != header(seed):
            raise ValueError("Ausgangsversion passt nicht")
        probe = cls(seed)
        for step in save["steps"][:save["confirmed"]]:
            if (
                step["run"] != RUN
                or step["sequence"] != len(probe.steps) + 1
                or step["previous"] != probe.end
                or step["event"][1] in probe.state["events"]
                or step["order"] in probe.orders
            ):
                raise ValueError("Widerspruch im bestätigten Verlauf")
            probe.submit(step["order"], step["event"])
        if len(probe.steps) != save["confirmed"] or probe.end != save["end"]:
            raise ValueError("Bestätigter Endstand fehlt")
        return probe


def start_report():
    probe = Probe()
    probe.submit("warn", ["warning", "warning", WARNING, [], "spieler"])
    probe.submit("start", ["advance", "start", START, []])
    probe.submit("report", ["report", "report", DEPARTURE, ["warning"], "spieler"])
    return probe


def receive(probe, actor, order):
    identifier = receipt_id("report", actor, "zustellung")
    return probe.submit(order, ["receipt", identifier, DEPARTURE, ["report"], actor, "zustellung"])


def resolve(probe, decisions):
    for actor, source in tuple(probe.state["pending"].items()):
        probe.submit(
            f"choose/{actor}",
            ["decision", f"choose/{actor}", probe.state["minute"], [source], actor, decisions[actor]],
        )
    group = probe.seed["group"]
    if (
        probe.state["minute"] <= DEPARTURE
        and not probe.state["bound"]
        and set(probe.state["pledges"]) == set(group)
    ):
        causes = [probe.state["pledges"][actor] for actor in group]
        probe.submit("leave", ["departure", "leave", probe.state["minute"], causes])


@pytest.mark.parametrize(
    ("recipients", "repeat"),
    [(VOLUNTEERS, False), (VOLUNTEERS[:1], False), (VOLUNTEERS[:1], True)],
    ids=["zwei-empfaenge", "ein-empfang", "doppelte-zustellung"],
)
def test_storage_probe_round_trip(recipients, repeat):
    results = []
    for reload in (False, True):
        probe = start_report()
        for actor in recipients:
            receive(probe, actor, f"receive/{actor}")
        if reload:
            before = deepcopy(probe.state)
            encoded = probe.save()
            probe = Probe.load(SEED, encoded)
            assert probe.state == Probe.load(SEED, encoded).state == before
        if repeat:
            before = deepcopy(probe.state)
            saved = probe.save()
            actor, = recipients
            assert receive(probe, actor, f"receive/{actor}") == receive(probe, actor, "retry")
            assert probe.state == before
            assert probe.save() == saved
        resolve(probe, dict.fromkeys(recipients, True))
        after = deepcopy(probe.state)
        resolve(probe, {})
        assert probe.state == after
        results.append(after)

        if recipients != VOLUNTEERS:
            probe.submit(
                "late-report",
                ["report", "late-report", DEPARTURE + 1, ["warning"], "spieler"],
            )
            second = VOLUNTEERS[1]
            source = receipt_id("late-report", second, "zustellung")
            probe.submit(
                "late-receipt",
                ["receipt", source, DEPARTURE + 1, ["late-report"], second, "zustellung"],
            )
            resolve(probe, {second: True})
            assert probe.state["minute"] == DEPARTURE + 1
            assert set(probe.state["pledges"]) == set(VOLUNTEERS)
            assert probe.state["bound"] == ()
            assert probe.state["departures"] == []

    continuous, restored = results
    expected_sources = {actor: receipt_id("report", actor, "zustellung") for actor in recipients}
    complete_group = recipients == VOLUNTEERS
    assert continuous == restored
    assert restored["minute"] == DEPARTURE
    assert restored["knowledge"] == {"spieler": "warning", **expected_sources}
    assert restored["pledges"] == {actor: f"choose/{actor}" for actor in recipients}
    assert restored["pending"] == {}
    assert restored["bound"] == (VOLUNTEERS if complete_group else ())
    assert restored["departures"] == (["leave"] if complete_group else [])


def test_storage_probe_rejects_other_seed_before_applying(monkeypatch):
    probe = start_report()
    encoded = probe.save()

    def unexpected_application(*_):
        pytest.fail("Der Versionsabgleich muss vor dem ersten Schritt erfolgen")

    with monkeypatch.context() as patch:
        patch.setitem(globals(), "apply_event", unexpected_application)
        with pytest.raises(ValueError, match="Ausgangsversion"):
            Probe.load({**SEED, "edition": 2}, encoded)
    assert probe.save() == encoded
    assert Probe.load(SEED, encoded).state == probe.state


@pytest.mark.parametrize("fabrication", ["fehlende-quelle", "doppelte-ereignis-id"])
def test_storage_probe_rejects_fabricated_history(fabrication):
    probe = start_report()
    first, second = VOLUNTEERS
    original = receive(probe, first, "first")
    encoded = probe.save()
    forged = json.loads(encoded)
    if fabrication == "fehlende-quelle":
        identifier = receipt_id("erfunden", second, "zustellung")
        event = ["receipt", identifier, DEPARTURE, ["erfunden"], second, "zustellung"]
        expected = "Ursache fehlt"
    else:
        event = [*original[:-1], "abweichender-vorgang"]
        expected = "Widerspruch"
    step = {
        "run": RUN,
        "sequence": forged["confirmed"] + 1,
        "previous": forged["end"],
        "order": "forged",
        "event": event,
    }
    forged["steps"].append(step)
    forged["confirmed"] += 1
    forged["end"] = checksum(step)

    with pytest.raises(ValueError, match=expected):
        Probe.load(SEED, json.dumps(forged))
    assert Probe.load(SEED, encoded).state == probe.state
