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
