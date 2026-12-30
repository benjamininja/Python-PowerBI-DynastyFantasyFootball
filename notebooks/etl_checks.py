"""
etl_checks.py — the publish-gate check suite (ADR-0008 amendment, #115).

Two tiers (decision 2):
  Gate   — our pipeline produced something broken. The owning Chain does not
           publish; its parquet is restored from git HEAD (run_pipeline.py).
  Review — the data mirrors Fantrax but disagrees with an expectation. Filed
           to ops.review_check through the seam (#784), and written to
           data/review/review_check.csv for the PC; the publish goes ahead.

Table Gates take their parameters from docs/data_model.yml (decision 16):
grain uniqueness, required keys, schema (columns + dtypes) and shrink limit.
Domain checks (coverage, known contracts, Unit sums, Starter slots, matchup
mirrors, the Dead Money schedule and the two drop Review checks today; drift,
dirty edges and replay with #116) are functions here, registered in
DOMAIN_CHECKS. A Gate check returns error strings; a Review check returns
(row_key, detail) findings, one filed row each.

The Close checks (`close_errors`, decision 7) are not in the suite: 04p runs
them on one Scoring Period before it moves that period's Update-Set from
closing to closed.

The gate functions are pure (DataFrame + registry entry in, verdict out) so
tests drive them without parquet. `run_suite` does the I/O; `file_review`
applies the filing lifecycle (decision 8) to ops.review_check.

Run the whole suite against the current snapshot:
    .\\run.ps1 scripts\\run_pipeline.py --check-only
"""
from __future__ import annotations

import io
import json
import logging
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd
import pyarrow.parquet as pq
import yaml

import etl_cap as cap
import etl_contract_moves as contract_moves
import etl_helpers as etl
import etl_rollover as rollover
from etl_helpers import DATA, REVIEW, TableNotFound, is_private, read_stored

log = logging.getLogger(__name__)
REPO = Path(__file__).resolve().parent.parent
MODEL_YML = REPO / "docs" / "data_model.yml"
REVIEW_CSV = REVIEW / "review_check.csv"
REVIEW_TABLE = "review_check"

DEFAULT_SHRINK_LIMIT = 0.20   # decision 6: >20% drop vs last published snapshot
TEAMS_TOTAL = 28
TEAMS_PER_CONFERENCE = 14
UNIT_COLUMNS = ["fpts_offense", "fpts_defense", "fpts_special_teams"]
POINTS_TOLERANCE = 0.01       # Fantrax serves points to the cent
SALARY_TOLERANCE = 1.0        # Salary Remaining against cap room, to $1 (#97)
STARTER_SLOT = "Starter"
CLOSED = "closed"             # dim_scoring_period.update_set_state (04p's CLOSED)
DROP = "drop"                 # fact_roster_transactions.event_type
NO_STINT = "no_stint"         # fact_roster_transactions.contract_source (02d)
DEFAULT_SOURCE = "default"
MINOR_DRIFT_GAP_DAYS = 1      # the nflverse capture compared sits this near Fantrax's newest (#524)

# ops.review_check columns (ADR-0018 decision 11, as amended by ADR-0008 d8/d9).
FILING_COLUMNS = ["check_name", "table_name", "row_key", "detail", "run_id",
                  "created_at", "last_seen_at", "pending", "resolved_at",
                  "resolution"]


# ---- Registry -------------------------------------------------------------------
def load_registry(path: Path = MODEL_YML) -> dict[str, dict]:
    """docs/data_model.yml tables, keyed by table name."""
    with Path(path).open(encoding="utf-8") as fh:
        tables = yaml.safe_load(fh).get("tables") or []
    return {t["name"]: t for t in tables}


def table_key(entry: dict) -> list[str]:
    """Key columns: ADR-0018's `pk` once #108 adds it, else the informational
    `grain` ("col" or "(a, b, c)")."""
    pk = entry.get("pk")
    if pk:
        return [pk] if isinstance(pk, str) else list(pk)
    return [c.strip() for c in str(entry["grain"]).strip("()").split(",") if c.strip()]


def chain_tables(registry: dict[str, dict]) -> dict[str, list[str]]:
    """Chain -> its tables. Tables with no `chain` are manual-only."""
    out: dict[str, list[str]] = {}
    for name, entry in registry.items():
        if entry.get("chain"):
            out.setdefault(entry["chain"], []).append(name)
    return {c: sorted(ts) for c, ts in out.items()}


# ---- Table Gates (pure) ------------------------------------------------------------
def check_grain(df: pd.DataFrame, key: list[str]) -> tuple[int, int]:
    """(duplicate rows among complete-key rows, rows with a null key column).

    Uniqueness is checked only where every key column is non-null, so a new
    duplicate still blocks while null-key rows are filed for review instead."""
    complete = df[key].notna().all(axis=1)
    dupes = int(df.loc[complete].duplicated(subset=key).sum())
    return dupes, int((~complete).sum())


def check_required_keys(df: pd.DataFrame, cols: Iterable[str]) -> list[str]:
    errs = []
    for c in cols:
        if c not in df.columns:
            errs.append(f"{c}: column missing")
        elif n := int(df[c].isna().sum()):
            errs.append(f"{c}: {n} null")
    return errs


def _same_dtype(declared: str, real: str) -> bool:
    text = ("str", "string", "object")
    return real == declared or (declared in text and real in text)


def schema_errors(entry: dict, real_cols: dict[str, str]) -> list[str]:
    """Declared columns vs a real {column: dtype} schema (name + dtype).
    str/string/object count as one text family."""
    name = entry.get("name")
    declared = {c["name"]: str(c["dtype"]) for c in (entry.get("columns") or [])}
    errs = []
    missing = set(real_cols) - set(declared)
    extra = set(declared) - set(real_cols)
    if missing:
        errs.append(f"[{name}] parquet has undeclared columns: {sorted(missing)}")
    if extra:
        errs.append(f"[{name}] yaml declares columns not in parquet: {sorted(extra)}")
    for col, dtype in declared.items():
        if col in real_cols and not _same_dtype(dtype, real_cols[col]):
            errs.append(f"[{name}].{col}: yaml dtype '{dtype}' != parquet dtype '{real_cols[col]}'")
    return errs


def check_shrink(rows_now: int, rows_head: int | None,
                 limit: float = DEFAULT_SHRINK_LIMIT,
                 accepted: bool = False, by_design: bool = False) -> str | None:
    """Collapse verdict vs the last published row count, or None if fine.
    New tables (no HEAD copy) and --accept-shrink tables never block; growth
    never blocks. `by_design` (registry `shrinks_by_design`, #545): a table of
    work still to do, which falls as the work is done and may reach zero."""
    if rows_head is None or accepted or by_design:
        return None
    if rows_now == 0 and rows_head > 0:
        return f"collapsed to 0 rows (HEAD {rows_head})"
    if rows_head and (rows_head - rows_now) / rows_head > limit:
        return (f"shrank {rows_head} -> {rows_now} rows "
                f"({(rows_head - rows_now) / rows_head:.0%} > {limit:.0%})")
    return None


def head_row_count(table: str, repo: Path = REPO) -> int | None:
    """Row count of data/<table>.parquet at git HEAD (the last published
    snapshot), read from parquet metadata. None if the table isn't in HEAD."""
    r = subprocess.run(["git", "show", f"HEAD:data/{table}.parquet"],
                       cwd=repo, capture_output=True)
    if r.returncode != 0:
        return None
    return pq.ParquetFile(io.BytesIO(r.stdout)).metadata.num_rows


# ---- Domain checks -----------------------------------------------------------------
def coverage_errors(roster: pd.DataFrame, teams: pd.DataFrame) -> list[str]:
    """Roster State covers 28 teams, 14 per Conference (decision 4).
    `roster` needs team_key; `teams` is dim_fantasy_teams."""
    present = set(roster["team_key"].dropna())
    conf = teams.set_index("team_key")["conference"]
    errs = []
    if len(present) != TEAMS_TOTAL:
        errs.append(f"{len(present)} teams, expected {TEAMS_TOTAL}")
    unknown = present - set(conf.index)
    if unknown:
        errs.append(f"team_key not in dim_fantasy_teams: {sorted(unknown)}")
    got = conf[conf.index.isin(present)].value_counts()
    for c in sorted(conf.dropna().unique()):
        if int(got.get(c, 0)) != TEAMS_PER_CONFERENCE:
            errs.append(f"conference {c}: {int(got.get(c, 0))} teams, "
                        f"expected {TEAMS_PER_CONFERENCE}")
    return errs


def newest_period(df: pd.DataFrame) -> pd.DataFrame:
    """The newest Scoring Period of the newest season in a
    replace-by-(season_id, period) fact."""
    season = df[df["season_id"] == df["season_id"].max()]
    return season[season["period"] == season["period"].max()]


def contract_errors(rows: pd.DataFrame, contracts: pd.DataFrame) -> list[str]:
    """Every contract_id is a dim_contract row. `rows` needs contract_id."""
    unknown = sorted(set(rows["contract_id"].dropna()) - set(contracts["contract_id"]))
    return [f"contract_id not in dim_contract: {unknown}"] if unknown else []


def unit_sum_errors(scoring: pd.DataFrame) -> list[str]:
    """Every Period Scoring row's three Units sum to its fpts (ADR-0016
    amendment decision 1)."""
    off = (scoring[UNIT_COLUMNS].sum(axis=1) - scoring["fpts"]).abs() > POINTS_TOLERANCE
    return [f"{int(off.sum())} rows whose Units do not sum to fpts"] if off.any() else []


def starter_slot_errors(scoring: pd.DataFrame, state: pd.DataFrame) -> list[str]:
    """Every Period Scoring row is on that period's Roster State, and its
    is_starter is true exactly when its Roster Slot is Starter (#118)."""
    key = ["season_id", "period", "team_key", "scorer_id"]
    m = scoring.merge(state[key + ["roster_slot"]], on=key, how="left")
    off_roster = m["roster_slot"].isna()
    wrong = ~off_roster & (m["is_starter"] != m["roster_slot"].eq(STARTER_SLOT))
    errs = []
    if off_roster.any():
        errs.append(f"{int(off_roster.sum())} rows not on that period's fact_roster_state "
                    f"(periods {sorted(set(m.loc[off_roster, 'period']))})")
    if wrong.any():
        errs.append(f"{int(wrong.sum())} rows whose is_starter disagrees with the Roster Slot "
                    f"(periods {sorted(set(m.loc[wrong, 'period']))})")
    return errs


def mirror_errors(matchup: pd.DataFrame) -> list[str]:
    """Every matchup row has its mirror: the opponent's row for the same
    period, naming this team, on the other side, with the two scores swapped.
    With the grain Gate that puts each team in one matchup per period."""
    key = ["season_id", "period"]
    m = matchup.merge(matchup, left_on=key + ["opponent_team_key"], right_on=key + ["team_key"],
                      how="left", suffixes=("", "_opp"))
    alone = m["team_key_opp"].isna()
    wrong = ~alone & ((m["opponent_team_key_opp"] != m["team_key"])
                      | (m["is_home_opp"] == m["is_home"])
                      | ((m["fpts_for"] - m["fpts_against_opp"]).abs() > POINTS_TOLERANCE)
                      | ((m["fpts_against"] - m["fpts_for_opp"]).abs() > POINTS_TOLERANCE))
    errs = []
    if alone.any():
        errs.append(f"{int(alone.sum())} rows whose opponent has no row that period "
                    f"(periods {sorted(set(m.loc[alone, 'period']))})")
    if wrong.any():
        errs.append(f"{int(wrong.sum())} rows that do not mirror their opponent's row "
                    f"(periods {sorted(set(m.loc[wrong, 'period']))})")
    return errs


def scoring_coverage_errors(scoring: pd.DataFrame, teams: pd.DataFrame,
                            periods: pd.DataFrame) -> list[str]:
    """Period Scoring covers 28 teams in every period it holds, and holds
    every Scoring Period from 1 to the last closed one of each season
    (decision 4). `periods` is dim_scoring_period."""
    errs = []
    for (season_id, period), rows in scoring.groupby(["season_id", "period"]):
        errs += [f"{season_id} period {period}: {e}" for e in coverage_errors(rows, teams)]
    closed = periods[periods["update_set_state"].eq(CLOSED)]
    for season_id, last in closed.groupby("season_id")["period"].max().items():
        held = set(scoring.loc[scoring["season_id"] == season_id, "period"])
        missing = sorted(set(range(1, int(last) + 1)) - held)
        if missing:
            errs.append(f"{season_id}: no rows for period(s) {missing}, "
                        f"closed through period {int(last)}")
    return errs


def _of_period(df: pd.DataFrame, season_id: str, period: int) -> pd.DataFrame:
    return df[(df["season_id"] == season_id) & (df["period"] == period)]


def close_errors(season_id: str, period: int,
                 load: Callable[[str], pd.DataFrame]) -> list[str]:
    """The Close checks of one Scoring Period, read off the stored tables
    (decision 7; ADR-0016 amendment decision 10). An empty list means the
    period may close.

      - its Roster State covers 28 teams;
      - its Matchups hold every team once, and each pair mirrors;
      - per team, the Matchup's score is the sum of that team's Starter rows
        in Period Scoring, to 0.01.

    Decision 10's other leg (the Starter sum equals Fantrax's `totalFpts`) is
    enforced by 04s when the period loads. `load` is a table loader."""
    teams = load("dim_fantasy_teams")
    state = _of_period(load("fact_roster_state"), season_id, period)
    matchup = _of_period(load("fact_matchup"), season_id, period)
    scoring = _of_period(load("fact_period_scoring"), season_id, period)

    errs = [f"Roster State: {e}" for e in coverage_errors(state, teams)]
    errs += [f"Matchups: {e}" for e in coverage_errors(matchup, teams)]
    twice = sorted(set(matchup.loc[matchup["team_key"].duplicated(), "team_key"]))
    if twice:
        errs.append(f"Matchups: team(s) listed more than once: {twice}")
    errs += [f"Matchups: {e}" for e in mirror_errors(matchup)]

    starters = scoring[scoring["is_starter"].astype(bool)].groupby("team_key")["fpts"].sum()
    score = matchup.drop_duplicates("team_key").set_index("team_key")["fpts_for"]
    off = (score - starters.reindex(score.index, fill_value=0.0)).abs() > POINTS_TOLERANCE
    if off.any():
        errs.append(f"{int(off.sum())} team(s) whose Matchup score is not their "
                    f"Starter sum: {sorted(off[off].index)}")
    return errs


def _drops(ledger: pd.DataFrame) -> pd.DataFrame:
    return ledger[ledger["event_type"] == DROP]


def dead_money_errors(dead: pd.DataFrame, ledger: pd.DataFrame,
                      contracts: pd.DataFrame) -> list[str]:
    """fact_dead_money follows the schedule (ADR-0016 decision 5; #96):

      - dead_money is cap_hit_pct x contract_value, to the cent;
      - the charging contract is a guaranteed dim_contract row at that pct;
      - every row is a drop on the ledger, and never one that ends no stint;
      - a drop's rows carry its ledger terms, number the guaranteed years left
        on its contract, and start in the drop's season;
      - every drop that ends a stint on a guaranteed contract, with a salary,
        has a row (so a ledger rebuilt without 02f does not publish).
    """
    move = ["transaction_id", "scorer_id", "team_key"]
    errs = []
    off = (dead["dead_money"] - dead["cap_hit_pct"] * dead["contract_value"]).abs() > 0.01
    if off.any():
        errs.append(f"{int(off.sum())} rows whose dead_money is not "
                    "cap_hit_pct x contract_value")

    rate = contracts[contracts["guaranteed"].astype(bool)].set_index("contract_id")["cap_hit_pct"]
    charged = dead["charge_contract_id"].map(rate).astype("float64")
    bad = charged.isna() | ((charged - dead["cap_hit_pct"]).abs() > 1e-9)
    if bad.any():
        errs.append(f"{int(bad.sum())} rows whose charge_contract_id is not a guaranteed "
                    f"dim_contract row at that cap_hit_pct: "
                    f"{sorted(set(dead.loc[bad, 'charge_contract_id'].dropna()))}")

    drops = _drops(ledger)
    m = dead[move].drop_duplicates().merge(drops[move + ["contract_source"]], on=move,
                                           how="left", indicator=True)
    unknown = m["_merge"].eq("left_only")
    if unknown.any():
        errs.append(f"{int(unknown.sum())} charged moves are not a drop on the ledger")
    stintless = m["contract_source"].eq(NO_STINT)
    if stintless.any():
        errs.append(f"{int(stintless.sum())} charged drops end no stint")

    # Each charged drop against its own ledger row: the terms at the drop, one
    # row per guaranteed year left, the first in the drop's season and the
    # rest in later ones (the grain Gate keeps the seasons distinct).
    led = drops[move + ["season_id", "contract_id", "contract_value"]].rename(
        columns={"season_id": "drop_season", "contract_id": "drop_contract",
                 "contract_value": "drop_value"})
    j = dead.merge(led, on=move, how="inner")
    terms = (j["contract_id"] != j["drop_contract"]) | (
        (j["contract_value"] - j["drop_value"]).abs() > 0.01)
    if terms.any():
        errs.append(f"{int(terms.sum())} rows whose contract_id or contract_value is not "
                    "the ledger drop's")
    first = j["charge_contract_id"] == j["contract_id"]
    season = (first & (j["season_id"] != j["drop_season"])) | (
        ~first & (j["season_id"] <= j["drop_season"]))
    if season.any():
        errs.append(f"{int(season.sum())} rows charged to the wrong season")
    by_type = contracts[contracts["guaranteed"].astype(bool)]
    years_left = {
        c.contract_id: int(((by_type["contract_type"] == c.contract_type)
                            & (by_type["contract_year"] >= c.contract_year)).sum())
        for c in contracts.itertuples() if pd.notna(c.contract_year)}
    got = j.groupby(move)["season_id"].size()
    want = j.drop_duplicates(move).set_index(move)["contract_id"].map(years_left)
    short = got != want.reindex(got.index)
    if short.any():
        errs.append(f"{int(short.sum())} drops whose row count is not the guaranteed "
                    "years left on the contract")

    owed = drops[(drops["contract_source"] != NO_STINT) & drops["contract_value"].notna()
                 & drops["contract_id"].isin(rate.index)]
    missing = owed[move].merge(dead[move].drop_duplicates(), on=move, how="left", indicator=True)
    missing = missing["_merge"].eq("left_only")
    if missing.any():
        errs.append(f"{int(missing.sum())} drops of a guaranteed contract have no row "
                    "(run 02f after 02d)")
    return errs


def _move_key(row) -> str:
    return f"{row.transaction_id}|{row.scorer_id}|{row.team_key}"


def stintless_drop_findings(ledger: pd.DataFrame, state: pd.DataFrame) -> list[tuple[str, str]]:
    """One finding per drop that ends no stint (#96 decision 2): no draft
    pick, claim or trade into that team is on the ledger before it, so it
    makes no Dead Money. The detail says whether Roster State ever showed the
    copy on the dropping team before the drop took effect: if it did, the
    ledger is missing the move in and the drop may be owed."""
    out = []
    for d in _drops(ledger)[lambda x: x["contract_source"] == NO_STINT].itertuples():
        seen = state[(state["season_id"] == d.season_id) & (state["team_key"] == d.team_key)
                     & (state["scorer_id"] == d.scorer_id)]
        if pd.notna(d.period):
            seen = seen[seen["period"] < d.period]
        periods = sorted(int(p) for p in set(seen["period"]))
        shown = (f"Roster State shows the copy on {d.team_key} in period(s) {periods}: "
                 "the ledger is missing the move in" if periods
                 else f"no Roster State row shows the copy on {d.team_key} before the drop")
        when = f"period {int(d.period)}" if pd.notna(d.period) else "no period (another season)"
        out.append((_move_key(d), f"drop of {d.scorer_id} by {d.team_key} on "
                                  f"{pd.Timestamp(d.event_date).date()} ({when}) ends no stint; "
                                  f"no Dead Money charged; {shown}"))
    return out


def default_contract_drop_findings(ledger: pd.DataFrame,
                                   periods: pd.DataFrame) -> list[tuple[str, str]]:
    """One finding per drop priced on a default contract whose Scoring Period
    is not closed (#96 decision 6): no Roster State row and no preseason
    capture showed the stint, so the contract is a rule's guess until the
    period's Roster State is final. A drop with no period (another season's
    move) has no Scoring Period to wait for and is not listed."""
    closed = periods[periods["update_set_state"].eq(CLOSED)]
    closed = set(zip(closed["season_id"], closed["period"].astype(int)))
    out = []
    for d in _drops(ledger)[lambda x: x["contract_source"] == DEFAULT_SOURCE].itertuples():
        if pd.isna(d.period) or (d.season_id, int(d.period)) in closed:
            continue
        out.append((_move_key(d), f"drop of {d.scorer_id} by {d.team_key} in period "
                                  f"{int(d.period)} is priced on the default contract "
                                  f"{d.contract_id}; the period is not closed"))
    return out


def dead_money_no_player_findings(dead: pd.DataFrame) -> list[tuple[str, str]]:
    """One finding per Dead Money row with no gsis_id (#206): the charge is on
    the books but no player in dim_nfl_players carries it. The row key is the
    table's grain."""
    out = []
    for r in dead[dead["gsis_id"].isna()].itertuples():
        out.append((f"{r.transaction_id}|{r.scorer_id}|{r.team_key}|{r.season_id}",
                    f"Dead Money row for scorer {r.scorer_id} in {r.season_id} "
                    f"({r.dead_money:,.2f}) has no gsis_id"))
    return out


def roster_membership_findings(roster: pd.DataFrame,
                               ledger: pd.DataFrame) -> list[tuple[str, str]]:
    """The ledger replay against the current roster, membership only (#97;
    zero grace, ADR-0008 decision 9). One finding per copy on the roster with
    no open stint on the ledger, and per open stint with no roster row.

    Held back, with one finding in their place: a roster built from the
    ledger replay (no saved reply; nothing to compare), and a ledger whose
    transaction capture is older than the roster read ("ledger is stale")."""
    if roster.empty:
        return []
    read = pd.to_datetime(roster["roster_captured_at"], utc=True).max()
    if pd.isna(read):
        return [("replay", "fact_fantasy_teams was built from the ledger replay: no saved "
                           "roster reply, so membership is not compared")]
    led = pd.to_datetime(roster["ledger_captured_at"], utc=True).max()
    if pd.isna(led) or led < read:
        when = "no transaction capture" if pd.isna(led) else f"captured {led.isoformat()}"
        return [("ledger_stale", f"the ledger is stale ({when}; roster read "
                                 f"{read.isoformat()}): per-row membership findings held "
                                 "until 04t and 02d run again")]
    extra, missing = cap.membership_differences(roster, cap.open_stints(ledger))
    return ([(f"{t}|{s}", f"{s} is on {t}'s roster with no open stint on the ledger")
             for t, s in extra]
            + [(f"{t}|{s}", f"the ledger has {s} on {t}, the roster does not")
               for t, s in missing])


class NotComparable(Exception):
    """A Review check had nothing it may compare this run: it files nothing
    and clears nothing, and it is not a failure."""


def team_cap_errors(table: pd.DataFrame, roster: pd.DataFrame, dead: pd.DataFrame,
                    teams: pd.DataFrame, contracts: pd.DataFrame,
                    seasons: pd.DataFrame) -> list[str]:
    """fact_team_cap agrees with what it is built from (ADR-0016's #97
    amendment, decision 4): two seasons, each covering 28 teams; the current
    row is the roster's season and the other its following one; every figure
    equals a recompute, so a roster or Dead Money rebuilt without 02h does not
    publish."""
    errs = []
    current = table[table["is_current_season"]]["season_id"].unique().tolist()
    this = cap.roster_season(roster)
    if current != [this]:
        errs.append(f"current-season rows are {current}, the roster's season is {this}")
    for season_id, rows in table.groupby("season_id"):
        errs += [f"{season_id}: {e}" for e in coverage_errors(rows, teams)]
    want = cap.team_cap(roster, dead, teams, contracts, seasons)
    key = ["season_id", "team_key"]
    m = want.merge(table, on=key, how="outer", suffixes=("", "_got"), indicator=True)
    unmatched = m["_merge"] != "both"
    if unmatched.any():
        errs.append(f"{int(unmatched.sum())} rows are not the expected seasons "
                    f"({sorted(want['season_id'].unique())})")
    charged = dead.groupby("season_id")["dead_money"].sum()
    for season_id, rows in want.groupby("season_id"):
        if abs(rows["dead_money"].sum() - charged.get(season_id, 0.0)) > POINTS_TOLERANCE:
            errs.append(f"{season_id}: Dead Money on a team outside dim_fantasy_teams")
    both = m[~unmatched]
    for col in cap.TEAM_CAP_FIGURES:
        over = (both[col] - both[f"{col}_got"]).abs() > POINTS_TOLERANCE
        off = over | both[col].isna() | both[f"{col}_got"].isna()
        if off.any():
            errs.append(f"{int(off.sum())} rows whose {col} is not a recompute from the "
                        "published tables (run 02h after 02f and 02e)")
    return errs


def _ours_at_period(r, state: pd.DataFrame, dead: pd.DataFrame) -> float | None:
    """Our figure on Fantrax's basis at the reply's own period (#509): the
    team's Roster State of that period (Minors and IR not charged, IR salary
    added back) less the season's Dead Money owed by then. A row from a drop
    in an earlier season (`own_season` false) is owed in full; a row from a
    drop in this season counts when drop_period <= that period, and a null
    drop_period counts as already owed. None when Roster State holds no row
    for the team at that period."""
    if pd.isna(r.fantrax_period):
        return None
    period = int(r.fantrax_period)
    mine = state[(state["season_id"] == r.season_id) & (state["period"] == period)
                 & (state["team_key"] == r.team_key)]
    if mine.empty:
        return None
    exempt = mine["roster_slot"].isin(cap.EXEMPT_SLOTS)
    charged = mine.loc[~exempt, "salary"].sum()
    ir = mine.loc[mine["roster_slot"] == cap.IR_SLOT, "salary"].sum()
    owed = ~dead["own_season"] | dead["drop_period"].isna() | (dead["drop_period"] <= period)
    gone = dead[(dead["season_id"] == r.season_id) & (dead["team_key"] == r.team_key)
                & owed]["dead_money"].sum()
    return float(r.original_cap - charged - ir - gone)


def salary_remaining_findings(table: pd.DataFrame, roster: pd.DataFrame,
                              state: pd.DataFrame, dead: pd.DataFrame,
                              ledger: pd.DataFrame) -> list[tuple[str, str]]:
    """Fantrax's Salary Remaining against our figure at Fantrax's own period
    (#509), on Fantrax's basis: IR salary added back, since Fantrax charges it
    (owner's ruling 2026-10-12, #97), and no reinvestment charge. Ours is built
    from fact_roster_state at the reply's period plus Dead Money dropped by
    then, so a move after the lock files nothing. A team with no Roster State
    at that period files nothing and is logged; the live roster is never used.
    One finding per team off by more than $1. Compared only when the roster
    read and Fantrax's capture fall on the same league day: Fantrax serves
    today's value alone. Otherwise it raises NotComparable, so the open
    findings stay open."""
    rows = table[table["is_current_season"] & table["fantrax_salary_remaining"].notna()
                 & table["roster_captured_at"].notna() & table["fantrax_captured_at"].notna()]
    if rows.empty:
        raise NotComparable("no roster read or no Fantrax number")
    read_days = rows["roster_captured_at"].dt.tz_convert(cap.LEAGUE_TZ).dt.date
    capture_days = rows["fantrax_captured_at"].dt.tz_convert(cap.LEAGUE_TZ).dt.date
    rows = rows[read_days == capture_days]
    if rows.empty:
        raise NotComparable(f"roster read {read_days.iloc[0]}, Fantrax captured {capture_days.iloc[0]}")
    led = pd.to_datetime(roster["ledger_captured_at"], utc=True).max()
    ledger_day = "no capture" if pd.isna(led) else str(led.tz_convert(cap.LEAGUE_TZ).date())
    drop_season = ledger.drop_duplicates("transaction_id").set_index("transaction_id")["season_id"]
    dead = dead.assign(own_season=dead["season_id"].eq(dead["transaction_id"].map(drop_season)))
    out, compared = [], 0
    for r in rows.itertuples():
        read_day = pd.Timestamp(r.roster_captured_at).tz_convert(cap.LEAGUE_TZ).date()
        ours = _ours_at_period(r, state, dead)
        if ours is None:
            log.warning("salary_remaining: no fact_roster_state for %s %s period %s; not compared",
                        r.season_id, r.team_key, r.fantrax_period)
            continue
        compared += 1
        if abs(ours - r.fantrax_salary_remaining) > SALARY_TOLERANCE:
            out.append((f"{r.season_id}|{r.team_key}",
                        f"{r.team_key} period {r.fantrax_period} on {read_day}: Fantrax's Salary "
                        f"Remaining {r.fantrax_salary_remaining:,.2f}, ours {ours:,.2f} on its "
                        f"basis (ledger captured {ledger_day})"))
    if not compared:
        raise NotComparable("no fact_roster_state at Fantrax's period for any team")
    return out


def minor_drift_findings(fantrax: pd.DataFrame, computed: pd.DataFrame,
                         state: pd.DataFrame, crosswalk: pd.DataFrame) -> list[tuple[str, str]]:
    """Fantrax's minors-eligibility verdict against nflverse's (#524; ADR-0008
    decision 9, one Scoring Period of grace). Both are read on Fantrax's newest
    capture day: `fantrax` is fact_minor_eligibility (04v, whose rows are the
    players Fantrax lists), `computed` fact_nfl_minor_eligibility (02j), taken
    on that day or, failing that, the nearest capture within one day (a run
    that crossed midnight, or the two steps run apart).

    The players compared are those Fantrax lists plus those on a fantasy roster
    in the newest Roster State, except a free agent the crosswalk has no gsis_id
    for (a prospect or an unmatched player: nflverse has nothing to say about
    him). One finding per scorer_id the two disagree on, in either direction,
    with the reason:
      - Fantrax lists the player, nflverse does not: the crosswalk has no
        gsis_id for the scorer, or nflverse's pool lacks the gsis_id, or
        nflverse counts 21 or more games;
      - a rostered player nflverse counts at 20 or fewer games, Fantrax does
        not list.
    No nflverse capture that near is not compared."""
    if fantrax.empty:
        raise NotComparable("fact_minor_eligibility holds no capture")
    day = fantrax["capture_date"].max()
    gap = (pd.to_datetime(computed["capture_date"]) - pd.Timestamp(day)).abs()
    near = computed[gap <= pd.Timedelta(days=MINOR_DRIFT_GAP_DAYS)]
    if near.empty:
        raise NotComparable(f"fact_nfl_minor_eligibility has no capture within "
                            f"{MINOR_DRIFT_GAP_DAYS} day(s) of {day}, Fantrax's newest")
    nearest = min(set(near["capture_date"]),
                  key=lambda d: (abs(pd.Timestamp(d) - pd.Timestamp(day)), d))
    mine = near[near["capture_date"] == nearest].drop_duplicates("gsis_id", keep="last")
    listed = set(fantrax.loc[fantrax["capture_date"] == day, "scorer_id"])
    rostered = set(newest_period(state)["scorer_id"])
    gsis = dict(zip(crosswalk["scorer_id"], crosswalk["gsis_id"]))
    counted = mine.set_index("gsis_id")
    out = []
    for sid in sorted(listed | rostered):
        g = gsis.get(sid)
        known = pd.notna(g) and g in counted.index
        games = int(counted.at[g, "career_games"]) if known else None
        nflverse = bool(counted.at[g, "eligible"]) if known else False
        if (sid in listed) == nflverse:
            continue
        if pd.isna(g) and sid not in rostered:
            continue   # a free agent the crosswalk never matched to an NFL player: nothing to compare
        if sid in listed:
            why = ("the crosswalk has no gsis_id for it" if pd.isna(g)
                   else "its gsis_id is not in nflverse's pool" if not known
                   else f"nflverse counts {games} games")
            side = "on a roster" if sid in rostered else "a free agent"
            out.append((sid, f"Fantrax lists {sid} ({side}) as minors-eligible; "
                             f"nflverse does not: {why}"))
        else:
            out.append((sid, f"{sid} is on a fantasy roster and nflverse counts {games} games "
                             f"(eligible); Fantrax does not list it as minors-eligible"))
    return out


def minor_contract_findings(roster: pd.DataFrame, teams: pd.DataFrame, players: pd.DataFrame,
                            fantrax: pd.DataFrame, computed: pd.DataFrame,
                            ledger: pd.DataFrame,
                            links: pd.DataFrame | None = None,
                            crosswalk: pd.DataFrame | None = None) -> list[tuple[str, str]]:
    """ADR-0019 decision 4 (#545): a contract that disagrees with eligibility on
    the current Roster State, in both directions. One finding per copy, keyed by
    team, scorer and the contract it should hold, from the rows of the Minor to
    1st list that are due now (the 19-or-20-games rows are a heads-up, not a
    mismatch). The list is the one GM Desk and the bot's `/contract-moves` show,
    so they agree, and so is the eligibility: Fantrax's newest list, or
    nflverse's count after it (#524; `crosswalk` lets nflverse decide).
    Findings name the scorer id and the team key, never a player."""
    if fantrax.empty:
        raise NotComparable("fact_minor_eligibility holds no capture")
    copies = contract_moves.roster_copies(roster, teams, players, fantrax,
                                          contract_moves.nflverse_games(computed, links), links)
    rows = contract_moves.minor_rows(
        copies, contract_moves.eligibility(fantrax, computed, crosswalk, links), teams, ledger)
    rows = rows[rows["status"] == contract_moves.DUE_NOW]
    out = []
    for r in rows.itertuples():
        games = "" if pd.isna(r.nfl_games) else f"; nflverse counts {int(r.nfl_games)} games"
        out.append((f"{r.team_key}|{r.scorer_id}|{r.move_to}",
                    f"{r.scorer_id} on {r.team_key} holds {r.contract_now}, belongs on "
                    f"{r.move_to}: {r.reason}{games}"))
    return out


def _after_rollover(roster: pd.DataFrame, labels: pd.DataFrame,
                    seasons: pd.DataFrame) -> tuple[str, pd.Timestamp, pd.DataFrame, list]:
    """What `rollover_label` and `claimed_contract` (#963, #1004) both need before
    they compare: the roster's one season, its read time, the label rows of the
    season before it, and the spans of `dim_season`. NotComparable: the roster
    holds no single season, has no read time, is still of a season the label
    table holds rows for, the table holds no row of the season before the
    roster's, or dim_season holds no span of the roster's season (a copy's
    acquisition could not be placed)."""
    held = roster["season"].dropna().unique()
    if len(held) != 1:
        raise NotComparable("the roster holds no single season")
    season = str(held[0])
    read = pd.to_datetime(roster["roster_captured_at"], utc=True).max()
    if pd.isna(read):
        raise NotComparable("the roster has no read time: it is a replay of the ledger")
    if (labels["season_id"] == season).any():
        raise NotComparable(f"the roster is still of {season}, the season that ended")
    start_year = int(season.split("-")[0])
    expected = labels[labels["season_id"] == f"{start_year - 1}-{start_year}"]
    if expected.empty:
        raise NotComparable("fact_rollover_label holds no row of the season before the roster's")
    spans = etl.season_spans(seasons)
    if season not in {span[2] for span in spans}:
        raise NotComparable("dim_season holds no span of the roster's season")
    return season, read, expected, spans


def rollover_label_findings(roster: pd.DataFrame, labels: pd.DataFrame, periods: pd.DataFrame,
                            seasons: pd.DataFrame, teams: pd.DataFrame) -> list[tuple[str, str]]:
    """After the rollover (#963, ADR-0024 decisions 1 and 7): the roster of the
    new season against the labels and salaries that `fact_rollover_label`
    expected of the season before it (02m stops writing once the roster's season
    changes, so those rows stay as last built). Joined on team and scorer. One
    finding per copy, the first that fits: a label other than `contract_next`;
    the label right and a salary other than `salary_next` (to the cent); a copy
    that should be back in the pool (`decision` let_go, no_choice or
    not_applicable) and is still on its team.

    No mismatch: a copy with no expected row (it joined after the rollover); a
    copy acquired in the roster's season (released and claimed again); a copy
    expected on Minor that shows 1st once Period 1 of the roster's season has
    started by the roster's read time (`minor_contract` reads that); a row with
    no `contract_next` and no `decision` (it says "check by hand" itself,
    counted); a kept player with no price is compared on the label alone.

    NotComparable: the roster holds no single season, has no read time, is
    still of a season the label table holds rows for, the table holds no row
    of the season before the roster's, or dim_season holds no span of the
    roster's season (a copy's acquisition could not be placed). One line of counts is logged once
    something was compared; findings name the scorer id and the team key, never
    a player."""
    season, read, expected, spans = _after_rollover(roster, labels, seasons)
    first = periods[(periods["season_id"] == season) & (periods["period"] == 1)]
    started = not first.empty and read >= pd.to_datetime(first["start_at"], utc=True).min()
    conference = dict(zip(teams["team_key"], teams["conference"]))
    held_in: dict = {}
    for team, scorer in zip(expected["team_key"], expected["scorer_id"]):
        held_in.setdefault(scorer, set()).add(conference.get(team))
    n = {"compared": 0, "label": 0, "salary": 0, "pool": 0, "hand": 0, "traded": 0}
    out = []
    for r in roster.merge(expected, on=["team_key", "scorer_id"], how="left").itertuples(index=False):
        if pd.isna(r.season_id):
            home = conference.get(r.team_key)
            n["traded"] += home is not None and home in held_in.get(r.scorer_id, ())
            continue
        acquired = etl.season_id_for(r.acquired_date, spans)
        if pd.notna(acquired) and acquired == season:
            continue
        if pd.isna(r.contract_next) and pd.isna(r.decision):
            n["hand"] += 1
            continue
        n["compared"] += 1
        who = f"{r.scorer_id} on {r.team_key}"
        kind = text = None
        if pd.notna(r.contract_next):
            graduated = r.contract_next == rollover.MINOR and r.contract_id == rollover.FIRST and started
            if r.contract_id != r.contract_next:
                if not graduated:
                    kind, text = "label", f"{who}: expected {r.contract_next}, the roster shows {r.contract_id}"
            elif pd.notna(r.salary_next) and not rollover.salary_matches(r.contract_value, r.salary_next):
                shown = "none" if pd.isna(r.contract_value) else f"{r.contract_value:,.2f}"
                kind, text = "salary", (f"{who}: the label {r.contract_id} is right, the salary shows "
                                        f"{shown}, expected {r.salary_next:,.2f}")
        elif r.decision in (rollover.LET_GO, rollover.NO_CHOICE, rollover.NOT_APPLICABLE):
            kind, text = "pool", f"{who} is expected back in the pool, the roster still shows {r.contract_id}"
        if kind:
            n[kind] += 1
            out.append((f"{r.team_key}|{r.scorer_id}", text))
    log.warning("rollover_label: %d compared, %d label, %d salary, %d back in the pool, %d to check by "
                "hand, %d on another team of the Conference not compared",
                n["compared"], n["label"], n["salary"], n["pool"], n["hand"], n["traded"])
    return out


CLAIM, DROP = "claim", "drop"   # fact_roster_transactions.event_type


def claimed_contract_findings(roster: pd.DataFrame, labels: pd.DataFrame, seasons: pd.DataFrame,
                              teams: pd.DataFrame, contracts: pd.DataFrame,
                              ledger: pd.DataFrame) -> list[tuple[str, str]]:
    """After the rollover (#1004, #553): a copy that came in from the pool after
    the season changed starts a new contract, so Fantrax should show `FA` at
    `min_salary` of `dim_contract`'s `FA` row. One finding per copy that shows
    another label, or `FA` at another salary (to the cent).

    A copy came in after the rollover when its player has no row of the season
    that ended in `fact_rollover_label` in that team's Conference; or his row
    says he goes back to the pool (`let_go`, `no_choice`, `not_applicable`) and
    he stands on another team of the Conference; or the same on his own team
    with an `acquired_date` in the roster's season (the copy `rollover_label`
    leaves out). A row that holds an expected label, or says "check by hand",
    is not looked at: that player was on a roster on March 1 and keeps his
    contract if he is dropped and claimed again.

    Of those, by how the player left the pool (#1194), not by `acquired_method`:
    his first move of the roster's season in the ledger (`fact_roster_transactions`,
    that `scorer_id`, the teams of that Conference, by `event_seq`), leaving out
    a `drop` dated before the first draft of the year (`FIRST_DRAFT_2027`) that
    is his first move there (the release of a copy held over March 1). A first
    move dated before that day, whatever its kind, or a `claim` from that day on,
    is looked at; any other kind from that day on is not (a draft or an auction:
    his contract goes with him). With no move left, the copy is looked at when
    the roster was read before that day (New York clock), and from that day on
    counted as "can't tell".

    NotComparable: the cases of `_after_rollover`, `dim_contract` holds no
    minimum salary for `FA`, or the roster was read on or after the first draft
    day and its `ledger_captured_at` is before it (the claims of March and April
    are not in the ledger yet). One line of counts is logged once something was
    compared; findings name the scorer id and the team key, never a player."""
    season, read, expected, spans = _after_rollover(roster, labels, seasons)
    free_agent = contracts[contracts["contract_id"] == rollover.FA]
    minimum = free_agent["min_salary"].iloc[0] if not free_agent.empty else None
    if minimum is None or pd.isna(minimum):
        raise NotComparable("dim_contract holds no minimum salary for FA")
    conference = dict(zip(teams["team_key"], teams["conference"]))
    ended = {(conference.get(r.team_key), r.scorer_id): r for r in expected.itertuples(index=False)}
    pool = (rollover.LET_GO, rollover.NO_CHOICE, rollover.NOT_APPLICABLE)
    draft_day = rollover.FIRST_DRAFT_2027
    after_draft = read.tz_convert(cap.LEAGUE_TZ).date() >= draft_day
    if after_draft:
        stamp = pd.to_datetime(roster["ledger_captured_at"], utc=True).max()
        if pd.isna(stamp) or stamp.tz_convert(cap.LEAGUE_TZ).date() < draft_day:
            raise NotComparable("the ledger was captured before the first draft day: the claims of "
                                "March and April are not in it yet")
    moves = ledger[ledger["season_id"] == season].assign(
        conference=lambda d: d["team_key"].map(conference)).sort_values("event_seq", kind="stable")
    first_move: dict = {}
    seen: set = set()
    for m in moves.itertuples(index=False):
        key = (m.conference, m.scorer_id)
        opening = key not in seen
        seen.add(key)
        if key in first_move:
            continue
        if opening and m.event_type == DROP and pd.Timestamp(m.event_date).date() < draft_day:
            continue                                # a held-over copy's release, left out
        first_move[key] = m
    n = {"looked": 0, "filed": 0, "tell": 0}
    out = []
    for r in roster.itertuples(index=False):
        home = conference.get(r.team_key)
        if home is None:
            continue
        acquired = etl.season_id_for(r.acquired_date, spans)
        in_season = pd.notna(acquired) and acquired == season
        row = ended.get((home, r.scorer_id))
        if row is not None and (row.decision not in pool or (row.team_key == r.team_key and not in_season)):
            continue
        move = first_move.get((home, r.scorer_id))
        if move is None:
            if after_draft:
                n["tell"] += 1
                continue
        elif pd.Timestamp(move.event_date).date() >= draft_day and move.event_type != CLAIM:
            continue
        n["looked"] += 1
        right_label = r.contract_id == rollover.FA
        if right_label and rollover.salary_matches(r.contract_value, minimum):
            continue
        n["filed"] += 1
        label = "none" if pd.isna(r.contract_id) else r.contract_id
        shown = "none" if pd.isna(r.contract_value) else f"{r.contract_value:,.2f}"
        out.append((f"{r.team_key}|{r.scorer_id}",
                    f"{r.scorer_id} on {r.team_key} came in after the rollover ({r.acquired_method}) "
                    f"and shows {label} at {shown}; a plain free agent starts on FA at {minimum:,.2f}"))
    log.warning("claimed_contract: %d looked at, %d filed, %d can't tell", n["looked"], n["filed"], n["tell"])
    return out


STARTUP_SLOTS, STARTUP_UNMADE = 980, 5   # the finished 2026 Startup draft
LOADER = "scripts/load_draft_and_overrides.py"


def private_table(load: Callable[[str], pd.DataFrame], name: str) -> pd.DataFrame:
    """A private table (#93 brief 6) through the loader `load`. One this store
    has no copy of (a snapshot folder holds none) is not compared."""
    try:
        return load(name)
    except TableNotFound:
        raise NotComparable(f"{name} is not in this store") from None


def overrides_errors(overrides: pd.DataFrame, players: pd.DataFrame | None = None,
                     links: pd.DataFrame | None = None) -> list[str]:
    """The decisions table (#93, planner ruling 4): not empty; every gsis_id is
    in dim_nfl_players (or is an old id dim_gsis_link maps on) or is `new`; no
    gsis_id is claimed by two scorer_ids. No fixed count: #431 adds rows."""
    if not len(overrides):
        return [f"dim_fantrax_crosswalk_override holds no rows -- run {LOADER} once"]
    errs = []
    real = overrides[overrides["gsis_id"] != "new"]
    if players is not None:
        known = set(players["gsis_id"]) | (set(links["old_gsis_id"]) if links is not None else set())
        unknown = int((~real["gsis_id"].isin(known)).sum())
        if unknown:
            errs.append(f"{unknown} override(s) hold a gsis_id that is neither in dim_nfl_players nor new")
    twice = int((real.groupby("gsis_id")["scorer_id"].nunique() > 1).sum())
    if twice:
        errs.append(f"{twice} gsis_id(s) are claimed by more than one scorer_id")
    return errs


def _optional(load: Callable[[str], pd.DataFrame], name: str) -> pd.DataFrame | None:
    try:
        return load(name)
    except TableNotFound:
        return None


def _nflverse_or_empty(load: Callable[[str], pd.DataFrame]) -> pd.DataFrame:
    """nflverse's eligibility table, or an empty one where this store has none
    (with none, Fantrax's list alone decides the check and the games stay a
    reference column)."""
    got = _optional(load, "fact_nfl_minor_eligibility")
    return got if got is not None else pd.DataFrame(columns=["gsis_id", "capture_date", "career_games"])


def draft_copy_errors(slots: pd.DataFrame) -> list[str]:
    """02d reads the Startup draft from a private copy: every slot, the unmade
    ones with no scorer_id."""
    errs = []
    if len(slots) != STARTUP_SLOTS:
        errs.append(f"fact_startup_draft_slot holds {len(slots)} slot(s), "
                    f"expected {STARTUP_SLOTS} -- run {LOADER} once")
    unmade = int(slots["scorer_id"].isna().sum())
    if unmade != STARTUP_UNMADE:
        errs.append(f"fact_startup_draft_slot holds {unmade} unmade slot(s), "
                    f"expected {STARTUP_UNMADE}")
    return errs


@dataclass(frozen=True)
class DomainCheck:
    name: str
    tier: str                      # "gate" | "review"
    table: str
    # gate: error strings. review: (row_key, detail) findings, one filed each.
    fn: Callable[[Callable[[str], pd.DataFrame]], list]
    grace_periods: int = 0         # decision 9; used from #116


# Each fn takes a table loader (name -> DataFrame).
DOMAIN_CHECKS = [
    DomainCheck("coverage", "gate", "fact_fantasy_teams",
                lambda load: coverage_errors(load("fact_fantasy_teams"),
                                             load("dim_fantasy_teams"))),
    DomainCheck("coverage", "gate", "fact_roster_state",
                lambda load: coverage_errors(newest_period(load("fact_roster_state")),
                                             load("dim_fantasy_teams"))),
    DomainCheck("contract", "gate", "fact_roster_state",
                lambda load: contract_errors(load("fact_roster_state"),
                                             load("dim_contract"))),
    DomainCheck("coverage", "gate", "fact_period_scoring",
                lambda load: scoring_coverage_errors(load("fact_period_scoring"),
                                                     load("dim_fantasy_teams"),
                                                     load("dim_scoring_period"))),
    DomainCheck("unit_sum", "gate", "fact_period_scoring",
                lambda load: unit_sum_errors(load("fact_period_scoring"))),
    DomainCheck("starter_slot", "gate", "fact_period_scoring",
                lambda load: starter_slot_errors(load("fact_period_scoring"),
                                                 load("fact_roster_state"))),
    DomainCheck("mirror", "gate", "fact_matchup",
                lambda load: mirror_errors(load("fact_matchup"))),
    DomainCheck("schedule", "gate", "fact_dead_money",
                lambda load: dead_money_errors(load("fact_dead_money"),
                                               load("fact_roster_transactions"),
                                               load("dim_contract"))),
    DomainCheck("overrides_present", "gate", "dim_fantrax_crosswalk",
                lambda load: overrides_errors(
                    private_table(load, "dim_fantrax_crosswalk_override"),
                    load("dim_nfl_players"), _optional(load, "dim_gsis_link"))),
    DomainCheck("draft_copy", "gate", "fact_draft_pick",
                lambda load: draft_copy_errors(
                    private_table(load, "fact_startup_draft_slot"))),
    DomainCheck("stintless_drop", "review", "fact_roster_transactions",
                lambda load: stintless_drop_findings(load("fact_roster_transactions"),
                                                     load("fact_roster_state"))),
    DomainCheck("default_contract_drop", "review", "fact_roster_transactions",
                lambda load: default_contract_drop_findings(load("fact_roster_transactions"),
                                                            load("dim_scoring_period"))),
    DomainCheck("dead_money_no_player", "review", "fact_dead_money",
                lambda load: dead_money_no_player_findings(load("fact_dead_money"))),
    DomainCheck("roster_membership", "review", "fact_fantasy_teams",
                lambda load: roster_membership_findings(load("fact_fantasy_teams"),
                                                        load("fact_roster_transactions"))),
    DomainCheck("minor_drift", "review", "fact_minor_eligibility",
                lambda load: minor_drift_findings(
                    load("fact_minor_eligibility"),
                    private_table(load, "fact_nfl_minor_eligibility"),
                    load("fact_roster_state"), load("dim_fantrax_crosswalk")),
                grace_periods=1),
    DomainCheck("minor_contract", "review", "fact_fantasy_teams",
                lambda load: minor_contract_findings(
                    load("fact_fantasy_teams"), load("dim_fantasy_teams"),
                    load("dim_nfl_players"), load("fact_minor_eligibility"),
                    _nflverse_or_empty(load), load("fact_roster_transactions"),
                    _optional(load, "dim_gsis_link"), load("dim_fantrax_crosswalk"))),
    DomainCheck("rollover_label", "review", "fact_fantasy_teams",
                lambda load: rollover_label_findings(
                    load("fact_fantasy_teams"), load("fact_rollover_label"),
                    load("dim_scoring_period"), load("dim_season"), load("dim_fantasy_teams"))),
    DomainCheck("claimed_contract", "review", "fact_fantasy_teams",
                lambda load: claimed_contract_findings(
                    load("fact_fantasy_teams"), load("fact_rollover_label"), load("dim_season"),
                    load("dim_fantasy_teams"), load("dim_contract"),
                    load("fact_roster_transactions"))),
    DomainCheck("team_cap", "gate", "fact_team_cap",
                lambda load: team_cap_errors(load("fact_team_cap"), load("fact_fantasy_teams"),
                                             load("fact_dead_money"), load("dim_fantasy_teams"),
                                             load("dim_contract"), load("dim_season"))),
    DomainCheck("salary_remaining", "review", "fact_team_cap",
                lambda load: salary_remaining_findings(load("fact_team_cap"),
                                                       load("fact_fantasy_teams"),
                                                       load("fact_roster_state"),
                                                       load("fact_dead_money"),
                                                       load("fact_roster_transactions"))),
]


# ---- Suite ----------------------------------------------------------------------
@dataclass
class Result:
    check: str
    table: str
    chain: str | None
    tier: str                      # "gate" | "review"
    ok: bool
    detail: str = ""
    findings: list[tuple[str, str]] = field(default_factory=list)  # review: (row_key, detail)
    ran: bool = True               # False: the check raised before it could look


def describe_read_error(exc: BaseException) -> str:
    """A failed read in the words every other database error uses
    (`etl_storage_pg.describe`): the driver's own error is found down the
    `__cause__` chain, because the seam re-raises it as a StorageError holding
    its first line, which can name a host or a login role."""
    try:
        import etl_storage_pg as pg
        psycopg, _ = pg._psycopg()
    except ImportError:
        return type(exc).__name__
    seen, err = set(), exc
    while err is not None and id(err) not in seen:
        if isinstance(err, psycopg.Error):
            return pg.describe(err)
        seen.add(id(err))
        err = err.__cause__
    return pg.describe(exc)


def run_suite(tables: Iterable[str] | None = None,
              accepted_shrink: Iterable[str] = (),
              registry: dict[str, dict] | None = None,
              data_dir: Path | None = DATA,
              head_rows: Callable[[str], int | None] = head_row_count) -> list[Result]:
    """Run every Table Gate and domain check for `tables` (default: every
    registered table). Never raises on bad data — failures come back as
    Results."""
    registry = registry if registry is not None else load_registry()
    tables = (sorted(n for n, e in registry.items() if not is_private(e))
              if tables is None else sorted(set(tables)))
    accepted = set(accepted_shrink)
    cache: dict[str, pd.DataFrame] = {}

    def load(name: str) -> pd.DataFrame:
        if name not in cache:
            cache[name] = read_stored(name, data_dir)
        return cache[name]

    results: list[Result] = []
    for name in tables:
        entry = registry[name]
        chain = entry.get("chain")

        def add(check, tier, errs, findings=()):
            results.append(Result(check, name, chain, tier, not errs and not findings,
                                  "; ".join(errs), list(findings)))

        try:
            df = load(name)
        except Exception as e:   # missing or unreadable parquet blocks the Chain
            where = "store" if data_dir is None else "snapshot"
            add("schema", "gate", [f"cannot read {where} table {name}: {describe_read_error(e)}"])
            continue

        add("schema", "gate", schema_errors(entry, {c: str(d) for c, d in df.dtypes.items()}))
        key = table_key(entry)
        if set(key) - set(df.columns):
            add("grain", "gate", [f"grain columns missing: {sorted(set(key) - set(df.columns))}"])
        else:
            dupes, null_key = check_grain(df, key)
            add("grain", "gate", [f"{dupes} duplicate rows on {key}"] if dupes else [])
            add("grain_null_key", "review", [],
                [("*", f"{null_key} of {len(df)} rows have a null grain column")]
                if null_key else [])
        add("required_keys", "gate", check_required_keys(df, entry.get("required_keys") or []))
        verdict = check_shrink(len(df), head_rows(name),
                               float(entry.get("shrink_limit", DEFAULT_SHRINK_LIMIT)),
                               name in accepted, bool(entry.get("shrinks_by_design")))
        add("shrink", "gate", [verdict] if verdict else [])

    for dc in DOMAIN_CHECKS:
        if dc.table not in tables:
            continue
        chain = registry[dc.table].get("chain")
        try:
            found = dc.fn(load)
        except NotComparable as e:
            results.append(Result(dc.name, dc.table, chain, dc.tier, True,
                                  f"not compared: {e}", ran=False))
            continue
        except Exception as e:
            # A Review check that cannot run is reported, files nothing and
            # clears nothing (`ran` False); a Gate that cannot run blocks.
            results.append(Result(dc.name, dc.table, chain, dc.tier, False,
                                  f"check raised: {describe_read_error(e)}", ran=False))
            continue
        if dc.tier == "review":
            results.append(Result(dc.name, dc.table, chain, dc.tier, not found,
                                  findings=list(found)))
        else:
            results.append(Result(dc.name, dc.table, chain, dc.tier, not found,
                                  "; ".join(found)))
    return results


# ---- The season hold (ADR-0024, decision 10) ------------------------------------------
SEASON_HOLD = "season_hold"
SEASON_HOLD_CHAIN = "fantrax_core"
SEASON_HOLD_TABLE = "dim_scoring_period"


def season_hold(fantrax_season: str, day, spans) -> str | None:
    """None when the season Fantrax reports is the `dim_season` season of
    `day` (the league day of the run). Else the one line that says the Chain
    publishes nothing, naming the two seasons and no row value: an early
    renewal (Fantrax ahead) and a late one (Fantrax behind) hold alike. A day
    no span holds is a hold too: no season can be compared."""
    run = etl.season_id_for(day, spans)
    if pd.notna(run) and run == fantrax_season:
        return None
    where = f"the league day is in {run}" if pd.notna(run) else "no dim_season span holds the league day"
    return (f"Fantrax reports season {fantrax_season}, {where}, so {SEASON_HOLD_CHAIN} "
            f"publishes nothing until the two agree")


def season_hold_result(line: str | None) -> Result:
    """The Review row of one run's season check. It is `ok` with no finding
    when the seasons agree, so the first such run clears the open row; one row
    key keeps one open row for the whole hold."""
    return Result(SEASON_HOLD, SEASON_HOLD_TABLE, SEASON_HOLD_CHAIN, "review", line is None,
                  findings=[(SEASON_HOLD_CHAIN, line)] if line else [])


# ---- Filing (decision 8) -----------------------------------------------------------
def _is_open(df: pd.DataFrame) -> pd.Series:
    return df["resolved_at"].fillna("").astype(str) == ""


def file_findings(existing: pd.DataFrame, findings: list[dict],
                  checks_run: set[tuple[str, str]], run_id: str,
                  now: str) -> tuple[pd.DataFrame, dict]:
    """Apply one run's Review findings to the filing table.

    One open row per (check_name, table_name, row_key). A repeat updates
    last_seen_at, run_id and the detail (so a count stays current). An open
    row this run no longer sees resolves as 'cleared' — but only if its check
    ran this run, so a partial run can't clear another Chain's rows. A
    recurrence after clearing opens a new row. `pending` (grace, decision 9)
    is always False until #116."""
    out = existing.reindex(columns=FILING_COLUMNS).copy()
    out = out.astype(object).where(out.notna(), "")
    seen = {(f["check_name"], f["table_name"], f["row_key"]): f for f in findings}
    stats = {"opened": 0, "repeated": 0, "cleared": 0}

    handled = set()
    for i in out.index[_is_open(out)]:
        k = (out.at[i, "check_name"], out.at[i, "table_name"], str(out.at[i, "row_key"]))
        if k in seen:
            out.loc[i, ["last_seen_at", "run_id", "detail"]] = [now, run_id, seen[k]["detail"]]
            handled.add(k)
            stats["repeated"] += 1
        elif k[:2] in checks_run:
            out.loc[i, ["resolved_at", "resolution"]] = [now, "cleared"]
            stats["cleared"] += 1

    new = [{"check_name": k[0], "table_name": k[1], "row_key": k[2],
            "detail": f["detail"], "run_id": run_id, "created_at": now,
            "last_seen_at": now, "pending": False, "resolved_at": "",
            "resolution": ""}
           for k, f in seen.items() if k not in handled]
    stats["opened"] = len(new)
    if new:
        out = pd.concat([out, pd.DataFrame(new, columns=FILING_COLUMNS)], ignore_index=True)
    stats["open"] = int(_is_open(out).sum())
    return out, stats


def review_findings(results: list[Result]) -> tuple[list[dict], set[tuple[str, str]]]:
    """Review-tier Results -> (findings, the (check, table) pairs that ran)."""
    findings, ran = [], set()
    for r in results:
        if r.tier != "review" or not r.ran:
            continue
        ran.add((r.check, r.table))
        findings += [{"check_name": r.check, "table_name": r.table,
                      "row_key": row_key, "detail": detail}
                     for row_key, detail in r.findings]
    return findings, ran


STAMPS = ("created_at", "last_seen_at", "resolved_at")
JSON_COLUMNS = ("row_key", "detail")
OPEN_KEY = ("check_name", "table_name", "row_key")   # review_check_one_open_idx


def filing_as_text(stored: pd.DataFrame) -> pd.DataFrame:
    """ops.review_check as `file_findings` reads it: row_key and detail
    decoded from their JSON text, each stamp ISO text, a null ''."""
    out = stored.reindex(columns=FILING_COLUMNS).astype(object)
    for col in JSON_COLUMNS:
        out[col] = [v if pd.isna(v) else json.loads(v) for v in out[col]]
    for col in STAMPS:
        out[col] = [v.isoformat() if pd.notna(v) else "" for v in out[col]]
    return out.where(out.notna(), "")


def filing_as_rows(out: pd.DataFrame) -> pd.DataFrame:
    """`file_findings`' text frame as ops.review_check rows. row_key and
    detail go back as JSON text, never a JSON null: a top-level null and SQL
    NULL read back alike."""
    rows = out[FILING_COLUMNS].copy()
    for col in JSON_COLUMNS:
        rows[col] = [None if col == "detail" and v == "" else json.dumps(v, ensure_ascii=False)
                     for v in rows[col]]
    for col in STAMPS:
        rows[col] = pd.to_datetime([v or None for v in rows[col]], utc=True,
                                   format="ISO8601").astype("datetime64[us, UTC]")
    rows["pending"] = [str(v) == "True" for v in rows["pending"]]
    rows["resolution"] = rows["resolution"].mask(rows["resolution"].eq(""))
    return rows


def file_review(results: list[Result], run_id: str,
                path: Path = REVIEW_CSV, now=None, store: bool = True) -> dict:
    """Apply this run's Review findings to ops.review_check through the seam
    (#784), write back the rows it touched, and write the whole filing to the
    CSV for the PC. The first filing into an empty table starts from that
    CSV, so the PC's history carries over. The write goes ahead only if the
    open rows are still those it read (`etl.upsert_if_open_unchanged`), else
    it reads again, up to etl.REVIEW_WRITE_TRIES times. With `store` False
    the CSV alone is the filing, read and written as before #784. Returns
    {opened, repeated, cleared, open}."""
    now = etl.review_stamp(now).isoformat()
    path = Path(path)
    findings, ran = review_findings(results)
    for _ in range(etl.REVIEW_WRITE_TRIES if store else 1):
        stored = etl.read_table(REVIEW_TABLE) if store and etl.table_exists(REVIEW_TABLE) else None
        seeded = store and stored is None and path.exists()
        existing = (filing_as_text(stored) if stored is not None
                    else pd.read_csv(path, dtype=str, keep_default_na=False) if path.exists()
                    else pd.DataFrame(columns=FILING_COLUMNS))
        out, stats = file_findings(existing, findings, ran, run_id, now)
        touched = out if seeded else out[(out[list(STAMPS)] == now).any(axis=1)]
        if not store or not len(touched) or etl.upsert_if_open_unchanged(
                REVIEW_TABLE, filing_as_rows(touched), OPEN_KEY,
                etl.open_review_rows(stored, OPEN_KEY)):
            break
    else:
        raise etl.StorageError(f"{REVIEW_TABLE}: its open rows changed under "
                               f"{etl.REVIEW_WRITE_TRIES} filings in a row; nothing filed")
    path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    return stats
