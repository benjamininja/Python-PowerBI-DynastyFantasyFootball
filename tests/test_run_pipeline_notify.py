"""notify() sends a Discord-form User-Agent and never prints the webhook URL (#362).
What a run posts (#785, ADR-0015 as amended 2026-11-29): nothing for a clean
run, the same day for a failed run or a held Chain, and one weekly digest of
counts from the first daily run of CFG.digest_weekday.

urlopen is mocked in every test; nothing is posted.
"""
import io
import json
import sys
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "tests"))

import etl_run_log as rl  # noqa: E402
import run_pipeline as rp  # noqa: E402
from test_run_log import pipe  # noqa: E402,F401  (the fixture)

URL = "https://discord.example.invalid/api/webhooks/123/tokenvalue"
TUESDAY = date(2026, 12, 1)
WEDNESDAY = date(2026, 12, 2)
NOW = datetime(2026, 12, 1, 11, 30, tzinfo=timezone.utc)


def test_notify_sends_user_agent_and_json_body(monkeypatch, capsys):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)
    seen = {}

    def fake_urlopen(req, timeout=None):
        seen["req"] = req
        return None

    monkeypatch.setattr(rp.urllib.request, "urlopen", fake_urlopen)
    rp.notify("hello")
    req = seen["req"]
    ua = req.get_header("User-agent")
    assert ua.startswith("DiscordBot (https://github.com/")
    assert req.get_header("Content-type") == "application/json"
    assert json.loads(req.data.decode("utf-8")) == {"content": "hello"}
    out = capsys.readouterr().out
    assert "[ok]" in out and URL not in out


def test_notify_http_error_is_caught_and_url_not_printed(monkeypatch, capsys):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)

    def fake_urlopen(req, timeout=None):
        raise urllib.error.HTTPError(URL, 403, "Forbidden", {}, io.BytesIO(b""))

    monkeypatch.setattr(rp.urllib.request, "urlopen", fake_urlopen)
    rp.notify("hello")
    out = capsys.readouterr().out
    assert "[warn] webhook failed" in out
    assert "HTTPError" in out
    assert URL not in out and "tokenvalue" not in out


def test_notify_error_text_holding_url_is_scrubbed(monkeypatch, capsys):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)

    def fake_urlopen(req, timeout=None):
        raise OSError(f"cannot reach {URL}")

    monkeypatch.setattr(rp.urllib.request, "urlopen", fake_urlopen)
    rp.notify("hello")
    out = capsys.readouterr().out
    assert "[warn]" in out and URL not in out


def test_notify_failed_post_prints_type_name_only(monkeypatch, capsys):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)

    def fake_urlopen(req, timeout=None):
        raise ValueError("secret detail 4242")

    monkeypatch.setattr(rp.urllib.request, "urlopen", fake_urlopen)
    rp.notify("hello")
    out = capsys.readouterr().out
    assert "[warn] webhook failed: ValueError" in out
    assert "secret detail" not in out and "4242" not in out


def run_row(day: int, status: str, trigger: str = "daily", error: str | None = None, run_id=None):
    return {"run_id": run_id or f"r{day}", "trigger": trigger, "status": status, "error": error,
            "started_at": datetime(2026, 11, day, 11, 17, tzinfo=timezone.utc)}


WEEK = [
    run_row(25, "committed"),
    run_row(26, "published"),
    run_row(27, "failed", error="step s9 failed; Chain c1 held; grain"),
    run_row(28, "published", trigger="poll"),
    run_row(30, "failed", error="Chain c2 held; Chain c1 held"),
]


@pytest.fixture
def on_day(pipe, monkeypatch):
    """Run main() on a league day, with the run history WEEK; returns the
    `since` each history read asked for."""
    asked = []

    def history(since):
        asked.append(since)
        return list(pipe.history)
    pipe.history = WEEK
    monkeypatch.setattr(rl, "recent_runs", history)
    monkeypatch.setattr(rp, "review_finding_counts", lambda since: {"new": 2, "cleared": 1, "open": 5})

    def set_day(day):
        monkeypatch.setattr(rp, "league_today", lambda: day)
    pipe.set_day = set_day
    return asked


def held(pipe, monkeypatch):
    """A Gate failure on c1's table: the Chain is held, the step was fine."""
    monkeypatch.setattr(rp.etl_checks, "run_suite", lambda tables=None, accept=None, **k: [
        rp.etl_checks.Result("grain", "dim_a", "c1", "gate", False, "2 duplicate keys")])


class TestWhatARunPosts:
    def test_a_clean_run_on_a_day_that_is_not_tuesday_posts_nothing(self, pipe, on_day):
        pipe.set_day(WEDNESDAY)
        assert pipe.run("--trigger", "daily") == 0
        assert pipe.notified == []
        assert on_day == []
        assert "✅ s1" in pipe.summary()

    def test_the_daily_run_on_tuesday_posts_one_digest_of_counts(self, pipe, on_day):
        pipe.set_day(TUESDAY)
        assert pipe.run("--trigger", "daily") == 0
        assert len(pipe.notified) == 1
        digest = pipe.notified[0]
        assert digest.startswith("**Weekly digest 2026-12-01** — the 7 days to this run")
        assert "🗂️ Runs: 3 passed, 2 failed" in digest
        assert "🛑 Chains held: c1 ×2, c2 ×1" in digest
        assert "🔎 Review findings: 2 new, 1 cleared, 5 open" in digest
        assert "📜 Terms checks due:" in digest
        assert "✅ s1" not in digest and "📦" not in digest
        assert len(on_day) == 1

    def test_the_digest_reads_the_seven_days_before_the_run(self, monkeypatch):
        asked = []
        monkeypatch.setattr(rl, "recent_runs", lambda since: asked.append(since) or [])
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: asked.append(since) or None)
        assert rp.weekly_digest("daily", TUESDAY, None, {}, now=NOW)
        assert asked == [NOW - timedelta(days=7)] * 2

    def test_a_second_daily_run_on_tuesday_posts_no_second_digest(self, pipe, on_day):
        pipe.set_day(TUESDAY)
        pipe.history = WEEK + [{**run_row(30, "published", run_id="early"),
                                "started_at": datetime(2026, 12, 1, 11, 17, tzinfo=timezone.utc)}]
        assert pipe.run("--trigger", "daily") == 0
        assert pipe.notified == []

    @pytest.mark.parametrize("status, error", [("failed", "RuntimeError raised before the run finished"),
                                               ("running", None)])
    def test_an_earlier_tuesday_run_that_raised_or_never_finished_does_not_count(
            self, pipe, on_day, status, error):
        pipe.set_day(TUESDAY)
        pipe.history = WEEK + [{**run_row(30, status, error=error, run_id="early"),
                                "started_at": datetime(2026, 12, 1, 11, 17, tzinfo=timezone.utc)}]
        assert pipe.run("--trigger", "daily") == 0
        assert len(pipe.notified) == 1 and pipe.notified[0].startswith("**Weekly digest")

    def test_a_tuesday_run_of_another_trigger_posts_no_digest(self, pipe, on_day):
        pipe.set_day(TUESDAY)
        for trigger in ("manual", "poll", "weekly"):
            assert pipe.run("--trigger", trigger) == 0
        assert pipe.notified == [] and on_day == []

    def test_a_dry_run_on_tuesday_posts_nothing(self, pipe, on_day):
        pipe.set_day(TUESDAY)
        assert pipe.run("--trigger", "daily", "--dry-run") == 0
        assert pipe.notified == []

    def test_the_day_is_the_configured_one(self, pipe, on_day, monkeypatch):
        monkeypatch.setattr(rp.etl_helpers.CFG, "digest_weekday", WEDNESDAY.weekday())
        pipe.set_day(TUESDAY)
        assert pipe.run("--trigger", "daily") == 0
        assert pipe.notified == []
        pipe.set_day(WEDNESDAY)
        assert pipe.run("--trigger", "daily") == 0
        assert len(pipe.notified) == 1 and pipe.notified[0].startswith("**Weekly digest 2026-12-02**")

    def test_a_failed_run_posts_the_same_day_with_what_failed_alone(self, pipe, on_day):
        pipe.set_day(WEDNESDAY)
        pipe.results = [{"name": "s1", "status": "failed", "detail": "boom"}]
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 1
        post = pipe.notified[0]
        assert post.startswith("**Pipeline ") and " failed** — phase OFFSEASON, week PRE" in post
        assert "❌ s1 — boom" in post
        assert "🛑 c1: held at HEAD — step s1 failed" in post
        for other in ("✅", "🗓️", "📜", "🔎", "Review queues", "**Chains:**"):
            assert other not in post

    def test_a_held_chain_posts_the_same_day(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        held(pipe, monkeypatch)
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 1
        post = pipe.notified[0]
        assert "🛑 c1: held at HEAD — " in post and "2 duplicate keys" in post
        assert "❌" not in post and "✅" not in post

    def test_a_held_chain_on_tuesday_posts_its_failure_and_the_digest(self, pipe, on_day, monkeypatch):
        pipe.set_day(TUESDAY)
        held(pipe, monkeypatch)
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 2
        assert pipe.notified[0].startswith("**Pipeline ") and "🛑 c1: held at HEAD" in pipe.notified[0]
        assert pipe.notified[1].startswith("**Weekly digest 2026-12-01**")

    def test_an_aborted_publish_posts_its_line(self, pipe, on_day):
        pipe.set_day(WEDNESDAY)
        pipe.commit_line = "ABORTED: data PR #9 left open, required check failed (tests)"
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 1
        assert "📦 ABORTED: data PR #9 left open" in pipe.notified[0]


class TestWarningsOfAPassingRun:
    """The owner's answer on #785 (2026-11-29, relayed by the manager): the run
    log not written and earlier runs still marked running post the same day;
    the login cap, calendar and access-table warnings wait for the digest."""

    def test_a_run_log_not_written_posts_the_same_day(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        monkeypatch.setenv(rl.URL_ENV, "postgresql://digest_user:digest-pw-77@127.0.0.1:1/none")

        def refused():
            raise OSError("connection refused")
        monkeypatch.setattr(rl, "_connect", refused)
        assert pipe.run("--trigger", "daily") == 0
        assert len(pipe.notified) == 1
        post = pipe.notified[0]
        assert post.startswith("⚠️ run log not written: connection refused")
        assert post.endswith("the run itself passed.")
        assert "✅" not in post and "📦" not in post and "digest-pw-77" not in post

    def test_earlier_runs_still_marked_running_post_the_same_day(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        monkeypatch.setattr(rl, "enabled", lambda: True)
        monkeypatch.setattr(rl, "_count", lambda sql: 2)
        monkeypatch.setattr(rl, "_write", lambda sql, params: None)
        assert pipe.run("--trigger", "daily") == 0
        assert len(pipe.notified) == 1
        assert pipe.notified[0].startswith("⚠️ 2 earlier run(s) still marked running")

    def test_a_failed_run_carries_the_warning_in_its_one_post(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        monkeypatch.setattr(rl, "enabled", lambda: True)
        monkeypatch.setattr(rl, "_count", lambda sql: 2)
        monkeypatch.setattr(rl, "_write", lambda sql, params: None)
        pipe.results = [{"name": "s1", "status": "failed", "detail": "boom"}]
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 1
        assert pipe.notified[0].startswith("⚠️ 2 earlier run(s)") and "❌ s1 — boom" in pipe.notified[0]

    def test_a_clean_run_with_two_fantrax_logins_waits_for_the_digest(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        monkeypatch.setattr(rp, "fantrax_logins", lambda session: ["04a", "04t"])
        assert pipe.run("--trigger", "daily") == 0
        assert pipe.notified == []
        assert pipe.summary().startswith("⚠️ 2 Fantrax logins in this run")


class TestDigestParts:
    def test_unreadable_parts_say_not_available(self, monkeypatch):
        monkeypatch.setattr(rp, "terms_line", lambda: "📜 Terms checks due: 0")
        text = rp.digest_text(TUESDAY, None, None, {
            "review_fuzzy_matches": {"rows": 9, "action": "a"},
            "review_dynasty_crosswalk": {"rows": -1, "action": "b"}})
        assert "🗂️ Run history: not available (the run log could not be read)" in text
        assert "🔎 Review findings: not available" in text
        assert "📥 Review queues: review_fuzzy_matches 9 · review_dynasty_crosswalk not available" in text
        assert "Chains held" not in text

    def test_no_held_chain_and_an_unfinished_run(self, monkeypatch):
        monkeypatch.setattr(rp, "terms_line", lambda: "📜 Terms checks due: 0")
        text = rp.digest_text(TUESDAY, [run_row(30, "published"), run_row(29, "running")],
                              {"new": 0, "cleared": 0, "open": 0}, {})
        assert "🗂️ Runs: 1 passed, 0 failed, 1 not finished" in text
        assert "🛑 Chains held: none" in text and "Review queues" not in text

    def test_a_log_that_cannot_be_read_still_posts_the_digest(self, monkeypatch):
        monkeypatch.setattr(rl, "recent_runs", lambda since: None)
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: None)
        assert rp.weekly_digest("daily", TUESDAY, None, {}, now=NOW).startswith("**Weekly digest")

    def test_held_chains_reads_the_failure_summary(self):
        error = rl.failure_summary([{"name": "s1", "status": "failed"}],
                                   {"failed": {"fantrax_core": ["step s1 failed"],
                                               "nflverse": ["grain t: 2 rows"]}}, "x")
        assert rl.held_chains(error) == ["fantrax_core", "nflverse"]
        assert rl.held_chains(None) == [] and rl.held_chains("step s1 failed") == []

    def test_held_chains_survive_the_error_cut(self):
        results = [{"name": f"step_with_a_long_name_{i:02d}", "status": "failed"} for i in range(30)]
        error = rl.failure_summary(results, {"failed": {"c1": [], "c2": []}}, "x")
        assert len(error) == rl.LINE_LIMIT * 2
        assert rl.held_chains(error) == ["c1", "c2"]

    def test_review_findings_counts_new_cleared_and_open(self, monkeypatch):
        utc = "datetime64[us, UTC]"
        stamps = pd.DataFrame({
            "created_at": pd.Series(pd.to_datetime(
                ["2026-11-20T11:17Z", "2026-11-28T11:17Z", "2026-11-29T11:17Z", "2026-10-01T11:17Z"]), dtype=utc),
            "resolved_at": pd.Series(pd.to_datetime(
                [None, "2026-11-30T11:17Z", None, "2026-11-01T11:17Z"]), dtype=utc)})
        monkeypatch.setattr(rp.etl_helpers, "read_table", lambda name, columns=None: stamps[columns])
        assert rp.review_finding_counts(NOW - timedelta(days=7)) == {"new": 2, "cleared": 1, "open": 2}

    def test_review_findings_of_an_empty_table_are_none_and_an_error_is_not_available(self, monkeypatch):
        def empty(name, columns=None):
            raise rp.etl_helpers.TableNotFound(name)
        monkeypatch.setattr(rp.etl_helpers, "read_table", empty)
        assert rp.review_finding_counts(NOW) == {"new": 0, "cleared": 0, "open": 0}

        def broken(name, columns=None):
            raise RuntimeError("SENTINEL-VALUE")
        monkeypatch.setattr(rp.etl_helpers, "read_table", broken)
        assert rp.review_finding_counts(NOW) is None

    def test_recent_runs_is_none_when_the_log_is_off(self, monkeypatch):
        monkeypatch.delenv(rl.URL_ENV, raising=False)
        monkeypatch.setattr(rl, "env_value", lambda key, path=None: None)
        assert rl.recent_runs(NOW) is None

    def test_recent_runs_reads_rows_and_an_error_is_a_warning(self, monkeypatch, capsys):
        monkeypatch.setattr(rl, "enabled", lambda: True)
        seen = []
        monkeypatch.setattr(rl, "_rows", lambda sql, params: seen.append((sql, params)) or [
            ("r1", "daily", NOW, "published", None)])
        assert rl.recent_runs(NOW) == [{"run_id": "r1", "trigger": "daily", "started_at": NOW,
                                        "status": "published", "error": None}]
        assert seen == [(rl.RECENT, (NOW,))]

        def broken(sql, params):
            raise OSError("server closed the connection")
        monkeypatch.setattr(rl, "_rows", broken)
        assert rl.recent_runs(NOW) is None
        assert "[warn] run history not read: server closed the connection" in capsys.readouterr().out
