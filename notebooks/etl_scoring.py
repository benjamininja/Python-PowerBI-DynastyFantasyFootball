"""The scoring of nflverse counts with the league's own rules, shared by
`02i_nflverse_scored_history.py` (the scored history, ADR-0023) and
`04q_period_points.py` (the shadow of #522). Moved here word for word from 02i;
no behaviour is changed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import etl_helpers as etl
from etl_helpers import stamp_period

REGULAR = "REG"
LEAGUE_POSITIONS = ("QB", "RB", "WR", "TE", "DL", "LB", "DB")
# A shared lineup slot (Fantrax's `position` in the roster reply) is no position and has no
# row in dim_position. Fantrax's rules name an override for three positions only (TE, DL,
# DB), so a shared slot is paid each category's default, and LB and WR carry the default:
# ID (DL, LB, DB) is paid as LB, RWT (RB, WR, TE) and SFX (QB, RB, WR, TE) as WR (#522).
SHARED_SLOTS = {"ID": "LB", "RWT": "WR", "SFX": "WR"}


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
