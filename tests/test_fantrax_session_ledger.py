"""The run's session folder and login count in scripts/run_pipeline.py and
etl_run_log (#525). The scraper that wrote the ledger is gone (#857), but the
run still opens, reads and removes the folder until the cleanup of
run_pipeline.py takes the code out; these tests hold what stays. Fakes only: no
browser, no network, no login.
"""
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import etl_run_log as rl  # noqa: E402
import run_pipeline as rp  # noqa: E402
from test_run_log import pipe  # noqa: E402,F401  (the fixture)


def test_a_run_with_no_ledger_counts_zero():
    folder = rp.open_fantrax_session()
    try:
        assert rp.fantrax_logins(folder) == []
    finally:
        rp.close_fantrax_session(folder)
    assert rp.fantrax_logins(None) == []


def test_the_folder_and_the_variable_are_gone_when_the_run_closes():
    folder = rp.open_fantrax_session()
    assert os.environ[rp.FANTRAX_SESSION_DIR_ENV] == str(folder)
    assert folder.is_dir()
    rp.close_fantrax_session(folder)
    assert rp.FANTRAX_SESSION_DIR_ENV not in os.environ
    assert not folder.exists()


class Recorder:
    def __init__(self, monkeypatch):
        self.updates = []
        monkeypatch.setattr(rl, "enabled", lambda: True)
        monkeypatch.setattr(rl, "_count", lambda sql: 0)
        monkeypatch.setattr(rl, "_write", self._write)

    def _write(self, sql, params):
        if sql.startswith("UPDATE"):
            self.updates.append((sql, params))


@pytest.fixture
def logged(monkeypatch, pipe):
    rec = Recorder(monkeypatch)
    seen = {}

    def steps_log_in(n):
        def mid_run():
            folder = Path(os.environ[rp.FANTRAX_SESSION_DIR_ENV])
            seen["folder"] = folder
            with (folder / rp.FANTRAX_LOGIN_LEDGER).open("a", encoding="utf-8") as f:
                f.write("04a_fantrax_weekly_scrape.py\n" * n)
        pipe.mid_run = mid_run

    return rec, seen, steps_log_in


def test_the_run_log_row_carries_the_count(pipe, logged):
    rec, seen, steps_log_in = logged
    steps_log_in(1)
    assert pipe.run() == 0
    sql, params = rec.updates[-1]
    assert "fantrax_logins = %s" in sql
    assert params[-2] == 1
    assert not seen["folder"].exists()
    assert rp.FANTRAX_SESSION_DIR_ENV not in os.environ
    assert not pipe.summary().startswith("⚠️")


def test_a_run_with_no_login_writes_zero(pipe, logged):
    rec, seen, steps_log_in = logged
    steps_log_in(0)
    assert pipe.run() == 0
    assert rec.updates[-1][1][-2] == 0


def test_a_second_login_is_counted_and_warned(pipe, logged):
    rec, seen, steps_log_in = logged
    steps_log_in(2)
    assert pipe.run() == 0
    assert rec.updates[-1][1][-2] == 2
    assert "2 Fantrax logins" in pipe.summary()


def test_a_run_that_raises_still_writes_the_count_and_cleans_up(pipe, logged):
    rec, seen, steps_log_in = logged
    steps_log_in(1)
    boom = pipe.mid_run

    def raising():
        boom()
        raise RuntimeError("step blew up")
    pipe.mid_run = raising
    with pytest.raises(RuntimeError):
        pipe.run()
    sql, params = rec.updates[-1]
    assert params[1] == "failed"
    assert params[-2] == 1
    assert not seen["folder"].exists()
    assert rp.FANTRAX_SESSION_DIR_ENV not in os.environ


def test_a_blocked_step_holds_its_chain_and_the_run_log_names_the_cap(pipe, logged):
    rec, seen, steps_log_in = logged
    pipe.results = [{"name": "s1", "status": "failed", "detail": ""}]

    def mid_run():
        folder = Path(os.environ[rp.FANTRAX_SESSION_DIR_ENV])
        (folder / rp.FANTRAX_LOGIN_LEDGER).write_text("a.py\nb.py\n", encoding="utf-8")
        (folder / rp.FANTRAX_BLOCKED_LEDGER).write_text("04t_fantrax_transaction_history.py\n",
                                                       encoding="utf-8")
    pipe.mid_run = mid_run
    assert pipe.run() == 1
    sql, params = rec.updates[-1]
    assert params[1] == "failed"
    assert "Fantrax login cap reached (1 step(s) blocked)" in params[4]
    assert "step s1 failed" in params[4]
    assert params[-2] == 2
    assert pipe.committed[0]["publish"] == []
    assert pipe.committed[0]["restore"] == ["dim_a"]
    assert pipe.summary().startswith("⚠️ Fantrax login cap reached")


def test_failure_summary_names_the_cap_with_no_script_name():
    text = rl.failure_summary([], None, "", ["04t_fantrax_transaction_history.py"])
    assert text == "Fantrax login cap reached (1 step(s) blocked)"


def test_a_dry_run_makes_no_folder(pipe, logged):
    rec, seen, steps_log_in = logged
    pipe.mid_run = lambda: seen.update(env=os.environ.get(rp.FANTRAX_SESSION_DIR_ENV))
    assert pipe.run("--dry-run") == 0
    assert seen["env"] is None
    assert rec.updates == []
