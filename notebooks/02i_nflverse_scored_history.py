# %% [markdown]
# # 02i_nflverse_scored_history  (nflverse counts scored with Fantrax's rules)
#
# **Purpose:** the scored history of the MouseRatPresents Baseline (#473 brief
# 4, ADR-0023). Each player's regular-season counts from nflverse
# (`load_player_stats`, `reg` level), for the 15 most recent full seasons plus
# the current one, scored with the league's own rules: the newest season of
# `dim_fantrax_scoring_rule`, the player's league position, and the nflverse
# columns `dim_scoring_category` maps to each Scoring Category.
# `rules_season_id` records which rules scored a row.
#
# **No Chain yet; filled from #1125 on.** Both tables are declared and published
# with no rows. The Daily Run does not start this step until #1125 gives them
# the `baseline` Chain, which fills them with the window below.
#
# **`fact_scored_season_stat`**, grain `(gsis_id, season, category_id)`: the
# count and its points. A row only where the count is not 0; a counted stat
# that pays 0 keeps its row, with 0 points. A category with no nflverse
# column scores 0 and has no row; each run names it. A player listed at more
# than one position is paid, in each category, the points of the first listed
# position that pays it (points not 0), else 0: a WR,DB is paid on both
# sides, as Fantrax does.
#
# **`fact_scored_player_season`**, grain `(gsis_id, season)`: games, the
# league position and where it came from, and the rules season. Position is
# the crosswalk's Fantrax position (the first listed one), else nflverse's,
# both through `dim_position`; a player with no league position (OL, K, P)
# has no rules row and is left out, counted. Games are the regular-season
# games with a snap from 2013 on (`load_snap_counts`; nflverse's file for 2012
# is empty), stats rows before (#473 Q7, the year put right on #1056); a player-season with stats rows and no mapped snap game takes
# its stats-row count.
#
# **Fails by name** on a mapped nflverse column the frame lacks, and on a
# rules category `dim_scoring_category` has no row for.
#
# **The drift check**, after scoring and before any write: our points
# against Fantrax's stored figures. 2025: season totals against
# `fact_fantrax_adp` (season 2025, week YTD, 8 games or more), printed only:
# it cannot fail the step, because every season is scored under today's
# rules (the owner's answer, #473 issuecomment-7244229278). Each season
# `fact_period_scoring` holds: points per closed Scoring Period it holds,
# nflverse week rows stamped to a period. Fantrax's figure is one per scorer
# and period, never a sum over teams: a player rostered in both Conferences
# has two rows; where they disagree (a Starter paid a shared slot's points),
# the higher, his own position's figure, is compared. A third row fails the
# step where the season is gated (below). A player passes when the gap is at most 0.5 points plus 2 percent of
# Fantrax's figure; the step fails when fewer than 95 percent pass, or when a
# Fantrax position's summed points differ by more than 1 percent (the owner,
# 2026-12-28, "Tighter limit"; ADR-0023 decision 3). The share inside the old
# bar (1 point plus 5 percent) and the exact share print beside it, then how
# the misses miss, the stored rows per player and period, and the NFL weeks
# each period holds. **The check gates only the league season whose id is the
# newest in `dim_fantrax_scoring_rule`**: an older season is scored under
# other rules, and for some players at another position, than Fantrax paid it
# with, so it is printed and fails nothing. A run that gates nothing says that
# the drift was not checked. Printed only, per league season
# `fact_period_scoring` holds: our points from period 1 to its last period
# against the `fact_fantrax_adp` row of that season whose `week` is that
# period's number (Fantrax pays each player at his own position there, and
# the table holds free agents too), one line per position and one in all.
#
# **Tackles:** Fantrax pays a tackle with an assist as a solo tackle (#1056, the
# planner's ruling: in 107 of 111 player-periods the whole gap in defense
# points was that), so `dim_scoring_category` maps Tackles - Solo to
# `def_tackles_solo+def_tackles_with_assist`.
#
# **Every run scores the whole window** (decision 4: the 15 most recent full
# seasons plus the current one; 17 seconds from nothing) and compares each
# table with the stored one. A table is written whole (mode replace) only when
# it differs, the stat table first; a second run writes nothing. So a changed
# rule, map line or category, a player Fantrax lists at another position (his
# whole history is scored at the position listed today, decision 6), a
# correction by nflverse in a past season and a season that has left the window
# all come through by themselves. A season with no rows from nflverse fails
# the step by name and writes nothing, so a failed download never takes a
# season out; only the newest may be missing, and only while the stored tables
# hold no row of it (from the league's rollover to nflverse's first week). The
# same holds for the snap counts: a past season from 2013 on with stats rows
# and no regular-season snap row fails by name, since every player of it would
# take his stats-row count as `games`; the newest may have none yet and says so.
#
# **Run:**  python notebooks/02i_nflverse_scored_history.py   (no login; after 01e, 04p and 01h)

# %%
import sys
from pathlib import Path

import numpy as np
import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_helpers as etl
from etl_helpers import read_table, stamp_period, write_table

STAT_TABLE = "fact_scored_season_stat"
PLAYER_TABLE = "fact_scored_player_season"
SEASONS_BACK = 15         # full seasons before the current one
SNAPS_FROM = 2013         # nflverse's snap file for 2012 is empty; earlier seasons count stats rows
REGULAR = "REG"
LEAGUE_POSITIONS = ("QB", "RB", "WR", "TE", "DL", "LB", "DB")
SNAP_COLUMNS = ["offense_snaps", "defense_snaps", "st_snaps"]
NO_GROUP = "(no points)"

STAT_KEY = ["gsis_id", "season", "category_id"]
STAT_DTYPES = {"gsis_id": "str", "season": "int64", "category_id": "str",
               "stat_count": "float64", "points": "float64"}
PLAYER_KEY = ["gsis_id", "season"]
PLAYER_DTYPES = {"gsis_id": "str", "season": "int64", "games": "int64", "position": "str",
                 "position_source": "str", "rules_season_id": "str"}

YTD_SEASON = 2025         # Fantrax's 2025 actuals in this league's scoring (04a YTD_SEASON_CODES)
YTD_WEEK = "YTD"
YTD_MIN_GAMES = 8
EXACT = 0.05              # the exact share: within this many points
BAR_POINTS, BAR_PCT, BAR_SHARE, BAR_POSITION = 0.5, 0.02, 0.95, 0.01   # the owner's bar, 2026-12-28
OLD_POINTS, OLD_PCT = 1.0, 0.05               # the first bar (2026-11-09): its share is printed only
HALF, EQUAL = (0.4, 0.6), (0.9, 1.1)          # ratio bands of a miss, ours over Fantrax's
ROW_AGREE = 0.01          # a scorer's two rows (one per Conference) agree within this
MAX_ROWS = 2              # rows per scorer and period: one per Conference
UNIT_COLUMNS = {"Offense": "fpts_offense", "Defense": "fpts_defense",
                "Special Teams": "fpts_special_teams"}


class DriftError(RuntimeError):
    """Our points miss Fantrax's past the fixed threshold."""


# %%
def current_season(periods: pd.DataFrame) -> int:
    """The NFL season of the newest league season on dim_scoring_period;
    `season_id` reads `2026-2027`, and the NFL season is its first year."""
    return nfl_season(periods["season_id"].max())


def nfl_season(season_id: str) -> int:
    return int(str(season_id)[:4])


def mapped_columns(colmap: dict[str, list[str]]) -> list[str]:
    return sorted({c for cols in colmap.values() for c in cols})


def rule_points(rules: pd.DataFrame, categories: pd.DataFrame) -> tuple[str, pd.Series]:
    """The newest rules season and its points per (category_id, position).
    Raises naming every rules category dim_scoring_category has no row for."""
    season_id = str(rules["season_id"].max())
    newest = rules[rules["season_id"] == season_id]
    missing = sorted(set(newest["category_id"]) - set(categories["category_id"]))
    if missing:
        raise ValueError(f"{len(missing)} rules category id(s) have no dim_scoring_category row: "
                         f"{missing} -- add a row in 01h")
    return season_id, newest.set_index(["category_id", "position"])["points"].astype(float)


def column_map(categories: pd.DataFrame, points: pd.Series) -> tuple[dict[str, list[str]], list[str]]:
    """category_id -> the nflverse columns whose sum is its count, for the
    categories the rules score; and the scored categories with no column,
    which score 0."""
    scored = set(points.index.get_level_values("category_id"))
    colmap, unmapped = {}, []
    for row in categories[categories["category_id"].isin(scored)].itertuples():
        cols = row.nflverse_columns
        if isinstance(cols, str) and cols.strip():
            colmap[row.category_id] = [c.strip() for c in cols.split("+")]
        else:
            unmapped.append(row.category_id)
    return colmap, sorted(unmapped)


def check_columns(frame: pd.DataFrame, colmap: dict[str, list[str]], what: str) -> list[str]:
    """The mapped columns, each found in `frame`. Raises naming every mapped
    column the frame lacks."""
    wanted = mapped_columns(colmap)
    missing = [c for c in wanted if c not in frame.columns]
    if missing:
        raise ValueError(f"{len(missing)} mapped nflverse column(s) missing from the {what} frame: "
                         f"{missing} -- fix the map in dim_scoring_category (01h)")
    return wanted


# %%
def to_players(stats: pd.DataFrame, keys: list[str], cols: list[str], links: pd.DataFrame,
               known: set) -> tuple[pd.DataFrame, int]:
    """nflverse stat rows summed per `keys`, each id moved to its newest
    (`dim_gsis_link`). Rows with no player id are dropped; ids
    dim_nfl_players lacks are dropped and their count returned."""
    df = stats[stats["player_id"].notna()].copy()
    df["gsis_id"] = etl.current_gsis(df["player_id"].astype(str), links)
    unknown = ~df["gsis_id"].isin(known)
    dropped = int(df.loc[unknown, "gsis_id"].nunique())
    df = df[~unknown]
    df[cols] = df[cols].fillna(0)
    return df.groupby(keys, as_index=False)[cols].sum(), dropped


def fantrax_position_lists(crosswalk: pd.DataFrame, lookup: pd.Series, links: pd.DataFrame) -> pd.Series:
    """gsis_id -> the league positions of the crosswalk's `position_raw`, in
    listed order, through dim_position, each once. The first is the player's
    position; the others are kept only where the first is a league position
    and they are too. A gsis_id with several scorer ids takes the first by
    scorer_id; one whose first listed position dim_position lacks has no
    list."""
    xw = crosswalk.dropna(subset=["gsis_id", "position_raw"]).copy()
    xw["gsis_id"] = etl.current_gsis(xw["gsis_id"].astype(str), links)
    xw = xw.sort_values("scorer_id").drop_duplicates("gsis_id")
    out = {}
    for gsis_id, raw in zip(xw["gsis_id"], xw["position_raw"]):
        mapped = [lookup.get(token.strip()) for token in str(raw).split(",")]
        first = mapped[0]
        if first is None or pd.isna(first):
            continue
        rest = [m for m in mapped[1:] if m in LEAGUE_POSITIONS] if first in LEAGUE_POSITIONS else []
        out[gsis_id] = tuple(dict.fromkeys([first, *rest]))
    return pd.Series(out, dtype="object")


def fantrax_positions(lists: pd.Series) -> pd.Series:
    """gsis_id -> league position: the first of each list."""
    return pd.Series([t[0] for t in lists], index=lists.index, dtype="object")


def pay_lists(gsis_ids: pd.Series, positions: pd.Series, lists: pd.Series) -> pd.Series:
    """The positions that pay each row, in order: the Fantrax list when its
    first is the row's position, else the position alone."""
    listed = gsis_ids.map(lists) if len(lists) else pd.Series(None, index=gsis_ids.index, dtype="object")
    return pd.Series([lst if isinstance(lst, tuple) and lst[0] == pos else (pos,)
                      for lst, pos in zip(listed, positions)], index=positions.index, dtype="object")


def effective_points(points: pd.Series, categories, pays) -> tuple[np.ndarray, list]:
    """Points per unit for each (category, paying positions): the points of
    the first listed position whose points are not 0, else 0. A position the
    rules lack is NaN, returned with the pairs asked for in vain."""
    table = points.to_dict()
    memo, missing = {}, set()
    out = np.empty(len(categories), dtype="float64")
    for i, key in enumerate(zip(categories, pays)):
        value = memo.get(key)
        if value is None:
            value = 0.0
            for pos in key[1]:
                got = table.get((key[0], pos))
                if got is None:
                    missing.add((key[0], pos))
                    value = np.nan
                    break
                if got != 0:
                    value = got
                    break
            memo[key] = value
        out[i] = value
    return out, sorted(missing)


def assign_positions(players: pd.DataFrame, fantrax: pd.Series,
                     lookup: pd.Series) -> tuple[pd.DataFrame, dict[str, int], dict[str, int]]:
    """`players` (gsis_id, season, nflverse `position`) with the league
    position and its source. Returns the rows with a league position, the
    raw nflverse values dim_position lacks (counted), and the player-seasons
    left out for want of a league position, by group."""
    out = players.copy()
    nfl = out["position"].map(lookup)
    ft = out["gsis_id"].map(fantrax)
    unknown = out.loc[ft.isna() & nfl.isna(), "position"].fillna("(none)").value_counts().to_dict()
    out["position_source"] = np.where(ft.notna(), "fantrax", "nflverse")
    out["position"] = ft.fillna(nfl)
    off = ~out["position"].isin(LEAGUE_POSITIONS)
    left = out.loc[off, "position"].fillna("(none)").value_counts().to_dict()
    return out[~off], {k: int(v) for k, v in unknown.items()}, {k: int(v) for k, v in left.items()}


def season_games(stats: pd.DataFrame, snaps: pd.DataFrame, pfr: dict,
                 links: pd.DataFrame) -> tuple[pd.Series, int]:
    """Games per (gsis_id, season): snaps above 0 from 2013, the stats-row
    count before. From 2013 a player-season with no mapped snap game takes
    its stats-row count; how many did is returned."""
    stat = stats.set_index(PLAYER_KEY)["games"]
    if snaps.empty:
        snap = pd.Series(dtype="int64")
    else:
        reg = snaps[(snaps["game_type"] == REGULAR) & (snaps["season"] >= SNAPS_FROM)]
        taken = reg[reg[SNAP_COLUMNS].fillna(0).sum(axis=1) > 0].copy()
        taken["gsis_id"] = etl.current_gsis(taken["pfr_player_id"].map(pfr), links)
        taken = taken.dropna(subset=["gsis_id"]).drop_duplicates(["gsis_id", "game_id"])
        snap = taken.groupby(PLAYER_KEY).size()
    seasons = stat.index.get_level_values("season")
    from_snaps = pd.Series(seasons >= SNAPS_FROM, index=stat.index)
    snap_games = snap.reindex(stat.index)
    fallback = int((from_snaps & snap_games.isna()).sum())
    games = stat.where(~from_snaps | snap_games.isna(), snap_games)
    return games.fillna(0).astype("int64"), fallback


def score(frame: pd.DataFrame, keys: list[str], colmap: dict[str, list[str]],
          points: pd.Series) -> pd.DataFrame:
    """Long rows, one per `keys` and category where the count is not 0, with
    `stat_count` and `points` (count times the rules' points, which are those
    of the first position in the row's `pay` tuple that pays the category,
    else 0). A counted stat that pays 0 keeps its row."""
    parts = []
    for cat, cols in colmap.items():
        count = frame[cols].fillna(0).sum(axis=1).astype(float)
        part = frame[keys + ["position", "pay"]].assign(category_id=cat, stat_count=count)
        parts.append(part[part["stat_count"] != 0])
    long = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(
        columns=keys + ["position", "pay", "category_id", "stat_count"])
    rate, missing = effective_points(points, long["category_id"].to_numpy(), long["pay"].to_numpy())
    if missing:
        raise ValueError(f"no rules points for {len(missing)} (category, position) pair(s): {missing[:5]}")
    long["points"] = long["stat_count"] * rate
    return long.drop(columns="pay")


def build_history(stats: pd.DataFrame, snaps: pd.DataFrame, players: pd.DataFrame,
                  crosswalk: pd.DataFrame, positions: pd.DataFrame, colmap: dict[str, list[str]],
                  points: pd.DataFrame, rules_season_id: str,
                  links: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """The two tables for the seasons in `stats` (a `reg` frame)."""
    cols = mapped_columns(colmap)
    known = set(players["gsis_id"].dropna())
    frame = stats.copy()
    frame["games"] = frame["games"].fillna(0)
    agg, dropped = to_players(frame, PLAYER_KEY, cols + ["games"], links, known)
    pos = (frame[frame["player_id"].notna()]
           .assign(gsis_id=lambda d: etl.current_gsis(d["player_id"].astype(str), links))
           .dropna(subset=["position"]).drop_duplicates(PLAYER_KEY)[PLAYER_KEY + ["position"]])
    agg = agg.merge(pos, on=PLAYER_KEY, how="left")
    lookup = positions.drop_duplicates("position_raw").set_index("position_raw")["position_group"]
    lists = fantrax_position_lists(crosswalk, lookup, links)
    agg, unknown, left = assign_positions(agg, fantrax_positions(lists), lookup)
    agg["pay"] = pay_lists(agg["gsis_id"], agg["position"], lists)
    games, fallback = season_games(agg, snaps, etl.pfr_to_gsis_map(players), links)
    stat_rows = score(agg, PLAYER_KEY, colmap, points)
    player_rows = agg[PLAYER_KEY + ["position", "position_source"]].copy()
    player_rows = player_rows.merge(games.rename("games").reset_index(), on=PLAYER_KEY, how="left")
    player_rows["rules_season_id"] = rules_season_id
    stat_df = stat_rows[list(STAT_DTYPES)].astype(STAT_DTYPES).sort_values(STAT_KEY).reset_index(drop=True)
    player_df = (player_rows[list(PLAYER_DTYPES)].astype(PLAYER_DTYPES)
                 .sort_values(PLAYER_KEY).reset_index(drop=True))
    for name, df, key in ((STAT_TABLE, stat_df, STAT_KEY), (PLAYER_TABLE, player_df, PLAYER_KEY)):
        dupes = int(df.duplicated(key).sum())
        if dupes:
            raise ValueError(f"{dupes} {name} rows repeat the key {key}")
    orphan = ~pd.MultiIndex.from_frame(stat_df[PLAYER_KEY]).isin(
        pd.MultiIndex.from_frame(player_df[PLAYER_KEY]))
    if orphan.any():
        raise ValueError(f"{int(orphan.sum())} {STAT_TABLE} rows have no {PLAYER_TABLE} row")
    info = {"dropped_ids": dropped, "unknown_positions": unknown, "no_league_position": left,
            "games_from_stats_rows": fallback}
    return stat_df, player_df, info


# %%
def check_seasons(window: list[int], present: set, stored: set) -> list[int]:
    """The seasons of `window` nflverse gave no rows for, and which of them
    may stay missing. Only the newest may, and only while `stored` (the
    seasons the stored tables hold) has no row of it: the state from the
    league's rollover to nflverse's first week. Any other missing season
    raises naming it, so a failed download never takes a season out."""
    missing = [s for s in window if s not in present]
    newest = max(window)
    allowed = [newest] if newest in missing and newest not in stored else []
    refused = [s for s in missing if s not in allowed]
    if refused:
        raise RuntimeError(f"nflverse returned no rows for season(s) {refused}: nothing is written"
                           + (f" ({newest} is stored, so it may not be missing)" if newest in refused else ""))
    return allowed


def check_snaps(window: list[int], stats: pd.DataFrame, snaps: pd.DataFrame) -> list[int]:
    """The seasons from SNAPS_FROM on with stats rows and no regular-season
    snap row, and which may stay so. Only the newest may (its games then come
    from the stats rows); a past season raises naming it, since every player
    of it would otherwise take his stats-row count as `games`."""
    held = (set(snaps.loc[snaps["game_type"] == REGULAR, "season"].unique().tolist())
            if len(snaps) else set())
    wanted = sorted(s for s in set(stats["season"].unique().tolist()) if s >= SNAPS_FROM and s in window)
    missing = [s for s in wanted if s not in held]
    refused = [s for s in missing if s != max(window)]
    if refused:
        raise RuntimeError(f"nflverse returned no regular-season snap rows for season(s) {refused} "
                           f"though their stats rows are there: nothing is written")
    return missing


def same_rows(a: pd.DataFrame, b: pd.DataFrame, key: list[str]) -> bool:
    """Do the two frames hold the same rows, floats within 1e-9?"""
    if len(a) != len(b) or list(a.columns) != list(b.columns):
        return False
    a = a.sort_values(key).reset_index(drop=True)
    b = b.sort_values(key).reset_index(drop=True)
    try:
        pd.testing.assert_frame_equal(a, b, check_dtype=False, check_exact=False, rtol=0, atol=1e-9)
    except AssertionError:
        return False
    return True


def write_if_changed(name: str, new: pd.DataFrame, stored: pd.DataFrame, key: list[str]) -> int | None:
    """Write `new` whole (mode replace) when it differs from `stored`; the
    table's row count, or None when nothing was written."""
    if same_rows(new, stored, key):
        return None
    return write_table(name, new, mode="replace")


# %%
def dominant_group(rows: pd.DataFrame, keys: list[str], categories: pd.DataFrame) -> pd.Series:
    """Per `keys`, the Category Group that gives most of the player's points."""
    if rows.empty:
        return pd.Series(dtype="object")
    group = rows["category_id"].map(categories.set_index("category_id")["category_group"])
    by = rows.assign(category_group=group).groupby(keys + ["category_group"])["points"].sum()
    top = by.reset_index().sort_values("points", ascending=False).drop_duplicates(keys)
    return top.set_index(keys)["category_group"]


def inside(ours: pd.Series, theirs: pd.Series) -> pd.Series:
    """Does each player pass the bar: a gap of at most 0.5 points plus 2 percent?"""
    return (ours - theirs).abs() <= BAR_POINTS + BAR_PCT * theirs.abs()


def inside_old(ours: pd.Series, theirs: pd.Series) -> pd.Series:
    """The first bar, printed only: a gap of at most 1 point plus 5 percent."""
    return (ours - theirs).abs() <= OLD_POINTS + OLD_PCT * theirs.abs()


def figures(df: pd.DataFrame) -> dict:
    """Counts and rates of one comparison. `df` holds `ours`, `theirs`,
    `position` and `group`, one row per compared player (and period)."""
    gap = df["ours"] - df["theirs"]
    passed = inside(df["ours"], df["theirs"])
    old = inside_old(df["ours"], df["theirs"])
    by_pos = {}
    for pos, part in df.assign(gap=gap).groupby("position"):
        theirs = float(part["theirs"].sum())
        by_pos[pos] = (float(part["gap"].sum()), theirs)
    by_group = df.assign(gap=gap).groupby("group")["gap"].sum().to_dict()
    n = len(df)
    return {"compared": n,
            "exact_share": float((gap.abs() <= EXACT).mean()) if n else None,
            "pass_share": float(passed.mean()) if n else None,
            "old_share": float(old.mean()) if n else None,
            "by_position": by_pos, "by_group": {k: float(v) for k, v in by_group.items()}}


def failures(label: str, fig: dict) -> list[str]:
    """The ways one season's figures miss the threshold."""
    out = []
    if fig["compared"] and fig["pass_share"] < BAR_SHARE:
        out.append(f"{label}: {fig['pass_share']:.1%} of {fig['compared']} compared pass, "
                   f"under {BAR_SHARE:.0%}")
    for pos, (gap, theirs) in sorted(fig["by_position"].items()):
        rel = abs(gap) / abs(theirs) if theirs else (0.0 if gap == 0 else float("inf"))
        if rel > BAR_POSITION:
            out.append(f"{label}: {pos} summed points differ by {rel:.2%}, over {BAR_POSITION:.0%}")
    return out


def ytd_comparison(adp: pd.DataFrame, history: pd.DataFrame, categories: pd.DataFrame,
                   lookup: pd.Series, links: pd.DataFrame) -> pd.DataFrame:
    """Our 2025 season points against Fantrax's YTD actuals, players with 8
    games or more."""
    a = adp[(adp["season"] == YTD_SEASON) & (adp["week"] == YTD_WEEK)
            & (adp["games_played"] >= YTD_MIN_GAMES) & adp["gsis_id"].notna()].copy()
    a["gsis_id"] = etl.current_gsis(a["gsis_id"].astype(str), links)
    a = a.sort_values("scorer_id").drop_duplicates("gsis_id")
    rows = history[history["season"] == YTD_SEASON]
    ours = rows.groupby("gsis_id")["points"].sum()
    group = dominant_group(rows, ["gsis_id"], categories)
    first = a["position_raw"].astype(str).str.split(",").str[0].str.strip()
    return pd.DataFrame({"gsis_id": a["gsis_id"].to_numpy(),
                         "theirs": a["fpts"].fillna(0).to_numpy(),
                         "ours": a["gsis_id"].map(ours).fillna(0).to_numpy(),
                         "position": first.map(lookup).fillna("(none)").to_numpy(),
                         "group": a["gsis_id"].map(group).fillna(NO_GROUP).to_numpy()})


def one_figure(scoring: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    """One Fantrax figure per scorer and period, never a sum over teams. The
    league keeps one copy of a player per Conference, so a player rostered
    in both has two rows, one per team. They disagree when a Starter fills a
    slot shared with another position and is paid that slot's points; the
    figure at his own position's points is the higher one, which is taken
    (planner's ruling, #473 issuecomment-7244163995). Returns the rows with
    `low` (the lower figure where the two disagree by more than 0.01) and
    `pair_kind` (both bench, mixed, both Starters), the scorer-periods with
    more than two rows, and the count of disagreeing pairs."""
    cols = ["fpts", *UNIT_COLUMNS.values()]
    by = scoring.groupby(["scorer_id", "period"])
    too_many = int((by.size() > MAX_ROWS).sum())
    starters = (scoring["is_starter"].astype(bool).groupby([scoring["scorer_id"], scoring["period"]])
                .transform("sum") if "is_starter" in scoring.columns else pd.Series(0, index=scoring.index))
    one = (scoring.assign(_low=by["fpts"].transform("min"), _starters=starters)
           .sort_values(["scorer_id", "period", "fpts", "team_key"], ascending=[True, True, False, True])
           .drop_duplicates(["scorer_id", "period"]).reset_index(drop=True))
    disagree = (one["fpts"] - one["_low"]) > ROW_AGREE + 1e-9
    one["low"] = one["_low"].where(disagree)
    kind = pd.Series(pd.NA, index=one.index, dtype="object")
    kind[disagree & (one["_starters"] == 0)] = "both bench"
    kind[disagree & (one["_starters"] == 1)] = "mixed"
    kind[disagree & (one["_starters"] >= 2)] = "both Starters"
    one["pair_kind"] = kind
    return one[["scorer_id", "period", *cols, "low", "pair_kind"]], too_many, int(disagree.sum())


def pair_counts(df: pd.DataFrame) -> dict:
    """The disagreeing pairs among compared player-periods: their kinds, and
    the share where our figure is inside the bar against the higher row
    (the one compared) and against the lower row."""
    p = df[df["pair_kind"].notna()]
    kinds = p["pair_kind"].value_counts()
    n = len(p)
    return {"pairs": n, "both_bench": int(kinds.get("both bench", 0)), "mixed": int(kinds.get("mixed", 0)),
            "both_starters": int(kinds.get("both Starters", 0)),
            "inside_vs_higher": round(float(inside(p["ours"], p["theirs"]).mean()), 3) if n else None,
            "inside_vs_lower": round(float(inside(p["ours"], p["low"]).mean()), 3) if n else None}


def stamped_weeks(weeks: pd.DataFrame, schedule: pd.DataFrame, periods: pd.DataFrame) -> pd.DataFrame:
    """The regular-season week rows of one league season, each with the
    Scoring Period its game falls in; a row in no period is dropped."""
    wk = weeks[weeks["season_type"] == REGULAR].copy()
    wk["period"] = stamp_period(wk["game_id"].map(schedule.set_index("game_id")["gameday"]), periods)
    return wk[wk["period"].notna()].astype({"period": "int64"})


def scored_weeks(wk: pd.DataFrame, keep, colmap: dict[str, list[str]], points: pd.Series,
                 links: pd.DataFrame, known: set, player_positions: pd.Series, fantrax_pos: pd.Series,
                 lists: pd.Series) -> pd.DataFrame:
    """Our scored rows per player and Scoring Period of `keep`, for the
    league positions: each player at his own position, a two-sided player
    paid by the first listed position that pays a category."""
    cols = mapped_columns(colmap)
    wk, _ = to_players(wk[wk["period"].isin(keep)], ["gsis_id", "period"], cols, links, known)
    wk["position"] = wk["gsis_id"].map(player_positions).astype("object").fillna(wk["gsis_id"].map(fantrax_pos))
    wk = wk[wk["position"].isin(LEAGUE_POSITIONS)].copy()
    wk["pay"] = pay_lists(wk["gsis_id"], wk["position"], lists)
    return score(wk, ["gsis_id", "period"], colmap, points)


def period_comparison(weeks: pd.DataFrame, schedule: pd.DataFrame, periods: pd.DataFrame,
                      scoring: pd.DataFrame, crosswalk: pd.DataFrame, player_positions: pd.Series,
                      fantrax_pos: pd.Series, colmap: dict[str, list[str]], points: pd.Series,
                      categories: pd.DataFrame, links: pd.DataFrame, known: set,
                      lists: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Our points per player and closed Scoring Period against
    fact_period_scoring, for one league season. Only periods the stored rows
    hold and dim_scoring_period marks closed are compared."""
    held = sorted(scoring["period"].unique().tolist())
    closed = set(periods.loc[periods["update_set_state"] == "closed", "period"])
    compared = [p for p in held if p in closed]
    last = max(held) if held else None
    later = sorted(set(periods.loc[~periods["is_playoff"], "period"].tolist()) - set(held))
    info = {"held": held, "compared": compared, "not_closed": [p for p in held if p not in closed],
            "after_last_frozen": [p for p in later if last is None or p > last]}
    rows_per = scoring[scoring["period"].isin(compared)].groupby(["period", "scorer_id"]).size()
    info["rows_per_player"] = {int(p): {"players": int(len(s)), "more_than_one": int((s > 1).sum()),
                                        "max_rows": int(s.max())}
                               for p, s in rows_per.groupby(level="period")}
    games = schedule.copy()
    if "game_type" in games.columns:
        games = games[games["game_type"] == REGULAR]
    games["period"] = stamp_period(games["gameday"], periods)
    stamped = games.dropna(subset=["period"]).groupby("period")["week"].nunique()
    span = periods.set_index("period")
    info["weeks"] = {int(p): {"span_days": int((span.at[p, "end_date"] - span.at[p, "start_date"]).days),
                              "nfl_weeks_stamped": int(stamped.get(p, 0)),
                              "games_stamped": int((games["period"] == p).sum())}
                     for p in compared}
    theirs, info["too_many_rows"], info["rows_disagree"] = one_figure(
        scoring[scoring["period"].isin(compared)])
    xw = crosswalk.dropna(subset=["gsis_id"]).set_index("scorer_id")["gsis_id"]
    theirs["gsis_id"] = theirs["scorer_id"].map(xw)
    info["no_gsis_id"] = int(theirs["gsis_id"].isna().sum())
    theirs = theirs.dropna(subset=["gsis_id"])
    theirs["gsis_id"] = etl.current_gsis(theirs["gsis_id"].astype(str), links)
    theirs = theirs.sort_values("scorer_id").drop_duplicates(["gsis_id", "period"])

    rows = scored_weeks(stamped_weeks(weeks, schedule, periods), compared, colmap, points, links, known,
                        player_positions, fantrax_pos, lists)
    rows["unit"] = rows["category_id"].map(categories.set_index("category_id")["unit"])
    ours = rows.groupby(["gsis_id", "period"])["points"].sum()
    units = (rows.groupby(["gsis_id", "period", "unit"])["points"].sum().unstack("unit")
             if len(rows) else pd.DataFrame())
    group = dominant_group(rows, ["gsis_id", "period"], categories)
    key = pd.MultiIndex.from_frame(theirs[["gsis_id", "period"]])
    df = pd.DataFrame({"period": theirs["period"].to_numpy(),
                       "theirs": theirs["fpts"].to_numpy(),
                       "ours": ours.reindex(key).fillna(0).to_numpy(),
                       "position": theirs["gsis_id"].map(fantrax_pos).fillna("(none)").to_numpy(),
                       "group": group.reindex(key).fillna(NO_GROUP).to_numpy(),
                       "joined": key.isin(ours.index),
                       "low": theirs["low"].to_numpy(),
                       "pair_kind": theirs["pair_kind"].to_numpy(),
                       "gsis_id": theirs["gsis_id"].to_numpy()})
    for unit, col in UNIT_COLUMNS.items():
        df[f"theirs_{unit}"] = theirs[col].to_numpy()
        mine = units[unit] if unit in units.columns else pd.Series(dtype=float)
        df[f"ours_{unit}"] = mine.reindex(key).fillna(0).to_numpy()
    return df, info


def miss_counts(df: pd.DataFrame) -> dict[str, int]:
    """How the player-periods that miss the exact share miss: ours 0 or
    missing while Fantrax's is above 0; else ours near half of Fantrax's,
    near equal, or elsewhere. Also the compared players with no row of ours."""
    ours, theirs = df["ours"], df["theirs"]
    miss = (ours - theirs).abs() > EXACT
    zero = miss & (ours == 0) & (theirs > 0)
    rest = miss & ~zero
    ratio = ours / theirs.where(theirs != 0)
    half = rest & ratio.between(*HALF)
    equal = rest & ratio.between(*EQUAL)
    return {"compared": int(len(df)), "misses": int(miss.sum()), "ours_zero_theirs_above": int(zero.sum()),
            "near_half": int(half.sum()), "near_equal": int(equal.sum()),
            "elsewhere": int((rest & ~half & ~equal).sum()),
            "no_row_of_ours": int((~df["joined"]).sum())}


def adp_comparison(adp_rows: pd.DataFrame, ours: pd.Series, our_positions: pd.Series, lookup: pd.Series,
                   links: pd.DataFrame) -> pd.DataFrame:
    """Our points per player against the `fact_fantrax_adp` rows of one
    season and week: every player either side holds where either figure is
    not 0, at his own position (Fantrax's first listed one, ours for a player
    Fantrax does not list). A position outside the league's seven is left
    out and counted in `attrs["not_league"]`."""
    a = adp_rows[adp_rows["gsis_id"].notna()].copy()
    a["gsis_id"] = etl.current_gsis(a["gsis_id"].astype(str), links)
    a = a.sort_values("scorer_id").drop_duplicates("gsis_id")
    first = a["position_raw"].astype(str).str.split(",").str[0].str.strip()
    theirs = pd.DataFrame({"gsis_id": a["gsis_id"].to_numpy(), "theirs": a["fpts"].fillna(0).to_numpy(),
                           "position": first.map(lookup).to_numpy()})
    alone = ours.index.difference(theirs["gsis_id"])
    extra = pd.DataFrame({"gsis_id": alone.to_numpy(), "theirs": 0.0,
                          "position": our_positions.reindex(alone).to_numpy()})
    df = pd.concat([theirs, extra], ignore_index=True)
    df["ours"] = df["gsis_id"].map(ours).fillna(0.0)
    df = df[(df["theirs"] != 0) | (df["ours"] != 0)]
    league = df["position"].isin(LEAGUE_POSITIONS)
    out = df[league].assign(group="all").reset_index(drop=True)
    out.attrs["not_league"] = int((~league).sum())
    return out


def print_adp_lines(label: str, df: pd.DataFrame) -> None:
    """One line per position and one in all: players, the exact share, the
    share inside the bar, and the summed gap in points and percent."""
    parts = [(f"position {pos}", part) for pos, part in sorted(df.groupby("position"))]
    for name, part in parts + [("all positions", df)]:
        fig = figures(part)
        if not fig["compared"]:
            print(f"[drift] {label}: {name}: 0 players compared")
            continue
        gap = float((part["ours"] - part["theirs"]).sum())
        theirs = float(part["theirs"].sum())
        rel = f"{gap / theirs:+.2%}" if theirs else "n/a"
        print(f"[drift] {label}: {name}: {fig['compared']} players; exact (within {EXACT}) "
              f"{fig['exact_share']:.1%}; inside the bar {fig['pass_share']:.1%}; "
              f"inside the old bar {fig['old_share']:.1%}; summed gap {gap:+.1f} ({rel})")


def unit_gaps(df: pd.DataFrame) -> dict[str, float]:
    return {u: float((df[f"ours_{u}"] - df[f"theirs_{u}"]).sum()) for u in UNIT_COLUMNS}


def print_figures(label: str, fig: dict) -> None:
    if not fig["compared"]:
        print(f"[drift] {label}: 0 players compared")
        return
    print(f"[drift] {label}: {fig['compared']} compared; exact (within {EXACT}) "
          f"{fig['exact_share']:.1%}; inside the bar {fig['pass_share']:.1%}; "
          f"inside the old bar {fig['old_share']:.1%}")
    for pos, (gap, theirs) in sorted(fig["by_position"].items()):
        rel = f"{gap / theirs:+.2%}" if theirs else "n/a"
        print(f"[drift]   position {pos}: summed gap {gap:+.1f} ({rel})")
    for grp, gap in sorted(fig["by_group"].items()):
        print(f"[drift]   dominant group {grp}: summed gap {gap:+.1f}")


# %%
def load_nflverse(seasons: list[int], week_seasons: list[int]) -> dict[str, pd.DataFrame]:
    """The nflverse frames, as pandas: `reg` stats and snaps for `seasons`,
    week stats and schedules for `week_seasons`. A season nflverse has not
    started is left out."""
    import nflreadpy as nfl

    last = int(nfl.get_current_season())
    seasons = [s for s in seasons if s <= last]
    week_seasons = [s for s in week_seasons if s <= last]
    snap_seasons = [s for s in seasons if s >= SNAPS_FROM]
    loads = {
        "stats": (seasons, lambda: nfl.load_player_stats(seasons=seasons, summary_level="reg")),
        "snaps": (snap_seasons, lambda: nfl.load_snap_counts(seasons=snap_seasons)),
        "weeks": (week_seasons, lambda: nfl.load_player_stats(seasons=week_seasons, summary_level="week")),
        "schedule": (week_seasons, lambda: nfl.load_schedules(seasons=week_seasons)),
    }
    frames = {}
    for name, (asked, load) in loads.items():
        if not asked:
            frames[name] = pd.DataFrame()
            continue
        try:
            frames[name] = load().to_pandas()
        except Exception as exc:
            raise RuntimeError(f"nflverse {name} for {asked} could not be loaded: {exc}") from exc
    return frames


def _stored(name: str, dtypes: dict) -> pd.DataFrame:
    """The stored rows of one of 02i's tables; none when it holds none. In a
    checkout whose registry does not declare the table yet, it holds none
    and the step says so: the drift report still prints, and a write would
    still be refused by the seam."""
    empty = pd.DataFrame({c: pd.Series(dtype=t) for c, t in dtypes.items()})
    if name not in etl._registry():
        print(f"[warn] {name} is not declared in the registry of this checkout: read as empty; "
              f"a write would be refused")
        return empty
    return read_table(name) if etl.table_exists(name) else empty


def main() -> int:
    periods_all = read_table("dim_scoring_period")
    season = current_season(periods_all)
    window = list(range(season - SEASONS_BACK, season + 1))
    categories = read_table("dim_scoring_category")
    rules_season_id, points = rule_points(read_table("dim_fantrax_scoring_rule"), categories)
    print(f"[info] {int((points == 0).sum())} of {len(points)} rules rows of {rules_season_id} pay 0 "
          f"(the pairs Fantrax does not pay)")
    colmap, unmapped = column_map(categories, points)
    names = categories.set_index("category_id")
    for cat in unmapped:
        print(f"[info] category {cat} {names.at[cat, 'category_code']} ({names.at[cat, 'category_name']}) "
              f"has no nflverse column: it scores 0 and writes no rows")

    players = read_table("dim_nfl_players")
    crosswalk = read_table("dim_fantrax_crosswalk")
    positions = read_table("dim_position")
    links = read_table(etl.GSIS_LINK_TABLE) if etl.table_exists(etl.GSIS_LINK_TABLE) else pd.DataFrame()
    lookup = positions.drop_duplicates("position_raw").set_index("position_raw")["position_group"]
    scoring = read_table("fact_period_scoring") if etl.table_exists("fact_period_scoring") else pd.DataFrame()
    week_ids = sorted(scoring["season_id"].unique().tolist()) if len(scoring) else []

    lists = fantrax_position_lists(crosswalk, lookup, links)
    fantrax_pos = fantrax_positions(lists)
    stored_stats = _stored(STAT_TABLE, STAT_DTYPES)
    stored_players = _stored(PLAYER_TABLE, PLAYER_DTYPES)
    stored_seasons = set(stored_stats["season"].unique().tolist()) | set(stored_players["season"].unique().tolist())
    print(f"[info] rules {rules_season_id}; scoring seasons {window[0]} to {window[-1]}")

    nfl = load_nflverse(window, [nfl_season(s) for s in week_ids])
    if nfl["stats"].empty:
        raise RuntimeError("nflverse returned no season stats: nothing is scored or written")
    absent = check_seasons(window, set(nfl["stats"]["season"].unique().tolist()), stored_seasons)
    if absent:
        print(f"[info] nflverse has no rows of season {absent} yet and none are stored: scored without it")
    confirmed = check_columns(nfl["stats"], colmap, "season stats")
    if not nfl["weeks"].empty:
        check_columns(nfl["weeks"], colmap, "week stats")
    blocks = sorted(c for c in nfl["stats"].columns if c.endswith("_blocks"))
    print(f"[ok] {len(confirmed)} mapped nflverse column(s) confirmed in the frame: {confirmed}")
    print(f"[info] block columns the frame holds: {blocks or 'none'}")

    stats = nfl["stats"][nfl["stats"]["season"].isin(window)]
    for s in check_snaps(window, stats, nfl["snaps"]):
        print(f"[info] season {s} has no regular-season snap rows yet: its games come from the stats rows")
    stat_new, player_new, info = build_history(stats, nfl["snaps"], players, crosswalk, positions,
                                               colmap, points, rules_season_id, links)
    print(f"[info] {info['dropped_ids']} player id(s) dim_nfl_players lacks were dropped; "
          f"{sum(info['no_league_position'].values())} player-season(s) with no league position left out, "
          f"by group: {info['no_league_position']}")
    if info["unknown_positions"]:
        print(f"[warn] nflverse position(s) dim_position lacks, by player-seasons: "
              f"{info['unknown_positions']} -- add a dim_position row")
    print(f"[info] {info['games_from_stats_rows']} player-season(s) from {SNAPS_FROM} took stats-row games "
          f"(no mapped snap game)")

    problems: list[str] = []
    gated: list[str] = []
    adp = read_table("fact_fantrax_adp")
    ytd = ytd_comparison(adp, stat_new, categories, lookup, links)
    fig = figures(ytd)
    print_figures(f"{YTD_SEASON} season totals", fig)
    for line in failures(f"{YTD_SEASON}", fig):
        print(f"[drift]   printed only, does not fail the step: {line}")
    known = set(players["gsis_id"].dropna())
    zero_units = categories[categories["category_id"].isin(unmapped)].groupby("unit")["category_code"]
    for season_id in week_ids:
        nfl_year = nfl_season(season_id)
        per = periods_all[periods_all["season_id"] == season_id]
        positions_of = player_new[player_new["season"] == nfl_year].set_index("gsis_id")["position"]
        year_weeks = nfl["weeks"][nfl["weeks"]["season"] == nfl_year]
        df, pinfo = period_comparison(year_weeks, nfl["schedule"], per,
                                      scoring[scoring["season_id"] == season_id], crosswalk, positions_of,
                                      fantrax_pos, colmap, points, categories, links, known, lists)
        print(f"[drift] {season_id}: periods held {pinfo['held']}, compared (closed) {pinfo['compared']}, "
              f"held but not closed {pinfo['not_closed']}, not compared (no Fantrax figure) "
              f"{pinfo['after_last_frozen']}; {pinfo['no_gsis_id']} scorer row(s) with no gsis_id")
        print(f"[drift] {season_id}: one Fantrax figure per scorer and period, the higher where two rows "
              f"disagree; {pinfo['rows_disagree']} scorer-period(s) whose rows disagree by more than "
              f"{ROW_AGREE}, {pinfo['too_many_rows']} with more than {MAX_ROWS} rows")
        found = []
        if pinfo["too_many_rows"]:
            found.append(f"{season_id}: {pinfo['too_many_rows']} scorer-period(s) of fact_period_scoring "
                         f"with more than {MAX_ROWS} rows")
        for period, part in df.groupby("period"):
            print_figures(f"{season_id} period {int(period)}", figures(part))
            print(f"[drift]   Unit gaps: {', '.join(f'{u} {g:+.1f}' for u, g in unit_gaps(part).items())}")
            print(f"[drift]   misses: {miss_counts(part)}")
            print(f"[drift]   disagreeing pairs: {pair_counts(part)}")
            print(f"[drift]   stored fact_period_scoring rows per player: "
                  f"{pinfo['rows_per_player'].get(int(period))}; weeks: {pinfo['weeks'].get(int(period))}")
        fig = figures(df)
        print_figures(f"{season_id} all compared periods", fig)
        print(f"[drift]   misses: {miss_counts(df)}")
        print(f"[drift]   disagreeing pairs: {pair_counts(df)}")
        stamped = stamped_weeks(year_weeks, nfl["schedule"], per)
        last = max(pinfo["held"])
        wk_label = f"{last:02d}"
        label = f"{season_id} periods 1 to {last} against fact_fantrax_adp week {wk_label}"
        ours_to_last = scored_weeks(stamped, list(range(1, last + 1)), colmap, points, links, known, positions_of,
                                    fantrax_pos, lists).groupby("gsis_id")["points"].sum()
        week_rows = adp[(adp["season"] == nfl_year) & (adp["week"] == wk_label)]
        if week_rows.empty:
            print(f"[drift] {label}: no fact_fantrax_adp row of that week")
        else:
            adp_df = adp_comparison(week_rows, ours_to_last, positions_of, lookup, links)
            print(f"[drift] {label}: {adp_df.attrs['not_league']} player(s) outside the league's seven "
                  f"positions left out")
            print_adp_lines(label, adp_df)
        gaps = unit_gaps(df)
        for unit, codes in zero_units:
            print(f"[drift]   cost of the 0-scored {sorted(codes)} (the {unit} residual): "
                  f"{-gaps.get(unit, 0.0):+.1f} points over {len(df)} player-periods")
        found += failures(f"{season_id}", fig)
        if season_id == rules_season_id and fig["compared"]:
            gated.append(season_id)
            problems += found
        else:
            for line in found:
                print(f"[drift]   printed only, not gated (the newest rules are {rules_season_id}'s): {line}")
    if problems:
        raise DriftError("drift past the threshold, nothing written: " + "; ".join(problems))
    if gated:
        print(f"[ok] drift inside the threshold: {gated} gated on its closed periods")
    else:
        print(f"[warn] drift was not checked: no closed period of the rules season {rules_season_id} was "
              f"compared; the seasons above are printed only")

    wrote = []
    for name, new, stored, key in ((STAT_TABLE, stat_new, stored_stats, STAT_KEY),
                                   (PLAYER_TABLE, player_new, stored_players, PLAYER_KEY)):
        total = write_if_changed(name, new, stored, key)
        if total is not None:
            wrote.append(name)
            print(f"[ok] {name}: {total} rows written")
    if not wrote:
        print("[ok] nothing changed: nothing written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
