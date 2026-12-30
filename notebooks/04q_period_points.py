# %% [markdown]
# # 04q_period_points  (a shadow: our points per Scoring Period against Fantrax's team scores)
#
# **Purpose:** Fantrax's published API gives a team's score and no player's
# points, so Period Scoring stands still at the last period the retired
# logged-in pull wrote (#522). This step works each rostered player's points
# per Scoring Period out from nflverse counts and the league's own rules
# (`etl_scoring`, the functions `02i` scores with), adds up each team's
# Starters and compares the sum with `fpts_for` of `fact_matchup`. It writes no
# table and makes no call to Fantrax; it prints `[shadow]` count lines, which
# the pipeline carries into its run log and notice.
#
# **The question:** how close do our points come to Fantrax's team scores,
# period by period, at each player's own position and at the position his row
# of the saved `getTeamRosters` reply gives him? Fantrax pays a Starter by the
# slot he fills; the roster state stores no slot, so the reply's `position`
# is the one place it might be.
#
# **Which periods:** the season `fact_roster_state` holds, each regular-season
# period with rows in both `fact_roster_state` and `fact_matchup`. The playoff
# periods hold none of them and are named as not compared.
#
# **Own position:** every player is paid as `02i` pays him: his position from
# `fact_scored_player_season`, else the crosswalk's, a two-sided player by the
# first listed position that pays a category.
#
# **Reply position:** where `04r` saved the reply of a period in this run
# (`data/raw/`), the `position` in a Starter's row is the lineup slot he fills.
# A shared slot (`etl_scoring.SHARED_SLOTS`: ID, RWT, SFX) is paid as Fantrax
# pays it, at LB, WR and WR; any other code maps through `dim_position` to one of
# the league's seven positions. The Starter is paid by that position first, then
# the positions of his Fantrax list in order, so a two-sided player keeps both
# sides. A code that does not map, and a Starter with no row in the reply, is
# counted and paid at his own position. "Differs from own position" counts a
# Starter only where the slot pays other points than his own position does. A
# period with no saved reply says so. The Starters per code print on lines of
# their own, whole.
#
# **Period Scoring:** for the periods `fact_period_scoring` holds, each row is
# compared with our own-position points by `02i`'s bar (`inside`).
#
# **Counts only:** no line holds a team key, a scorer id or a name, and an
# error prints its type alone while the step exits 0.
#
# **Run:**  python notebooks/04q_period_points.py   (no login, no write)

# %%
import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_helpers as etl
from etl_checks import POINTS_TOLERANCE
from etl_helpers import CFG as FX_CFG, read_table, table_exists
from etl_scoring import (LEAGUE_POSITIONS, SHARED_SLOTS, check_columns, column_map,
                         fantrax_position_lists, fantrax_positions, mapped_columns, rule_points, score,
                         scored_weeks, stamped_weeks, to_players)

sh = importlib.import_module("02i_nflverse_scored_history")
rs = importlib.import_module("04r_fantrax_roster_state")

STARTER = rs.ROSTER_SLOT["ACTIVE"]
LINE_MAX = 200
ONE_POINT, TWO_PERCENT = 1.0, 0.02
EPS = 1e-9
NO_ROW = "(no row)"
NO_POSITION = "(none)"
OTHER_CODE = "(other)"
EMPTY_CODE = "(empty)"
CODE_PATTERN = re.compile(r"[A-Za-z0-9,/_-]{1,12}")


# %%
def shadow(text: str) -> str:
    """One `[shadow]` line, at most LINE_MAX characters."""
    out = f"[shadow] {text}"
    return out if len(out) <= LINE_MAX else out[:LINE_MAX - 3] + "..."


def spans(periods) -> str:
    """Period numbers as runs: 1 to 12, or 1 to 3, 5."""
    nums = sorted({int(p) for p in periods})
    runs, start = [], None
    for i, n in enumerate(nums):
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            runs.append((start, prev)); start = prev = n
        if i == len(nums) - 1:
            runs.append((start, prev))
    return ", ".join(str(a) if a == b else f"{a} to {b}" for a, b in runs)


def periods_to_compare(season_periods: pd.DataFrame, state: pd.DataFrame, matchup: pd.DataFrame,
                       season_id: str) -> list[int]:
    """The regular-season periods of `season_periods` with rows in both
    fact_roster_state and fact_matchup for `season_id`."""
    regular = set(season_periods.loc[~season_periods["is_playoff"], "period"].astype(int))
    has_state = set(state.loc[state["season_id"] == season_id, "period"].astype(int))
    has_score = set(matchup.loc[matchup["season_id"] == season_id, "period"].astype(int))
    return sorted(regular & has_state & has_score)


def bar_counts(ours: pd.Series, theirs: pd.Series) -> dict[str, int]:
    """Teams compared and the teams within 0.01, within 1 point and within 2
    percent of the team score. A team with no score is not compared and is
    inside no bar."""
    known = theirs.notna()
    gap = (ours - theirs)[known].abs()
    return {"compared": int(known.sum()),
            "cent": int((gap <= POINTS_TOLERANCE + EPS).sum()),
            "point": int((gap <= ONE_POINT + EPS).sum()),
            "percent": int((gap <= TWO_PERCENT * theirs[known].abs() + EPS).sum())}


def bars_text(b: dict[str, int]) -> str:
    return f"within 0.01 {b['cent']}, 1 point {b['point']}, 2 percent {b['percent']}"


def period_line(period: int, own: dict[str, int], reply: dict[str, int] | None, no_gsis: int) -> str:
    reply_text = "no saved reply" if reply is None else bars_text(reply)
    return shadow(f"period {period}: {own['compared']} teams compared; own position {bars_text(own)}; "
                  f"reply position {reply_text}; Starters with no gsis_id {no_gsis}")


# %%
def starter_rows(state: pd.DataFrame, season_id: str, periods, scorer_gsis: pd.Series) -> pd.DataFrame:
    """The Starters of `periods`: period, team_key, scorer_id and gsis_id
    (empty where the crosswalk gives none)."""
    rows = state[(state["season_id"] == season_id) & state["period"].isin(periods)
                 & (state["roster_slot"] == STARTER)]
    out = rows[["period", "team_key", "scorer_id"]].copy().reset_index(drop=True)
    out["period"] = out["period"].astype("int64")
    out["gsis_id"] = out["scorer_id"].map(scorer_gsis)
    return out


def position_map(gsis_ids, player_positions: pd.Series, fantrax_pos: pd.Series) -> pd.Series:
    """gsis_id -> the position `02i` pays the player at: the scored history's,
    else the crosswalk's (as `scored_weeks` takes it)."""
    ids = pd.Index(pd.unique(pd.Series(list(gsis_ids), dtype="object").dropna()))
    return player_positions.reindex(ids).astype("object").fillna(fantrax_pos.reindex(ids).astype("object"))


def clean_code(code) -> str:
    """A reply's `position` code as printed: a short code of letters, digits
    and `, / _ -`, else `(other)`, so a line never carries free text from the
    reply. An empty or non-text code is `(empty)`, which is not a Starter
    missing from the reply (`(no row)`)."""
    if not isinstance(code, str) or not code.strip():
        return EMPTY_CODE
    code = code.strip()
    return code if CODE_PATTERN.fullmatch(code) else OTHER_CODE


def read_replies(raw_dir, year: int, periods, teams: pd.DataFrame, season_id: str) -> pd.DataFrame:
    """The roster replies `04r` saved for `periods`: period, team_key,
    scorer_id and the reply's `position` code. A period with no saved reply,
    or one stamped with another season or echoing another period, is
    left out."""
    key_of = dict(zip(teams["fantrax_team_id"], teams["team_key"]))
    recs = []
    for period in periods:
        path = Path(raw_dir) / rs.RAW_NAME.format(year=year, period=int(period))
        if not path.exists():
            continue
        body = json.loads(path.read_text(encoding="utf-8"))
        try:
            echoed = int(body.get("period"))
        except (TypeError, ValueError):
            continue
        if body.get("season_id") not in (None, season_id) or echoed != int(period):
            continue
        for team_id, roster in (body.get("rosters") or {}).items():
            for item in (roster or {}).get("rosterItems") or []:
                recs.append((int(period), key_of.get(team_id), item.get("id"), clean_code(item.get("position"))))
    out = pd.DataFrame.from_records(recs, columns=["period", "team_key", "scorer_id", "code"])
    out = out.dropna(subset=["team_key", "scorer_id"]).drop_duplicates(["period", "team_key", "scorer_id"])
    return out.astype({"period": "int64"})


def attach_reply(starters: pd.DataFrame, replies: pd.DataFrame, lookup: pd.Series) -> pd.DataFrame:
    """`starters` with `has_reply` (a reply is saved for the period), `code`
    (the reply's code, `(no row)` where the Starter has no row in a saved
    reply) and `reply_pos` (the position that pays the Starter: the shared
    slot's position first, else the league position the code maps to through
    dim_position, else empty)."""
    out = starters.merge(replies, on=["period", "team_key", "scorer_id"], how="left")
    out["has_reply"] = out["period"].isin(set(replies["period"]))
    out["code"] = out["code"].where(out["code"].notna() | ~out["has_reply"], NO_ROW)
    mapped = out["code"].map(lookup)
    mapped = mapped.where(mapped.isin(LEAGUE_POSITIONS))
    slot = out["code"].map(SHARED_SLOTS)
    out["reply_pos"] = slot.where(slot.notna(), mapped).astype("object")
    return out


def pay_tuple(reply_pos: str, listed) -> tuple[str, ...]:
    """The positions that pay a Starter of the reply half, in order: the reply
    position, then the league positions of his Fantrax list, each once."""
    return tuple(dict.fromkeys([reply_pos, *(p for p in listed if p in LEAGUE_POSITIONS)]))


def pay_alike(points: pd.Series):
    """`alike(a, b)`: positions `a` and `b` carry the same points in every
    category of `points` (per (category_id, position)). A position the rules
    lack is alike to itself alone."""
    table = points.unstack("position").fillna(0.0)

    def alike(a, b) -> bool:
        if a == b:
            return True
        if a not in table.columns or b not in table.columns:
            return False
        return bool(((table[a] - table[b]).abs() < EPS).all())
    return alike


def points_at(counts: pd.DataFrame, wanted: pd.DataFrame, colmap: dict[str, list[str]],
              points: pd.Series, lists: pd.Series | None = None) -> pd.Series:
    """Points per (gsis_id, period, position), each player paid by `pay_tuple`
    of that position and his Fantrax list in `lists` (gsis_id -> positions;
    none given means the position alone). `counts` is nflverse counts per
    player and period; `wanted` holds the (gsis_id, period, position) triples
    to score."""
    triples = wanted.drop_duplicates()
    frame = counts.merge(triples, on=["gsis_id", "period"])
    listed = frame["gsis_id"].map(lists) if lists is not None and len(lists) else pd.Series(None, index=frame.index)
    frame["pay"] = [pay_tuple(p, lst if isinstance(lst, tuple) else ()) for p, lst in zip(frame["position"], listed)]
    long = score(frame, ["gsis_id", "period"], colmap, points)
    return long.groupby(["gsis_id", "period", "position"])["points"].sum()


def starter_points(starters: pd.DataFrame, ours: pd.Series, at_reply: pd.Series,
                   own_pos: pd.Series, alike=None) -> pd.DataFrame:
    """`starters` with `own` (his points at the position `02i` pays him: 0 for
    a Starter with no gsis_id or no points), `reply` (at the reply position
    where it is mapped, else `own`), `differs` (the reply position is mapped
    and pays other points than his own known position, by `alike(a, b)`; the
    default is the same position) and `own_unknown` (it is mapped and he has no
    known own position, so there is nothing to differ from)."""
    alike = alike or (lambda a, b: a == b)
    out = starters.copy()
    by_player = pd.MultiIndex.from_arrays([out["gsis_id"], out["period"]])
    out["own"] = ours.reindex(by_player).fillna(0.0).to_numpy()
    mapped = out["reply_pos"].notna()
    by_slot = pd.MultiIndex.from_arrays([out["gsis_id"], out["period"], out["reply_pos"]])
    paid = at_reply.reindex(by_slot).fillna(0.0).to_numpy()
    out["reply"] = pd.Series(paid, index=out.index).where(mapped, out["own"])
    own = own_pos.reindex(out.index)
    out["own_unknown"] = mapped & own.isna()
    known = mapped & own.notna()
    unlike = pd.Series([not alike(r, o) for r, o in zip(out["reply_pos"], own)], index=out.index)
    out["differs"] = known & unlike
    return out


def team_lines(starters: pd.DataFrame, matchup: pd.DataFrame, season_id: str) -> list[str]:
    """One line per period of `starters`: teams compared with `fpts_for` and
    the bars, at the own position and at the reply position."""
    sums = starters.groupby(["period", "team_key"])[["own", "reply"]].sum().reset_index()
    score_rows = matchup[(matchup["season_id"] == season_id)
                         & matchup["period"].isin(set(starters["period"]))]
    both = score_rows[["period", "team_key", "fpts_for"]].merge(sums, on=["period", "team_key"], how="left")
    both[["own", "reply"]] = both[["own", "reply"]].fillna(0.0)
    has_reply = starters.groupby("period")["has_reply"].first()
    no_gsis = starters[starters["gsis_id"].isna()].groupby("period").size()
    lines = []
    for period, part in both.groupby("period", sort=True):
        reply = bar_counts(part["reply"], part["fpts_for"]) if has_reply.get(period, False) else None
        lines.append(period_line(int(period), bar_counts(part["own"], part["fpts_for"]), reply,
                                 int(no_gsis.get(period, 0))))
    return lines


def reply_line(starters: pd.DataFrame) -> str:
    """The Starters of the periods with a saved reply: how many differ from
    their own known position (the slot pays other points), how many have no
    known own position, and how many codes did not map. The codes are in
    `codes_lines`."""
    got = starters[starters["has_reply"]]
    if got.empty:
        return shadow("no roster reply is saved for the periods compared: reply position not compared")
    return shadow(f"replies read, periods {spans(got['period'])}: {len(got)} Starters; "
                  f"differ from own position {int(got['differs'].sum())}; "
                  f"own position unknown {int(got['own_unknown'].sum())}; "
                  f"code not mapped {int(got['reply_pos'].isna().sum())}")


def codes_lines(starters: pd.DataFrame) -> list[str]:
    """The Starters per code of the periods with a saved reply, all of them:
    one line when they fit under LINE_MAX, else as many as it takes, so the
    cut never takes a code. No line when no reply is saved."""
    got = starters[starters["has_reply"]]
    if got.empty:
        return []
    head = f"[shadow] Starters by code, periods {spans(got['period'])}: "
    lines, current = [], []
    for code, n in sorted(Counter(got["code"]).items()):
        entry = f"{code} {n}"
        if current and len(head) + len(", ".join([*current, entry])) > LINE_MAX:
            lines.append(shadow(head[len("[shadow] "):] + ", ".join(current)))
            current = []
        current.append(entry)
    lines.append(shadow(head[len("[shadow] "):] + ", ".join(current)))
    return lines


def scoring_line(scoring: pd.DataFrame, ours: pd.Series, scorer_gsis: pd.Series, own_pos: pd.Series) -> str:
    """Each row of Period Scoring against our own-position points, by 02i's
    bar: rows compared, rows inside, those outside by position."""
    rows = scoring[["period", "scorer_id", "fpts"]].copy()
    rows["gsis_id"] = rows["scorer_id"].map(scorer_gsis)
    no_gsis = int(rows["gsis_id"].isna().sum())
    rows = rows.dropna(subset=["gsis_id"])
    by_player = pd.MultiIndex.from_arrays([rows["gsis_id"], rows["period"]])
    mine = pd.Series(ours.reindex(by_player).fillna(0.0).to_numpy(), index=rows.index)
    passed = sh.inside(mine, rows["fpts"])
    position = rows["gsis_id"].map(own_pos).fillna(NO_POSITION)
    outside = Counter(position[~passed])
    where = ", ".join(f"{p} {n}" for p, n in sorted(outside.items())) or "none"
    return shadow(f"Period Scoring, periods {spans(scoring['period'])}: {len(rows)} player rows compared, "
                  f"{int(passed.sum())} inside the bar, {len(rows) - int(passed.sum())} outside "
                  f"(by position: {where}); {no_gsis} rows with no gsis_id")


def playoff_line(season_periods: pd.DataFrame) -> str:
    playoff = season_periods.loc[season_periods["is_playoff"], "period"]
    if playoff.empty:
        return shadow("no playoff period in dim_scoring_period, none to leave out")
    return shadow(f"playoff periods {spans(playoff)} not compared (no Roster State, team score or Period Scoring)")


# %%
def load_weeks(nfl_year: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """nflverse week stats and the schedule of one season, as pandas."""
    import nflreadpy as nfl

    try:
        weeks = nfl.load_player_stats(seasons=[nfl_year], summary_level="week").to_pandas()
        schedule = nfl.load_schedules(seasons=[nfl_year]).to_pandas()
    except Exception as exc:
        raise RuntimeError(f"nflverse week stats or schedule for {nfl_year} could not be loaded") from exc
    if weeks.empty:
        raise RuntimeError(f"nflverse returned no week rows for {nfl_year}")
    return weeks, schedule


def stored(name: str) -> pd.DataFrame:
    """A stored table, or an empty frame where it is not there."""
    return read_table(name) if table_exists(name) else pd.DataFrame()


def run(weeks_loader=load_weeks, raw_dir=None) -> list[str]:
    """The step's lines. `weeks_loader(nfl_year)` gives the nflverse week
    stats and the schedule."""
    state, matchup = stored("fact_roster_state"), stored("fact_matchup")
    periods_all = read_table("dim_scoring_period")
    seasons = sorted(state["season_id"].unique()) if len(state) else []
    season_id = str(seasons[-1]) if seasons else None
    season_periods = periods_all[periods_all["season_id"] == season_id] if season_id else periods_all.iloc[0:0]
    compare = (periods_to_compare(season_periods, state, matchup, season_id)
               if season_id and len(matchup) else [])
    if not compare:
        return [shadow("period points: no regular-season period has rows in both fact_roster_state "
                       "and fact_matchup, nothing compared")]
    nfl_year = sh.nfl_season(season_id)

    categories = read_table("dim_scoring_category")
    _, points = rule_points(read_table("dim_fantrax_scoring_rule"), categories)
    colmap, _ = column_map(categories, points)
    players, crosswalk = read_table("dim_nfl_players"), read_table("dim_fantrax_crosswalk")
    lookup = read_table("dim_position").drop_duplicates("position_raw").set_index("position_raw")["position_group"]
    links = read_table(etl.GSIS_LINK_TABLE) if etl.table_exists(etl.GSIS_LINK_TABLE) else pd.DataFrame()
    known = set(players["gsis_id"].dropna())
    lists = fantrax_position_lists(crosswalk, lookup, links)
    fantrax_pos = fantrax_positions(lists)
    scored = stored("fact_scored_player_season")
    player_positions = (scored[scored["season"] == nfl_year].set_index("gsis_id")["position"]
                        if len(scored) else pd.Series(dtype="object"))

    xw = crosswalk.dropna(subset=["gsis_id"]).drop_duplicates("scorer_id").set_index("scorer_id")["gsis_id"]
    scorer_gsis = pd.Series(etl.current_gsis(xw.astype(str), links).to_numpy(), index=xw.index)

    scoring = stored("fact_period_scoring")
    scoring = scoring[scoring["season_id"] == season_id] if len(scoring) else scoring
    held = sorted(set(scoring["period"].astype(int)) & set(season_periods.loc[~season_periods["is_playoff"], "period"])
                  ) if len(scoring) else []
    keep = sorted(set(compare) | set(held))

    weeks, schedule = weeks_loader(nfl_year)
    check_columns(weeks, colmap, "week stats")
    stamped = stamped_weeks(weeks, schedule, season_periods)
    ours_rows = scored_weeks(stamped, keep, colmap, points, links, known, player_positions, fantrax_pos, lists)
    ours = ours_rows.groupby(["gsis_id", "period"])["points"].sum()

    starters = starter_rows(state, season_id, compare, scorer_gsis)
    teams = read_table("dim_fantasy_teams")
    replies = read_replies(raw_dir if raw_dir is not None else FX_CFG.raw_dir, nfl_year, compare, teams, season_id)
    starters = attach_reply(starters, replies, lookup)
    all_ids = set(ours.index.get_level_values("gsis_id")) | set(scorer_gsis.dropna()) | set(starters["gsis_id"].dropna())
    pos_of = position_map(all_ids, player_positions, fantrax_pos)
    own_pos = starters["gsis_id"].map(pos_of)
    counts, _ = to_players(stamped[stamped["period"].isin(compare)], ["gsis_id", "period"],
                           mapped_columns(colmap), links, known)
    wanted = starters.loc[starters["reply_pos"].notna() & starters["gsis_id"].notna(), ["gsis_id", "period"]]
    wanted = wanted.assign(position=starters.loc[wanted.index, "reply_pos"])
    at_reply = points_at(counts, wanted, colmap, points, lists)
    starters = starter_points(starters, ours, at_reply, own_pos, pay_alike(points))

    lines = team_lines(starters, matchup, season_id)
    if len(scoring) and held:
        lines.append(scoring_line(scoring[scoring["period"].isin(held)], ours, scorer_gsis, pos_of))
    lines += [reply_line(starters), *codes_lines(starters), playoff_line(season_periods)]
    return lines


def main() -> int:
    try:
        for text in run():
            print(text)
    except Exception as exc:
        print(shadow(f"period points failed, nothing compared ({type(exc).__name__})"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
