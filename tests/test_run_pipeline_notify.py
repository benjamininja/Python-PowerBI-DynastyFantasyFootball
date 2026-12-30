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
from types import SimpleNamespace

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "tests"))

import etl_run_log as rl  # noqa: E402
import run_pipeline as rp  # noqa: E402
from test_run_log import pipe  # noqa: E402,F401  (the fixture)

REAL_NOTIFY = rp.notify
REAL_FANTRAX_SEASON = rp.fantrax_season
REAL_BUILD_STEPS = rp.build_steps
URL ="https://discord.example.invalid/api/webhooks/123/tokenvalue"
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
    assert rp.notify("hello") is True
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
    assert rp.notify("hello") is False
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


def run_row(day: int, status: str, trigger: str = "daily", error: str | None = None, run_id=None,
            month: int = 11):
    started = datetime(2026, month, day, 11, 17, tzinfo=timezone.utc)
    return {"run_id": run_id or f"r{month}-{day}", "trigger": trigger, "status": status,
            "error": error, "started_at": started, "finished_at": started + timedelta(minutes=5)}


LAST_DIGEST = run_row(24, "published")
WEEK = [
    LAST_DIGEST,
    run_row(25, "committed"),
    run_row(26, "published"),
    run_row(27, "failed", error="step s9 failed; Chain c1 held; grain"),
    run_row(28, "published", trigger="poll"),
    run_row(30, "failed", error="Chain c2 held; Chain c1 held"),
]
THE_TUESDAY_DIGEST = run_row(1, "published", month=12, run_id="tuesday")


def clocked(monkeypatch):
    """The clock of run_pipeline and etl_run_log, set by `Clock.current`."""
    class Clock(datetime):
        current = NOW

        @classmethod
        def now(cls, tz=None):
            return cls.current
    monkeypatch.setattr(rp, "datetime", Clock)
    monkeypatch.setattr(rl, "datetime", Clock)
    return Clock


@pytest.fixture
def on_day(pipe, monkeypatch):
    """Run main() on a league day at 11:30 UTC, with the run history WEEK
    (and, after the Tuesday, the Tuesday's digest run); returns the `since`
    each history read asked for."""
    asked = []

    def history(since):
        asked.append(since)
        return list(pipe.history)
    pipe.history = WEEK
    monkeypatch.setattr(rl, "recent_runs", history)
    monkeypatch.setattr(rp, "review_finding_counts", lambda since: {"new": 2, "cleared": 1, "open": 5})
    clock = clocked(monkeypatch)

    def set_day(day):
        monkeypatch.setattr(rp, "league_today", lambda: day)
        clock.current = datetime(day.year, day.month, day.day, 11, 30, tzinfo=timezone.utc)
        pipe.history = WEEK + ([THE_TUESDAY_DIGEST] if day > TUESDAY else [])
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

    def test_with_no_earlier_digest_in_the_log_it_counts_the_seven_days_before_the_run(self, monkeypatch):
        logs, findings = [], []
        monkeypatch.setattr(rl, "recent_runs", lambda since: logs.append(since) or [])
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: findings.append(since) or None)
        assert rp.weekly_digest("daily", TUESDAY, None, {}, now=NOW).startswith(
            "**Weekly digest 2026-12-01** — the 7 days to this run")
        assert logs == [NOW - timedelta(days=35)]
        assert findings == [NOW - timedelta(days=7)]

    def test_a_week_with_its_digest_counts_from_the_last_one_to_this_run(self, pipe, on_day, monkeypatch):
        pipe.set_day(TUESDAY)
        seen = []
        monkeypatch.setattr(rp, "review_finding_counts",
                            lambda since: seen.append(since) or {"new": 0, "cleared": 0, "open": 0})
        assert pipe.run("--trigger", "daily") == 0
        assert seen == [LAST_DIGEST["finished_at"]]
        assert pipe.notified[0].startswith("**Weekly digest 2026-12-01** — the 7 days to this run")
        assert "🗂️ Runs: 3 passed, 2 failed" in pipe.notified[0]

    def test_the_days_after_a_posted_digest_post_none(self, pipe, on_day):
        for day in (WEDNESDAY, date(2026, 12, 3), date(2026, 12, 7)):
            pipe.set_day(day)
            assert pipe.run("--trigger", "daily") == 0
        assert pipe.notified == []

    def test_a_log_that_cannot_be_read_posts_on_the_digest_day_only(self, monkeypatch):
        monkeypatch.setattr(rl, "recent_runs", lambda since: None)
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: None)
        assert rp.weekly_digest("daily", WEDNESDAY, None, {}, now=NOW) is None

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
        assert pipe.notified == []
        assert len(on_day) == 3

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

    def test_a_failed_roster_capture_posts_the_same_day_and_holds_no_chain(self, pipe, on_day, monkeypatch):
        pipe.set_day(WEDNESDAY)
        monkeypatch.setattr(rp, "run_roster_shadow", lambda *a, **k: {
            "name": "roster_shadow", "status": "failed",
            "detail": "[shadow] stopped: roster reply: 1 team(s) of dim_fantasy_teams lacking, 0 not in it; "
                      "nothing written"})
        assert pipe.run("--trigger", "daily") == 1
        assert len(pipe.notified) == 1
        post = pipe.notified[0]
        assert post.startswith("**Pipeline ") and " failed** — phase OFFSEASON, week PRE" in post
        assert "❌ roster_shadow (no Chain: a failure here holds no data Chain)" in post
        assert "[shadow] stopped: roster reply: 1 team(s)" in post
        assert "🛑" not in post and "✅" not in post
        assert pipe.committed[0]["publish"] == ["dim_a"] and pipe.committed[0]["restore"] == []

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


class MemoryLog:
    """ops.etl_run_log in memory: what RunLog writes and recent_runs reads."""

    def __init__(self, monkeypatch, rows):
        self.rows = [dict(r) for r in rows]
        self.reads_fail = False
        monkeypatch.setattr(rl, "enabled", lambda: True)
        monkeypatch.setattr(rl, "_count", lambda sql: 0)
        monkeypatch.setattr(rl, "_write", self.write)
        monkeypatch.setattr(rl, "steps_done", lambda week_key: None)
        monkeypatch.setattr(rl, "recent_runs", self.recent)

    def row(self, run_id):
        return next(r for r in self.rows if r["run_id"] == run_id)

    def write(self, sql, params):
        if sql == rl.INSERT:
            run_id, trigger, started, _ = params
            self.rows.append({"run_id": run_id, "trigger": trigger, "started_at": started,
                              "finished_at": None, "status": "running", "error": None})
        elif sql == rl.UPDATE:
            finished, status, _, _, error, _, _, _, run_id = params
            self.row(run_id).update(finished_at=finished, status=status, error=error)
        elif sql == rl.ADD_ERROR:
            text, _, run_id = params
            row = self.row(run_id)
            row["error"] = text if row["error"] is None else f"{row['error']}; {text}"
        else:
            raise AssertionError(sql)

    def recent(self, since):
        if self.reads_fail:
            return None
        return sorted((dict(r) for r in self.rows if r["started_at"] >= since),
                      key=lambda r: r["started_at"])


@pytest.fixture
def world(pipe, monkeypatch):
    """main() on league days at 11:17 UTC against an in-memory run log that
    starts with LAST_DIGEST (a Tuesday run that posted last week's digest) and
    two Review-finding reads recorded in `finds`."""
    clock = clocked(monkeypatch)
    finds = []
    monkeypatch.setattr(rp, "review_finding_counts",
                        lambda since: finds.append(since) or {"new": 1, "cleared": 0, "open": 3})

    def at(day):
        clock.current = datetime(day.year, day.month, day.day, 11, 17, tzinfo=timezone.utc)
        monkeypatch.setattr(rp, "league_today", lambda: day)

    def daily():
        assert pipe.run("--trigger", "daily") == 0
    log = MemoryLog(monkeypatch, [LAST_DIGEST])
    return SimpleNamespace(log=log, finds=finds, at=at, daily=daily, pipe=pipe,
                           real_notify=REAL_NOTIFY)


def digests(pipe):
    return [p for p in pipe.notified if p.startswith("**Weekly digest")]


class TestADigestIsNotLost:
    """#823: a week's digest that did not post posts from the next daily run,
    once, counting from the last digest that did."""

    def test_a_normal_week_posts_on_tuesday_and_not_after(self, world):
        for day in (TUESDAY, WEDNESDAY, date(2026, 12, 3), date(2026, 12, 7)):
            world.at(day)
            world.daily()
        assert len(world.pipe.notified) == 1
        assert world.pipe.notified[0].startswith("**Weekly digest 2026-12-01** — the 7 days to this run")
        assert world.finds == [LAST_DIGEST["finished_at"]]

    def test_a_digest_missed_on_tuesday_posts_from_the_next_daily_run_once(self, world):
        world.log.rows += [run_row(26, "failed", error="Chain c1 held; step s9 failed"),
                           run_row(29, "published", trigger="poll")]
        world.at(date(2026, 12, 2))
        world.daily()
        (digest,) = digests(world.pipe)
        assert digest.startswith("**Weekly digest 2026-12-02** — the 8 days to this run")
        assert "🗂️ Runs: 2 passed, 1 failed" in digest
        assert "🛑 Chains held: c1 ×1" in digest
        assert world.finds == [LAST_DIGEST["finished_at"]]
        for day in (date(2026, 12, 3), date(2026, 12, 4), date(2026, 12, 7)):
            world.at(day)
            world.daily()
        assert len(digests(world.pipe)) == 1

    def test_two_missed_weeks_are_counted_in_the_one_digest(self, world):
        tuesday = run_row(17, "published")
        world.log.rows = [
            run_row(10, "failed", error="Chain c9 held"),
            tuesday,
            run_row(19, "published", trigger="poll"),
            run_row(20, "failed", error="KeyError raised before the run finished"),
            run_row(26, "running"),
            run_row(28, "published", trigger="poll", error=None),
        ]
        world.at(date(2026, 12, 2))
        world.daily()
        (digest,) = digests(world.pipe)
        assert "the 15 days to this run" in digest
        assert "🗂️ Runs: 3 passed, 1 failed, 1 not finished" in digest
        assert "Chains held: none" in digest
        assert world.finds == [tuesday["finished_at"]]

    def test_a_digest_older_than_the_log_read_counts_the_last_seven_days(self, world):
        world.log.rows = [run_row(1, "published", month=10)]
        world.at(WEDNESDAY)
        world.daily()
        (digest,) = digests(world.pipe)
        assert "the 7 days to this run" in digest
        assert world.finds == [datetime(2026, 12, 2, 11, 17, tzinfo=timezone.utc) - timedelta(days=7)]

    def test_a_run_that_raised_after_it_finished_on_tuesday_does_not_hold_back_the_rerun(
            self, world, monkeypatch):
        real, boom = rp.summarize, [True]

        def summarize(*args, **kwargs):
            if boom[0]:
                raise RuntimeError("summary failed")
            return real(*args, **kwargs)
        monkeypatch.setattr(rp, "summarize", summarize)
        world.at(TUESDAY)
        with pytest.raises(RuntimeError):
            world.daily()
        assert world.pipe.notified == []
        (raised,) = [r for r in world.log.rows if r["run_id"] not in (LAST_DIGEST["run_id"],)]
        assert raised["status"] == "published"
        assert raised["error"] == "RuntimeError raised after the run finished"
        boom[0] = False
        world.daily()
        (digest,) = digests(world.pipe)
        assert digest.startswith("**Weekly digest 2026-12-01** — the 7 days to this run")
        assert world.finds == [LAST_DIGEST["finished_at"]]
        world.daily()
        assert len(digests(world.pipe)) == 1

    def test_a_raise_while_posting_the_digest_is_noted_and_the_rerun_posts_it(self, world, monkeypatch):
        sent = []

        def refuse(text):
            sent.append(text)
            raise RuntimeError("post failed")
        monkeypatch.setattr(rp, "notify", refuse)
        world.at(TUESDAY)
        with pytest.raises(RuntimeError):
            world.daily()
        monkeypatch.setattr(rp, "notify", world.pipe.notified.append)
        world.daily()
        assert len(digests(world.pipe)) == 1

    def test_a_digest_the_webhook_refused_is_noted_and_the_next_daily_run_posts_it(
            self, world, monkeypatch):
        monkeypatch.setattr(rp, "notify", world.real_notify)
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)
        sent = []

        def refused(req, timeout=None):
            raise urllib.error.HTTPError(URL, 503, "Unavailable", {}, io.BytesIO(b""))

        def accepted(req, timeout=None):
            sent.append(json.loads(req.data.decode("utf-8"))["content"])
        monkeypatch.setattr(rp.urllib.request, "urlopen", refused)
        world.at(TUESDAY)
        world.daily()
        (tuesday,) = [r for r in world.log.rows if r["run_id"] != LAST_DIGEST["run_id"]]
        assert tuesday["status"] == "published" and tuesday["error"] == rp.DIGEST_UNSENT
        monkeypatch.setattr(rp.urllib.request, "urlopen", accepted)
        world.at(WEDNESDAY)
        world.daily()
        world.at(date(2026, 12, 3))
        world.daily()
        (digest,) = sent
        assert digest.startswith("**Weekly digest 2026-12-02** — the 8 days to this run")
        assert world.finds[-1] == LAST_DIGEST["finished_at"]

    def test_a_catch_up_day_whose_log_read_failed_is_not_taken_for_the_run_that_posted(self, world):
        world.at(WEDNESDAY)
        world.log.reads_fail = True
        world.daily()
        assert world.pipe.notified == []
        (wednesday,) = [r for r in world.log.rows if r["run_id"] != LAST_DIGEST["run_id"]]
        assert wednesday["status"] == "published" and wednesday["error"] == rp.DIGEST_UNSENT
        world.log.reads_fail = False
        world.at(date(2026, 12, 3))
        world.daily()
        (digest,) = digests(world.pipe)
        assert digest.startswith("**Weekly digest 2026-12-03** — the 9 days to this run")
        assert world.finds == [LAST_DIGEST["finished_at"]]

    def test_a_failed_run_keeps_its_held_chains_in_the_note(self, world, monkeypatch):
        monkeypatch.setattr(rp, "summarize", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
        world.pipe.results = [{"name": "s1", "status": "failed", "detail": "boom"}]
        world.at(WEDNESDAY)
        with pytest.raises(RuntimeError):
            world.pipe.run("--trigger", "daily")
        error = world.log.rows[-1]["error"]
        assert error.startswith("Chain c1 held; step s1 failed; ")
        assert error.endswith("RuntimeError raised after the run finished")
        assert rl.held_chains(error) == ["c1"]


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


STEP_FAILS = [{"name": "s1", "status": "failed", "detail": "boom"}]
STEP_CAUSE = "Chain c1 held; step s1 failed"
GATE_CAUSE = "Chain c1 held; grain dim_a"
THURSDAY = date(2026, 12, 3)


def posts(world):
    return [p for p in world.pipe.notified if not p.startswith("**Weekly digest")]


def go(world, day, code=0, results=None):
    world.at(day)
    world.pipe.results = results or [{"name": "s1", "status": "ok", "detail": ""}]
    assert world.pipe.run("--trigger", "daily") == code


class TestAFailurePostsOnlyOnAChange:
    """#876 (ADR-0015 as amended 2026-12-23): a failed run posts when a failure
    starts, when its cause changes, and when the run before cannot be read; the
    first passing run after a failure posts once."""

    def test_a_first_failure_posts_and_the_same_failure_the_next_day_does_not(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        (post,) = posts(world)
        assert post.startswith("**Pipeline ") and "❌ s1 — boom" in post
        assert rp.CAUSE_CHANGED not in post and rp.PRIOR_UNREAD not in post
        assert rp.QUIET_LINE in post
        for day in (THURSDAY, date(2026, 12, 4), date(2026, 12, 5)):
            go(world, day, 1, STEP_FAILS)
        assert len(posts(world)) == 1
        assert [r["error"] for r in world.log.rows[-3:]] == [STEP_CAUSE] * 3

    def test_a_changed_cause_posts(self, world, monkeypatch):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        held(world.pipe, monkeypatch)
        go(world, THURSDAY, 1)
        first, second = posts(world)
        assert rp.CAUSE_CHANGED not in first
        assert rp.CAUSE_CHANGED in second and "2 duplicate keys" in second
        assert world.log.rows[-1]["error"] == GATE_CAUSE
        go(world, date(2026, 12, 4), 1)
        assert len(posts(world)) == 2

    def test_the_first_passing_run_after_a_failure_posts_once(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        go(world, THURSDAY, 1, STEP_FAILS)
        go(world, date(2026, 12, 4))
        _, recovered = posts(world)
        assert recovered.startswith("**Pipeline ") and " recovered**" in recovered
        assert "since 2026-12-02, 2 run(s)" in recovered and STEP_CAUSE in recovered
        go(world, date(2026, 12, 5))
        go(world, date(2026, 12, 6))
        assert len(posts(world)) == 2

    def test_a_failure_after_a_recovery_posts_again(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        go(world, THURSDAY)
        go(world, date(2026, 12, 4), 1, STEP_FAILS)
        assert len(posts(world)) == 3 and " recovered**" in posts(world)[1]

    def test_a_passing_run_after_a_passing_run_posts_nothing(self, world):
        go(world, WEDNESDAY)
        go(world, THURSDAY)
        assert world.pipe.notified[1:] == []

    def test_a_failed_run_posts_when_the_log_is_off(self, pipe, monkeypatch):
        monkeypatch.delenv(rl.URL_ENV, raising=False)
        monkeypatch.setattr(rl, "env_value", lambda key, path=None: None)
        clocked(monkeypatch)
        monkeypatch.setattr(rp, "league_today", lambda: WEDNESDAY)
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: None)
        pipe.results = STEP_FAILS
        for _ in range(2):
            assert pipe.run("--trigger", "daily") == 1
        assert [p.count(rp.PRIOR_UNREAD) for p in pipe.notified] == [1, 1]

    def test_a_failed_run_posts_when_the_log_cannot_be_read(self, world):
        world.log.reads_fail = True
        go(world, WEDNESDAY, 1, STEP_FAILS)
        go(world, THURSDAY, 1, STEP_FAILS)
        assert [p.count(rp.PRIOR_UNREAD) for p in posts(world)] == [1, 1]

    def test_a_failed_run_posts_when_the_run_before_never_finished(self, world):
        world.log.rows.append(run_row(30, "running"))
        go(world, WEDNESDAY, 1, STEP_FAILS)
        first, = posts(world)
        assert rp.PRIOR_UNREAD in first
        go(world, THURSDAY, 1, STEP_FAILS)
        assert len(posts(world)) == 1

    def test_a_failed_run_posts_when_the_run_before_raised_after_it_finished(self, world):
        world.log.rows.append(run_row(30, "failed", error=f"{STEP_CAUSE}; RuntimeError {rp.RAISED_AFTER}"))
        go(world, WEDNESDAY, 1, STEP_FAILS)
        assert len(posts(world)) == 1 and rp.PRIOR_UNREAD in posts(world)[0]

    def test_a_failure_the_webhook_refused_posts_again_on_the_next_run(self, world, monkeypatch):
        monkeypatch.setattr(rp, "notify", world.real_notify)
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)
        sent = []

        def refused(req, timeout=None):
            raise urllib.error.HTTPError(URL, 503, "Unavailable", {}, io.BytesIO(b""))

        def accepted(req, timeout=None):
            sent.append(json.loads(req.data.decode("utf-8"))["content"])
        monkeypatch.setattr(rp.urllib.request, "urlopen", refused)
        go(world, WEDNESDAY, 1, STEP_FAILS)
        assert world.log.rows[-1]["error"].startswith(f"{STEP_CAUSE}; {rp.STATE_UNSENT}")
        monkeypatch.setattr(rp.urllib.request, "urlopen", accepted)
        go(world, THURSDAY, 1, STEP_FAILS)
        go(world, date(2026, 12, 4), 1, STEP_FAILS)
        failures = [p for p in sent if not p.startswith("**Weekly")]
        assert len(failures) == 1 and rp.PRIOR_UNREAD in failures[0]

    def test_a_run_that_raised_posts_once_per_type(self, world):
        for day, exc, count in ((WEDNESDAY, KeyError("k"), 1), (THURSDAY, KeyError("other"), 1),
                                (date(2026, 12, 4), ValueError("v"), 2),
                                (date(2026, 12, 5), ValueError("v"), 2)):
            world.at(day)
            world.pipe.results = exc
            with pytest.raises(type(exc)):
                world.pipe.run("--trigger", "daily")
            assert len(posts(world)) == count
        assert "raised ValueError before it finished" in posts(world)[-1]
        assert rp.CAUSE_CHANGED in posts(world)[-1]
        go(world, date(2026, 12, 6), 1, STEP_FAILS)
        assert len(posts(world)) == 3

    def test_a_raise_posts_when_the_run_before_cannot_be_read(self, world):
        world.log.reads_fail = True
        for day in (WEDNESDAY, THURSDAY):
            world.at(day)
            world.pipe.results = KeyError("k")
            with pytest.raises(KeyError):
                world.pipe.run("--trigger", "daily")
        assert len(posts(world)) == 2 and rp.PRIOR_UNREAD in posts(world)[1]

    def test_a_failed_run_of_another_trigger_posts_every_time(self, world):
        for day in (WEDNESDAY, THURSDAY):
            world.at(day)
            world.pipe.results = STEP_FAILS
            assert world.pipe.run("--trigger", "manual") == 1
        assert len(posts(world)) == 2
        assert all(rp.CAUSE_CHANGED not in p and rp.PRIOR_UNREAD not in p for p in posts(world))

    def test_a_daily_failure_after_a_failed_manual_run_posts_as_a_start(self, world):
        world.at(WEDNESDAY)
        world.pipe.results = STEP_FAILS
        assert world.pipe.run("--trigger", "manual") == 1
        go(world, THURSDAY, 1, STEP_FAILS)
        assert len(posts(world)) == 2

    def test_a_manual_run_that_passes_posts_no_recovery(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.at(THURSDAY)
        world.pipe.results = [{"name": "s1", "status": "ok", "detail": ""}]
        assert world.pipe.run("--trigger", "manual", "--steps", "s1") == 0
        assert len(posts(world)) == 1


def manual_row(day, status, error=None, month=12):
    return run_row(day, status, trigger="manual", error=error, month=month, run_id=f"manual-{month}-{day}")


class TestOnlyTheDailyRunIsTheRunBefore:
    """The planner's ruling on #888: a manual run (`--publish-manual` writes a
    row and never posts; a `--steps` run can pass without the failed step)
    neither hides a recovery nor makes a false one."""

    def test_a_daily_fail_a_manual_publish_and_a_daily_pass_post_the_recovery(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.log.rows.append(manual_row(3, "published"))
        go(world, date(2026, 12, 4))
        failure, recovered = posts(world)
        assert " recovered**" in recovered and "since 2026-12-02, 1 run(s)" in recovered

    def test_a_daily_fail_a_manual_publish_and_the_same_daily_fail_post_once(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.log.rows.append(manual_row(3, "published"))
        go(world, date(2026, 12, 4), 1, STEP_FAILS)
        assert len(posts(world)) == 1

    def test_a_manual_fail_between_two_daily_passes_posts_no_recovery(self, world):
        go(world, WEDNESDAY)
        world.log.rows.append(manual_row(3, "failed", error=STEP_CAUSE))
        go(world, date(2026, 12, 4))
        assert posts(world) == []

    def test_a_partial_manual_pass_after_a_daily_fail_is_no_recovery_and_no_break(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.log.rows.append(manual_row(3, "published"))
        go(world, date(2026, 12, 4), 1, STEP_FAILS)
        go(world, date(2026, 12, 5), 1, STEP_FAILS)
        assert len(posts(world)) == 1

    def test_the_digest_counts_the_daily_streak_only(self, world):
        world.log.rows += [run_row(26, "failed", error=STEP_CAUSE),
                           manual_row(27, "published", month=11),
                           run_row(28, "failed", error=STEP_CAUSE)]
        go(world, TUESDAY, 1, STEP_FAILS)
        (digest,) = digests(world.pipe)
        assert "since 2026-11-26, 3 run(s)" in digest

    def test_a_manual_run_that_raised_posts_each_time(self, world):
        for day in (WEDNESDAY, THURSDAY):
            world.at(day)
            world.pipe.results = KeyError("k")
            with pytest.raises(KeyError):
                world.pipe.run("--trigger", "manual")
        assert len(posts(world)) == 2


class TestTheDigestNamesWhatStillFails:
    def test_a_tuesday_digest_names_the_open_failure_and_since_when(self, world):
        world.log.rows += [run_row(26, "failed", error=STEP_CAUSE), run_row(27, "failed", error=STEP_CAUSE)]
        go(world, TUESDAY, 1, STEP_FAILS)
        assert posts(world) == []
        (digest,) = digests(world.pipe)
        assert f"🚨 Still failing: {STEP_CAUSE} — since 2026-11-26, 3 run(s)" in digest
        assert digest.splitlines()[1].startswith("🚨 Still failing")

    def test_a_failure_that_started_today_is_since_today(self, world):
        go(world, TUESDAY, 1, STEP_FAILS)
        (digest,) = digests(world.pipe)
        assert f"🚨 Still failing: {STEP_CAUSE} — since 2026-12-01, 1 run(s)" in digest

    def test_a_streak_with_a_different_cause_before_it_starts_at_the_change(self, world):
        world.log.rows += [run_row(25, "failed", error=GATE_CAUSE), run_row(26, "failed", error=STEP_CAUSE),
                           run_row(27, "running"), run_row(28, "failed", error=STEP_CAUSE)]
        go(world, TUESDAY, 1, STEP_FAILS)
        (digest,) = digests(world.pipe)
        assert "since 2026-11-26, 3 run(s)" in digest

    def test_a_passing_tuesday_has_nothing_still_failing(self, world):
        go(world, TUESDAY)
        (digest,) = digests(world.pipe)
        assert "🚨 Still failing: none" in digest

    def test_a_streak_that_runs_to_the_start_of_the_log_read_is_at_least(self, world):
        world.log.rows = [run_row(d, "failed", error=STEP_CAUSE) for d in (20, 21, 22)]
        go(world, TUESDAY, 1, STEP_FAILS)
        (digest,) = digests(world.pipe)
        assert "since at least 2026-11-20, 4 run(s)" in digest

    def test_a_log_that_cannot_be_read_names_the_failure_without_a_date(self, monkeypatch):
        monkeypatch.setattr(rl, "recent_runs", lambda since: None)
        monkeypatch.setattr(rp, "review_finding_counts", lambda since: None)
        digest = rp.weekly_digest("daily", TUESDAY, None, {}, now=NOW, failing=STEP_CAUSE)
        assert f"🚨 Still failing: {STEP_CAUSE} — since not available" in digest

    def test_a_held_chain_on_tuesday_still_posts_once_and_the_digest_names_it(self, world, monkeypatch):
        held(world.pipe, monkeypatch)
        go(world, TUESDAY, 1)
        (failure,) = posts(world)
        (digest,) = digests(world.pipe)
        assert "🛑 c1: held at HEAD" in failure and GATE_CAUSE in digest


class TestWarningsRepeat:
    def test_the_run_log_not_written_posts_every_day(self, world, monkeypatch):
        def refused(sql, params):
            raise OSError("connection refused")
        monkeypatch.setattr(rl, "_write", refused)
        for day in (WEDNESDAY, THURSDAY, date(2026, 12, 4)):
            go(world, day)
        assert len(posts(world)) == 3
        assert all(p.startswith(rl.NOT_WRITTEN) for p in posts(world))

    def test_rows_still_marked_running_post_only_for_the_run_after_them(self, world, monkeypatch):
        monkeypatch.setattr(rl, "_count", lambda sql: 1)
        world.log.rows.append(run_row(30, "running"))
        go(world, WEDNESDAY)
        go(world, THURSDAY)
        go(world, date(2026, 12, 4))
        (post,) = posts(world)
        assert post.startswith("⚠️ 1 earlier run(s) still marked running")

    def test_a_failed_run_on_the_same_cause_posts_a_due_warning_alone(self, world, monkeypatch):
        go(world, WEDNESDAY, 1, STEP_FAILS)

        def update_refused(sql, params):
            if sql == rl.UPDATE:
                raise OSError("connection refused")
            world.log.write(sql, params)
        monkeypatch.setattr(rl, "_write", update_refused)
        go(world, THURSDAY, 1, STEP_FAILS)
        first, second = posts(world)
        assert second.startswith(rl.NOT_WRITTEN)
        assert second.endswith("the run failed again, for the same cause as the run before.")
        assert "❌" not in second


class TestCauseKey:
    def test_the_counts_and_the_pr_number_are_not_the_cause(self):
        a = "Chain c1 held; Fantrax login cap reached (2 step(s) blocked); ABORTED: data PR #7 left open"
        b = "Chain c1 held; Fantrax login cap reached (5 step(s) blocked); ABORTED: data PR #19 left open"
        assert rp.cause_key(a) == rp.cause_key(b) and rp.cause_key(a) is not None

    def test_the_order_and_the_notes_are_not_the_cause(self):
        assert rp.cause_key(f"step s1 failed; Chain c1 held; {rp.DIGEST_UNSENT}") == rp.cause_key(
            f"Chain c1 held; step s1 failed; KeyError {rp.RAISED_AFTER}; {rp.STATE_UNSENT}")

    def test_a_different_step_chain_or_gate_is_another_cause(self):
        base = rp.cause_key(STEP_CAUSE)
        for other in ("Chain c2 held; step s1 failed", "Chain c1 held; step s1 skipped",
                      "Chain c1 held; step s2 failed", GATE_CAUSE):
            assert rp.cause_key(other) != base

    def test_two_raises_of_one_type_are_one_cause(self):
        assert rp.cause_key(f"KeyError {rp.RAISED}") == rp.cause_key(f"KeyError {rp.RAISED}")
        assert rp.cause_key(f"KeyError {rp.RAISED}") != rp.cause_key(f"ValueError {rp.RAISED}")
        assert rp.cause_key(f"KeyError {rp.RAISED}") != rp.cause_key(STEP_CAUSE)

    def test_a_cut_last_part_is_left_out(self):
        head = "; ".join(f"step step_{i:02d} failed" for i in range(18))
        full = (head + "; step one_long_name failed")[:rl.LINE_LIMIT * 2]
        other = (head + "; step two_long_name failed")[:rl.LINE_LIMIT * 2]
        assert len(full) == rl.LINE_LIMIT * 2 and full != other
        assert rp.cause_key(full) == rp.cause_key(other)
        assert rp.cause_key(full[:-1]) != rp.cause_key(other[:-1])

    def test_no_cause_is_none(self):
        assert rp.cause_key(None) is None and rp.cause_key("") is None
        assert rp.cause_key(f"KeyError {rp.RAISED_AFTER}") is None


def boom(world, day, exc):
    world.at(day)
    world.pipe.results = exc
    with pytest.raises(type(exc)):
        world.pipe.run("--trigger", "daily")


class TestARaisingRunStillPostsTheDigest:
    """F1 of the code review: a run that raises leaves before the posts at the
    end of main(), so a fault that raises every day posted once and then nothing."""

    def test_the_same_raise_every_day_posts_once_and_the_digest_goes_out_on_tuesday(self, world):
        monday = date(2026, 11, 30)
        boom(world, monday, KeyError("k"))
        assert len(posts(world)) == 1 and digests(world.pipe) == []
        boom(world, TUESDAY, KeyError("k"))
        assert len(posts(world)) == 1
        (digest,) = digests(world.pipe)
        assert digest.startswith("**Weekly digest 2026-12-01**")
        assert "🚨 Still failing: KeyError raised before the run finished — since 2026-11-30, 2 run(s)" in digest
        assert world.log.rows[-1]["error"] == f"KeyError {rp.RAISED}; {rp.DIGEST_SENT}"

    def test_the_run_after_does_not_post_the_digest_again(self, world):
        boom(world, TUESDAY, KeyError("k"))
        boom(world, WEDNESDAY, KeyError("k"))
        boom(world, THURSDAY, KeyError("k"))
        assert len(digests(world.pipe)) == 1
        assert len(posts(world)) == 1

    def test_a_run_that_passes_after_a_raised_digest_posts_no_second_one(self, world):
        boom(world, TUESDAY, KeyError("k"))
        go(world, WEDNESDAY)
        assert len(digests(world.pipe)) == 1
        assert len(posts(world)) == 2 and " recovered**" in posts(world)[1]

    def test_the_next_tuesday_gets_its_own_digest(self, world):
        boom(world, TUESDAY, KeyError("k"))
        boom(world, date(2026, 12, 8), KeyError("k"))
        assert len(digests(world.pipe)) == 2

    def test_a_digest_the_webhook_refused_from_a_raised_run_is_posted_by_the_next_run(self, world):
        sent = []
        world.pipe.notified = sent
        refuse = [True]

        def maybe(text):
            if refuse[0] and text.startswith("**Weekly digest"):
                return False
            sent.append(text)
        world.pipe.mp.setattr(rp, "notify", maybe)
        boom(world, TUESDAY, KeyError("k"))
        assert world.log.rows[-1]["error"].endswith(rp.DIGEST_UNSENT)
        refuse[0] = False
        boom(world, WEDNESDAY, KeyError("k"))
        assert len(digests(world.pipe)) == 1

    def test_a_run_of_another_trigger_that_raises_posts_no_digest(self, world):
        world.at(TUESDAY)
        world.pipe.results = KeyError("k")
        with pytest.raises(KeyError):
            world.pipe.run("--trigger", "manual")
        assert digests(world.pipe) == []


class TestADatedCauseIsOneCause:
    """F2: the dated data branch, a file count and the stderr of a refused merge
    are not the cause."""

    @pytest.mark.parametrize("a, b", [
        ("ABORTED: could not create branch data/2026-12-01-offseason-wkPRE: fatal: x",
         "ABORTED: could not create branch data/2026-12-02-offseason-wkPRE: fatal: y"),
        ("ABORTED: data/2026-12-01-offseason-wk1 pushed but no data PR was opened: boom",
         "ABORTED: data/2026-12-02-offseason-wk1-2 pushed but no data PR was opened: bang"),
        ("ABORTED: 3 file(s) under data/ differ from HEAD with ETL_STORAGE=postgres; the snapshot is not clean",
         "ABORTED: 7 file(s) under data/ differ from HEAD with ETL_STORAGE=postgres; the snapshot is not clean"),
        ("ABORTED: data PR #7 left open, merge refused (error 405 on 2026-12-01)",
         "ABORTED: data PR #9 left open, merge refused (error 409 on 2026-12-02)")])
    def test_the_same_fault_on_two_days_has_one_key(self, a, b):
        first = rl.failure_summary([], None, a)
        second = rl.failure_summary([], None, b)
        assert rp.cause_key(first) == rp.cause_key(second) and rp.cause_key(first)

    def test_a_different_abort_is_another_cause(self):
        assert rp.cause_key("ABORTED: push failed") != rp.cause_key("ABORTED: commit failed")
        assert rp.cause_key("ABORTED: data PR #7 left open, required check failed (tests)") != rp.cause_key(
            "ABORTED: data PR #7 left open, required check failed (checks)")

    def test_through_main_one_fault_posts_once_and_the_streak_is_unbroken(self, world):
        for day in (date(2026, 11, 30), TUESDAY):
            world.at(day)
            world.pipe.commit_line = f"ABORTED: could not create branch data/{day.isoformat()}-offseason-wkPRE: x"
            assert world.pipe.run("--trigger", "daily") == 1
        assert len(posts(world)) == 1
        (digest,) = digests(world.pipe)
        assert "since 2026-11-30, 2 run(s)" in digest and rp.CAUSE_CHANGED not in posts(world)[0]


class TestARecoveryIsNotLost:
    """F3."""

    def test_a_run_left_running_between_a_failure_and_a_pass_does_not_hide_the_recovery(self, world):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.log.rows.append(run_row(3, "running", month=12))
        go(world, date(2026, 12, 4))
        assert len(posts(world)) == 2 and " recovered**" in posts(world)[1]
        assert "since 2026-12-02, 1 run(s)" in posts(world)[1]

    def test_a_recovery_the_webhook_refused_is_posted_by_the_next_passing_run(self, world, monkeypatch):
        monkeypatch.setattr(rp, "notify", world.real_notify)
        monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)
        sent = []

        def refused(req, timeout=None):
            raise urllib.error.HTTPError(URL, 503, "Unavailable", {}, io.BytesIO(b""))

        def accepted(req, timeout=None):
            sent.append(json.loads(req.data.decode("utf-8"))["content"])
        monkeypatch.setattr(rp.urllib.request, "urlopen", accepted)
        go(world, WEDNESDAY, 1, STEP_FAILS)
        monkeypatch.setattr(rp.urllib.request, "urlopen", refused)
        go(world, THURSDAY)
        assert world.log.rows[-1]["error"].startswith(rp.STATE_UNSENT)
        monkeypatch.setattr(rp.urllib.request, "urlopen", accepted)
        go(world, date(2026, 12, 4))
        go(world, date(2026, 12, 5))
        recovered = [p for p in sent if " recovered**" in p]
        assert len(recovered) == 1 and "since 2026-12-02, 1 run(s)" in recovered[0]

    def test_a_passing_run_whose_warning_post_was_refused_owes_no_recovery(self, world):
        world.log.rows.append(run_row(30, "published", error=rp.STATE_UNSENT))
        go(world, WEDNESDAY)
        assert posts(world) == []


class TestTheOtherAdvisories:
    def test_a_manual_run_left_running_makes_the_stale_warning_due(self, world, monkeypatch):
        monkeypatch.setattr(rl, "_count", lambda sql: 1)
        world.log.rows.append(manual_row(1, "running", month=12))
        world.log.rows[-1]["started_at"] = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        go(world, WEDNESDAY)
        (post,) = posts(world)
        assert post.startswith("⚠️ 1 earlier run(s) still marked running")

    def test_the_quiet_line_is_only_where_it_is_true(self, world, pipe):
        go(world, WEDNESDAY, 1, STEP_FAILS)
        world.at(THURSDAY)
        world.pipe.results = STEP_FAILS
        assert world.pipe.run("--trigger", "manual") == 1
        first, manual = posts(world)
        assert rp.QUIET_LINE in first and rp.QUIET_LINE not in manual

    def test_a_fault_in_the_decision_posts_the_failure(self, world, monkeypatch):
        def broken(*a, **k):
            raise ValueError("bad row")
        monkeypatch.setattr(rp, "state_post", broken)
        go(world, WEDNESDAY, 1, STEP_FAILS)
        (post,) = posts(world)
        assert "❌ s1 — boom" in post and rp.PRIOR_UNREAD in post and rp.QUIET_LINE not in post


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
            ("r1", "daily", NOW, NOW, "published", None)])
        assert rl.recent_runs(NOW) == [{"run_id": "r1", "trigger": "daily", "started_at": NOW,
                                        "finished_at": NOW, "status": "published", "error": None}]
        assert seen == [(rl.RECENT, (NOW,))]

        def broken(sql, params):
            raise OSError("server closed the connection")
        monkeypatch.setattr(rl, "_rows", broken)
        assert rl.recent_runs(NOW) is None
        assert "[warn] run history not read: server closed the connection" in capsys.readouterr().out

    def test_add_error_notes_the_row_and_never_raises(self, monkeypatch):
        seen = []
        monkeypatch.setattr(rl, "_write", lambda sql, params: seen.append((sql, params)))
        text = "RuntimeError raised after the run finished"
        log = rl.RunLog("daily")
        log.add_error(text)
        assert seen == []
        log.run_id = "r1"
        log.add_error(text)
        assert seen == [(rl.ADD_ERROR, (text, text, "r1"))]

        def broken(sql, params):
            raise OSError("server closed the connection")
        monkeypatch.setattr(rl, "_write", broken)
        log.add_error(text)
        assert log.warning.startswith("⚠️ run log not written: server closed the connection")


SEASONS = pd.DataFrame({
    "season_id": ["2026-2027", "2027-2028"],
    "season_fantasy_start_date": pd.to_datetime(["2026-03-01", "2027-03-01"]),
    "season_fantasy_end_date": pd.to_datetime(["2027-02-28", "2028-02-29"]),
})
OK = {"status": "ok", "detail": ""}
HELD_NOTE = "Chain fantrax_core held for the season"


@pytest.fixture
def renewal(world, monkeypatch):
    """main() with 04p's reply saying `fantrax` and two Chains: fantrax_core
    (04p, and a second step) and nflverse. The re-key is recorded, not run."""
    state = SimpleNamespace(fantrax="2027-2028", filed=[], rekeyed=[], world=world)
    pipe = world.pipe
    steps = [{"name": "04p_league_info", "chain": "fantrax_core"},
             {"name": "fx2", "chain": "fantrax_core"},
             {"name": "nv1", "chain": "nflverse"}]
    monkeypatch.setattr(rp, "build_steps", lambda profile: steps)
    monkeypatch.setattr(rp.etl_checks, "chain_tables",
                        lambda reg: {"fantrax_core": ["fa"], "nflverse": ["nv"]})
    pipe.counts.update(fa=1, nv=1)
    monkeypatch.setattr(rp, "fantrax_season", lambda results, raw_dir=None: state.fantrax)
    monkeypatch.setattr(rp, "read_seasons", lambda: SEASONS)
    monkeypatch.setattr(rp.etl_checks, "file_review",
                        lambda results, run_id: state.filed.append(list(results))
                        or {"open": 1, "opened": 1, "cleared": 0, "repeated": 0})
    monkeypatch.setattr(rp, "rekey_gsis_links",
                        lambda plan, chains, accept, read_from: state.rekeyed.append(
                            (dict(plan.get("held", {})), dict(plan["failed"]), list(plan["restore"]))))
    state.results = lambda **status: [{"name": n, "status": status.get(n, "ok"), "detail": "boom"}
                                      for n in ("04p_league_info", "fx2", "nv1")]

    def at(day):
        world.at(day)
        pipe.results = state.results()
    state.at = at
    return state


class TestTheSeasonHold:
    """#558, brief 5: Fantrax renewed before Mar 1 (or not by it) holds the
    Fantrax Chain alone, and the run stays green."""

    def test_an_early_renewal_holds_fantrax_core_and_nflverse_publishes(self, renewal):
        renewal.at(date(2027, 2, 20))
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        (commit,) = renewal.world.pipe.committed
        assert commit["publish"] == ["nv"] and commit["restore"] == ["fa"]
        summary = renewal.world.pipe.summary()
        assert "🛑 fantrax_core: HELD: season — Fantrax reports season 2027-2028" in summary
        assert "✅ nflverse: published" in summary and "held at HEAD" not in summary
        assert posts(renewal.world) == []

    def test_a_late_renewal_holds_it_too(self, renewal):
        renewal.fantrax = "2026-2027"
        renewal.at(date(2027, 3, 5))
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        (commit,) = renewal.world.pipe.committed
        assert commit["publish"] == ["nv"] and commit["restore"] == ["fa"]
        assert "HELD: season — Fantrax reports season 2026-2027" in renewal.world.pipe.summary()

    def test_the_first_day_of_the_new_season_does_not_hold(self, renewal):
        renewal.at(date(2027, 3, 1))
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        (commit,) = renewal.world.pipe.committed
        assert commit["publish"] == ["fa", "nv"] and commit["restore"] == []
        assert "HELD: season" not in renewal.world.pipe.summary()

    def test_today_does_not_hold(self, renewal):
        renewal.fantrax = "2026-2027"
        renewal.at(date(2026, 11, 14))
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        assert renewal.world.pipe.committed[0]["restore"] == []

    def test_the_hold_is_made_before_the_rekey_sees_the_plan(self, renewal):
        renewal.at(date(2027, 2, 20))
        renewal.world.pipe.run("--trigger", "daily")
        ((held, failed, restore),) = renewal.rekeyed
        assert list(held) == ["fantrax_core"] and failed == {} and restore == ["fa"]

    def test_one_review_row_is_filed_by_the_hold_itself(self, renewal):
        renewal.at(date(2027, 2, 20))
        renewal.world.pipe.run("--trigger", "daily")
        (filed,) = renewal.filed
        (row,) = [r for r in filed if r.check == "season_hold"]
        assert not row.ok and [k for k, _ in row.findings] == ["fantrax_core"]
        assert "2027-2028" in row.findings[0][1] and "2026-2027" in row.findings[0][1]

    def test_a_run_that_agrees_files_the_check_clean_so_the_row_clears(self, renewal):
        renewal.at(date(2027, 3, 1))
        renewal.world.pipe.run("--trigger", "daily")
        (filed,) = renewal.filed
        (row,) = [r for r in filed if r.check == "season_hold"]
        assert row.ok and row.findings == [] and row.ran

    def test_the_run_log_carries_the_note_and_is_not_failed(self, renewal):
        renewal.at(date(2027, 2, 20))
        renewal.world.pipe.run("--trigger", "daily")
        row = renewal.world.log.rows[-1]
        assert row["status"] in ("published", "committed") and row["error"] == HELD_NOTE
        assert rl.season_held(row["error"]) == [("fantrax_core", [])]
        assert rl.held_chains(row["error"]) == []

    def test_a_gate_that_fails_is_part_of_the_hold_and_named(self, renewal, monkeypatch):
        monkeypatch.setattr(rp.etl_checks, "run_suite", lambda tables=None, accept=None, **k: [
            rp.etl_checks.Result("coverage", "fa", "fantrax_core", "gate", False, "3 teams short")])
        renewal.at(date(2027, 2, 20))
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        assert renewal.world.pipe.committed[0]["restore"] == ["fa"]
        assert "coverage fa: 3 teams short" in renewal.world.pipe.summary()
        assert renewal.world.log.rows[-1]["error"] == "Gate coverage fa would fail, " + HELD_NOTE

    def test_a_step_of_the_chain_that_fails_still_turns_the_run_red(self, renewal):
        renewal.world.at(date(2027, 2, 20))
        renewal.world.pipe.results = renewal.results(fx2="failed")
        assert renewal.world.pipe.run("--trigger", "daily") == 1
        error = renewal.world.log.rows[-1]["error"]
        assert error.startswith("Chain fantrax_core held; step fx2 failed")
        assert HELD_NOTE not in error
        summary = renewal.world.pipe.summary()
        assert "held at HEAD" in summary and "HELD: season" not in summary
        assert "season mismatch: Fantrax reports season 2027-2028" in summary
        assert error.endswith("season mismatch")
        (row,) = [r for r in renewal.filed[0] if r.check == "season_hold"]
        assert not row.ok and [k for k, _ in row.findings] == ["fantrax_core"]

    def test_a_real_failure_in_the_same_run_still_sets_the_exit_code(self, renewal):
        renewal.world.at(date(2027, 2, 20))
        renewal.world.pipe.results = renewal.results(nv1="failed")
        assert renewal.world.pipe.run("--trigger", "daily") == 1
        error = renewal.world.log.rows[-1]["error"]
        assert error == "Chain nflverse held; step nv1 failed; " + HELD_NOTE
        assert rl.held_chains(error) == ["nflverse"]
        (post,) = posts(renewal.world)
        assert "🛑 nflverse: held at HEAD" in post and "HELD: season" in post
        assert renewal.world.pipe.committed[0]["restore"] == ["fa", "nv"]

    def test_the_weekly_digest_names_the_hold_and_counts_its_days(self, renewal):
        renewal.world.log.rows += [
            {**run_row(30, "published", run_id="h1"), "error": HELD_NOTE,
             "started_at": datetime(2026, 11, 29, 11, 17, tzinfo=timezone.utc)},
            {**run_row(30, "published", run_id="h2"), "error": "Gate coverage fa would fail, " + HELD_NOTE,
             "started_at": datetime(2026, 11, 30, 11, 17, tzinfo=timezone.utc)},
        ]
        renewal.at(TUESDAY)
        assert renewal.world.pipe.run("--trigger", "daily") == 0
        (digest,) = [p for p in renewal.world.pipe.notified if p.startswith("**Weekly digest")]
        assert "🛑 Chains held: none" in digest
        assert ("🗓️ Season hold (HELD: season): fantrax_core ×3 day(s), "
                "Gate(s) that would fail: coverage fa") in digest

    def test_a_week_with_no_hold_has_no_hold_line(self):
        assert "Season hold" not in rp.digest_text(TUESDAY, [run_row(25, "committed")], None, {})


class TestTheSeasonNotChecked:
    """Ruling A on PR #1100 (F2): when a run would publish fantrax_core and
    cannot tell Fantrax's season, the Chain is withheld and the run is red.
    The other Chains publish, and no Review row is filed: nothing was compared."""

    @pytest.fixture
    def real(self, renewal, monkeypatch, tmp_path):
        monkeypatch.setattr(rp, "fantrax_season", REAL_FANTRAX_SEASON)
        monkeypatch.setattr(rp.etl_helpers.CFG, "raw_dir", str(tmp_path))
        self.reply = tmp_path / rp.etl_helpers.LEAGUEINFO_RAW
        self.reply.write_text(json.dumps({"seasonYear": 2027}), encoding="utf-8")
        renewal.at(date(2027, 2, 20))
        return renewal

    def test_the_reply_is_read_for_real_and_a_mismatch_holds_the_season(self, real):
        assert real.world.pipe.run("--trigger", "daily") == 0
        assert "HELD: season — Fantrax reports season 2027-2028" in real.world.pipe.summary()

    def without_04p(self, real):
        real.world.pipe.results = [r for r in real.results() if r["name"] != "04p_league_info"]

    def unreadable_reply(self, real):
        self.reply.write_text("not json", encoding="utf-8")

    def unreadable_calendar(self, real):
        def broken():
            raise OSError("no store")
        real.world.pipe.mp.setattr(rp, "read_seasons", broken)

    CASES = [("without_04p", "04p_league_info was not among this run's steps"),
             ("unreadable_reply", "the saved league reply cannot be read (JSONDecodeError)"),
             ("unreadable_calendar", "dim_season cannot be read (OSError)")]

    @pytest.mark.parametrize("make, why", CASES, ids=[c[0] for c in CASES])
    def test_a_season_that_cannot_be_told_withholds_the_chain_and_turns_the_run_red(
            self, real, make, why, capsys):
        getattr(self, make)(real)
        assert real.world.pipe.run("--trigger", "daily") == 1
        (commit,) = real.world.pipe.committed
        assert commit["publish"] == ["nv"] and commit["restore"] == ["fa"]
        assert f"[warn] season not checked: {why}" in capsys.readouterr().out
        summary = real.world.pipe.summary()
        assert f"🛑 fantrax_core: held at HEAD — season not checked: {why}" in summary
        assert "make the run again with 04p_league_info among its steps" in summary
        assert real.world.log.rows[-1]["error"] == "Chain fantrax_core held; season not checked"
        assert all(r.check != "season_hold" for r in real.filed[0])

    def test_a_chain_that_already_failed_a_step_keeps_its_own_reasons(self, real):
        real.world.pipe.results = [r for r in real.results(fx2="failed") if r["name"] != "04p_league_info"]
        assert real.world.pipe.run("--trigger", "daily") == 1
        assert real.world.log.rows[-1]["error"] == "Chain fantrax_core held; step fx2 failed"

    def test_a_run_that_did_not_run_the_chain_checks_nothing(self, real, capsys):
        real.world.pipe.results = [r for r in real.results() if r["name"] == "nv1"]
        assert real.world.pipe.run("--trigger", "daily") == 0
        assert "season not checked" not in capsys.readouterr().out

    def test_a_parquet_run_that_commits_nothing_only_warns(self, real, capsys):
        self.without_04p(real)
        assert real.world.pipe.run("--trigger", "daily", "--no-commit") == 0
        assert real.world.pipe.committed == []
        assert "[warn] season not checked: 04p_league_info was not among" in capsys.readouterr().out

    def test_a_postgres_run_that_commits_nothing_still_puts_the_chain_back(self, real, monkeypatch):
        self.without_04p(real)
        seen = []
        monkeypatch.setattr(rp, "storage_is_postgres", lambda: True)
        monkeypatch.setattr(rp.etl_checks, "run_suite", lambda tables=None, accept=None, **k: [])
        monkeypatch.setattr(rp, "publish_postgres",
                            lambda plan, export=True: seen.append((list(plan["restore"]), export)))
        assert real.world.pipe.run("--trigger", "daily", "--no-commit") == 1
        assert seen == [(["fa"], False)]

    def test_the_hold_names_a_step_that_build_steps_lists(self):
        steps = {s["name"]: s["chain"] for s in REAL_BUILD_STEPS(None)}
        assert steps[rp.LEAGUE_INFO_STEP] == rp.SEASON_CHAIN


class TestAReloadThatWasRefused:
    """F1 of PR #1100: a held Chain whose tables could not be put back alone
    gets a full reload and nothing publishes; the run must be red."""

    @pytest.mark.parametrize("first_refused, code", [(True, 1), (False, 0)])
    def test_a_season_hold_whose_reload_was_refused_turns_the_run_red(
            self, renewal, monkeypatch, first_refused, code):
        fake = SimpleNamespace(
            URL_ENV="TEST_PG_URL", describe=str,
            export_published=lambda tables, data, changes: None,
            reload_snapshot=lambda url, tables, data: SimpleNamespace(
                problems=["orphan key"] if first_refused and tables == ["fa"] else []))
        monkeypatch.setitem(sys.modules, "etl_storage_pg", fake)
        monkeypatch.setenv("TEST_PG_URL", "postgresql://example.invalid/none")
        monkeypatch.setattr(rp, "storage_is_postgres", lambda: True)
        monkeypatch.setattr(rp, "_dirty_data", lambda tables, cwd: 0)
        monkeypatch.setattr(rp.etl_checks, "run_suite", lambda tables=None, accept=None, **k: [])
        renewal.at(date(2027, 2, 20))
        assert renewal.world.pipe.run("--trigger", "daily") == code
        row = renewal.world.log.rows[-1]
        if first_refused:
            (commit,) = renewal.world.pipe.committed
            assert commit["publish"] == [] and commit["restore"] == ["fa"]
            assert row["status"] == "failed"
            assert row["error"].startswith("reload of the held tables refused, nothing published")
            assert rl.held_chains(row["error"]) == []
        else:
            assert row["status"] in ("published", "committed")


REFUSED = "reload of the held tables refused, nothing published"


def long_reason(check: str, table: str) -> str:
    return f"{check} {table}: " + "detail of the finding " * 20


class TestTheRedPostNamesItsCause:
    """#1109: the failure post says why a run is red where the season hold or
    a refused reload keeps it from reading as a green one."""

    def post(self, plan, **kw):
        return rp.failure_post("OFFSEASON", "PRE", [], plan, "committed 1 file(s)", **kw)

    def test_a_refused_reload_has_its_line_with_the_words_of_the_run_log(self):
        plan = {"failed": {}, "held": {"fantrax_core": ["season mismatch"]}, "reload_refused": True}
        assert REFUSED in self.post(plan)
        assert REFUSED in rl.failure_summary([], plan, "committed 1 file(s)")

    def test_no_refused_reload_no_line(self):
        plan = {"failed": {"c1": ["step s1 failed"]}}
        assert "reload" not in self.post(plan)

    def test_the_mismatch_comes_first_for_a_chain_that_also_failed_a_step(self):
        plan = {"failed": {"fantrax_core": ["step s_core failed"]}, "passed": []}
        assert rp.hold_season(plan, {"fantrax_core": []}, "Fantrax reports season 2027-2028") is False
        (line,) = rp.held_lines(plan)
        assert line.startswith("🛑 fantrax_core: held at HEAD — season mismatch: Fantrax reports")
        assert "step s_core failed" in line

    def test_three_long_reasons_keep_every_gate_name(self):
        reasons = [long_reason("coverage", "fact_fantasy_teams"), long_reason("grain", "fb"),
                   long_reason("unique", "fc")]
        (line,) = rp.held_lines({"failed": {"c1": reasons}})
        for name in ("coverage fact_fantasy_teams", "grain fb", "unique fc"):
            assert name in line
        assert len(line) < 3 * (rp.HELD_REASON_CUT + 2) + 40

    def test_a_season_hold_cuts_each_reason_alone_too(self):
        reasons = ["season mismatch: " + "m" * 400, long_reason("grain", "fb")]
        (line,) = rp.held_lines({"held": {"fantrax_core": reasons}})
        assert line.startswith("🛑 fantrax_core: HELD: season — season mismatch: ") and "grain fb" in line

    def test_the_longest_post_stays_under_discords_limit(self):
        steps = [{"name": f"step_{i}", "status": "failed", "detail": "x" * 60} for i in range(3)]
        fail = {"name": "access_loads", "status": "failed", "detail": "access: " + "a" * 60}
        shadow = {"name": "roster_shadow", "status": "failed",
                  "detail": "[shadow] stopped: roster reply: " + "s" * 80 + "\n[shadow] " + "t" * 80}
        reasons = [long_reason("coverage", "fact_fantasy_teams"), long_reason("grain", "fb"),
                   long_reason("unique", "fc")]
        plan = {"failed": {"fantrax_core": ["season mismatch: " + "m" * 300, *reasons]},
                "reload_refused": True}
        text = rp.failure_post("OFFSEASON", "PRE", steps, plan, "ABORTED: " + "z" * 150, access=fail,
                               warning=rl.NOT_WRITTEN, note=rp.CAUSE_CHANGED, shadow=shadow)
        assert REFUSED in text and "[shadow] stopped" in text and rp.QUIET_LINE in text
        assert len(text) < 2000


class TestTheCauseLinesComeBeforeTheDetails:
    """F1 and F2 of the review of PR #1197: notify sends only the first 1,900
    characters, so the reload and ABORTED lines stand before the step and held
    lines, whose length has no limit as a whole."""

    def test_the_reload_and_aborted_lines_are_in_the_first_1900_characters(self):
        tail = "\n".join(f"line {i} of a long error tail " + "e" * 80 for i in range(8))
        steps = [{"name": f"step_{i}", "status": "failed", "detail": tail} for i in range(2)]
        reasons = [long_reason("coverage", f"table_{i}") for i in range(8)]
        plan = {"failed": {"c1": reasons, "c2": reasons}, "reload_refused": True}
        warning = rl.NOT_WRITTEN + " (" + "w" * 120 + ")"
        text = rp.failure_post("OFFSEASON", "PRE", steps, plan, "ABORTED: data PR #9 left open", warning=warning)
        assert len(text) > 1900
        head = text[:1900]
        assert f"♻️ {REFUSED}" in head and "📦 ABORTED: data PR #9 left open" in head

    def test_the_lines_follow_the_header_and_the_note(self):
        steps = [{"name": "s1", "status": "failed", "detail": "boom"}]
        plan = {"failed": {"c1": ["step s1 failed"]}, "reload_refused": True}
        lines = rp.failure_post("OFFSEASON", "PRE", steps, plan, "ABORTED: x", note=rp.CAUSE_CHANGED).splitlines()
        assert lines[1] == rp.CAUSE_CHANGED
        assert lines[2] == f"♻️ {REFUSED}" and lines[3] == "📦 ABORTED: x"
        assert lines[4].startswith("❌ s1")


class TestSeasonNoteReading:
    def test_the_two_notes_are_read_apart(self):
        error = ("Chain c1 held; Gate coverage fa, grain fb would fail, Chain fantrax_core "
                 "held for the season; Chain c2 held")
        assert rl.held_chains(error) == ["c1", "c2"]
        assert rl.season_held(error) == [("fantrax_core", ["coverage fa", "grain fb"])]

    def test_an_error_with_no_note_reads_none(self):
        assert rl.season_held(None) == [] and rl.season_held("step s1 failed") == []
