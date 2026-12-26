"""Step 02l, the owners' contract choices and their deadlines (#962, ADR-0025 decision 3).

The step's logic, against an in-memory store that stands in for the seam: what the
role sees, what is published, and what each write did. The reads on the real
database (what etl_writer is shown, the types) are in tests/test_migrations_apply.py.
"""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import etl_helpers as etl

step = importlib.import_module("02l_contract_choices")

STAMP = "datetime64[us, UTC]"
PASSED = pd.Timestamp("2026-11-19T17:00:00Z")
LATER = pd.Timestamp("2027-02-15T17:00:00Z")
FINAL = pd.Timestamp("2027-03-01T04:59:59Z")


def stamps(values):
    return pd.to_datetime(list(values), utc=True).astype(STAMP)


def choices(*rows):
    """(team_key, scorer_id, choice, origin, changed_at) as the published columns."""
    frame = pd.DataFrame({
        "season_id": ["S1"] * len(rows), "team_key": [r[0] for r in rows],
        "scorer_id": [r[1] for r in rows], "choice_kind": ["fa_keep"] * len(rows),
        "choice": [r[2] for r in rows], "origin": [r[3] for r in rows],
        "changed_at": stamps(r[4] for r in rows)})
    return frame[step.FACT_COLUMNS]


def windows(*rows):
    """(choice_kind, deadline_at, final_at)."""
    frame = pd.DataFrame({
        "season_id": ["S1"] * len(rows), "choice_kind": [r[0] for r in rows],
        "deadline_at": stamps(r[1] for r in rows), "final_at": stamps(r[2] for r in rows)})
    return frame[step.WINDOW_COLUMNS]


class Store:
    """The seam as the step sees it: the two source tables as the role shows them
    (so only rows already visible are put in), and the published tables."""

    def __init__(self):
        self.source = {step.SOURCE_FACT: step.empty(step.FACT), step.SOURCE_WINDOW: step.empty(step.WINDOW)}
        self.published = {}
        self.writes = []
        self.asked = []

    def read_source(self, schema, name, columns=None):
        self.asked.append((schema, name, list(columns)))
        frame = self.source[(schema, name)]
        if frame.empty:
            raise etl.TableNotFound(f"{schema}.{name}")
        return frame[list(columns)].reset_index(drop=True)

    def read_table(self, name, columns=None):
        frame = self.published.get(name)
        if frame is None or frame.empty:
            raise etl.TableNotFound(name)
        return frame.copy()

    def write_table_checked(self, name, df, *, reads, check, mode="upsert"):
        problems = check({t: self.published.get(t) for t in reads})
        if problems:
            return etl.Checked(problems, None)
        old = self.published.get(name, step.empty(name))
        both = pd.concat([old, df], ignore_index=True).drop_duplicates(subset=step.FACT_KEY, keep="last")
        self.published[name] = both.reset_index(drop=True)
        self.writes.append((name, mode, len(df)))
        return etl.Checked([], len(both))

    def write_table(self, name, df, *, mode="replace", **_):
        self.published[name] = df.reset_index(drop=True)
        self.writes.append((name, mode, len(df)))
        return len(df)


@pytest.fixture
def store(monkeypatch):
    s = Store()
    monkeypatch.setattr(etl, "source_available", lambda: True)
    for name in ("read_source", "read_table", "write_table_checked", "write_table"):
        monkeypatch.setattr(etl, name, getattr(s, name))
    return s


def two_windows():
    return windows(("resign", PASSED, FINAL), ("fa_keep", LATER, FINAL))


def first_choices():
    return choices(("T1", "a", "keep", "app", PASSED), ("T1", "b", "let_go", "loader", PASSED),
                   ("T2", "a", "keep", "app", PASSED))


def test_with_no_database_it_says_so_writes_nothing_and_succeeds(monkeypatch, capsys):
    monkeypatch.setattr(etl, "source_available", lambda: False)
    monkeypatch.setattr(etl, "write_table", lambda *a, **k: pytest.fail("wrote"))
    monkeypatch.setattr(etl, "write_table_checked", lambda *a, **k: pytest.fail("wrote"))
    assert step.run() == 0
    assert step.NO_DATABASE in capsys.readouterr().out


def test_the_first_run_publishes_what_the_role_sees(store, capsys):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    assert len(store.published[step.FACT]) == 3
    assert len(store.published[step.WINDOW]) == 2
    assert capsys.readouterr().out.count("new 3") == 1


def test_a_second_run_with_nothing_changed_writes_nothing(store, capsys):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    done = list(store.writes)
    capsys.readouterr()
    assert step.run() == 0
    assert store.writes == done
    out = capsys.readouterr().out
    assert f"{step.FACT}: nothing to write" in out and f"{step.WINDOW}: nothing to write" in out


def test_a_corrected_row_is_carried_and_keeps_its_commissioner_origin(store):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    fixed = first_choices()
    fixed.loc[1, ["choice", "origin", "changed_at"]] = ["keep", "commissioner", pd.Timestamp("2026-11-25T09:00:00Z")]
    fixed["changed_at"] = fixed["changed_at"].astype(STAMP)
    store.source[step.SOURCE_FACT] = fixed
    before = len(store.writes)
    assert step.run() == 0
    assert store.writes[before:] == [(step.FACT, "upsert", 1)]
    row = store.published[step.FACT].set_index(step.FACT_KEY).loc[("S1", "T1", "b", "fa_keep")]
    assert (row["choice"], row["origin"]) == ("keep", "commissioner")
    assert len(store.published[step.FACT]) == 3


def test_a_published_choice_that_is_gone_fails_and_writes_nothing(store, capsys):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    done, kept = list(store.writes), store.published[step.FACT].copy()
    store.source[step.SOURCE_FACT] = first_choices().iloc[:2]
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL))
    assert step.run() == 1
    assert store.writes == done
    pd.testing.assert_frame_equal(store.published[step.FACT], kept)
    assert "FAILED: fact_contract_choices: 1 published choice(s) are not in the source" in capsys.readouterr().out


def test_no_visible_choice_at_all_fails_when_one_was_published(store):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    store.source[step.SOURCE_FACT] = step.empty(step.FACT)
    assert step.run() == 1


def resign_choice():
    row = choices(("T1", "a", "resign", "app", PASSED))
    row["choice_kind"] = "resign"
    return row


def test_a_window_with_published_choices_whose_deadline_is_gone_from_the_source_fails_and_writes_nothing(store, capsys):
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    done, kept = list(store.writes), store.published[step.WINDOW].copy()
    store.source[step.SOURCE_WINDOW] = windows(("fa_keep", LATER, FINAL))
    assert step.run() == 1
    assert store.writes == done
    pd.testing.assert_frame_equal(store.published[step.WINDOW], kept)
    assert "FAILED: dim_choice_window: 1 window(s) with published choices have no deadline in the source" \
        in capsys.readouterr().out


def test_a_source_that_shows_no_deadline_at_all_fails_and_writes_nothing(store, capsys):
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = step.empty(step.WINDOW)
    assert step.run() == 1
    assert store.writes == []
    assert "FAILED: dim_choice_window: the source shows no deadline at all" in capsys.readouterr().out


def test_a_source_that_shows_no_deadline_fails_after_a_publication_too(store):
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    done = list(store.writes)
    store.source[step.SOURCE_WINDOW] = step.empty(step.WINDOW)
    assert step.run() == 1
    assert store.writes == done
    assert len(store.published[step.WINDOW]) == 2


def test_a_deadline_is_copied_as_it_stands_a_passed_one_included(store):
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    moved = PASSED + pd.Timedelta(days=1)
    store.source[step.SOURCE_WINDOW] = windows(("resign", moved, FINAL), ("fa_keep", LATER, FINAL))
    assert step.run() == 0
    assert store.published[step.WINDOW].set_index("choice_kind").loc["resign", "deadline_at"] == moved


MOVED = pd.Timestamp("2027-02-17T17:00:00Z")


def published_with_an_open_window(store):
    """The first run: `resign` passed with its choice, `fa_keep` open (2027-02-15 17:00)."""
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    assert store.published[step.WINDOW].set_index("choice_kind").loc["fa_keep", "deadline_at"] == LATER


def test_a_deadline_moved_on_its_last_day_is_followed_by_the_next_run_and_every_one_after(store):
    published_with_an_open_window(store)
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL), ("fa_keep", MOVED, FINAL))
    for _ in range(2):
        assert step.run() == 0
        assert store.published[step.WINDOW].set_index("choice_kind").loc["fa_keep", "deadline_at"] == MOVED
    assert len(store.published[step.FACT]) == 1


def test_a_deadline_removed_on_its_last_day_is_followed_by_the_next_run(store):
    published_with_an_open_window(store)
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL))
    assert step.run() == 0
    assert list(store.published[step.WINDOW]["choice_kind"]) == ["resign"]


def test_the_choices_of_the_moved_window_are_published_once_it_passes_and_then_hold_it(store, capsys):
    published_with_an_open_window(store)
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL), ("fa_keep", MOVED, FINAL))
    store.source[step.SOURCE_FACT] = pd.concat(
        [resign_choice(), choices(("T1", "a", "keep", "app", MOVED))], ignore_index=True)
    assert step.run() == 0
    assert len(store.published[step.FACT]) == 2
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL))
    done = list(store.writes)
    assert step.run() == 1
    assert store.writes == done
    assert "1 window(s) with published choices have no deadline" in capsys.readouterr().out


def test_a_published_choice_is_still_never_unpublished_when_a_deadline_was_moved(store):
    published_with_an_open_window(store)
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL), ("fa_keep", MOVED, FINAL))
    store.source[step.SOURCE_FACT] = step.empty(step.FACT)
    done = list(store.writes)
    assert step.run() == 1
    assert store.writes == done


def test_an_open_deadline_follows_the_source(store):
    store.source[step.SOURCE_FACT] = resign_choice()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    moved = LATER + pd.Timedelta(days=3)
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL), ("fa_keep", moved, FINAL))
    assert step.run() == 0
    shown = store.published[step.WINDOW].set_index("choice_kind")
    assert shown.loc["fa_keep", "deadline_at"] == moved
    store.source[step.SOURCE_WINDOW] = windows(("resign", PASSED, FINAL))
    assert step.run() == 0
    assert list(store.published[step.WINDOW]["choice_kind"]) == ["resign"]


def test_the_step_asks_for_no_column_the_tables_do_not_publish(store):
    store.source[step.SOURCE_FACT] = first_choices()
    store.source[step.SOURCE_WINDOW] = two_windows()
    assert step.run() == 0
    asked = {(s, n): c for s, n, c in store.asked}
    assert asked[step.SOURCE_FACT] == step.FACT_COLUMNS
    assert asked[step.SOURCE_WINDOW] == step.WINDOW_COLUMNS


@pytest.mark.parametrize("table", ["fact_contract_choices", "dim_choice_window"])
def test_no_published_column_holds_who_changed_a_choice_its_price_or_a_note(table):
    names = [c["name"] for c in etl._table_entry(table)["columns"]]
    for forbidden in ("changed_by", "locked_value", "action_id", "note", "reason", "decided_by"):
        assert not [n for n in names if forbidden in n], (table, forbidden)


def test_the_timestamps_are_published_zone_aware():
    for table, column in (("fact_contract_choices", "changed_at"), ("dim_choice_window", "deadline_at"),
                          ("dim_choice_window", "final_at")):
        col = next(c for c in etl._table_entry(table)["columns"] if c["name"] == column)
        assert (col["dtype"], col["sql_type"]) == (STAMP, "timestamptz")


def test_a_failure_prints_the_error_kind_and_never_a_value(monkeypatch, capsys):
    def boom(**_):
        raise RuntimeError("secret-looking-value")
    monkeypatch.setattr(step, "run", boom)
    assert step.main() == 1
    out = capsys.readouterr().out
    assert "RuntimeError" in out and "secret-looking-value" not in out
