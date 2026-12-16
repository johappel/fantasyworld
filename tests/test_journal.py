"""Prüfung der Wiederherstellung und Schreibgrenzen mit synthetischen Läufen."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from server import journal
from server.library import Character, Library, WorkSnapshot


@pytest.fixture
def library(tmp_path):
    work = WorkSnapshot(
        version=1, title="Prüfwerk", setting="", preview="", characters=[],
        openings={"jona": "Prolog J", "hannah": "Prolog H", "custom": "Prolog"},
    )
    return Library(tmp_path / "test.sqlite3", work)


def event(event_id="e1", minute=11, cause="seed", before=False, after=True):
    return {
        "id": event_id, "minute": minute, "place": "Prüfort", "causes": [cause],
        "changes": [{"key": "flag", "before": before, "after": after}],
    }


def create(db, run_id="lauf"):
    return journal.create(db, run_id, {"edition": 1}, {"minute": 10, "flag": False})


def test_replay_retry_and_isolation(library):
    with library.transaction() as db:
        initial = create(db)
        other = create(db, "zweiter")
        assert set(initial) == {"origin", "initial", "state", "steps", "head"}
        first = journal.append(db, "lauf", initial["head"], "a1", event())
        second_event = event(event_id="e2", cause="e1", before=True, after=False)
        second = journal.append(db, "lauf", first["head"], "a2", second_event)

    restarted = Library(library.path, library.work)
    with restarted.transaction() as db:
        assert journal.load(db, "lauf") == second
        assert second["initial"] == {"minute": 10, "flag": False}
        assert second["state"] == {"minute": 11, "flag": False}
        assert second["steps"][1]["previous"] == first["head"]
        assert journal.append(db, "lauf", initial["head"], "a1", event()) == first
        with pytest.raises(journal.Conflict):
            journal.append(db, "lauf", initial["head"], "a1", event(after=None))
        with pytest.raises(journal.Conflict):
            journal.append(db, "lauf", first["head"], "a3", event())
        assert journal.load(db, "zweiter") == other
        journal.discard(db, "lauf")
        assert journal.ids(db) == ["zweiter"]
        assert db.execute("SELECT COUNT(*) FROM journal_steps").fetchone()[0] == 0


@pytest.mark.parametrize("invalid", [
    event(minute=9),
    event(minute=True),
    event(cause="unbekannt"),
    event(event_id="seed"),
    event(before=0),
    {**event(), "place": ""},
    {**event(), "changes": [{"key": "minute", "before": 10, "after": 11}]},
])
def test_invalid_event_leaves_end_unchanged(library, invalid):
    with library.transaction() as db:
        initial = create(db)
        with pytest.raises(journal.JournalError):
            journal.append(db, "lauf", initial["head"], "a1", invalid)
        assert journal.load(db, "lauf") == initial


@pytest.mark.parametrize("manipulation", [
    "DELETE FROM journal_steps",
    "UPDATE journal_steps SET head = 'falscher Schritt'",
    "UPDATE journal_runs SET head = 'falsches Ende'",
])
def test_loading_catches_corruption(library, manipulation):
    with library.transaction() as db:
        initial = create(db)
        journal.append(db, "lauf", initial["head"], "a1", event())
        db.execute(manipulation)
    with library.transaction() as db, pytest.raises(journal.JournalError):
        journal.load(db, "lauf")


def test_two_writers_using_same_head_confirm_one_step(library):
    with library.transaction() as db:
        initial = create(db)

    def try_append(order):
        try:
            with library.transaction() as db:
                return journal.append(db, "lauf", initial["head"], order, event(event_id=order))
        except journal.Conflict:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(try_append, ("a1", "a2")))
    confirmed, = [result for result in results if result is not None]
    with library.transaction() as db:
        assert journal.load(db, "lauf") == confirmed


def test_variant_binds_to_original_work_and_needs_explicit_initial_state(library):
    character = Character(
        role="custom", name="Mira", age=31, occupation="Busfahrerin", status="open", profile="youth",
    )
    variant = library.start("start", character, lambda: None)
    with library.transaction() as db:
        archived = tuple(db.execute("SELECT seed, digest, work_digest FROM variants").fetchone())
    assert library.load_journal(variant.id) is None
    with pytest.raises(journal.JournalError):
        library.append_journal(variant.id, None, "a1", event())
    initial = {"minute": 10, "flag": False}
    with pytest.raises(journal.JournalError):
        library.append_journal(variant.id, None, "a1", event(cause="unbekannt"), initial=initial)
    assert library.load_journal(variant.id) is None

    first = library.append_journal(variant.id, None, "a1", event(), initial=initial)
    new_work = library.work.model_copy(update={"title": "Spätere Fassung"})
    restarted = Library(library.path, new_work)
    second = restarted.append_journal(
        variant.id, first["head"], "a2", event(event_id="e2", cause="e1", before=True, after=False),
    )
    assert restarted.load_journal(variant.id) == second
    assert restarted.append_journal(variant.id, None, "a1", event(), initial=initial) == first
    assert first["origin"]["checksum"] == archived[1]
    assert first["origin"]["work_digest"] == archived[2]
    with restarted.transaction() as db:
        assert tuple(db.execute("SELECT seed, digest, work_digest FROM variants").fetchone()) == archived
