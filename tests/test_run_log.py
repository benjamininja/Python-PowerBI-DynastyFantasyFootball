"""ops.etl_run_log, written by scripts/run_pipeline.py (#137, ADR-0018
decision 11).

The unit cases need no server. The [pg] cases run main() against the
throwaway database in TEST_DATABASE_URL, as the etl_writer login; with it
unset they skip, and REQUIRE_TEST_DATABASE=1 (the storage-pg CI job) makes a
skip a failure. A case never touches a row it did not insert.
"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import etl_run_log as rl  # noqa: E402
import run_pipeline as rp  # noqa: E402

pytestmark = pytest.mark.pg

SENTINEL = "SENTINEL-CELL-VALUE-91827"
UNREACHABLE = "postgresql://runlog_user:hunter2-pw@127.0.0.1:1/none"
HEAD = "a" * 40


def database_url():
    required = bool(os.environ.get("REQUIRE_TEST_DATABASE"))
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        if required:
            pytest.fail("REQUIRE_TEST_DATABASE is set but TEST_DATABASE_URL is not", pytrace=False)
        pytest.skip("TEST_DATABASE_URL is not set")
    try:
        import psycopg  # noqa: F401
    except ImportError:
        if required:
            pytest.fail("REQUIRE_TEST_DATABASE is set but psycopg is not installed", pytrace=False)
        pytest.skip("psycopg is not installed")
    return url


class Pipeline:
    """main() with the steps, checks, commit and Discord stubbed out."""

    def __init__(self, monkeypatch, tmp_path):
        self.mp = monkeypatch
        self.notified = []
        self.committed = []
        self.results = [{"name": "s1", "status": "ok", "detail": ""}]
        self.commit_line = "committed + merged 1 parquet file(s) via data PR #1"
        self.landed_sha = "b" * 40
        self.mid_run = None
        self.counts = {"dim_a": 3}
        mp = monkeypatch
        mp.setattr(rp, "_load_04a", lambda: SimpleNamespace(
            CFG=None, derive_week_label=lambda cfg: "PRE"))
        mp.setattr(rp, "derive_phase", lambda: "OFFSEASON")
        mp.setattr(rp, "build_steps", lambda profile: [{"name": "s1", "chain": "c1"}])
        mp.setattr(rp, "run_steps", self._run_steps)
        mp.setattr(rp.etl_checks, "load_registry", lambda: {})
        mp.setattr(rp.etl_checks, "chain_tables", lambda reg: {"c1": ["dim_a"]})
        mp.setattr(rp.etl_checks, "run_suite", lambda tables=None, accept=None: [])
        mp.setattr(rp.etl_checks, "file_review",
                   lambda results, run_id: {"open": 0, "opened": 0, "cleared": 0, "repeated": 0})
        mp.setattr(rp, "review_counts", lambda: {})
        mp.setattr(rp, "commit_data", self._commit_data)
        mp.setattr(rp, "notify", self.notified.append)
        mp.setattr(rp, "OUT_DIR", tmp_path)
        mp.setattr(rl, "head_sha", lambda repo: HEAD)
        mp.setattr(rl, "row_counts", lambda tables: {t: self.counts[t] for t in tables})
        self.summary_file = tmp_path / "pipeline_summary.md"

    def _run_steps(self, steps, phase, only, dry_run, groups=None):
        if self.mid_run:
            self.mid_run()
        if isinstance(self.results, BaseException):
            raise self.results
        return self.results

    def _commit_data(self, *args, **kwargs):
        self.committed.append(kwargs)
        if rl.data_merged(self.commit_line):
            kwargs["landed"].update(pr=1, sha=self.landed_sha)
        return self.commit_line

    def run(self, *argv):
        self.mp.setattr(sys, "argv", ["run_pipeline.py", *argv])
        return rp.main()

    def summary(self):
        """The run's summary: pipeline_summary.md. A run that did not fail
        posts none of it to Discord (#785)."""
        return self.summary_file.read_text(encoding="utf-8")


@pytest.fixture
def pipe(monkeypatch, tmp_path):
    return Pipeline(monkeypatch, tmp_path)


class TestHelpers:
    def test_first_line_is_one_line_without_the_url_or_password(self, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        exc = RuntimeError(f"bad {UNREACHABLE} for hunter2-pw\nDETAIL: Failing row contains ({SENTINEL})")
        line = rl.first_line(exc)
        assert "\n" not in line
        for hidden in (UNREACHABLE, "hunter2-pw", "DETAIL", SENTINEL):
            assert hidden not in line

    def test_first_line_of_an_empty_message_names_the_error_type(self):
        assert rl.first_line(KeyError()) == "KeyError"

    def test_status(self):
        assert rl.final_status(1, "committed + merged 2 parquet file(s) via data PR #7") == "failed"
        assert rl.final_status(0, "committed + merged 2 parquet file(s) via data PR #7") == "published"
        assert rl.final_status(1, "ABORTED: data PR #7 left open, required check failed (tests)") == "failed"
        assert rl.final_status(0, "committed 2 file(s), push skipped (--no-push)") == "committed"
        assert rl.final_status(0, "no data changes — commit skipped") == "committed"
        assert rl.final_status(0, "commit skipped (flag)") == "committed"
        assert rl.final_status(0, "commit skipped: on branch 'x', not main") == "committed"

    def test_failure_summary_names_steps_and_checks_but_no_detail(self):
        results = [{"name": "s_core", "status": "failed", "detail": SENTINEL},
                   {"name": "s_two", "status": "skipped", "detail": SENTINEL},
                   {"name": "s_ok", "status": "ok", "detail": ""}]
        plan = {"failed": {"fantrax_core": ["step s_core failed", f"grain dim_a: {SENTINEL}"]}}
        text = rl.failure_summary(results, plan, f"ABORTED: push failed: {SENTINEL}")
        assert text == ("Chain fantrax_core held; step s_core failed; step s_two skipped; "
                        "grain dim_a; ABORTED: push failed")
        assert SENTINEL not in text

    def test_failure_summary_leaves_a_season_hold_out(self):
        plan = {"failed": {"nflverse": ["step s1 failed"]},
                "held": {"fantrax_core": ["Fantrax reports season 2027-2028", f"grain dim_a: {SENTINEL}"]}}
        text = rl.failure_summary([{"name": "s1", "status": "failed", "detail": ""}], plan, "committed")
        assert text == "Chain nflverse held; step s1 failed"

    def test_a_season_hold_note_is_not_a_held_chain_and_reads_back(self):
        note = "Gate grain dim_a would fail, Chain fantrax_core held for the season"
        assert rl.held_chains(f"Chain nflverse held; {note}") == ["nflverse"]
        assert rl.season_held(f"Chain nflverse held; {note}") == [("fantrax_core", ["grain dim_a"])]

    def test_failure_summary_names_a_failed_roster_capture_and_holds_no_chain(self):
        failed = {"name": "roster_shadow", "status": "failed", "detail": f"[shadow] stopped: {SENTINEL}"}
        ok = {"name": "roster_shadow", "status": "ok", "detail": "[shadow] roster_capture: wrote 6 row(s)"}
        assert rl.failure_summary([], {"failed": {}}, "committed", [], None, failed) == (
            "step roster_shadow failed (no Chain held)")
        access = {"name": "access_loads", "status": "failed", "detail": ""}
        assert rl.failure_summary([], {"failed": {}}, "committed", [], access, failed) == (
            "step access_loads failed (no Chain held); step roster_shadow failed (no Chain held)")
        assert rl.failure_summary([], {"failed": {}}, "committed", [], None, ok) == "run exited non-zero"

    def test_failure_summary_with_no_reason_still_says_something(self):
        assert rl.failure_summary([], None, "") == "run exited non-zero"

    def test_row_counts_marks_an_unreadable_table(self, monkeypatch):
        import etl_helpers as etl

        def read_table(name):
            if name == "gone":
                raise etl.TableNotFound(name)
            return [1, 2, 3]
        monkeypatch.setattr(etl, "read_table", read_table)
        assert rl.row_counts(["there", "gone"]) == {"there": 3, "gone": -1}


class TestNoRunLog:
    @pytest.fixture
    def connects(self, monkeypatch):
        calls = []
        monkeypatch.setattr(rl, "_connect", lambda: calls.append(1))
        return calls

    def test_no_url_writes_nothing_and_the_run_is_unchanged(self, pipe, connects, capsys):
        assert pipe.run() == 0
        assert connects == []
        assert pipe.committed
        assert not pipe.summary().startswith("⚠️")
        assert f"{rl.URL_ENV} not set - run log skipped" in capsys.readouterr().out

    def test_dry_run_writes_nothing(self, pipe, connects, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        assert pipe.run("--dry-run") == 0
        assert connects == []

    def test_check_only_writes_nothing(self, pipe, connects, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        monkeypatch.setattr(rp, "check_only", lambda accepted: 0)
        assert pipe.run("--check-only") == 0
        assert connects == []

    def test_a_trigger_outside_the_list_is_refused(self, pipe):
        with pytest.raises(SystemExit) as stopped:
            pipe.run("--trigger", "hourly")
        assert stopped.value.code == 2


class TestTheRosterCaptureInARun:
    """main() with the capture hook (#551 brief 3): a failure turns the run red and
    leaves every Chain's verdict as it was; the hook gets the instant the run began."""

    FAILED = {"name": "roster_shadow", "status": "failed",
              "detail": "[shadow] stopped: roster reply: 1 team(s) of dim_fantasy_teams lacking, 0 not in it; "
                        "nothing written"}
    OK = {"name": "roster_shadow", "status": "ok",
          "detail": "[shadow] roster_capture: wrote 6 row(s), 6 new: 6 on a roster, 0 on no roster by "
                    "pool_status (none), 0 of them held from the capture before"}

    def test_a_failing_capture_turns_the_run_red_and_leaves_every_chain_as_it_was(self, pipe):
        pipe.mp.setattr(rp, "run_roster_shadow", lambda *a, **k: self.FAILED)
        assert pipe.run() == 1
        assert pipe.committed and pipe.committed[0]["publish"] == ["dim_a"] and pipe.committed[0]["restore"] == []
        summary = pipe.summary()
        assert "❌ roster_shadow (no Chain: a failure here holds no data Chain)" in summary
        assert "[shadow] stopped: roster reply" in summary and "🛑" not in summary
        assert "✅ c1: published" in summary

    def test_a_failing_capture_is_named_in_the_notice(self, pipe):
        pipe.mp.setattr(rp, "run_roster_shadow", lambda *a, **k: self.FAILED)
        assert pipe.run() == 1
        assert len(pipe.notified) == 1
        assert "❌ roster_shadow" in pipe.notified[0] and "[shadow] stopped: roster reply" in pipe.notified[0]
        assert "🛑" not in pipe.notified[0]

    def test_a_capture_that_passed_changes_nothing_and_its_counts_are_in_the_summary(self, pipe):
        pipe.mp.setattr(rp, "run_roster_shadow", lambda *a, **k: self.OK)
        assert pipe.run() == 0
        assert pipe.committed[0]["publish"] == ["dim_a"]
        assert pipe.notified == []
        assert "✅ roster_shadow" in pipe.summary() and "wrote 6 row(s)" in pipe.summary()

    def test_a_failing_capture_and_a_failing_access_load_are_both_named_in_the_run_error(self, pipe):
        pipe.mp.setattr(rp, "run_roster_shadow", lambda *a, **k: self.FAILED)
        pipe.mp.setattr(rp, "run_access_loads", lambda *a, **k: {"name": "access_loads", "status": "failed",
                                                                 "detail": "access: load failed"})
        assert pipe.run() == 1
        assert "❌ access_loads" in pipe.notified[0] and "❌ roster_shadow" in pipe.notified[0]

    def test_the_hook_gets_the_instant_the_run_began_and_runs_after_the_steps(self, pipe):
        seen = {}

        def hook(dry_run, no_commit, only, groups, since, **kw):
            seen["since"] = since
            return None
        pipe.mid_run = lambda: seen.update(steps=rp.datetime.now(rp.timezone.utc))
        pipe.mp.setattr(rp, "run_roster_shadow", hook)
        before = rp.datetime.now(rp.timezone.utc)
        assert pipe.run() == 0
        assert before <= seen["since"] <= seen["steps"] and seen["since"].tzinfo is not None


class TestEnvFileFallback:
    def write_env(self, monkeypatch, tmp_path, text):
        path = tmp_path / "fallback.env"
        path.write_text(text, encoding="utf-8")
        monkeypatch.setattr(rl, "ENV_FILE", path)

    def test_pytest_cannot_find_the_live_url(self):
        assert rl.URL_ENV not in os.environ
        assert rl.ENV_FILE != REPO / ".env"
        assert not rl.ENV_FILE.exists()
        assert rl.database_url() is None
        assert not rl.enabled()

    def test_the_file_line_is_read_the_way_notify_reads_its_key(self, monkeypatch, tmp_path):
        self.write_env(monkeypatch, tmp_path,
                       f"# {rl.URL_ENV}=postgresql://commented.invalid/x\n"
                       "OTHER=1\n"
                       f"  {rl.URL_ENV}=\"postgresql://file.invalid/db\"  \n")
        assert rl.database_url() == "postgresql://file.invalid/db"

    @pytest.mark.parametrize("line", [
        "export KEY=postgresql://file.invalid/db",
        "KEY = postgresql://file.invalid/db",
        "export KEY = \"postgresql://file.invalid/db\"",
        "KEY=postgresql://file.invalid/db # the live one",
        "KEY='postgresql://file.invalid/db' # the live one",
        "  KEY=postgresql://file.invalid/db\t# tab comment",
    ])
    def test_the_dotenv_forms_a_shell_or_editor_writes_are_read(self, monkeypatch, tmp_path, line):
        path = tmp_path / "forms.env"
        path.write_text(f"OTHER=1\n{line}\n", encoding="utf-8")
        assert rl.env_value("KEY", path) == "postgresql://file.invalid/db"

    @pytest.mark.parametrize("text", ["# KEY=x\n", "KEYS=x\n", "export OTHER=x\n", "KEY=# only a comment\n", "KEY=\"\"\n"])
    def test_lines_that_are_not_the_key_are_skipped(self, tmp_path, text):
        path = tmp_path / "skip.env"
        path.write_text(text, encoding="utf-8")
        assert rl.env_value("KEY", path) is None

    def test_notify_reads_its_webhook_with_the_same_parser(self, monkeypatch, tmp_path):
        (tmp_path / ".env").write_text("export DISCORD_WEBHOOK_URL = 'https://hook.invalid/x' # note\n",
                                       encoding="utf-8")
        monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
        monkeypatch.setattr(rp, "REPO", tmp_path)
        sent = []
        monkeypatch.setattr(rp.urllib.request, "urlopen", lambda req, timeout=None: sent.append(req.full_url))
        rp.notify("hello")
        assert sent == ["https://hook.invalid/x"]

    def test_the_environment_wins_over_the_file(self, monkeypatch, tmp_path):
        self.write_env(monkeypatch, tmp_path, f"{rl.URL_ENV}=postgresql://file.invalid/db\n")
        monkeypatch.setenv(rl.URL_ENV, "postgresql://env.invalid/db")
        assert rl.database_url() == "postgresql://env.invalid/db"

    @pytest.mark.parametrize("text", ["", "OTHER=1\n", f"{rl.URL_ENV}=\n"])
    def test_a_file_without_the_key_is_not_a_url(self, monkeypatch, tmp_path, text):
        self.write_env(monkeypatch, tmp_path, text)
        assert rl.database_url() is None

    def test_a_run_uses_the_file_url_and_prints_nothing_of_it(self, pipe, monkeypatch, tmp_path, capsys):
        self.write_env(monkeypatch, tmp_path, f"{rl.URL_ENV}={UNREACHABLE}\n")
        seen = []

        class Conn:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                seen.append(sql.split()[0])
                return SimpleNamespace(fetchone=lambda: (0,))
        monkeypatch.setattr(rl, "_connect", Conn)
        assert pipe.run() == 0
        assert seen == ["SET", "SELECT", "SET", "INSERT", "SET", "UPDATE", "SET", "SELECT"]
        shown = capsys.readouterr()
        assert "hunter2-pw" not in shown.out + shown.err + "".join(pipe.notified)

    def test_an_error_with_the_file_url_in_it_is_scrubbed(self, monkeypatch, tmp_path):
        self.write_env(monkeypatch, tmp_path, f"{rl.URL_ENV}={UNREACHABLE}\n")
        line = rl.first_line(RuntimeError(f"cannot use {UNREACHABLE}"))
        assert UNREACHABLE not in line and "hunter2-pw" not in line


class TestUnreachable:
    def test_the_run_goes_on_and_the_summary_leads_with_the_warning(self, pipe, monkeypatch, capsys):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        assert pipe.run() == 0
        assert len(pipe.committed) == 1
        first = pipe.summary().splitlines()[0]
        assert first.startswith("⚠️ run log not written: ")
        assert first.endswith("The Supabase project may be paused; resume it from the dashboard.")
        assert len(pipe.notified) == 1 and pipe.notified[0].splitlines()[0] == first
        shown = capsys.readouterr()
        assert "hunter2-pw" not in shown.out + shown.err + "".join(pipe.notified)

    def test_a_crash_after_a_failed_log_write_still_sends_the_warning(self, pipe, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        pipe.results = RuntimeError(SENTINEL)
        with pytest.raises(RuntimeError):
            pipe.run()
        assert len(pipe.notified) == 1
        assert pipe.notified[0].startswith("⚠️ run log not written: ")
        assert "RuntimeError" in pipe.notified[0] and SENTINEL not in pipe.notified[0]

    def test_a_crash_with_a_working_log_posts_the_failure_alone(self, pipe, monkeypatch):
        pipe.results = RuntimeError(SENTINEL)
        with pytest.raises(RuntimeError):
            pipe.run()
        assert len(pipe.notified) == 1
        assert pipe.notified[0].startswith("**Pipeline ")
        assert "RuntimeError" in pipe.notified[0] and SENTINEL not in pipe.notified[0]

    def test_a_failed_run_keeps_its_exit_code(self, pipe, monkeypatch):
        import psycopg
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)

        def refused():
            raise psycopg.OperationalError("connection failed: Connection refused")
        monkeypatch.setattr(rl, "_connect", refused)
        pipe.results = [{"name": "s1", "status": "failed", "detail": "boom"}]
        assert pipe.run() == 1
        assert pipe.notified[0].startswith("⚠️ run log not written")

    def test_the_connection_gives_up_after_ten_seconds(self, monkeypatch):
        import psycopg
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        asked = {}

        def connect(url, **kwargs):
            asked.update(kwargs)
            raise psycopg.OperationalError("connection failed")
        monkeypatch.setattr(psycopg, "connect", connect)
        log = rl.RunLog("manual")
        log.start(HEAD)
        assert asked["connect_timeout"] == 10
        assert log.run_id is None and log.warning

    def test_a_missing_driver_is_a_warning_too(self, pipe, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)

        def no_driver():
            raise ImportError("No module named 'psycopg'")
        monkeypatch.setattr(rl, "_connect", no_driver)
        assert pipe.run() == 0
        assert "No module named 'psycopg'" in pipe.summary().splitlines()[0]

    def test_a_failed_update_warns_and_leaves_the_exit_code(self, pipe, monkeypatch):
        monkeypatch.setenv(rl.URL_ENV, UNREACHABLE)
        seen = []

        class Conn:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                seen.append(sql)
                if sql.startswith("UPDATE"):
                    raise OSError("server closed the connection")
                return SimpleNamespace(fetchone=lambda: (0,))
        monkeypatch.setattr(rl, "_connect", Conn)
        assert pipe.run() == 0
        assert [s.split()[0] for s in seen] == ["SET", "SELECT", "SET", "INSERT", "SET", "UPDATE",
                                                "SET", "SELECT"]
        assert seen[0] == f"SET LOCAL statement_timeout = {rl.STATEMENT_TIMEOUT_MS}"
        assert rl.STATEMENT_TIMEOUT_MS == 10000
        assert pipe.summary().startswith("⚠️ run log not written: server closed the connection")


class TestDotenvGuard:
    def test_load_dotenv_cannot_set_the_database_url(self, tmp_path):
        env_file = tmp_path / ".env"
        env_file.write_text(f"{rl.URL_ENV}=postgresql://live.invalid/none\n", encoding="utf-8")
        from dotenv import load_dotenv
        import dotenv.main
        load_dotenv(env_file, override=True)
        dotenv.main.load_dotenv(env_file, override=True)
        assert rl.URL_ENV not in os.environ


@pytest.fixture
def pg(monkeypatch):
    """The test database as the SUPABASE_DB_URL of the run, and its rows."""
    import psycopg
    url = database_url()
    monkeypatch.setenv(rl.URL_ENV, url)

    def rows():
        with psycopg.connect(url) as conn:
            return conn.execute(
                "SELECT run_id::text, trigger, status, git_sha, snapshot_commit_sha, "
                "rows_written, error, started_at, finished_at FROM ops.etl_run_log").fetchall()
    before = {r[0] for r in rows()}

    def mine():
        return [r for r in rows() if r[0] not in before]
    yield SimpleNamespace(url=url, mine=mine)
    with psycopg.connect(url) as conn:
        for row in mine():
            conn.execute("DELETE FROM ops.etl_run_log WHERE run_id = %s::uuid", (row[0],))


class TestPostgres:
    def test_a_published_run_inserts_running_and_finishes_published(self, pipe, pg, capsys):
        seen = []
        pipe.mid_run = lambda: seen.extend(pg.mine())
        assert pipe.run("--trigger", "weekly") == 0
        assert [r[2] for r in seen] == ["running"]
        assert seen[0][1] == "weekly" and seen[0][3] == HEAD and seen[0][8] is None
        (row,) = pg.mine()
        run_id, trigger, status, git_sha, snapshot, rows_written, error, started, finished = row
        assert (trigger, status, git_sha, snapshot) == ("weekly", "published", HEAD, pipe.landed_sha)
        assert rows_written == {"dim_a": 3}
        assert error is None
        assert started.tzinfo is not None and started <= finished
        assert not pipe.summary().startswith("⚠️")
        assert run_id in capsys.readouterr().out

    def test_the_trigger_defaults_to_manual(self, pipe, pg):
        pipe.run()
        assert [r[1] for r in pg.mine()] == ["manual"]

    def test_a_run_with_no_data_commit_finishes_committed(self, pipe, pg):
        pipe.commit_line = "no data changes — commit skipped"
        assert pipe.run("--trigger", "daily") == 0
        (row,) = pg.mine()
        assert (row[2], row[4], row[5], row[6]) == ("committed", None, {"dim_a": 3}, None)

    def test_a_no_commit_run_finishes_committed(self, pipe, pg):
        assert pipe.run("--no-commit") == 0
        assert pipe.committed == []
        assert [r[2] for r in pg.mine()] == ["committed"]

    def test_a_failed_run_finishes_failed_with_names_only(self, pipe, pg, capsys):
        pipe.results = [{"name": "s1", "status": "failed", "detail": SENTINEL}]
        pipe.commit_line = "no data changes — commit skipped"
        assert pipe.run() == 1
        (row,) = pg.mine()
        assert row[2] == "failed"
        assert row[6] == "Chain c1 held; step s1 failed"
        shown = capsys.readouterr()
        assert SENTINEL not in row[6]
        assert SENTINEL not in "".join(l for l in (shown.out + shown.err).splitlines()
                                       if "run log" in l)

    def test_the_column_names_a_run_exported_land_in_column_changes_and_none_is_null(self, pg):
        import psycopg
        changes = {"dim_a": {"added": ["new_col"], "dropped": ["old_col"]}}
        stored = []
        for given in (changes, None):
            log = rl.RunLog("manual")
            log.start(HEAD)
            log.finish("committed", column_changes=given)
            with psycopg.connect(pg.url) as conn:
                stored.append(conn.execute("SELECT column_changes, cadence FROM ops.etl_run_log "
                                           "WHERE run_id = %s::uuid", (log.run_id,)).fetchone())
        assert stored == [(changes, None), (None, None)]

    def test_add_error_notes_a_finished_run_and_keeps_the_rest(self, pg):
        note = "RuntimeError raised after the run finished"
        stored = []
        for failure in (None, "Chain c1 held"):
            log = rl.RunLog("daily")
            log.start(HEAD)
            log.finish("failed" if failure else "published", rows_written={"dim_a": 3}, error=failure)
            log.add_error(note)
            stored.append([r for r in pg.mine() if r[0] == log.run_id][0])
        assert [(r[2], r[5], r[6]) for r in stored] == [
            ("published", {"dim_a": 3}, note), ("failed", {"dim_a": 3}, f"Chain c1 held; {note}")]
        assert all(r[8] is not None for r in stored)

    def test_a_crash_finishes_the_row_failed_and_raises(self, pipe, pg):
        pipe.results = RuntimeError(SENTINEL)
        with pytest.raises(RuntimeError):
            pipe.run()
        (row,) = pg.mine()
        assert row[2] == "failed"
        assert row[6] == "RuntimeError raised before the run finished"
        assert row[8] is not None

    def test_rows_left_running_by_a_killed_run_are_counted_in_the_summary_not_changed(self, pipe, pg):
        import psycopg
        with psycopg.connect(pg.url) as conn:
            before = conn.execute(rl.COUNT_STALE).fetchone()[0]
            old = conn.execute(
                "INSERT INTO ops.etl_run_log (run_id, trigger, started_at, status) "
                "VALUES (gen_random_uuid(), 'manual', now() - interval '2 days', 'running') "
                "RETURNING run_id::text").fetchone()[0]
        assert pipe.run() == 0
        assert pipe.summary().splitlines()[0].startswith(f"⚠️ {before + 1} earlier run(s) still marked running")
        by_id = {r[0]: r for r in pg.mine()}
        assert by_id[old][2] == "running" and by_id[old][8] is None

    def test_a_run_in_flight_is_not_stale_but_an_old_one_is(self, pg):
        import psycopg
        with psycopg.connect(pg.url) as conn:
            before = conn.execute(rl.COUNT_STALE).fetchone()[0]
            ids = [conn.execute(
                "INSERT INTO ops.etl_run_log (run_id, trigger, started_at, status) "
                f"VALUES (gen_random_uuid(), 'manual', now() - interval '{age}', 'running') "
                "RETURNING run_id::text").fetchone()[0] for age in ("1 minute", "7 hours")]
            after = conn.execute(rl.COUNT_STALE).fetchone()[0]
        assert after == before + 1
        with psycopg.connect(pg.url) as conn:
            for run_id in ids:
                conn.execute("DELETE FROM ops.etl_run_log WHERE run_id = %s::uuid", (run_id,))

    def test_a_failed_stale_count_still_inserts_the_run_row(self, pg, monkeypatch, capsys):
        def broken(sql):
            raise OSError("count refused")
        monkeypatch.setattr(rl, "_count", broken)
        log = rl.RunLog("manual")
        log.start(HEAD)
        out = capsys.readouterr().out
        assert log.run_id is not None and log.warning is None
        assert "[warn] stale-run count failed: count refused" in out
        assert [r[2] for r in pg.mine()] == ["running"]

    def test_a_stalled_statement_is_a_write_error(self, pipe, pg, monkeypatch):
        import psycopg
        monkeypatch.setattr(rl, "STATEMENT_TIMEOUT_MS", 500)
        holder = psycopg.connect(pg.url)

        def lock_the_row():
            (row,) = pg.mine()
            holder.execute("SELECT 1 FROM ops.etl_run_log WHERE run_id = %s::uuid FOR UPDATE", (row[0],))
        pipe.mid_run = lock_the_row
        try:
            assert pipe.run() == 0
        finally:
            holder.close()
        assert len(pipe.committed) == 1
        first = pipe.summary().splitlines()[0]
        assert first.startswith("⚠️ run log not written: ")
        assert "statement timeout" in first
        assert [r[2] for r in pg.mine()] == ["running"]

    def test_a_database_error_prints_no_row_values(self, pg, capsys):
        log = rl.RunLog(f"bogus-{SENTINEL}")
        log.start(HEAD)
        shown = capsys.readouterr()
        assert log.run_id is None
        assert log.warning.startswith("⚠️ run log not written: ")
        assert "violates check constraint" in log.warning
        assert SENTINEL not in log.warning + shown.out + shown.err
        assert "\n" not in log.warning
        assert pg.mine() == []

