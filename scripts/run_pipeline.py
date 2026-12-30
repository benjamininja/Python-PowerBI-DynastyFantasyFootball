"""Weekly ETL orchestrator — phase-aware, Task Scheduler entrypoint.

Runs the scheduled slice of the pipeline in dependency order, gates each
Chain, surfaces review-queue counts, commits the passing Chains' refreshed
data (allowlisted `data/*.parquet` ONLY) by its own data PR, which it merges
itself once pii-scan, tests, bot-tests, checks, storage-pg and validate pass
(#361, #736; see CONTRIBUTING.md),
and posts to a private Discord channel via webhook: a failed run or a held
Chain the same day only when the failure starts, its cause changes or the run before
cannot be read, one post when it recovers, a run-log warning that is due, and one weekly digest of
counts (naming what still fails and since when) from the first daily run
on or after CFG.digest_weekday when none has posted since, counting from the last posted digest
(ADR-0015 as amended 2026-11-29, #785; #823; 2026-12-23, #876). The full
summary goes to the console and pipeline_summary.md every run.

Publish gate (ADR-0008 amendment, #115): the publish unit is a Chain
(fantrax_core, rookie, dynasty_profile, nflverse, team_manifest, contract_choices, rollover_label, baseline, future_picks — each step
and each registry table carries one). After the steps, notebooks/etl_checks.py runs
the Gate checks on every table of each Chain that ran. A Chain with a failed
or skipped step or a failed Gate is held: its tracked parquet is restored
from git HEAD and never staged; the other Chains still publish. One id-only
exception (ADR-0008 amendment, #639): the gsis_id re-key belongs to the nflverse
Chain and is all or nothing. A table holding a gsis_id of a Chain that did not
run or was held goes back to its published rows, has each old gsis_id of
dim_gsis_link put on its newest id and publishes with the nflverse Chain's link
row, or neither does (one table refusing, one Gate failing or a step raising
puts every remapped table back and holds nflverse). When nflverse is not a
passing Chain, a passing Chain's table that an in-step writer already put on a
link row that does not publish is put back on its published ids (#697), or its
Chain is held. The season hold (ADR-0024, decision 10, #558): when the season
Fantrax reports (04p's saved reply) is not the dim_season season of the run's
league day, in either direction, fantrax_core publishes nothing (it is put back
as a held Chain, before the re-key) and the other Chains publish. It is a runner
step and a Review row, never a Gate, so the run exits 0 and says `HELD: season`;
a failed step of the Chain, or a failure of another Chain, still turns it red.
Two more cases are red, never a hold: a season that cannot be told (04p was not
in the run or did not pass, or its reply or dim_season cannot be read), and a
refused reload of the held tables, where nothing publishes; the failure post
says which (#1109).
The hold ends by itself on the first run whose date is in Fantrax's season. A run never
stages a manual-only table (no Chain). It reaches main by a PR of its own or,
on the owner's command only, by `--publish-manual TABLE ...` (#616): an
allowlisted manual-only table is Gate-checked and exported from the store,
then lands by the same data PR as a Chain publish.

Phase model (derived from 04a's week label + the season calendar):
  INSEASON   week label != PRE and the NFL season hasn't ended
  PRESEASON  week label == PRE, within ~45 days of Week-1 Thursday
  OFFSEASON  everything else (fixes the "February clamps to week 18" edge:
             derive_week_label alone would keep saying 18 forever)

Cadence (ADR-0020): each step is `daily` or `close_day`. A close_day step runs
on its Close Day, or on the first run after it with no success for that week
in ops.etl_run_log; `--cadence all` runs every step. The week is
(season, period) in season and the ISO week off season.

NOT scheduled, by design: live-draft chain (04w -> 02d -> 02e -> 05a) and the
manual-Excel rookie steps (03x, 03y). The review applies are scheduled (#789):
03z (fuzzy matches), 04z_apply_review (the Fantrax crosswalk) and 04h_apply_review
(the dynasty crosswalk) each read the decisions the review queue page wrote and
apply them, with no sign-in. Nothing here writes to Fantrax: the one
write-side path (`04v --apply`) was removed under ADR-0011 and stays removed
(ADR-0019: Fantrax sets the `Minor` contract itself). Nothing here signs in to
Fantrax either (the owner's ruling of 2026-11-28, #760): a step that names a
signed-in script, and every step that needs one, is retired by
`retired_steps` and never runs; their tables keep their last published rows,
unless a hand load of the transaction history wrote them (it publishes with the
fantrax_core Chain at the next Daily Run).

Run:  .\\run_weekly.ps1            (Task Scheduler wrapper, logs console)
      .\\run.ps1 scripts\\run_pipeline.py --dry-run --phase OFFSEASON
      .\\run.ps1 scripts\\run_pipeline.py --check-only   (suite only, no steps)
      .\\run.ps1 scripts\\run_pipeline.py --publish-manual TABLE [TABLE ...]
                                                     (the owner only, #616)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, NamedTuple

import pandas as pd

REPO = Path(__file__).resolve().parent.parent


def _find_python(repo: Path) -> Path:
    for candidate in (repo / ".venv" / "Scripts" / "python.exe", repo / ".venv" / "bin" / "python"):
        if candidate.exists():
            return candidate
    return Path(sys.executable)


VENV_PY = _find_python(REPO)
NB = REPO / "notebooks"
OUT_DIR = REPO / "data" / "outputs"
STEP_TIMEOUT_S = 1800
REQUIRED_CHECKS = ("pii-scan", "tests", "bot-tests", "checks", "storage-pg", "validate")
CHECKS_TIMEOUT_S = 1800
CHECKS_POLL_S = 30

sys.path.insert(0, str(NB))
import etl_checks  # noqa: E402  (notebooks/ on the path, like the notebooks do)
import etl_helpers  # noqa: E402
import etl_run_log  # noqa: E402

CLOSE_DAY_STEPS = frozenset({"03b_walterfootball", "03d_draftsharks_rookie",
                             "04c_dim_dynasty_metric", "04h_draftsharks_boards"})
CADENCES = ("due", "all")

# Review queues surfaced (never blocking): ops table -> the action that drains
# it. The counts are the table's open rows (#784).
REVIEW_QUEUES = {
    "review_fuzzy_matches": "decide on the review page; the daily run applies it (03z)",
    "review_fantrax_crosswalk": "decide on the review page; the daily run applies it (04z_apply_review)",
    "review_dynasty_crosswalk": "decide on the review page; the daily run applies it (04h_apply_review)",
}


_FX04A = None


def _load_04a():
    """Import 04a by file path (leading-digit module name). Cached."""
    global _FX04A
    if _FX04A is None:
        spec = importlib.util.spec_from_file_location(
            "fx04a", NB / "04a_fantrax_weekly_scrape.py")
        _FX04A = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_FX04A)
    return _FX04A


def derive_phase(today: date | None = None) -> str:
    """INSEASON / PRESEASON / OFFSEASON from the week label + season calendar.

    Prefers dim_season's season_nfl_end_date (relative season 0) when
    populated; falls back to CFG.week1_thursday arithmetic (week-18 Monday).
    """
    today = today or date.today()
    fx = _load_04a()
    week = fx.derive_week_label(fx.CFG, today)
    w1_thu = date.fromisoformat(fx.CFG.week1_thursday)
    week1_monday = w1_thu + timedelta(days=4)
    season_end = week1_monday + timedelta(weeks=17)  # week-18 Monday
    try:
        import pandas as pd
        ds = etl_helpers.read_table("dim_season")
        row = ds[ds["relative_nfl_season_number"] == 0]
        end = row["season_nfl_end_date"].iloc[0] if len(row) else None
        if pd.notna(end):
            season_end = pd.Timestamp(end).date()
    except Exception:
        pass  # calendar fallback already set

    if week != fx.CFG.preseason_label and today <= season_end + timedelta(days=3):
        return "INSEASON"
    if week == fx.CFG.preseason_label and 0 <= (w1_thu - today).days <= 45:
        return "PRESEASON"
    return "OFFSEASON"


FANTRAX_SESSION_DIR_ENV = "FANTRAX_SESSION_DIR"
FANTRAX_LOGIN_LEDGER = "logins"
FANTRAX_BLOCKED_LEDGER = "blocked"


def open_fantrax_session() -> Path:
    """One folder per run. It carries the Fantrax session and the login
    count between the steps' processes (#525); removed when the run ends."""
    folder = Path(tempfile.mkdtemp(prefix="fantrax_session_"))
    os.environ[FANTRAX_SESSION_DIR_ENV] = str(folder)
    return folder


def close_fantrax_session(folder: Path | None) -> None:
    if folder is None:
        return
    os.environ.pop(FANTRAX_SESSION_DIR_ENV, None)
    shutil.rmtree(folder, ignore_errors=True)


def _ledger(folder: Path | None, name: str) -> list[str]:
    if folder is None:
        return []
    try:
        return (folder / name).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []


def fantrax_logins(folder: Path | None) -> list[str]:
    """The scripts that logged in to Fantrax this run, one entry per login."""
    return _ledger(folder, FANTRAX_LOGIN_LEDGER)


def fantrax_blocked(folder: Path | None) -> list[str]:
    """The scripts whose login the per-run cap refused (no login was tried)."""
    return _ledger(folder, FANTRAX_BLOCKED_LEDGER)


# The owner's ruling of 2026-11-28 (#760, #429 round 8): no scheduled run or
# PC task signs in to Fantrax. A step whose command names one of these scripts
# never runs from here, nor does any step that needs one (transitively); their
# tables are not written, so they keep their last published rows. A hand load
# (scripts/load_fantrax_history.py --write, #879) writes the ledger and the
# tables that follow it into the store after the Gates of this Chain passed on
# them in a shadow. This Chain still runs every day (02e, 02h and 02k rebuild
# from the stored ledger), so `plan_publish` publishes those tables with it at the
# next Daily Run, and no retired step has to run.
LOGIN_SCRIPTS = frozenset({
    "04a_fantrax_weekly_scrape.py", "04s_fantrax_inseason_capture.py",
    "04t_fantrax_transaction_history.py", "04v_minor_contracts.py",
    "04w_fantrax_draft_results.py"})
RETIRED_TEXT = ("Fantrax logged-in pulls retired by the owner's ruling of 2026-11-28 (#760): "
                "{names} not run; their tables keep their last published rows")


def signs_in(step: dict) -> bool:
    return any(Path(str(c)).name in LOGIN_SCRIPTS for c in step.get("cmd", ()))


def retired_steps(steps: list[dict]) -> set[str]:
    """The steps that sign in to Fantrax and every step that needs one of them."""
    retired = {s["name"] for s in steps if signs_in(s)}
    grew = True
    while grew:
        more = {s["name"] for s in steps
                if s["name"] not in retired and set(s.get("needs", ())) & retired}
        retired |= more
        grew = bool(more)
    return retired


def retired_line(steps: list[dict], phase: str, only: set[str] | None,
                 groups: set[str] | None) -> str | None:
    """The run log's one line on the retired steps this run would have run."""
    retired = retired_steps(steps)
    names = [s["name"] for s in steps if s["name"] in retired and _selected(s, phase, only, groups)]
    return RETIRED_TEXT.format(names=", ".join(names)) if names else None


def _script(p: str, *args: str) -> list[str]:
    return [str(VENV_PY), str(NB / p), *args]


def _nbconvert(p: str) -> list[str]:
    return [str(VENV_PY), "-m", "nbconvert", "--to", "notebook",
            "--execute", "--inplace", str(NB / p)]


def _nbconvert_untracked(p: str) -> list[str]:
    """Execute a notebook that reads the owner sheet without saving its
    outputs into the tracked file: the executed copy goes to data/outputs
    (gitignored). The tracked notebook stays output-free (nbstripout and
    check_pii.py OUTPUT_FREE)."""
    return [str(VENV_PY), "-m", "nbconvert", "--to", "notebook", "--execute",
            "--output-dir", str(OUT_DIR), "--output", p, str(NB / p)]


# Step table: name -> (cmd, phases it runs in, upstream deps, Chain, "group").
# "phases" (calendar timing) and "group" (domain area) are orthogonal — e.g.
# the rookie chain below isn't phase-gated at all (runs in every phase) but
# is its own group, so --phase and --group filter independently. "chain" is
# the publish unit and must match the `chain:` of the tables the step writes
# in docs/data_model.yml (tests/test_run_pipeline_gating.py enforces it).
# Order matters (sequential execution).
def build_steps(profile: str | None) -> list[dict]:
    steps = [
        # The team-manifest (a private Google Sheet, read as a service account;
        # #609, #614) in a Chain of its own, so a missing or unreadable
        # GOOGLE_SHEETS_KEY_FILE holds only this table's publish. First, so the
        # fantrax_core steps that read dim_fantasy_teams (02d, 02e, 02h, 02k)
        # read it as the run leaves it; none of them needs it. Runs out of
        # data/outputs, so the owner's sheet never lands in the tracked notebook.
        {"name": "01c_dim_fantasy_teams", "cmd": _nbconvert_untracked("01c_dim_fantasy_teams_seed.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "team_manifest", "group": "pre_season"},
        {"name": "01f_dim_season", "cmd": _nbconvert("01f_dim_season_seed.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "fantrax_core", "group": "pre_season"},
        # The owner of every future pick (public getDraftPicks, one call, no
        # sign-in; #394), in a Chain of its own so a failure of this step (no
        # key, a refused or unreadable reply, a pick year with no season in
        # the published dim_season) holds only fact_draft_pick_future, never
        # the rosters. Needs nothing; it follows 01c in the list and reads its
        # table as the run leaves it. It reads dim_season as published
        # (data/), not as 01f leaves it: a season that a held fantrax_core
        # does not publish would orphan the new pick rows at the publish.
        {"name": "04u_future_picks", "cmd": _script("04u_fantrax_public_api.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "future_picks", "group": "regular_season"},
        # Public getLeagueInfo (no login): dim_scoring_period with the
        # Update-Set states, and dim_division. It checks the season against
        # dim_season, so it follows 01f.
        {"name": "04p_league_info", "cmd": _script("04p_fantrax_league_info.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["01f_dim_season"], "chain": "fantrax_core", "group": "regular_season"},
        # Public getTeamRosters (no login): the Roster State of every
        # regular-season period that has started and is not closed. It reads
        # the periods and their Update-Set states from 04p's table.
        {"name": "04r_roster_state", "cmd": _script("04r_fantrax_roster_state.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04p_league_info"], "chain": "fantrax_core", "group": "regular_season"},
        # Logged-in getLiveScoringStats + getStandings (04a's session): Period
        # Scoring and Matchups of every period 04r just read whose games are
        # final. Its Starter Gate reads that period's Roster State, so it
        # follows 04r. A closed period is skipped.
        {"name": "04s_scoring", "cmd": _script("04s_fantrax_inseason_capture.py"),
         "phases": {"INSEASON"}, "needs": ["04r_roster_state"], "chain": "fantrax_core", "group": "regular_season"},
        # Public getMatchupScores (no login; #520): writes fact_matchup from
        # fxea (`--live`). It compares every ended period's rows, closed ones
        # included, with fact_matchup as published, prints `[shadow]` count
        # lines (kept by run_steps for the notice) and writes the periods not
        # closed, only when no compared period differs. A failure exits 1
        # with the error's kind alone on stderr, never a team key or id.
        {"name": "04m_matchup_scores", "cmd": _script("04m_fantrax_matchup_scores.py", "--live"),
         "phases": {"INSEASON"}, "needs": ["04p_league_info"], "chain": "fantrax_core", "group": "regular_season"},
        {"name": "01e_dim_nfl_players", "cmd": _nbconvert("01e_dim_nfl_players_seed.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "nflverse", "group": "pre_season"},
        # Combine / pro-day metrics (nflverse, no login). Rebuilt right after
        # the player dim so its gsis_id never points at an id 01e just
        # dropped or changed (#149).
        {"name": "02a_combine_metrics", "cmd": _nbconvert("02a_fact_nfl_combine_pro_day_metrics.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["01e_dim_nfl_players"], "chain": "nflverse", "group": "pre_season"},
        # Snap counts and the injury report (nflverse, no login; ADR-0017).
        # It maps players through 01e's season and stamps each row with a
        # Scoring Period from 04p's table, which an earlier run has written.
        # Its own group, so `--group injury` refreshes it between weekly runs.
        {"name": "02g_nflverse_inseason", "cmd": _script("02g_nflverse_inseason.py"),
         "phases": {"INSEASON"}, "needs": ["01e_dim_nfl_players"], "chain": "nflverse", "group": "injury"},
        # Minors eligibility of every player from nflverse (no login; #524,
        # #538). It reads 01e's player list and 04p's Scoring Periods, and
        # writes the table the minor_drift check compares with 04v's.
        {"name": "02j_minor_eligibility", "cmd": _script("02j_nflverse_minor_eligibility.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["01e_dim_nfl_players", "04p_league_info"], "chain": "nflverse", "group": "pre_season"},
        # The MouseRatPresents Baseline (#1125, ADR-0023), a Chain of its own so a
        # drift failure holds these three tables and no other. 01h seeds the
        # Scoring Category map every run, so a changed line of the notebook
        # reaches the database with the next run; it reads 04p's rules table.
        {"name": "01h_dim_scoring_category", "cmd": _nbconvert("01h_dim_scoring_category.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04p_league_info"], "chain": "baseline", "group": "pre_season"},
        # Fifteen seasons of nflverse counts scored with the league's rules (no
        # login). It reads 01e's players, 04p's rules and 01h's map. Not 04z:
        # that step is retired (#760), and a step that needs it never runs.
        {"name": "02i_nflverse_scored_history", "cmd": _script("02i_nflverse_scored_history.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["01e_dim_nfl_players", "04p_league_info", "01h_dim_scoring_category"], "chain": "baseline", "group": "pre_season"},
        # A shadow (#522): our points per Scoring Period from nflverse against
        # Fantrax's team scores, printed as `[shadow]` count lines (kept by
        # run_steps for the notice). It writes no table and signs in nowhere.
        # It sits in the baseline Chain, which holds only the scored history,
        # so its timeout can never hold what owners read. No need: a step that
        # is skipped holds its Chain. It runs after 04r, 04m, 01h and 02i and
        # reads the files they leave, which are whole or absent, never partial.
        {"name": "04q_period_points", "cmd": _script("04q_period_points.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "baseline", "group": "pre_season"},
        {"name": "04a_scrape", "cmd": _script("04a_fantrax_weekly_scrape.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "fantrax_core", "group": "regular_season"},
        # Logged-in transaction history (04a's session, like 04v): the raw
        # capture 02d builds the ledger from and 04z reads for scorers seen
        # only in a trade or claim. If it fails, 02d is skipped and the Chain
        # is held.
        {"name": "04t_txn_history", "cmd": _script("04t_fantrax_transaction_history.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04a_scrape"], "chain": "fantrax_core", "group": "regular_season"},
        {"name": "04a_backfill_gp", "cmd": _script("04a_fantrax_weekly_scrape.py", "--backfill-gp"),
         "phases": {"INSEASON"}, "needs": ["04a_scrape"], "chain": "fantrax_core", "group": "regular_season"},
        # The decisions of the review queue page on the Fantrax crosswalk (no
        # sign-in; #789): one row of the override table for each decision that
        # passes the Record a crosswalk override workflow's check, which 04z
        # reads first. It writes only that private table, which no reload
        # touches, so a held fantrax_core never takes its rows back; it sits in
        # this Chain because its rows are 04z's input, so a failure of the
        # step holds the whole Chain's publish for the run. It needs nothing,
        # so the retired pulls never stop it.
        {"name": "04z_apply_review", "cmd": [str(VENV_PY), str(REPO / "scripts" / "apply_fantrax_crosswalk_review.py")],
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "fantrax_core", "group": "regular_season"},
        {"name": "04z_crosswalk", "cmd": _nbconvert("04z_fantrax_crosswalk.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04a_scrape", "04t_txn_history", "04a_backfill_gp"], "chain": "fantrax_core", "group": "regular_season"},
        {"name": "04v_minor_contracts", "cmd": _script("04v_minor_contracts.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04z_crosswalk"], "chain": "fantrax_core", "group": "regular_season"},
        {"name": "02d_ledger", "cmd": _script("02d_fact_roster_transactions.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04v_minor_contracts", "04t_txn_history"], "chain": "fantrax_core", "group": "regular_season"},
        # Dead Money from the ledger's drops (no network). 02e's cap summary
        # reads it, so it sits between the ledger and the roster.
        {"name": "02f_dead_money", "cmd": _script("02f_fact_dead_money.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["02d_ledger"], "chain": "fantrax_core", "group": "regular_season"},
        # The owners' rosters (no network, no sign-in): built from the reply
        # 04r saved this run and the ledger as stored. It needs 04r, not 02d:
        # the ledger steps (02d, 02f) stay retired, so the ledger stands
        # still until a hand load (#926). The list order, not `needs`, puts it
        # after 02d and 02f wherever they run.
        {"name": "02e_derive", "cmd": _script("02e_fact_fantasy_teams_derive.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04r_roster_state"], "chain": "fantrax_core", "group": "regular_season"},
        # The published cap table (no network): this season is the roster's,
        # and each season's row carries only that season's Dead Money, as
        # stored (02f stays retired, #926).
        {"name": "02h_team_cap", "cmd": _script("02h_fact_team_cap.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["02e_derive"], "chain": "fantrax_core", "group": "regular_season"},
        # The commissioners' contract lists (no network; #545, #961): Minor to
        # 1st, Expiring and the re-sign Decision table off the current roster.
        # It needs the roster (02e) alone, as 02e needs 04r alone (#926): the
        # ledger (02d) and 04v's eligibility capture sign in and stay retired,
        # so it reads them as stored. The ledger is read only for the move
        # back to Minor (a copy that came in as a Minor). A standing ledger can
        # miss such a row (a copy with no open stint is left out) and could
        # name a wrong one: a copy claimed on FA after the ledger's last move
        # still has its old draft stint open. So a copy on FA now whose open
        # stint holds another label is left out too, and 02k logs how many
        # (#961). 04v's list stands until 02j's next capture.
        # dim_nfl_players and dim_gsis_link (both 01e) and
        # fact_nfl_minor_eligibility (02j) are read as the run leaves them,
        # with no need, so an nflverse failure does not hold this Chain.
        # dim_fantasy_teams (01c, the team_manifest Chain) is read the same way.
        {"name": "02k_contract_moves", "cmd": _script("02k_fact_contract_move.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"},
         "needs": ["02e_derive"], "chain": "fantrax_core", "group": "regular_season"},
        # The owners' contract choices and their deadlines (no sign-in; #962, ADR-0025
        # decision 3): reads app.contract_choices and ops.choice_deadline as
        # etl_writer, whose policy shows a choice once its deadline has passed. A
        # Chain of its own, so a failure of this step (a published choice gone from
        # the source) holds only its two tables, never the rosters. Needs nothing.
        {"name": "02l_contract_choices", "cmd": _script("02l_contract_choices.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "contract_choices", "group": "pre_season"},
        # Each rostered copy's expected 2027-28 label and salary (no network, no
        # sign-in; #559, ADR-0024): the roster (02e) with the choices and
        # deadlines 02l left, the price list and the minors eligibility, all
        # read as stored. It needs 02e alone, so a failure of 02l never stops it
        # (a published choice stays published). A Chain of its own, so a failure
        # of this step holds only fact_rollover_label, never the rosters or the
        # choices. It builds only while the roster holds season 2026-2027.
        {"name": "02m_rollover_label", "cmd": _script("02m_fact_rollover_label.py"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["02e_derive"], "chain": "rollover_label", "group": "regular_season"},
        # Rookie chain (auto-safe scrapes only): 03b and 03d ingest expert
        # sources directly. 03x (manual Excel) and 03y need a human in the
        # loop, per notebooks/README.md, and are never added to this
        # orchestrator. 03z applies the decisions the review queue page wrote
        # (#789): a decision in the table is the human's word, a row with none
        # stays open. It runs first, so the matching below uses the aliases it
        # records.
        {"name": "03z_apply_fuzzy_review", "cmd": [str(VENV_PY), str(REPO / "scripts" / "apply_fuzzy_review.py")],
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "rookie", "group": "rookie"},
        {"name": "03b_walterfootball", "cmd": _nbconvert("03b_walterfootball_rankings.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "rookie", "group": "rookie"},
        {"name": "03d_draftsharks_rookie", "cmd": _nbconvert("03d_draftsharks_rankings.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "rookie", "group": "rookie"},
        # Dynasty chain (#413): 04c's metric rows first (the dsros_ keys have a
        # foreign key to it), then every DraftSharks board in one write. Both run
        # each Close Day; one Chain verdict covers both. 04y stays under the profile.
        # 04h also reads tables of 01e and 04p (the nflverse and fantrax_core
        # Chains) as an earlier run left them, so only 04c is named in needs.
        # The decisions of the review queue page on the dynasty crosswalk (no
        # sign-in; #789), kept on the player's own row of dim_dynasty_crosswalk,
        # which 04h reads first. It runs daily and before it, so a
        # decision lands before the next rebuild; it needs nothing.
        {"name": "04h_apply_review", "cmd": [str(VENV_PY), str(REPO / "scripts" / "apply_dynasty_crosswalk_review.py")],
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "dynasty_profile", "group": "pre_season"},
        {"name": "04c_dim_dynasty_metric", "cmd": _nbconvert("04c_dim_dynasty_metric.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": [], "chain": "dynasty_profile", "group": "pre_season"},
        {"name": "04h_draftsharks_boards", "cmd": _nbconvert("04h_draftsharks_boards.ipynb"),
         "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04c_dim_dynasty_metric"], "chain": "dynasty_profile", "group": "pre_season"},
    ]
    if profile == "dynasty":
        # Runs after 04h of the same run, which writes the ds_adp rows it reads.
        steps += [
            {"name": "04y_composite", "cmd": _nbconvert("04y_composite_dynasty_metrics.ipynb"),
             "phases": {"INSEASON", "PRESEASON", "OFFSEASON"}, "needs": ["04c_dim_dynasty_metric", "04h_draftsharks_boards"], "chain": "dynasty_profile", "group": "pre_season"},
        ]
    retired = retired_steps(steps)
    for s in steps:
        s["cadence"] = "close_day" if s["name"] in CLOSE_DAY_STEPS else "daily"
        s["retired"] = s["name"] in retired
    return steps


def _selected(s: dict, phase: str, only: set[str] | None, groups: set[str] | None) -> bool:
    if phase not in s["phases"] or (only and s["name"] not in only):
        return False
    return not (groups and s.get("group") not in groups)


def league_today() -> date:
    return etl_helpers.league_date()


def close_day_state(today: date, periods=None, weekday: int | None = None) -> dict:
    """What the close_day steps owe on `today`, from `etl_helpers.close_state`,
    which alone defines the week (ADR-0020). `week_key` and `close_day` are
    None when no week is owed; `reason` says why: owed, not_yet or covered (a
    quiet day), unreadable (the calendar could not be read: no week, no guess).
    `periods` and `weekday` default to the stored table and the config."""
    owed = etl_helpers.close_state(today, periods, weekday)
    week = owed.week
    return {"week_key": week.key if week else None,
            "close_day": week.close_day if week else None,
            "mode": week.mode if week else None,
            "is_playoff": week.is_playoff if week else False,
            "reason": owed.reason}


def apply_cadence(steps: list[dict], phase: str, only: set[str] | None,
                  groups: set[str] | None, cadence: str, state: dict, today: date,
                  done_for: Callable[[str], set[str] | None]) -> tuple[list[dict], dict]:
    """Drop the close_day steps that are not due. Only a close_day step that
    phase, --steps and --group would otherwise run counts as ran or deferred.
    With an unreadable calendar (`state["reason"]`) no step is due, whatever
    `cadence` says. Otherwise a step is due when `cadence` is "all", or when the week in `state` has no
    record of it in `done_for(week_key)`; with no record to read (None) it is
    due on its Close Day only. Returns (steps to run, the cadence report)."""
    kept, ran, deferred = [], [], []
    record: list = []
    for s in steps:
        if s.get("cadence", "daily") != "close_day" or not _selected(s, phase, only, groups):
            kept.append(s)
            continue
        if state["reason"] == "unreadable":
            due = False
        elif cadence == "all":
            due = True
        elif state["week_key"] is None:
            due = False
        else:
            if not record:
                record.append(done_for(state["week_key"]))
            due = (today == state["close_day"]) if record[0] is None else s["name"] not in record[0]
        if due:
            kept.append(s)
            ran.append(s["name"])
        else:
            deferred.append(s["name"])
    return kept, {"filter": cadence, "week_key": state["week_key"],
                  "close_day": state["close_day"].isoformat() if state["close_day"] else None,
                  "mode": state["mode"], "is_playoff": state["is_playoff"],
                  "reason": state["reason"], "ran": ran, "deferred": deferred}


def close_steps_done(report: dict, results: list[dict], steps: list[dict], plan: dict | None,
                     commit_line: str) -> list[str]:
    """The close_day steps of this run that count as a success for its week: ok,
    their Chain passed and was not withheld, and the data was not aborted or
    left uncommitted."""
    landed = etl_run_log.data_committed(commit_line) or commit_line.startswith("no data changes")
    if not plan or not landed:
        return []
    chain_of = {s["name"]: s["chain"] for s in steps}
    good = set(plan["passed"]) - set(plan.get("unpublished", ()))
    return [r["name"] for r in results if r["name"] in report["ran"]
            and r["status"] == "ok" and chain_of[r["name"]] in good]


NO_WEEK = {"not_yet": "no Close Day yet", "covered": "week covered by the last period's run",
           "unreadable": "calendar unreadable, no week"}


def cadence_line(report: dict) -> str:
    when = f"week {report['week_key']}, Close Day {report['close_day']}" if report["week_key"] \
        else NO_WEEK.get(report.get("reason"), "no week owed")
    return (f"filter={report['filter']} ({when}); close_day ran: "
            f"{', '.join(report['ran']) or 'none'}; deferred: {', '.join(report['deferred']) or 'none'}")


def cadence_warning(report: dict) -> str | None:
    """A run-summary warning when the calendar could not be read: close_day
    steps are skipped (their catch-up runs once it reads), never keyed on a
    guessed week."""
    if report.get("reason") != "unreadable":
        return None
    return ("⚠️ dim_scoring_period could not be read: close_day steps skipped "
            f"({', '.join(report['deferred']) or 'none selected'}); they run once the calendar reads")


def run_steps(steps: list[dict], phase: str, only: set[str] | None,
              dry_run: bool, groups: set[str] | None = None) -> list[dict]:
    results = []
    status = {}   # name -> ok|failed|skipped
    env = {**os.environ, "PYTHONUTF8": "1"}
    retired = retired_steps(steps)
    for s in steps:
        name = s["name"]
        if only and name in only and phase not in s["phases"]:
            print(f"[skip] {name} (not in {phase})")
        if name in retired or not _selected(s, phase, only, groups):
            continue
        bad_dep = next((d for d in s["needs"] if status.get(d) in ("failed", "skipped")), None)
        if bad_dep:
            status[name] = "skipped"
            results.append({"name": name, "status": "skipped",
                            "detail": f"upstream {bad_dep} did not succeed"})
            print(f"[skip] {name} (needs {bad_dep})")
            continue
        print(f"[step] {name} ({s['chain']}): {' '.join(s['cmd'][1:])}")
        if dry_run:
            status[name] = "ok"
            results.append({"name": name, "status": "dry-run", "detail": ""})
            continue
        t0 = datetime.now()
        try:
            proc = subprocess.run(s["cmd"], cwd=REPO, env=env,
                                  capture_output=True, text=True,
                                  timeout=STEP_TIMEOUT_S)
            ok = proc.returncode == 0
            tail = "\n".join((proc.stderr or proc.stdout or "").splitlines()[-8:])
            shadow = shadow_lines(proc.stdout)
        except subprocess.TimeoutExpired:
            ok, tail, shadow = False, f"timeout after {STEP_TIMEOUT_S}s", []
        status[name] = "ok" if ok else "failed"
        secs = (datetime.now() - t0).total_seconds()
        results.append({"name": name, "status": status[name],
                        "detail": "\n".join(shadow) if ok else tail, "secs": round(secs)})
        print(f"[{'ok' if ok else 'FAIL'}] {name} ({secs:.0f}s)")
        for line in shadow if ok else tail.splitlines():
            print(line)
    return results


SHADOW_PREFIX = "[shadow]"


REVIEW_APPLY_PREFIX = "[review-apply] "

# Each review apply step and its queue. A decision whose write a reload took
# back (a held Chain, a failed export, a run that never published) is applied
# again by the step itself at its next start (`etl_review_apply`, F1 of #1036),
# so nothing here undoes a stamp.
APPLY_STEPS = {
    "03z_apply_fuzzy_review": "review_fuzzy_matches",
    "04z_apply_review": "review_fantrax_crosswalk",
    "04h_apply_review": "review_dynasty_crosswalk",
}


def shadow_lines(text: str | None) -> list[str]:
    """A passing step's shadow-check lines (#520): counts a shadow build prints
    beside the build it may replace, and every line of a review apply (#789: its
    count line, then one line for each kind of reason it refused a decision, with
    how many). A step's other output is kept only when it fails; these are kept
    when it passes, so the run log and the notice carry them. A review apply
    prints no key, name, source id or gsis_id on those lines, since the log is
    public (`etl_review_apply.report_lines`)."""
    return [line.strip() for line in (text or "").splitlines()
            if line.startswith((SHADOW_PREFIX, REVIEW_APPLY_PREFIX))]


ACCESS_STEP = "access_loads"
ACCESS_PREFIX = "access:"
ACCESS_TIMEOUT_S = 300


def access_lines(text: str | None) -> list[str]:
    """Only the lines the access step marks as its own (counts, tab names and row
    numbers, never an id). Whatever else it printed, a traceback included, stays
    out of the notice and the log."""
    return [line.strip() for line in (text or "").splitlines() if line.startswith(ACCESS_PREFIX)]


def run_access_loads(dry_run: bool, no_commit: bool, only: set[str] | None,
                     groups: set[str] | None, run=subprocess.run) -> dict | None:
    """The scheduled run's load of the role table and the owner crosswalk (#700,
    ADR-0026 decision 2). It is not a step of any Chain, so a failure holds no
    data Chain: its result stays out of `results` and `plan_publish` and goes to
    the notice and the exit code on its own. It runs when no subset is named, or
    when `--steps` names it; never under --dry-run (the plan is printed) or
    --no-commit. Returns None when it does not run, else {name, status, detail}."""
    if (only or groups) and not (only and ACCESS_STEP in only):
        return None
    cmd = [str(VENV_PY), str(REPO / "scripts" / "load_access_tables.py")]
    print(f"[step] {ACCESS_STEP} (no Chain): {' '.join(cmd[1:])}")
    if dry_run:
        return {"name": ACCESS_STEP, "status": "dry-run", "detail": ""}
    if no_commit:
        print(f"[skip] {ACCESS_STEP} (--no-commit)")
        return None
    try:
        proc = run(cmd, cwd=REPO, env={**os.environ, "PYTHONUTF8": "1"},
                   capture_output=True, text=True, timeout=ACCESS_TIMEOUT_S)
        ok, lines = proc.returncode == 0, access_lines(proc.stdout)
        if not ok and not lines:
            lines = [f"{ACCESS_PREFIX} load stopped before it reported (exit {proc.returncode}); "
                     "the four tables are as they were"]
    except subprocess.TimeoutExpired:
        ok, lines = False, [f"{ACCESS_PREFIX} load timed out after {ACCESS_TIMEOUT_S}s; the four tables are as they were"]
    for line in lines:
        print(line)
    print(f"[{'ok' if ok else 'FAIL'}] {ACCESS_STEP}")
    return {"name": ACCESS_STEP, "status": "ok" if ok else "failed", "detail": "\n".join(lines)}


SHADOW_STEP = "roster_shadow"
SHADOW_TIMEOUT_S = 300


def run_roster_shadow(dry_run: bool, no_commit: bool, only: set[str] | None,
                      groups: set[str] | None, since: datetime,
                      run=subprocess.run) -> dict | None:
    """The day's roster capture (#551 brief 3): `scripts/roster_shadow.py` saves
    every roster in `ops.fact_roster_capture`. Like the access loads it is not a
    step of any Chain, so a failure holds no Chain: its result stays out of
    `results` and `plan_publish` and goes to the notice, the run log and the exit
    code on its own, because a day not captured cannot be saved later. It runs
    when no subset is named, or when `--steps` names it; never under --dry-run
    (the plan is printed) or --no-commit. `since` is the instant the run began:
    a reply saved before it is not of this run. Only its `[shadow]` lines (counts,
    never a name or an id) are kept. Returns None when it does not run, else
    {name, status, detail}."""
    if (only or groups) and not (only and SHADOW_STEP in only):
        return None
    cmd = [str(VENV_PY), str(REPO / "scripts" / "roster_shadow.py"), "--since", since.isoformat()]
    print(f"[step] {SHADOW_STEP} (no Chain): {' '.join(cmd[1:3])}")
    if dry_run:
        return {"name": SHADOW_STEP, "status": "dry-run", "detail": ""}
    if no_commit:
        print(f"[skip] {SHADOW_STEP} (--no-commit)")
        return None
    try:
        proc = run(cmd, cwd=REPO, env={**os.environ, "PYTHONUTF8": "1"},
                   capture_output=True, text=True, timeout=SHADOW_TIMEOUT_S)
        ok = proc.returncode == 0
        lines = [line.strip() for line in (proc.stdout or "").splitlines() if line.startswith(SHADOW_PREFIX)]
        if not ok and not lines:
            lines = [f"{SHADOW_PREFIX} capture stopped before it reported (exit {proc.returncode}); "
                     "the capture is not confirmed"]
    except subprocess.TimeoutExpired:
        ok, lines = False, [f"{SHADOW_PREFIX} capture timed out after {SHADOW_TIMEOUT_S}s; "
                            "the capture is not confirmed"]
    for line in lines:
        print(line)
    print(f"[{'ok' if ok else 'FAIL'}] {SHADOW_STEP}")
    return {"name": SHADOW_STEP, "status": "ok" if ok else "failed", "detail": "\n".join(lines)}


def review_counts() -> dict:
    """Open rows per review queue, read from its ops table through the seam
    (#784). Never raises: a table that cannot be read counts -1."""
    counts = {}
    for name, action in REVIEW_QUEUES.items():
        try:
            n = etl_helpers.open_queue_rows(name)
        except Exception:
            n = -1
        counts[name] = {"rows": n, "action": action, "refused": None}
    return counts


APPLY_COUNT_LINE = re.compile(rf"^{re.escape(REVIEW_APPLY_PREFIX)}(\w+): applied \d+, refused (\d+)")


def refused_counts(results: list[dict]) -> dict[str, int | None]:
    """Per review queue, the decisions that stand refused at this run, read from
    the count line of its apply step (F3 of #1036). A refused row stays open, so
    each daily run counts it again: this is the number at this run, never a sum.
    None where the line cannot be read (the step did not run, failed, or had no
    database), so the digest says so and shows no 0."""
    counts: dict[str, int | None] = {queue: None for queue in REVIEW_QUEUES}
    for r in results:
        if r["name"] not in APPLY_STEPS or r["status"] != "ok":
            continue
        for line in (r.get("detail") or "").splitlines():
            m = APPLY_COUNT_LINE.match(line)
            if m and m.group(1) in counts:
                counts[m.group(1)] = int(m.group(2))
    return counts


def plan_publish(steps: list[dict], results: list[dict],
                 gate_results: list, chain_tables: dict[str, list[str]]) -> dict:
    """Which Chains publish. A Chain is judged only if one of its steps ran
    (or was skipped) this run; it fails on a failed step, a step skipped for
    an upstream failure, or a failed Gate check on one of its tables.
    Returns {passed, failed: {chain: [reasons]}, publish, restore} with
    publish/restore as table names."""
    chain_of = {s["name"]: s["chain"] for s in steps}
    why: dict[str, list[str]] = {}
    for r in results:
        c = chain_of[r["name"]]
        why.setdefault(c, [])
        if r["status"] in ("failed", "skipped"):
            why[c].append(f"{STEP_REASON}{r['name']} {r['status']}")
    for g in gate_results:
        if g.tier == "gate" and not g.ok and g.chain in why:
            why[g.chain].append(f"{g.check} {g.table}: {g.detail}")
    passed = sorted(c for c, w in why.items() if not w)
    failed = {c: w for c, w in sorted(why.items()) if w}
    return {"passed": passed, "failed": failed,
            "publish": sorted(t for c in passed for t in chain_tables.get(c, [])),
            "restore": sorted(t for c in failed for t in chain_tables.get(c, []))}


def _git(*args: str, cwd: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def _git_bytes(*args: str, cwd: Path = REPO) -> bytes:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed")
    return r.stdout


def _parquet_paths(tables: list[str]) -> list[str]:
    return [f"data/{t}.parquet" for t in tables]


def _gh(*args: str, cwd: Path = REPO) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["gh", *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        return subprocess.CompletedProcess(["gh", *args], 1, "", f"{type(exc).__name__}: {exc}")


def _checks_state(pr: int, cwd: Path) -> tuple[str, list[str]]:
    """One read of the PR's required checks: ("failed", names that failed),
    ("passed", []) or ("pending", names not yet passed). A check that gh does
    not list yet (the PR was just opened) is pending."""
    done = _gh("pr", "checks", str(pr), "--json", "name,bucket", cwd=cwd)
    try:
        rows = json.loads(done.stdout or "[]")
    except ValueError:
        rows = []
    seen: dict[str, set[str]] = {}
    for row in rows:
        if row.get("name") in REQUIRED_CHECKS:
            seen.setdefault(row["name"], set()).add(row.get("bucket"))
    failed = [n for n in REQUIRED_CHECKS if seen.get(n, set()) & {"fail", "cancel"}]
    if failed:
        return "failed", failed
    waiting = [n for n in REQUIRED_CHECKS if not (n in seen and seen[n] <= {"pass", "skipping"})]
    return ("pending", waiting) if waiting else ("passed", [])


def _wait_for_checks(pr: int, cwd: Path, timeout_s: float, poll_s: float) -> tuple[str, list[str]]:
    """Poll until the required checks pass or one fails; "timeout" when
    `timeout_s` runs out first."""
    deadline = time.monotonic() + timeout_s
    while True:
        state, names = _checks_state(pr, cwd)
        if state != "pending":
            return state, names
        if time.monotonic() >= deadline:
            return "timeout", names
        time.sleep(poll_s)


def _pr_view(pr: int, cwd: Path) -> dict:
    view = _gh("pr", "view", str(pr), "--json", "state,mergeCommit", cwd=cwd)
    try:
        info = json.loads(view.stdout or "{}")
    except ValueError:
        return {}
    return info if isinstance(info, dict) else {}


PR_INTRO = "Machine-generated parquet refresh via scripts/run_pipeline.py"
MANUAL_INTRO = ("Manual-only table(s) exported from the store on the owner's "
                "--publish-manual command via scripts/run_pipeline.py (#616)")


def _pr_body(staged: list[str], run_id: str | None, rows: dict | None,
             intro: str = PR_INTRO) -> str:
    lines = [f"{intro} "
             "(allowlisted data-only commit). Opened and merged by the pipeline "
             "once pii-scan, tests, bot-tests, checks, storage-pg and validate "
             "pass.", "",
             f"Run log: {run_id or 'not written'}", "", "Tables:"]
    for path in staged:
        table = Path(path).stem
        lines.append(f"- {table}: {(rows or {}).get(table, 'rows unknown')}")
    return "\n".join(lines)


def _free_branch(stem: str, cwd: Path) -> str:
    """`stem`, or `stem-2`, `stem-3`, ... : the first name no local branch and
    no origin branch holds (an earlier run's PR may still be open)."""
    for n in range(1, 100):
        name = stem if n == 1 else f"{stem}-{n}"
        local = _git("rev-parse", "--verify", "--quiet", f"refs/heads/{name}", cwd=cwd).returncode == 0
        remote = _git("ls-remote", "--exit-code", "--heads", "origin", name, cwd=cwd).returncode == 0
        if not (local or remote):
            return name
    return stem


def _drop_branch(name: str, cwd: Path) -> subprocess.CompletedProcess:
    """Back to main, then delete the local data branch: its commit is on the
    remote PR, or is not wanted, and main must stay the checked-out branch."""
    back = _git("switch", "main", cwd=cwd)
    if back.returncode == 0:
        _git("branch", "-D", name, cwd=cwd)
    return back


def commit_data(phase: str, week: str, push: bool, publish: list[str],
                restore: list[str], cwd: Path = REPO, run_id: str | None = None,
                rows: dict | None = None, landed: dict | None = None,
                checks_timeout_s: float = CHECKS_TIMEOUT_S,
                poll_s: float = CHECKS_POLL_S, title: str | None = None,
                branch_stem: str | None = None, intro: str = PR_INTRO) -> str:
    """Allowlisted data commit, per Chain, landed by its own data PR (#361).
    Restores the failed Chains' tracked parquet from HEAD, stages exactly the
    passing Chains' tracked parquet (never a glob), verifies every staged
    path, skips when nothing changed (change detection). With push, commits
    to data/<date>-<phase>-wk<NN>, rebases it on origin/main, pushes it, opens
    a PR, waits for the required checks (bounded) and rebase-merges it. A
    failed check, a timeout or a refused merge leaves the PR open. `landed`,
    when given, receives {"pr", "sha"} once the PR has merged. Without push
    the commit stays on local main and nothing is pushed. `title`,
    `branch_stem` and `intro` replace the run's PR title, branch stem and
    body opening (the manual publish of #616 sets them).
    `publish`/`restore` are table names. Returns a one-line outcome."""
    branch = _git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd).stdout.strip()
    if branch != "main":
        return f"commit skipped: on branch '{branch}', not main"
    held = _git("ls-files", "--", *_parquet_paths(restore), cwd=cwd).stdout.split() if restore else []
    if held:
        r = _git("checkout", "HEAD", "--", *held, cwd=cwd)
        if r.returncode != 0:
            return f"ABORTED: restore of held Chains failed: {r.stderr.strip()[:200]}"
    paths = _parquet_paths(publish)
    tracked = set(_git("ls-files", "--", *paths, cwd=cwd).stdout.split()) if paths else set()
    new = [p for p in paths if p not in tracked and (cwd / p).exists()]
    if new:
        # A new table reaches main by PR (registry entry + review), not here.
        print(f"[warn] untracked parquet left unstaged (add it by PR): {new}")
    if tracked:
        _git("add", "--", *sorted(tracked), cwd=cwd)
    staged = [l for l in _git("diff", "--cached", "--name-only", "--no-renames",
                              cwd=cwd).stdout.splitlines() if l]
    if not staged:
        return "no data changes — commit skipped"
    bad = [p for p in staged if p not in set(paths)]
    if bad:
        _git("reset", cwd=cwd)
        return f"ABORTED: non-allowlisted staged path(s): {bad}"
    title = title or f"data: pipeline refresh {date.today().isoformat()} ({phase.lower()}, wk {week})"
    msg = (f"{title}\n\n"
           f"{intro} "
           f"(allowlisted data-only commit).\n\n"
           f"Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>")
    data_branch = None
    if push:
        wk = re.sub(r"[^A-Za-z0-9._-]", "", week)
        data_branch = _free_branch(
            branch_stem or f"data/{date.today().isoformat()}-{phase.lower()}-wk{wk}", cwd)
        s = _git("switch", "-c", data_branch, cwd=cwd)
        if s.returncode != 0:
            _git("reset", cwd=cwd)
            _git("checkout", "HEAD", "--", *sorted(tracked), cwd=cwd)
            return f"ABORTED: could not create branch {data_branch}: {s.stderr.strip()[:200]}"
    c = _git("commit", "-m", msg, cwd=cwd)
    if c.returncode != 0:
        if data_branch:
            _drop_branch(data_branch, cwd)
        return f"ABORTED: commit failed: {c.stderr.strip()[:200]}"
    if not data_branch:
        return f"committed {len(staged)} file(s), push skipped (--no-push)"
    # autostash: nbconvert --inplace leaves executed .ipynb files dirty in the
    # working tree, which would otherwise block the rebase.
    r = _git("-c", "rebase.autostash=true", "pull", "--rebase", "origin", "main", cwd=cwd)
    if r.returncode != 0:
        _git("rebase", "--abort", cwd=cwd)
        _drop_branch(data_branch, cwd)
        return f"ABORTED: rebase conflict — resolve manually: {r.stderr.strip()[:200]}"
    p = _git("push", "-u", "origin", data_branch, cwd=cwd)
    if p.returncode != 0:
        _drop_branch(data_branch, cwd)
        return f"ABORTED: push failed: {p.stderr.strip()[:200]}"
    made = _gh("pr", "create", "--base", "main", "--head", data_branch, "--title", title,
               "--body", _pr_body(staged, run_id, rows, intro), cwd=cwd)
    found = re.search(r"/pull/(\d+)", made.stdout) if made.returncode == 0 else None
    if not found:
        _drop_branch(data_branch, cwd)
        return (f"ABORTED: {data_branch} pushed but no data PR was opened: "
                f"{(made.stderr or made.stdout).strip()[:200]}")
    pr = int(found.group(1))
    state, names = _wait_for_checks(pr, cwd, checks_timeout_s, poll_s)
    # Whatever the checks say, data/ goes back to main's files until the PR lands.
    back = _drop_branch(data_branch, cwd)
    if back.returncode != 0:
        return f"ABORTED: data PR #{pr} left open, could not switch back to main"
    if state == "failed":
        return f"ABORTED: data PR #{pr} left open, required check failed ({', '.join(names)})"
    if state == "timeout":
        return (f"ABORTED: data PR #{pr} left open, checks not done after "
                f"{int(checks_timeout_s // 60)} min (waiting on {', '.join(names)})")
    merge = _gh("pr", "merge", str(pr), "--rebase", "--delete-branch", cwd=cwd)
    info = _pr_view(pr, cwd)
    if info.get("state") != "MERGED":
        return (f"ABORTED: data PR #{pr} left open, merge refused "
                f"({' '.join((merge.stderr or merge.stdout).split())[:200]})")
    _git("branch", "-D", data_branch, cwd=cwd)
    sha = (info.get("mergeCommit") or {}).get("oid")
    if not sha:
        sha = (_pr_view(pr, cwd).get("mergeCommit") or {}).get("oid")
    notes = []
    pulled = _git("-c", "merge.autostash=true", "pull", "--ff-only", "origin", "main", cwd=cwd)
    if pulled.returncode != 0:
        print(f"[warn] data PR #{pr} merged but local main did not fast-forward: "
              f"{pulled.stderr.strip()[:200]}")
        notes.append("local main not fast-forwarded, run git pull")
    if not sha:
        sha = _git("rev-parse", "origin/main", cwd=cwd).stdout.strip() or None
        notes.append("landed sha taken from origin/main" if sha else "landed sha unknown")
    if landed is not None:
        landed.update(pr=pr, sha=sha)
    return (f"committed + merged {len(staged)} parquet file(s) via data PR #{pr}"
            + "".join(f"; {n}" for n in notes))


def storage_is_postgres() -> bool:
    return (os.environ.get("ETL_STORAGE") or "parquet") == "postgres"


def _withhold(plan: dict) -> None:
    """Nothing publishes: the passing Chains are listed as not published."""
    plan["publish"] = []
    plan["unpublished"] = list(plan["passed"])
    plan.pop("riders", None)


def _dirty_data(tables: list[str], cwd: Path) -> int:
    """How many data/ files of `tables` differ from HEAD (modified, staged or
    untracked). Raises when git cannot say, so a git error never reads as clean.
    An empty list is 0: git given no path answers for the whole tree (#988)."""
    if not tables:
        return 0
    r = _git("status", "--porcelain", "--untracked-files=all", "--", *_parquet_paths(tables), cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError("git could not compare data/ with HEAD")
    return len([line for line in r.stdout.splitlines() if line.strip()])


def _data_to_head(tables: list[str], cwd: Path) -> None:
    """Put the data/ files of `tables` back to HEAD: tracked ones are checked
    out, untracked ones (no HEAD copy) are removed. An empty list does nothing:
    git given no path would check out every tracked file (#988)."""
    if not tables:
        return
    paths = _parquet_paths(tables)
    r = _git("ls-files", "--", *paths, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError("git could not list data/")
    tracked = r.stdout.split()
    if tracked and _git("checkout", "HEAD", "--", *tracked, cwd=cwd).returncode != 0:
        raise RuntimeError("git could not restore data/ to HEAD")
    for path in set(paths) - set(tracked):
        (cwd / path).unlink(missing_ok=True)


def publish_postgres(plan: dict, cwd: Path = REPO, export: bool = True) -> str | None:
    """The Postgres branch of the publish step (#136, ADR-0014). The steps
    wrote to the database and left data/ equal to HEAD. The failed Chains'
    tables are reloaded from that snapshot in one transaction; if the database
    refuses (a passing Chain's rows reference a key the reload removes), every
    table the run wrote is reloaded and nothing publishes; if it refuses that
    too the run is ABORTED. Then each passing Chain's tables are exported from
    the database to data/, rows sorted by primary key, for commit_data to stage.
    Changes plan["publish"] and adds plan["notes"]; the full reload sets
    plan["reload_refused"], which turns the run red even where only a season
    hold (plan["held"]) put tables back. Returns an ABORTED line, or
    None when commit_data should go on. Prints and returns names and counts,
    never a cell."""
    import etl_storage_pg as pg
    data = cwd / "data"
    notes = plan.setdefault("notes", [])
    written = sorted(set(plan["publish"]) | set(plan["restore"]))
    url = os.environ.get(pg.URL_ENV)
    try:
        if not url:
            raise RuntimeError(f"{pg.URL_ENV} is not set")
        if plan["restore"]:
            moved = _dirty_data(written, cwd)
            if moved:
                _withhold(plan)
                return (f"ABORTED: {moved} file(s) under data/ differ from HEAD "
                        f"with ETL_STORAGE=postgres; the snapshot to reload from is not clean")
            loaded = pg.reload_snapshot(url, plan["restore"], data)
            if loaded.problems:
                notes.append(f"reload of the held Chains refused ({loaded.problems[0]}); "
                             f"all {len(written)} table(s) the run wrote reloaded from the snapshot, "
                             f"nothing published")
                loaded = pg.reload_snapshot(url, written, data)
                if loaded.problems:
                    _withhold(plan)
                    return f"ABORTED: reload from the snapshot refused: {loaded.problems[0]}"
                _withhold(plan)
                plan["reload_refused"] = True
    except Exception as exc:
        _withhold(plan)
        return f"ABORTED: reload from the snapshot failed: {pg.describe(exc)}"
    if export and plan["publish"]:
        published = list(plan["publish"])
        changes: dict = {}
        try:
            pg.export_published(published, data, changes)
            if changes:
                plan["column_changes"] = changes
                notes.append("snapshot columns changed (names only): " + "; ".join(
                    f"{t} added {c['added']} dropped {c['dropped']}" for t, c in sorted(changes.items())))
        except Exception as exc:
            _withhold(plan)
            try:
                _data_to_head(published, cwd)
                loaded = pg.reload_snapshot(url, sorted(set(published) | set(plan["restore"])), data)
                if loaded.problems:
                    raise RuntimeError(loaded.problems[0])
            except Exception as again:
                return f"ABORTED: export failed ({pg.describe(exc)}); recovery failed ({pg.describe(again)})"
            return f"ABORTED: export failed: {pg.describe(exc)}"
    return None


def restore_to_head(tables: list[str], cwd: Path = REPO) -> None:
    """Put `tables` back to the published snapshot in the store the run writes:
    the files from git HEAD for parquet, a reload from data/ (which a Postgres
    run leaves equal to HEAD) for the database. Raises when it cannot."""
    if not storage_is_postgres():
        _data_to_head(tables, cwd)
        return
    import etl_storage_pg as pg
    url = os.environ.get(pg.URL_ENV)
    if not url:
        raise RuntimeError(f"{pg.URL_ENV} is not set")
    moved = _dirty_data(tables, cwd)
    if moved:
        raise RuntimeError(f"{moved} file(s) under data/ differ from HEAD; the snapshot to reload from is not clean")
    loaded = pg.reload_snapshot(url, tables, cwd / "data")
    if loaded.problems:
        raise RuntimeError(loaded.problems[0])


GSIS_CHAIN = "nflverse"


def hold_chain(plan: dict, chain: str, reason: str, chains: dict[str, list[str]],
               key: str = "failed") -> None:
    """Hold a Chain that had passed: it leaves plan["passed"], its tables go to
    plan["restore"], and so do the riders, which stop publishing with it. It is
    written under plan[key]: "failed" turns the run red, "held" (the season
    hold) does not."""
    riders = set(plan.pop("riders", ()))
    plan["passed"] = [c for c in plan["passed"] if c != chain]
    plan[key] = {**plan.get(key, {}), chain: [reason]}
    out = set(chains.get(chain, ())) | riders
    plan["publish"] = sorted(set(plan["publish"]) - out)
    plan["restore"] = sorted(set(plan["restore"]) | out)


SEASON_CHAIN = etl_checks.SEASON_HOLD_CHAIN
SEASON_TAG = "HELD: season"
SEASON_NOTE = etl_run_log.SEASON_NOTE
STEP_REASON = "step "
MISMATCH_REASON = "season mismatch: "
UNCHECKED_REASON = "season not checked: "
LEAGUE_INFO_STEP = "04p_league_info"


class SeasonUnknown(Exception):
    """Fantrax's season cannot be told in this run."""


def hold_season(plan: dict, chains: dict[str, list[str]], line: str) -> bool:
    """The season hold (ADR-0024, decision 10): the Chain fantrax_core publishes
    nothing and the run does not turn red. It goes under plan["held"], never
    plan["failed"], which the exit code and the failure cause read.

    A passing Chain is put back by `hold_chain`, once. A Chain that already
    failed on Gate checks alone is already put back: it only moves, its Gates
    named after `line`. A Chain with a failed or skipped step stays failed
    (the run is red, as any step failure) and the mismatch is added to its
    reasons, so the summary and the cause name it; a Chain that did not run
    stays as it is. Returns whether the Chain is held for the season."""
    reasons = plan["failed"].get(SEASON_CHAIN)
    if reasons is not None:
        if any(r.startswith(STEP_REASON) for r in reasons):
            plan["failed"][SEASON_CHAIN] = [f"{MISMATCH_REASON}{line}", *reasons]
            return False
        plan["failed"] = {c: w for c, w in plan["failed"].items() if c != SEASON_CHAIN}
        plan["held"] = {**plan.get("held", {}), SEASON_CHAIN: [line, *reasons]}
        return True
    if SEASON_CHAIN not in plan["passed"]:
        return False
    hold_chain(plan, SEASON_CHAIN, line, chains, key="held")
    return True


def season_note(chain: str, reasons: list[str]) -> str:
    """The note a held run carries on its run log row, for the weekly digest.
    No `; ` inside: the log joins its parts with it. A Gate that would have
    failed comes first, by check and table, never its detail."""
    gates = [r.split(":", 1)[0] for r in reasons[1:]]
    return (f"Gate {', '.join(gates)} would fail, " if gates else "") + f"Chain {chain} {SEASON_NOTE}"


def read_seasons() -> pd.DataFrame:
    return etl_helpers.read_table("dim_season")


def fantrax_season(results: list[dict], raw_dir: Path | None = None) -> str:
    """The season of the getLeagueInfo reply 04p saved first of all, only when
    04p ran and passed in this run (an older reply on the PC is not read).
    Raises SeasonUnknown, saying why, when it did not, or the reply cannot be
    read."""
    ran = next((r for r in results if r["name"] == LEAGUE_INFO_STEP), None)
    if ran is None:
        raise SeasonUnknown(f"{LEAGUE_INFO_STEP} was not among this run's steps")
    if ran["status"] != "ok":
        raise SeasonUnknown(f"{LEAGUE_INFO_STEP} did not pass in this run")
    path = Path(raw_dir if raw_dir is not None else etl_helpers.CFG.raw_dir) / etl_helpers.LEAGUEINFO_RAW
    try:
        return etl_helpers.season_id_of(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SeasonUnknown(f"the saved league reply cannot be read ({type(exc).__name__})") from exc


def season_check(results: list[dict], day: date,
                 raw_dir: Path | None = None) -> tuple[etl_checks.Result | None, str | None]:
    """This run's season check: (the Review Result to file, None), or (None,
    the line that says what was not checked and the way out) when Fantrax's
    season cannot be told (04p was not in the run or did not pass, its saved
    reply cannot be read, or dim_season cannot be read). Nothing was compared,
    so no row is filed or cleared."""
    try:
        fantrax = fantrax_season(results, raw_dir)
        try:
            spans = etl_helpers.season_spans(read_seasons())
        except Exception as exc:
            raise SeasonUnknown(f"dim_season cannot be read ({type(exc).__name__})") from exc
    except SeasonUnknown as exc:
        return None, (f"{UNCHECKED_REASON}{exc}, so {SEASON_CHAIN} publishes nothing; "
                      f"make the run again with {LEAGUE_INFO_STEP} among its steps")
    return etl_checks.season_hold_result(etl_checks.season_hold(fantrax, day, spans)), None


def rekey_all_or_nothing(plan: dict, chains: dict[str, list[str]], candidates: list[str],
                         needs: Callable[[list[str]], list[str]],
                         restore: Callable[[list[str]], None],
                         rekey: Callable[[list[str], bool], dict],
                         undo: Callable[[list[str]], None],
                         gate: Callable[[list[str]], list[str]]) -> list[str]:
    """The gsis_id re-key belongs to the nflverse Chain (#639, ADR-0008
    amendment): the link row it publishes and the id change in every published
    table that holds a gsis_id publish together, or none of it does.

    Does nothing unless nflverse is a passing Chain. The targets are the gsis
    tables of the passing Chains (this run's vetted rows) and the `candidates`
    outside them, a Chain that did not run or was held, of which `needs` picks
    those whose PUBLISHED rows hold an old id; each of those goes back to its
    published rows first (`restore`), so a store a failed or `--no-commit` run
    left remapped heals, and no unvetted row rides. `rekey(tables, dry_run)`
    must return the rekey_gsis_tables dict. The dry run decides first: one
    refused table holds nflverse and nothing is written. Then the remap is
    written and `gate` returns the changed tables whose Gate fails; one failure,
    or any step that raises, puts every remapped table back (`undo`) and holds
    nflverse (`hold_chain`). A failing `restore` or `undo` is not caught: the
    run ends as failed. On success the riders move into plan["publish"] and
    plan["riders"]. Returns the riders."""
    if GSIS_CHAIN not in plan["passed"]:
        return []
    passing = [t for c in plan["passed"] for t in chains.get(c, ())]
    written: list[str] = []
    reason = None
    try:
        riders = needs(candidates)
    except Exception as exc:
        return hold_with(plan, chains, f"gsis re-key held: published rows unreadable ({type(exc).__name__})")
    if riders:
        restore(riders)
    targets = sorted(set(passing) | set(riders))
    try:
        dry = rekey(targets, True)
        if dry["refused"]:
            reason = "gsis re-key held: " + "; ".join(sorted(dry["refused"].values()))
        elif dry["changed"]:
            done = rekey(targets, False)
            written = list(done["changed"])
            failing = gate(written)
            if failing:
                reason = f"gsis re-key held: Gate failed on {', '.join(failing)} after the id change"
    except Exception as exc:
        reason = f"gsis re-key held: a step raised ({type(exc).__name__})"
        written = written or targets
    if reason:
        if written:
            undo(written)
        hold_chain(plan, GSIS_CHAIN, reason, chains)
        return []
    rode = [t for t in written if t in riders]
    if rode:
        plan["publish"] = sorted(set(plan["publish"]) | set(rode))
        plan["restore"] = sorted(set(plan["restore"]) - set(rode))
        plan["riders"] = rode
    return rode


def hold_with(plan: dict, chains: dict[str, list[str]], reason: str) -> list[str]:
    hold_chain(plan, GSIS_CHAIN, reason, chains)
    return []


def put_back_unpublished_ids(plan: dict, chains: dict[str, list[str]],
                             put_back: Callable[[list[str], bool], dict],
                             gate: Callable[[list[str]], list[str]]) -> list[str]:
    """#697, the other half of the ADR-0008 amendment (#639): when nflverse is
    not a passing Chain, no table publishes an id from a link row that does not
    publish. An in-step writer (04z, the dynasty crosswalk) has already applied
    the run's link row from the store, so each passing Chain's gsis tables are
    put back on the ids the published rows knew (`put_back(tables, dry_run)`
    must return the put_back_gsis_tables dict).

    Does nothing when nflverse passes: `rekey_all_or_nothing` owns that case.
    The dry run decides first: a Chain with a table that refuses (a key that
    would break, a loop) is held, and so is a Chain whose put-back table then
    fails its Gate (`gate` returns the tables that fail) or any Chain when a
    step raises; a held Chain's tables go back to the published rows with it
    (`hold_chain`), and the other Chains publish as before. Returns the tables
    put back that still publish."""
    if GSIS_CHAIN in plan["passed"]:
        return []
    chain_of = {t: c for c, ts in chains.items() for t in ts}

    def passing() -> list[str]:
        return [t for c in plan["passed"] for t in chains.get(c, ())]

    def hold(why: dict[str, str]) -> None:
        for chain in sorted({chain_of[t] for t in why}):
            if chain in plan["passed"]:
                reasons = "; ".join(sorted(r for t, r in why.items() if chain_of[t] == chain))
                hold_chain(plan, chain, f"gsis put-back held: {reasons}", chains)

    targets = passing()
    try:
        dry = put_back(targets, True)
        hold(dry["refused"])
        targets = passing()
        if dry["refused"]:
            dry = put_back(targets, True)
            hold(dry["refused"])
            targets = passing()
        if not dry["changed"]:
            return []
        done = put_back(targets, False)
        hold({t: "Gate failed after the id change" for t in gate(list(done["changed"]))})
        kept = [t for t in done["changed"] if chain_of[t] in plan["passed"]]
    except Exception as exc:
        hold({t: f"a step raised ({type(exc).__name__})" for t in targets})
        return []
    for t in kept:
        print(f"[gsis] {t}: ids of a link row that does not publish put back on the published ids")
    return kept


def read_published(tables: list[str], cwd: Path = REPO) -> dict[str, pd.DataFrame | None]:
    """The rows HEAD publishes for each of `tables` (git show, so no file of the
    store is touched), None for a table HEAD holds no snapshot of. Raises when
    git cannot say."""
    tracked = tracked_at_head(tables, cwd)
    out: dict[str, pd.DataFrame | None] = {}
    with tempfile.TemporaryDirectory() as tmp:
        for t in tables:
            if f"data/{t}.parquet" not in tracked:
                out[t] = None
                continue
            (Path(tmp) / f"{t}.parquet").write_bytes(_git_bytes("show", f"HEAD:data/{t}.parquet", cwd=cwd))
            out[t] = etl_helpers.read_stored(t, tmp)
    return out


def put_back_links(plan: dict, chains: dict[str, list[str]], accept_shrink: list[str],
                   read_from: dict) -> None:
    """#697: `put_back_unpublished_ids` over the real store. The published rows
    are read from HEAD (git show), so no file of the store is touched here."""
    cache: dict = {}

    def load() -> tuple:
        if not cache:
            published = read_published([etl_helpers.GSIS_LINK_TABLE, "dim_nfl_players"])
            stored = (etl_helpers.read_table(etl_helpers.GSIS_LINK_TABLE)
                      if etl_helpers.table_exists(etl_helpers.GSIS_LINK_TABLE)
                      else pd.DataFrame(columns=etl_helpers.GSIS_LINK_COLUMNS))
            players = published["dim_nfl_players"]
            cache["unpublished"] = etl_helpers.unpublished_gsis_links(stored, published[etl_helpers.GSIS_LINK_TABLE])
            cache["valid"] = set() if players is None else set(players["gsis_id"].dropna())
        return cache["unpublished"], cache["valid"]

    def put_back(tables, dry_run):
        unpublished, valid = load()
        return etl_helpers.put_back_gsis_tables(unpublished, valid, only=tables, dry_run=dry_run)

    def gate(tables):
        suite = etl_checks.run_suite(tables, accept_shrink, **read_from)
        return sorted({r.table for r in suite if r.tier == "gate" and not r.ok})

    put_back_unpublished_ids(plan, chains, put_back, gate)


def rekey_report(result: dict) -> None:
    """Print what a `rekey_gsis_tables` call changed, names and counts only."""
    for name in result["changed"]:
        moved = ", ".join(f"{c} {n}" for c, n in result["stats"][name]["changed"].items())
        print(f"[gsis] {name}: old gsis_id put on its newest id ({moved})")


def rekey_gsis_links(plan: dict, chains: dict[str, list[str]], accept_shrink: list[str],
                     read_from: dict) -> None:
    """#639: `rekey_all_or_nothing` over the real store. Not caught here: a
    restore or an undo that fails ends the run as failed, its notice sent."""
    if GSIS_CHAIN not in plan["passed"]:
        print(f"[gsis] {GSIS_CHAIN} did not pass: no gsis_id is re-keyed from this run's links")
        put_back_links(plan, chains, accept_shrink, read_from)
        return
    chain_of = {t: c for c, ts in chains.items() for t in ts}
    listed = [t for t in etl_helpers.gsis_id_tables()
              if chain_of.get(t) and chain_of[t] not in plan["passed"]]
    tracked = tracked_at_head(listed) if listed else set()
    candidates = [t for t in listed if f"data/{t}.parquet" in tracked]
    old = (set(etl_helpers.read_table(etl_helpers.GSIS_LINK_TABLE)["old_gsis_id"])
           if etl_helpers.table_exists(etl_helpers.GSIS_LINK_TABLE) else set())
    saved: dict = {}

    def needs(tables):
        if storage_is_postgres():
            if _dirty_data(tables, REPO):
                raise RuntimeError("data/ differs from HEAD; the published rows are not clean")
        else:
            _data_to_head(tables, REPO)
        out = []
        for t in tables:
            ids = etl_helpers.read_stored(t, REPO / "data")["gsis_id"].dropna()
            if old & set(ids):
                out.append(t)
        return out

    def rekey(tables, dry_run):
        done = etl_helpers.rekey_gsis_tables(only=tables, dry_run=dry_run, undo=saved)
        if not dry_run:
            rekey_report(done)
        return done

    def undo(tables):
        for t in tables:
            if t in saved:
                etl_helpers.write_table(t, saved[t])

    def gate(tables):
        suite = etl_checks.run_suite(tables, accept_shrink, **read_from)
        return sorted({r.table for r in suite if r.tier == "gate" and not r.ok})

    riders = rekey_all_or_nothing(plan, chains, candidates, needs, restore_to_head, rekey, undo, gate)
    if riders:
        print(f"[chain] riders: {', '.join(riders)} publish with the {GSIS_CHAIN} re-key")
    elif GSIS_CHAIN not in plan["passed"]:
        print(f"[chain] {GSIS_CHAIN}: HELD — {'; '.join(plan['failed'][GSIS_CHAIN])}")


def tracked_at_head(tables: list[str], cwd: Path = REPO) -> set[str]:
    """The `data/<table>.parquet` paths of `tables` that HEAD holds. Raises
    when git cannot say, so a git error never reads as tracked. An empty list
    holds nothing: git given no path lists the repository root (#988)."""
    if not tables:
        return set()
    r = _git("ls-tree", "--name-only", "HEAD", "--", *_parquet_paths(tables), cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError("git could not list data/ at HEAD")
    return set(r.stdout.split())


def manual_refusals(names: list[str], registry: dict[str, dict], tracked: set[str]) -> list[str]:
    """The allowlist of --publish-manual (#616): one line per named table that
    may not go by it. A table passes only when docs/data_model.yml declares it
    with no `chain:`, it is published (not private), and HEAD already tracks
    its snapshot. Pure: reads no store and no file."""
    out = []
    for name in names:
        entry = registry.get(name)
        if entry is None:
            out.append(f"{name}: not declared in docs/data_model.yml")
        elif entry.get("chain"):
            out.append(f"{name}: in Chain {entry['chain']}, which publishes it")
        elif etl_helpers.is_private(entry):
            out.append(f"{name}: private, never published")
        elif f"data/{name}.parquet" not in tracked:
            out.append(f"{name}: no snapshot tracked at HEAD (a new table goes by its own PR)")
    return out


def manual_preflight(names: list[str], cwd: Path = REPO) -> list[str]:
    """The checkout checks of --publish-manual (#616, PR #669 review), made
    before any read: the checkout is on main, and the index holds no staged
    path but the named tables' own. commit_data stops the run on a staged
    path outside its tables, so this check names the files before any step
    runs, not after the export. Raises when git
    cannot say."""
    out = []
    branch = _git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd)
    if branch.returncode != 0:
        raise RuntimeError("git could not read the current branch")
    if branch.stdout.strip() != "main":
        out.append(f"on branch '{branch.stdout.strip()}', not main")
    staged = _git("diff", "--cached", "--name-only", cwd=cwd)
    if staged.returncode != 0:
        raise RuntimeError("git could not read the index")
    named = set(_parquet_paths(names))
    others = sorted(p for p in staged.stdout.splitlines() if p and p not in named)
    if others:
        out.append(f"the index holds staged path(s) that are not named tables: {', '.join(others)}")
    return out


def publish_manual(names: list[str], accepted_shrink: list[str], push: bool, dry_run: bool,
                   cwd: Path = REPO) -> int:
    """--publish-manual (#616, ADR-0008 decision 3): the owner's command to
    publish named manual-only tables. Refuses, before any read, a table off
    the allowlist (`manual_refusals`), a checkout off main or with other
    staged paths (`manual_preflight`), or a store that is not Postgres. Then,
    read-only, runs the tables' Gate checks against the store and exports
    them to data/, and lands them by commit_data, the data PR of a Chain
    publish. Runs no step and signs in nowhere. Exit 0 published or nothing
    changed, 1 failed, 2 refused. Prints table names and counts only."""
    names = list(dict.fromkeys(names))
    refused = manual_refusals(names, etl_checks.load_registry(), tracked_at_head(names, cwd))
    refused += manual_preflight(names, cwd)
    for line in refused:
        print(f"refused: {line}")
    if refused:
        return 2
    if dry_run:
        print(f"[dry run] would publish {len(names)} manual-only table(s): {', '.join(names)}")
        if not storage_is_postgres():
            print("[dry run] a real run refuses: ETL_STORAGE is not postgres")
        return 0
    import etl_storage_pg as pg
    if not storage_is_postgres():
        print("refused: ETL_STORAGE is not postgres; the store is the source of a manual publish")
        return 2
    if not os.environ.get(pg.URL_ENV):
        print(f"refused: {pg.URL_ENV} is not set")
        return 2
    runlog = etl_run_log.RunLog("manual")
    runlog.start(etl_run_log.head_sha(cwd))
    rows, changes, landed = None, {}, {}
    try:
        with pg.session_read_only():
            suite = etl_checks.run_suite(names, accepted_shrink, data_dir=None)
        for r in suite:
            if not r.ok:
                mark = "FAIL" if r.tier == "gate" else "FIND"
                print(f"[{mark}] {r.tier:6} {r.check:15} {r.table}"
                      + (f" — {r.detail}" if r.detail else ""))
        gate_fail = [r for r in suite if r.tier == "gate" and not r.ok]
        if gate_fail:
            line = ("ABORTED: Gate failed, nothing exported: "
                    + "; ".join(f"{g.check} {g.table}" for g in gate_fail))
        else:
            try:
                with pg.session_read_only():
                    rows = pg.export_published(names, cwd / "data", changes)
                line = None
            except Exception as exc:
                rows = None
                _data_to_head(names, cwd)
                line = f"ABORTED: export failed: {pg.describe(exc)}"
            if line is None:
                today = date.today().isoformat()
                line = commit_data("MANUAL", "", push=push, publish=names, restore=[], cwd=cwd,
                                   run_id=runlog.run_id, rows=rows, landed=landed,
                                   title=f"data: manual publish {today} ({', '.join(names)})",
                                   branch_stem=f"data/{today}-manual", intro=MANUAL_INTRO)
        code = 1 if line.startswith("ABORTED") else 0
        runlog.finish(
            etl_run_log.final_status(code, line),
            snapshot_commit_sha=(landed.get("sha") if etl_run_log.data_merged(line)
                                 else etl_run_log.head_sha(cwd)
                                 if etl_run_log.data_committed(line) else None),
            rows_written=rows, error=line if code else None,
            column_changes=changes or None)
    except BaseException as exc:
        runlog.finish("failed", error=f"{type(exc).__name__} raised before the manual publish finished")
        raise
    print(f"[info] {line}")
    return code


def notify(text: str) -> bool:
    """Discord webhook (DISCORD_WEBHOOK_URL in .env / env). Never raises.
    False when nothing was sent (no webhook, or the post failed), else True."""
    url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not url:
        url = etl_run_log.env_value("DISCORD_WEBHOOK_URL", REPO / ".env")
    if not url:
        print("[info] no DISCORD_WEBHOOK_URL — notification skipped")
        return False
    try:
        req = urllib.request.Request(
            url, data=json.dumps({"content": text[:1900]}).encode("utf-8"),
            headers={"Content-Type": "application/json",
                     "User-Agent": "DiscordBot (https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball, 1.0)"})
        urllib.request.urlopen(req, timeout=15)
        print("[ok] Discord notification sent")
        return True
    except Exception as e:
        print(f"[warn] webhook failed: {type(e).__name__}")
        return False


def terms_line() -> str:
    try:
        import check_sources
        n = check_sources.terms_due_count(check_sources.load_yaml())
    except Exception:
        return "📜 Terms checks due: unavailable (docs/sources.yml could not be read)"
    return f"📜 Terms checks due: {n}"


def step_line(r: dict) -> str:
    mark = {"ok": "✅", "dry-run": "▫️", "skipped": "⏭️"}.get(r["status"], "❌")
    return f"{mark} {r['name']}" + (f" — {r['detail']}" if r["detail"] else "")


def access_result_lines(access: dict) -> list[str]:
    mark = {"ok": "✅", "dry-run": "▫️"}.get(access["status"], "❌")
    return ([f"{mark} {access['name']} (no Chain: a failure here holds no data Chain)"]
            + [("⚠️ " if "CHANGED" in d else "   ") + d for d in access["detail"].splitlines()])


HELD_REASON_CUT = 200
RELOAD_REFUSED = "reload of the held tables refused, nothing published"


def held_reasons(reasons: list[str]) -> str:
    """The reasons of a held Chain on one line, each cut by itself: the start
    of every reason stays, and it names the step or the Gate (#1109)."""
    return "; ".join(r[:HELD_REASON_CUT] for r in reasons)


def held_lines(plan: dict | None) -> list[str]:
    plan = plan or {}
    return ([f"🛑 {c}: held at HEAD — {held_reasons(w)}"
             for c, w in plan.get("failed", {}).items()]
            + [f"🛑 {c}: {SEASON_TAG} — {held_reasons(w)}"
               for c, w in plan.get("held", {}).items()])


def summarize(phase: str, week: str, results: list[dict], reviews: dict,
              commit_line: str, plan: dict | None = None,
              filed: dict | None = None, cadence: dict | None = None,
              access: dict | None = None, retired: str | None = None,
              shadow: dict | None = None) -> str:
    lines = [f"**Pipeline {date.today().isoformat()}** — phase {phase}, week {week}"]
    if cadence:
        lines.append(f"🗓️ {cadence_line(cadence)}")
        if cadence_warning(cadence):
            lines.append(cadence_warning(cadence))
    if retired:
        lines.append(f"🔒 {retired}")
    lines += [step_line(r) for r in results]
    if access:
        lines += access_result_lines(access)
    if shadow:
        lines += access_result_lines(shadow)
    if plan:
        lines.append("**Chains:**")
        lines += [f"✅ {c}: " + ("passed, not published" if c in plan.get("unpublished", ()) else "published")
                  for c in plan["passed"]]
        lines += held_lines(plan)
        if plan.get("riders"):
            lines.append(f"♻️ gsis ids put on their newest id and published outside their Chain: "
                         f"{', '.join(plan['riders'])}")
        lines += [f"♻️ {n}" for n in plan.get("notes", [])]
    if filed and "error" in filed:
        lines.append(f"⚠️ Review findings not filed ({filed['error']}); the publish went ahead")
    elif filed:
        lines.append(f"🔎 Review findings: {filed['open']} open "
                     f"({filed['opened']} new, {filed['cleared']} cleared)")
    pending = {f: v for f, v in reviews.items() if v["rows"] > 0}
    if pending:
        lines.append("**Review queues:**")
        lines += [f"• {f}: {v['rows']} rows → {v['action']}" for f, v in pending.items()]
    lines.append(terms_line())
    lines.append(f"📦 {commit_line}")
    return "\n".join(lines)


DIGEST_DAYS = 7
DIGEST_LOOKBACK_DAYS = 5 * DIGEST_DAYS
RAISED = "raised before the run finished"
RAISED_AFTER = "raised after the run finished"
DIGEST_UNSENT = "digest not sent"
STATE_UNSENT = "state post not sent"
DIGEST_SENT = "digest posted"
NOTES = (RAISED_AFTER, DIGEST_UNSENT, STATE_UNSENT, DIGEST_SENT, SEASON_NOTE)
LOST_POST_NOTES = (RAISED_AFTER, STATE_UNSENT)
CAUSE_CHANGED = "🔀 The cause changed: the run before failed for a different cause."
PRIOR_UNREAD = "❔ The run before could not be read, so this failure is posted."
QUIET_LINE = ("🔕 The same failure on later runs posts nothing; the weekly digest lists it "
              "while it lasts.")
BLOCKED_COUNT = re.compile(r"\(\d+ step\(s\) blocked\)")
PR_NUMBER = re.compile(r"#\d+")
DATA_BRANCH = re.compile(r"\bdata/[\w.\-]+")
FILE_COUNT = re.compile(r"\b\d+ file\(s\)")
MERGE_REFUSED = re.compile(r"merge refused \(.*")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def same_cause_part(part: str) -> str:
    """One failure part with what changes between two runs of one fault made
    equal: the blocked-step count, the data PR number, the dated data branch,
    a file count, a date, and the stderr text of a refused merge."""
    part = BLOCKED_COUNT.sub("(N step(s) blocked)", part)
    part = DATA_BRANCH.sub("data/BRANCH", part)
    part = MERGE_REFUSED.sub("merge refused", part)
    part = FILE_COUNT.sub("N file(s)", part)
    return DATE.sub("DATE", PR_NUMBER.sub("#N", part))


def cause_parts(error: str | None) -> tuple[list[str], list[str]]:
    """A run's `error` as its failure parts and the notes appended after them
    (add_error's `; note`, RAISED_AFTER, DIGEST_UNSENT, STATE_UNSENT)."""
    parts = [p for p in (error or "").split("; ") if p]
    notes = []
    while parts and parts[-1].endswith(NOTES):
        notes.append(parts.pop())
    return parts, notes


def cause_text(error: str | None) -> str:
    return "; ".join(cause_parts(error)[0])


def cause_key(error: str | None) -> frozenset | None:
    """What makes two failures one: the set of failure_summary's parts, with what
    changes between two runs of one fault made equal (same_cause_part), and the
    last part left out when the text was cut at the length limit (it may be half
    a part). A raise is one part, its type: two raises of one type are one
    cause. None for an error with no cause in it."""
    parts = cause_parts(error)[0]
    if len(parts) > 1 and len("; ".join(parts)) >= etl_run_log.LINE_LIMIT * 2:
        parts = parts[:-1]
    return frozenset(same_cause_part(p) for p in parts) or None


class Prior(NamedTuple):
    """The run before this one, as far as a post is concerned. `kind` is
    unreadable, passed or failed; `unfinished` is an earlier run that never
    finished (or no way to tell); `lost` is a failed run whose own post may
    not have gone out."""
    kind: str
    unfinished: bool = False
    key: frozenset | None = None
    text: str = ""
    lost: bool = False


def read_history(now: datetime | None = None) -> list[dict] | None:
    now = now or datetime.now(timezone.utc)
    return etl_run_log.recent_runs(now - timedelta(days=DIGEST_LOOKBACK_DAYS))


def lost_post(run: dict) -> bool:
    """A run whose own post may not have gone out: it raised after it finished,
    or the webhook refused its post."""
    return any(n.endswith(LOST_POST_NOTES) for n in cause_parts(run["error"])[1])


def prior_run(history: list[dict] | None, run_id: str | None, finished: bool = False) -> Prior:
    """The latest daily run that is not this one and started before it (a run of
    another trigger posts no recovery, and `--publish-manual` and `--steps` runs
    prove nothing about the daily steps). Unreadable: no log, no row of this
    run's own, no earlier daily run, one that never finished, or a failed one
    with no cause. `unfinished` is also set by a run of any trigger left
    running just before this one.

    `finished=True` is the read for a recovery: a daily run left running is
    passed over, and so is a passing run whose own post may be lost, so the
    failure before them still owes its recovery."""
    if history is None or run_id is None:
        return Prior("unreadable", unfinished=True)
    own = next((r for r in history if r["run_id"] == run_id), None)
    if own is None:
        return Prior("unreadable", unfinished=True)
    before = [r for r in history if r["run_id"] != run_id and r["started_at"] < own["started_at"]]
    left_running = bool(before) and max(before, key=lambda r: r["started_at"])["status"] == "running"
    daily = sorted((r for r in before if r["trigger"] == "daily"),
                   key=lambda r: r["started_at"], reverse=True)
    for prev in daily:
        if prev["status"] == "running":
            if finished:
                continue
            return Prior("unreadable", unfinished=True)
        if prev["status"] != "failed":
            if finished and lost_post(prev):
                continue
            return Prior("passed", unfinished=left_running)
        key = cause_key(prev["error"])
        if key is None:
            return Prior("unreadable", unfinished=left_running)
        return Prior("failed", unfinished=left_running, key=key,
                     text=cause_text(prev["error"]), lost=lost_post(prev))
    return Prior("unreadable", unfinished=left_running)


def failure_streak(history: list[dict], run_id: str | None, key: frozenset | None,
                   skip_lost: bool = False) -> tuple[datetime | None, int, bool]:
    """The unbroken run of failed daily runs with cause `key` that ends at the
    daily run before this one (a still-running row neither breaks nor extends
    it; other triggers are not in it): the start of the first, how many, and
    whether it runs back to the start of the read, so the true start is
    earlier. `skip_lost` also passes over a passing run whose post may be lost
    (a recovery owed)."""
    own = next((r for r in history if r["run_id"] == run_id), None)
    rows = sorted((r for r in history if r["run_id"] != run_id and r["trigger"] == "daily"
                   and (own is None or r["started_at"] < own["started_at"])),
                  key=lambda r: r["started_at"])
    first, count, broke = None, 0, False
    for r in reversed(rows):
        if r["status"] == "running" or (skip_lost and r["status"] != "failed" and lost_post(r)):
            continue
        if r["status"] == "failed" and cause_key(r["error"]) == key:
            first, count = r["started_at"], count + 1
            continue
        broke = True
        break
    return first, count, count > 0 and not broke


def failure_note(prior: Prior, key: frozenset | None) -> str | None:
    """None when a failed run posts nothing: the run before failed for the same
    cause and its post went out. Else the line the post opens with ("" when the
    failure simply starts)."""
    if prior.kind == "passed":
        return ""
    if prior.kind == "failed" and not prior.lost:
        return None if prior.key == key else CAUSE_CHANGED
    return PRIOR_UNREAD


def warning_due(warning: str | None, prior: Prior) -> bool:
    """The run log not written always posts. Earlier runs still marked running
    are counted again by every later run, so it posts only when the run before
    is itself the unfinished one (or cannot be read)."""
    if not warning:
        return False
    return warning.startswith(etl_run_log.NOT_WRITTEN) or prior.unfinished


def since_text(first: datetime | None, open_ended: bool) -> str:
    if first is None:
        return "since not available"
    return f"since {'at least ' if open_ended else ''}{etl_helpers.league_date(first).isoformat()}"


def failure_post(phase: str, week: str, results: list[dict], plan: dict | None,
                 commit_line: str, access: dict | None = None,
                 warning: str | None = None, note: str = "", quiet: bool = True,
                 shadow: dict | None = None) -> str:
    """The post of a failed run that starts a failure, changes its cause or
    follows a run that could not be read: what failed and nothing else
    (ADR-0015 as amended 2026-11-29, #785, and 2026-12-23, #876). `quiet` adds
    the line that says the same failure on later runs posts nothing."""
    lines = [warning] if warning else []
    lines.append(f"**Pipeline {date.today().isoformat()} failed** — phase {phase}, week {week}")
    if note:
        lines.append(note)
    lines += [step_line(r) for r in results if r["status"] in ("failed", "skipped")]
    if access and access["status"] == "failed":
        lines += access_result_lines(access)
    if shadow and shadow["status"] == "failed":
        lines += access_result_lines(shadow)
    lines += held_lines(plan)
    if (plan or {}).get("reload_refused"):
        lines.append(f"♻️ {RELOAD_REFUSED}")
    if commit_line.startswith("ABORTED"):
        lines.append(f"📦 {commit_line}")
    if quiet:
        lines.append(QUIET_LINE)
    return "\n".join(lines)


def warning_post(warning: str, failed: bool = False) -> str:
    """The post of a run with a run-log warning that is due: the log not
    written, or earlier runs still marked running (the owner's answer on #785,
    2026-11-29). The other warnings of a passing run wait for the digest."""
    verdict = ("the run failed again, for the same cause as the run before."
               if failed else "the run itself passed.")
    return f"{warning}\n**Pipeline {date.today().isoformat()}**: {verdict}"


def raise_post(exc: BaseException, warning: str | None = None, note: str = "",
               quiet: bool = True) -> str:
    """The post of a run that raised, when it is news: the exception's type only."""
    lines = [warning] if warning else []
    lines.append(f"**Pipeline {date.today().isoformat()} failed**: "
                 f"the pipeline raised {type(exc).__name__} before it finished.")
    if note:
        lines.append(note)
    if quiet:
        lines.append(QUIET_LINE)
    return "\n".join(lines)


def recovery_post(prior: Prior, history: list[dict] | None, run_id: str | None,
                  warning: str | None = None) -> str:
    """The one post of the first passing run after a failure: since when it
    failed, and why."""
    first, count, open_ended = (failure_streak(history, run_id, prior.key, skip_lost=True)
                                if history else (None, 0, False))
    lines = [warning] if warning else []
    lines.append(f"**Pipeline {date.today().isoformat()} recovered**: the run passed after "
                 f"failing {since_text(first, open_ended)}"
                 + (f", {count} run(s)" if count else "") + f". It failed for: {prior.text}")
    return "\n".join(lines)


def quiet_after(trigger: str, history: list[dict] | None, run_id: str | None) -> bool:
    """Whether the same failure on the next run posts nothing, which QUIET_LINE
    says: a daily run whose own row is in the log it read. A run of another
    trigger, or one with no log to read, posts again."""
    return (trigger == "daily" and history is not None
            and any(r["run_id"] == run_id for r in history))


def state_post(code: int, cause: str | None, prior: Prior, history: list[dict] | None,
               run_id: str | None, warning: str | None,
               failure: Callable[[str | None, str, bool], str], trigger: str = "daily",
               recovery: Prior | None = None) -> str | None:
    """The one post a finished run makes about its own state, or None: a failure
    that starts, changes or follows a run that could not be read (`failure`
    builds it from the warning due, the note and whether the next run is quiet);
    the first passing run after a failure (`recovery` is the prior read that
    passes over a run left running); a run-log warning that is due. A run of
    another trigger than daily posts its own failure every time and never a
    recovery."""
    due = warning if warning_due(warning, prior) else None
    if code:
        note = failure_note(prior, cause_key(cause)) if trigger == "daily" else ""
        if note is not None:
            return failure(due, note, quiet_after(trigger, history, run_id))
        return warning_post(due, failed=True) if due else None
    owed = recovery or prior
    if owed.kind == "failed" and trigger == "daily":
        return recovery_post(owed, history, run_id, due)
    return warning_post(due) if due else None


def raise_text(exc: BaseException, runlog, cause: str, history: list[dict] | None) -> str | None:
    """state_post for a run that raised. A fault in the decision posts: a
    failure is never hidden by the code that decides to hide it."""
    due, note, quiet = runlog.warning, PRIOR_UNREAD, False
    try:
        prior = prior_run(history, runlog.run_id)
        due = runlog.warning if warning_due(runlog.warning, prior) else None
        note = failure_note(prior, cause_key(cause)) if runlog.trigger == "daily" else ""
        quiet = quiet_after(runlog.trigger, history, runlog.run_id)
    except Exception as err:
        print(f"[warn] the run before was not compared ({type(err).__name__})")
    if note is None:
        return warning_post(due, failed=True) if due else None
    return raise_post(exc, due, note, quiet)


def raise_digest(runlog, cause: str, history: list[dict] | None) -> None:
    """The weekly digest of a daily run that raised: the run never reaches the
    posts at the end of main(), so a fault that raises every day would post once
    and then nothing, the digest included. A digest that goes out is noted on
    the run (DIGEST_SENT), so the runs after it do not post it again. Never
    raises."""
    if runlog.trigger != "daily":
        return
    try:
        digest = weekly_digest(runlog.trigger, league_today(), runlog.run_id, review_counts(),
                               note=runlog.add_error, history=history, failing=cause)
        if digest:
            runlog.add_error(DIGEST_SENT if notify(digest) is not False else DIGEST_UNSENT)
    except Exception as err:
        print(f"[warn] the weekly digest of the raised run was not posted ({type(err).__name__})")


def review_finding_counts(since: datetime) -> dict | None:
    """Review findings opened and cleared since `since`, and open now, from
    ops.review_check through the seam (#784). A table with no rows is none of
    each; None when it cannot be read. Never raises."""
    try:
        stamps = etl_helpers.read_table(etl_checks.REVIEW_TABLE,["created_at", "resolved_at"])
    except etl_helpers.TableNotFound:
        return {"new": 0, "cleared": 0, "open": 0}
    except Exception as exc:
        print(f"[warn] review findings not read ({type(exc).__name__})")
        return None
    since = pd.Timestamp(since)
    return {"new": int((stamps["created_at"] >= since).sum()),
            "cleared": int((stamps["resolved_at"] >= since).sum()),
            "open": int(stamps["resolved_at"].isna().sum())}


def still_failing_line(history: list[dict] | None, run_id: str | None, failing: str | None,
                       today: date) -> str:
    """What still fails as of this run, and since when: this run's own cause
    (`failing`, None when it passed) and the unbroken failed runs before it with
    that cause."""
    if not failing:
        return "🚨 Still failing: none"
    text = cause_text(failing)
    if history is None:
        return f"🚨 Still failing: {text} — since not available (the run log could not be read)"
    first, count, open_ended = failure_streak(history, run_id, cause_key(failing))
    own = next((r for r in history if r["run_id"] == run_id), None)
    start = first or (own["started_at"] if own else None)
    since = (since_text(start, open_ended) if start else f"since {today.isoformat()}")
    return f"🚨 Still failing: {text} — {since}, {count + 1} run(s)"


def digest_text(today: date, runs: list[dict] | None, findings: dict | None,
                queues: dict, days: int = DIGEST_DAYS, failing_line: str | None = None) -> str:
    """The weekly digest: counts only, for the `days` days to this run."""
    lines = [f"**Weekly digest {today.isoformat()}** — the {days} days to this run"]
    if failing_line:
        lines.append(failing_line)
    if runs is None:
        lines.append("🗂️ Run history: not available (the run log could not be read)")
    else:
        status = Counter(r["status"] for r in runs)
        line = (f"🗂️ Runs: {status['committed'] + status['published']} passed, "
                f"{status['failed']} failed")
        if status["running"]:
            line += f", {status['running']} not finished"
        lines.append(line)
        held = Counter(c for r in runs for c in etl_run_log.held_chains(r["error"]))
        lines.append("🛑 Chains held: " + (", ".join(f"{c} ×{n}" for c, n in sorted(held.items()))
                                          if held else "none"))
        season = {}
        for r in runs:
            for c, gates in etl_run_log.season_held(r["error"]):
                days, seen = season.setdefault(c, (set(), set()))
                days.add(etl_helpers.league_date(r["started_at"]))
                seen.update(gates)
        for c, (days, gates) in sorted(season.items()):
            lines.append(f"🗓️ Season hold ({SEASON_TAG}): {c} ×{len(days)} day(s)"
                         + (f", Gate(s) that would fail: {', '.join(sorted(gates))}" if gates else ""))
    if findings is None:
        lines.append("🔎 Review findings: not available")
    else:
        lines.append(f"🔎 Review findings: {findings['new']} new, {findings['cleared']} cleared, "
                     f"{findings['open']} open")
    if queues:
        def queue_text(name: str, v: dict) -> str:
            if v["rows"] < 0:
                return f"{name} not available"
            if "refused" not in v:
                return f"{name} {v['rows']}"
            refused = "refused: not read" if v["refused"] is None else f"{v['refused']} refused"
            return f"{name} {v['rows']} open ({refused})"
        lines.append("📥 Review queues: " + " · ".join(queue_text(n, v) for n, v in queues.items()))
        if any("refused" in v for v in queues.values()):
            lines.append("↳ refused = decisions that stand refused at this run, counted again each "
                         "day, not summed; the reasons are in the run log of each apply step")
    lines.append(terms_line())
    return "\n".join(lines)


def digest_day_on_or_before(day: date) -> date:
    """The latest league day on or before `day` that is CFG.digest_weekday."""
    return day - timedelta(days=(day.weekday() - etl_helpers.CFG.digest_weekday) % 7)


def reached_posts(run: dict, run_id: str | None) -> bool:
    """A daily run other than this one that reached its posts: finished, and
    neither raised before it finished nor after, nor left its digest unsent or
    unknown (the notes add_error makes). A run that raised and posted the
    digest from its handler (DIGEST_SENT) did post it."""
    parts = (run["error"] or "").split("; ")
    stopped = any(p.endswith((RAISED, RAISED_AFTER, DIGEST_UNSENT)) for p in parts)
    return (run["trigger"] == "daily" and run["run_id"] != run_id
            and run["status"] != "running"
            and (not stopped or DIGEST_SENT in parts))


def posted_digest(run: dict, since_day: date, run_id: str | None) -> bool:
    """An earlier daily run on or after the league day `since_day` that reached
    its posts. The first one after a digest day is the run that posted that
    day's digest, and a later one was held back by it."""
    return reached_posts(run, run_id) and etl_helpers.league_date(run["started_at"]) >= since_day


def last_digest_run(runs: list[dict], run_id: str | None) -> dict | None:
    """The run that posted the latest digest the log shows: the first run that
    reached its posts in the latest digest week that has one."""
    reached = sorted((r for r in runs if reached_posts(r, run_id)), key=lambda r: r["started_at"])
    if not reached:
        return None

    def week(r: dict) -> date:
        return digest_day_on_or_before(etl_helpers.league_date(r["started_at"]))
    return next(r for r in reached if week(r) == week(reached[-1]))


UNREAD = object()


def weekly_digest(trigger: str, today: date, run_id: str | None, queues: dict,
                  now: datetime | None = None, note=None, history=UNREAD,
                  failing: str | None = None) -> str | None:
    """The digest, from the first daily run on or after the league day
    CFG.digest_weekday names that reached its posts, when no run has posted one
    since that day; None on any other run. Its counts start where the last
    posted digest ended, or DIGEST_DAYS days back when the log shows none. An
    earlier run that raised or never finished posted none, so it does not
    count. A run log that cannot be read still posts it on the digest day: a
    second digest is better than none. On another day it posts none, and
    `note` (the run's add_error) marks the run unknown, so a later run does
    not take it for the one that posted."""
    if trigger != "daily":
        return None
    now = now or datetime.now(timezone.utc)
    due_day = digest_day_on_or_before(today)
    runs = read_history(now) if history is UNREAD else history
    whole = runs
    since = now - timedelta(days=DIGEST_DAYS)
    days = DIGEST_DAYS
    if runs is None:
        if today != due_day:
            if note:
                note(DIGEST_UNSENT)
            return None
    else:
        if any(posted_digest(r, due_day, run_id) for r in runs):
            print("[info] an earlier daily run since the digest day posted the weekly digest")
            return None
        last = last_digest_run(runs, run_id)
        if last:
            since = last.get("finished_at") or last["started_at"]
            days = max(1, round((now - since) / timedelta(days=1)))
            runs = [r for r in runs if r["started_at"] > last["started_at"]]
        else:
            runs = [r for r in runs if r["started_at"] >= since]
    return digest_text(today, runs, review_finding_counts(since), queues, days,
                       still_failing_line(whole, run_id, failing, today))


def check_only(accepted_shrink: list[str]) -> int:
    """--check-only: the whole suite against the current snapshot (every
    registered table, manual ones included). No steps, no commit, no Discord.
    Files Review findings to the local CSV, and to ops.review_check only on
    the parquet store: the suite reads the snapshot, which never files to the
    database. Exit 1 on any Gate failure."""
    results = etl_checks.run_suite(accepted_shrink=accepted_shrink)
    for r in results:
        mark = "ok  " if r.ok else ("FAIL" if r.tier == "gate" else "FIND")
        extra = r.detail or "; ".join(d for _, d in r.findings)
        print(f"[{mark}] {r.tier:6} {r.check:15} {r.table}" + (f" — {extra}" if extra else ""))
    store = not storage_is_postgres()
    filed = etl_checks.file_review(results, run_id=_run_id(), store=store)
    gate_fail = [r for r in results if r.tier == "gate" and not r.ok]
    where = f"ops.{etl_checks.REVIEW_TABLE} and " if store else ""
    print(f"\n{len(results)} checks, {len(gate_fail)} Gate failure(s); review findings "
          f"{filed['open']} open ({filed['opened']} new, {filed['repeated']} repeat, "
          f"{filed['cleared']} cleared) -> {where}{etl_checks.REVIEW_CSV}")
    return 1 if gate_fail else 0


def file_findings_guarded(results: list) -> dict:
    """File a run's Review findings (#784). A Review finding never holds the
    publish (ADR-0008 decision 2), so a filing that raises (a lost
    connection, a lock wait, open rows that kept moving) is reported by its
    error's kind alone and the run goes on to publish."""
    try:
        return etl_checks.file_review(results, run_id=_run_id())
    except Exception as exc:
        print(f"[warn] review findings not filed: {type(exc).__name__}")
        return {"error": type(exc).__name__}


def _run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def resolve_storage_env(env_file: Path | None = None) -> str:
    for key in ("ETL_STORAGE", etl_run_log.URL_ENV):
        if not os.environ.get(key):
            value = etl_run_log.env_value(key, REPO / ".env" if env_file is None else env_file)
            if value:
                os.environ[key] = value
    return os.environ.get("ETL_STORAGE") or "parquet"


def check_selection(raw_steps: str | None, raw_groups: str | None,
                    profile: str | None) -> tuple[set[str] | None, set[str] | None, list[str], list[str]]:
    """--steps and --group (#978): each comma list is split, spaces around a
    name dropped, and every name checked before anything runs. A step is
    known when `build_steps` holds it under any profile, or it is
    `ACCESS_STEP` or `SHADOW_STEP`; a group, when a step holds it. Returns (only, groups,
    errors, notes): an empty or unknown name is an error that lists the names
    known; a known step that `profile` leaves out is a note."""
    built = build_steps(profile)
    every = {s["name"]: s for s in build_steps("dynasty")} | {s["name"]: s for s in build_steps(None)}
    known_steps = sorted(set(every) | {ACCESS_STEP, SHADOW_STEP})
    known_groups = sorted({s["group"] for s in every.values() if s.get("group")})
    errors, notes, parsed = [], [], []
    for flag, raw, known in (("--steps", raw_steps, known_steps), ("--group", raw_groups, known_groups)):
        if raw is None:
            parsed.append(None)
            continue
        names = [n.strip() for n in raw.split(",")]
        bad = [n for n in names if n and n not in known]
        if "" in names:
            errors.append(f"{flag}: an empty name in '{raw}'")
        if bad:
            errors.append(f"{flag}: unknown {', '.join(bad)}; known: {', '.join(known)}")
        parsed.append({n for n in names if n})
    only, groups = parsed
    if only:
        built_names = {s["name"] for s in built} | {ACCESS_STEP, SHADOW_STEP}
        out = sorted(n for n in only if n in every and n not in built_names)
        if out:
            notes.append(f"{', '.join(out)} not built under --profile {profile or 'none'}, so not run")
    return only, groups, errors, notes


def main() -> int:
    # Console may be cp1252 (bare python.exe outside run_weekly.ps1's
    # PYTHONUTF8): keep the summary's emoji from crashing the print. Guarded
    # because a Jupyter kernel's stdout (00_fantasy_etl_flow.ipynb calling
    # main() directly) is an OutStream, not a real file object.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Phase-aware weekly ETL pipeline")
    ap.add_argument("--phase", choices=["INSEASON", "PRESEASON", "OFFSEASON"],
                    help="override phase derivation (testing)")
    ap.add_argument("--steps", help="comma-separated step names to run (subset)")
    ap.add_argument("--group", help="comma-separated groups to run "
                    "(pre_season,rookie,regular_season,injury) — orthogonal "
                    "to --phase, combines with AND")
    ap.add_argument("--cadence", choices=CADENCES, default="due",
                    help="due (default): a close_day step runs on its Close Day "
                         "or the first run after it that has no success for "
                         "the week; all: every step runs whatever the day "
                         "(close_day steps still wait for a readable calendar)")
    ap.add_argument("--profile", choices=["dynasty"],
                    help="extra chain: dynasty = 04y, after 04c and 04h "
                         "(which run on each Close Day without it)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the step plan, execute nothing, commit nothing")
    ap.add_argument("--no-commit", action="store_true",
                    help="run steps and checks, stop before publishing (a held "
                         "Chain's output stays on disk for inspection)")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--check-only", action="store_true",
                    help="run the check suite on the current snapshot only: "
                         "no steps, no commit, no Discord; exit 1 on a Gate failure")
    ap.add_argument("--accept-shrink", action="append", default=[], metavar="TABLE",
                    help="let TABLE shrink past its limit (known rollover); repeatable")
    ap.add_argument("--trigger", choices=etl_run_log.TRIGGERS, default="manual",
                    help="what started the run, for ops.etl_run_log")
    ap.add_argument("--publish-manual", nargs="+", metavar="TABLE",
                    help="the owner's command only (#616): export the named manual-only "
                         "tables from the store and land them by the data PR; no steps")
    args = ap.parse_args()

    print(f"storage: {resolve_storage_env()}")

    if args.publish_manual:
        clash = [flag for flag, on in (("--steps", args.steps), ("--group", args.group),
                                       ("--profile", args.profile), ("--check-only", args.check_only),
                                       ("--no-commit", args.no_commit)) if on]
        if clash:
            print(f"refused: --publish-manual runs no steps; drop {', '.join(clash)}")
            return 2
        return publish_manual(args.publish_manual, args.accept_shrink,
                              push=not args.no_push, dry_run=args.dry_run)

    if args.check_only:
        return check_only(args.accept_shrink)

    only, groups, errors, notes = check_selection(args.steps, args.group, args.profile)
    for line in errors:
        print(f"refused: {line}")
    if errors:
        return 2
    for line in notes:
        print(f"[info] {line}")

    began = datetime.now(timezone.utc)
    runlog = etl_run_log.RunLog(args.trigger)
    session = None if args.dry_run else open_fantrax_session()
    logins: list[str] = []
    blocked: list[str] = []
    access = shadow = None
    if not args.dry_run:
        runlog.start(etl_run_log.head_sha(REPO))
    try:
        phase = args.phase or derive_phase()
        week = _load_04a().derive_week_label(_load_04a().CFG)
        print(f"[info] phase={phase} week={week} "
              f"{'[DRY RUN]' if args.dry_run else ''}")

        steps = build_steps(args.profile)
        today = league_today()
        state = close_day_state(today)
        steps, cadence = apply_cadence(steps, phase, only, groups, args.cadence, state,
                                       today, etl_run_log.steps_done)
        print(f"[cadence] {cadence_line(cadence)}")
        retired = retired_line(steps, phase, only, groups)
        if retired:
            print(f"[retired] {retired}")
        results = run_steps(steps, phase, only, args.dry_run, groups)
        access = run_access_loads(args.dry_run, args.no_commit, only, groups)
        shadow = run_roster_shadow(args.dry_run, args.no_commit, only, groups, began)
        logins = fantrax_logins(session)
        blocked = fantrax_blocked(session)
        if session:
            print(f"[info] fantrax logins: {len(logins)}"
                  f"{' (' + ', '.join(logins) + ')' if logins else ''}")
        if blocked:
            print(f"[info] fantrax login cap reached, blocked: {', '.join(blocked)}")

        plan, filed = None, None
        if not args.dry_run:
            # Gate every table of each Chain that had a step run this phase.
            chains = etl_checks.chain_tables(etl_checks.load_registry())
            ran = {s["chain"] for s in steps if s["name"] in {r["name"] for r in results}}
            # data_dir=None: under Postgres the Gates read the database.
            read_from = {"data_dir": None} if storage_is_postgres() else {}
            ran_tables = [t for c in ran for t in chains.get(c, [])]
            suite = etl_checks.run_suite(ran_tables, args.accept_shrink, **read_from)
            plan = plan_publish(steps, results, suite, chains)
            # ADR-0024, decision 10: before the re-key, which then sees a held
            # fantrax_core and moves its ids only. The hold files its own row.
            season, unchecked = season_check(results, today)
            if season is not None and not season.ok:
                hold_season(plan, chains, season.findings[0][1])
            elif unchecked and SEASON_CHAIN in plan["passed"]:
                # The season cannot be told: the Chain is withheld and the run
                # is red. A parquet run that commits nothing is the exception,
                # where nothing lasting is written and the line is enough.
                print(f"[warn] {unchecked}")
                if storage_is_postgres() or not args.no_commit:
                    hold_chain(plan, SEASON_CHAIN, unchecked, chains)
            for c in plan["passed"]:
                print(f"[chain] {c}: pass")
            for c, w in plan["failed"].items():
                print(f"[chain] {c}: HELD — {'; '.join(w)}")
            for c, w in plan.get("held", {}).items():
                print(f"[chain] {c}: {SEASON_TAG} — {'; '.join(w)}")
            # #639: the gsis_id re-key is the nflverse Chain's and is all or
            # nothing. Nothing publishes under --no-commit, and a held Chain's
            # output stays on disk for inspection, so it does not run there.
            if not args.no_commit:
                rekey_gsis_links(plan, chains, args.accept_shrink, read_from)
            # File only what publishes: a held Chain's tables revert to HEAD.
            # A rider's rows are its published rows, whose findings were filed
            # when they published, and the results here were computed on the
            # held run's unvetted rows (ADR-0008 amendment, #639).
            riders = set(plan.get("riders", ()))
            filed = file_findings_guarded(
                [r for r in suite if r.table in plan["publish"] and r.table not in riders]
                + ([season] if season is not None else []))

        reviews = review_counts()
        for queue, refused in refused_counts(results).items():
            if queue in reviews:
                reviews[queue]["refused"] = refused
        rows, landed = None, {}
        if args.dry_run:
            commit_line = "commit skipped (flag)"
        elif args.no_commit:
            # The database is the system of record: a held Chain's rows go
            # back to the snapshot even when nothing is exported or committed.
            aborted = publish_postgres(plan, export=False) if storage_is_postgres() else None
            commit_line = aborted or "commit skipped (flag)"
        else:
            aborted = publish_postgres(plan) if storage_is_postgres() else None
            if not aborted:
                rows = etl_run_log.row_counts(plan["publish"])
            commit_line = aborted or commit_data(phase, week, push=not args.no_push,
                                                 publish=plan["publish"], restore=plan["restore"],
                                                 run_id=runlog.run_id, rows=rows, landed=landed)
        print(f"[info] {commit_line}")

        failed = bool(plan and (plan["failed"] or plan.get("reload_refused"))) or any(
            r["status"] not in ("ok", "dry-run") for r in results) or bool(
            access and access["status"] == "failed") or bool(
            shadow and shadow["status"] == "failed")
        code = 1 if failed or commit_line.startswith("ABORTED") else 0

        cadence["done"] = [] if args.no_commit or not cadence["week_key"] else close_steps_done(
            cadence, results, steps, plan, commit_line)
        cause = (etl_run_log.failure_summary(results, plan, commit_line, blocked, access, shadow)
                 if code else None)
        if runlog.run_id:
            runlog.finish(
                etl_run_log.final_status(code, commit_line),
                snapshot_commit_sha=(landed.get("sha") if etl_run_log.data_merged(commit_line)
                                     else etl_run_log.head_sha(REPO)
                                     if etl_run_log.data_committed(commit_line) else None),
                rows_written=(rows if rows is not None
                              else etl_run_log.row_counts(plan["publish"])),
                error=cause,
                cadence=cadence,
                column_changes=(plan or {}).get("column_changes")
                if not commit_line.startswith("ABORTED") else None,
                fantrax_logins=len(logins))
            for c, w in (plan or {}).get("held", {}).items():
                runlog.add_error(season_note(c, w))
    except BaseException as exc:
        cause = f"{type(exc).__name__} {RAISED}"
        runlog.finish("failed", error=cause,
                      fantrax_logins=len(fantrax_logins(session)) if session else None)
        if not args.dry_run:
            history = read_history()
            text = raise_text(exc, runlog, cause, history)
            if text and notify(text) is False:
                runlog.add_error(STATE_UNSENT)
            raise_digest(runlog, cause, history)
        raise
    finally:
        close_fantrax_session(session)

    try:
        summary = summarize(phase, week, results, reviews, commit_line, plan, filed, cadence,
                            access, retired, shadow)
        if blocked:
            summary = (f"⚠️ Fantrax login cap reached: {len(blocked)} step(s) blocked "
                       f"({', '.join(blocked)}); they catch up at the next run.\n{summary}")
        elif len(logins) > 1:
            summary = f"⚠️ {len(logins)} Fantrax logins in this run; one is expected.\n{summary}"
        if runlog.warning:
            summary = f"{runlog.warning}\n{summary}"
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUT_DIR / "pipeline_summary.md").write_text(summary, encoding="utf-8")
        print("\n" + summary)
        if not args.dry_run:
            history = read_history()

            def failure(warning, note, quiet):
                return failure_post(phase, week, results, plan, commit_line, access,
                                    warning, note, quiet, shadow)
            try:
                text = state_post(
                    code, cause, prior_run(history, runlog.run_id), history, runlog.run_id,
                    runlog.warning, failure, args.trigger,
                    prior_run(history, runlog.run_id, finished=True))
            except Exception as err:
                print(f"[warn] the run before was not compared ({type(err).__name__})")
                text = (failure(runlog.warning, PRIOR_UNREAD, False) if code
                        else warning_post(runlog.warning) if runlog.warning else None)
            if text and notify(text) is False:
                runlog.add_error(STATE_UNSENT)
            digest = weekly_digest(args.trigger, today, runlog.run_id, reviews,
                                   note=runlog.add_error, history=history, failing=cause)
            if digest and notify(digest) is False:
                runlog.add_error(DIGEST_UNSENT)
    except BaseException as exc:
        runlog.add_error(f"{type(exc).__name__} {RAISED_AFTER}")
        raise

    return code


if __name__ == "__main__":
    sys.exit(main())
