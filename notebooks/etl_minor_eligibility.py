"""Minors eligibility for every reader of it (#524; ADR-0019, amended 2026-12-23).

One list, read by `02d`'s default contract, the commissioners' contract lists
(`02k`, `etl_contract_moves`) and the `minor_contract` check:

- Fantrax's lists (`fact_minor_eligibility`, 04v) stand for the days they cover:
  a day on or before Fantrax's newest capture reads what it read before.
- After that capture, nflverse's count (`fact_nfl_minor_eligibility`, 02j) is
  the verdict, one entry per nflverse capture day: eligible through 20 career
  regular-season games.
- A scorer nflverse cannot place keeps Fantrax's last verdict: one with no
  `gsis_id` in the crosswalk, or whose `gsis_id` is outside that capture's pool.
  For a season with no Fantrax capture of its own, the last verdict is the last
  entry of the season before, as `merge()` gives that season, and a call with no
  season gives each season's entries so (`merge()`).

Pure functions: tables in, a `MinorEligibility` out. Nothing here reads a store.
"""
from __future__ import annotations

from typing import NamedTuple

import pandas as pd


class MinorEligibility(NamedTuple):
    captures: list              # [(capture day, {eligible scorer_ids})], oldest first
    fantrax_through: object     # Fantrax's newest capture day, or None when it holds none
    nflverse_past: frozenset    # scorer_ids Fantrax's newest list holds that nflverse's
                                # newest capture counts past the limit

    @property
    def newest_ids(self) -> set:
        """The scorer_ids eligible on the newest entry; empty when there is none."""
        return self.captures[-1][1] if self.captures else set()

    @property
    def newest_day(self):
        return self.captures[-1][0] if self.captures else None

    @property
    def from_nflverse(self) -> bool:
        """Is the newest entry nflverse's, with Fantrax's list behind it?"""
        return (self.fantrax_through is not None and self.newest_day is not None
                and self.newest_day > self.fantrax_through)


def _day(value):
    return None if value is None or pd.isna(value) else pd.Timestamp(value).normalize()


def fantrax_captures(eligibility, season=None) -> list:
    """fact_minor_eligibility -> one set of scorer_ids per capture day. A row in
    a capture means Fantrax held the player minors-eligible that day. `season`
    keeps one season's captures, so that an old list cannot stamp `Minor` over
    a player who has since moved on."""
    if eligibility is None or eligibility.empty:
        return []
    if season is not None:
        eligibility = eligibility[eligibility["season"] == season]
    return [(_day(day), set(rows["scorer_id"]))
            for day, rows in eligibility.groupby("capture_date", sort=True)]


def _current(ids: pd.Series, links) -> pd.Series:
    """`ids` moved to their newest gsis_id when `links` (dim_gsis_link) is given."""
    if links is None or links.empty:
        return ids
    import etl_helpers
    return etl_helpers.current_gsis(ids, links)


def one_row_per_player(capture: pd.DataFrame, links=None) -> pd.DataFrame:
    """One nflverse capture with each gsis_id moved to its newest, 02j may not
    having run since 01e added a link, and one row per player: an old id and
    its new one are one player and the larger count stays, as 02j's
    `remap_history` keeps it, whatever order the rows are stored in. The verdict
    (`_nflverse_entries`) and the games shown beside it (`etl_contract_moves.
    nflverse_games`) both read a capture through this."""
    moved = capture.assign(gsis_id=_current(capture["gsis_id"], links))
    return moved.sort_values("career_games", kind="stable").drop_duplicates("gsis_id", keep="last")


def _scorer_gsis(crosswalk: pd.DataFrame, links) -> pd.DataFrame:
    """(scorer_id, gsis_id) pairs, each gsis_id moved to its newest id, the way
    the capture's ids are (`_nflverse_entries`), so the two sides meet whichever
    of them still holds an old id."""
    pairs = crosswalk.dropna(subset=["gsis_id"])[["scorer_id", "gsis_id"]].drop_duplicates()
    return pairs.assign(gsis_id=_current(pairs["gsis_id"], links))


def _nflverse_entries(nflverse: pd.DataFrame, pairs: pd.DataFrame, last_list: set,
                      after, season, links=None) -> tuple[list, frozenset]:
    """One entry per nflverse capture day after `after` (None: every day), and
    the scorers `last_list` holds that the newest of those days counts past the
    limit. The capture's gsis_ids go through `links` as the crosswalk's do
    (`one_row_per_player`)."""
    frame = nflverse
    if season is not None and "season" in frame.columns:
        frame = frame[frame["season"] == season]
    if frame.empty:
        return [], frozenset()
    frame = frame.assign(_day=pd.to_datetime(frame["capture_date"]).dt.normalize())
    if after is not None:
        frame = frame[frame["_day"] > after]
    entries, past = [], frozenset()
    for day, cap in sorted(frame.groupby("_day"), key=lambda item: item[0]):
        cap = one_row_per_player(cap, links)
        placed = set(pairs.loc[pairs["gsis_id"].isin(cap["gsis_id"]), "scorer_id"])
        eligible_gsis = cap.loc[cap["eligible"].astype(bool), "gsis_id"]
        counted = set(pairs.loc[pairs["gsis_id"].isin(eligible_gsis), "scorer_id"])
        entries.append((day, counted | (last_list - placed)))
        past = frozenset((last_list & placed) - counted)
    return entries, past


def _first_season(*frames):
    """The oldest `season` any of the frames holds, or None when none has one."""
    years = [int(y) for f in frames if f is not None and not f.empty and "season" in f.columns
             for y in f["season"].dropna().unique()]
    return min(years) if years else None


def _seasons(*frames):
    """The seasons the non-empty frames hold, oldest first; None when one of
    them has no `season` column."""
    years = set()
    for f in frames:
        if f is None or f.empty:
            continue
        if "season" not in f.columns:
            return None
        years |= {int(y) for y in f["season"].dropna().unique()}
    return sorted(years)


def merge(fantrax, nflverse=None, crosswalk=None, links=None, season=None) -> MinorEligibility:
    """The merged eligibility. `fantrax` is fact_minor_eligibility, `nflverse`
    fact_nfl_minor_eligibility, `crosswalk` dim_fantrax_crosswalk and `links`
    dim_gsis_link. Without nflverse or the crosswalk the result is Fantrax's
    lists alone.

    The last list nflverse's entries start from is Fantrax's last capture of the
    season. A `season` with no Fantrax capture of its own starts from the last
    entry of the season before, as this function gives that season (rule 3 of
    ADR-0019's amendment of 2026-12-23): a player nflverse cannot place there
    keeps his last verdict, and one it can place is decided by its count alone.

    With no `season`, and more than one season on file, the result is each
    season's captures as this function gives them for that season, oldest
    first, so every reader has the one verdict `02d` has. `fantrax_through` is
    Fantrax's newest capture day and `nflverse_past` the scorers of Fantrax's
    newest capture that the newest entry leaves out, when that entry is
    nflverse's (as with one season). With
    one season on file, or none named in the tables, nothing is carried: the
    entries are Fantrax's captures and nflverse's days after them."""
    if season is None and nflverse is not None and not nflverse.empty and crosswalk is not None:
        years = _seasons(fantrax, nflverse)
        if years is not None and len(years) > 1:
            parts = [merge(fantrax, nflverse, crosswalk, links, year) for year in years]
            through = next((p.fantrax_through for p in reversed(parts)
                            if p.fantrax_through is not None), None)
            joined = MinorEligibility([c for p in parts for c in p.captures], through, frozenset())
            fantrax_newest = fantrax_captures(fantrax)[-1][1] if through is not None else set()
            past = (frozenset(fantrax_newest - joined.newest_ids) if joined.from_nflverse
                    else frozenset())
            return joined._replace(nflverse_past=past)
    captures = fantrax_captures(fantrax, season)
    through = captures[-1][0] if captures else None
    if nflverse is None or nflverse.empty or crosswalk is None:
        return MinorEligibility(captures, through, frozenset())
    if captures:
        last_list = set(captures[-1][1])
    else:
        oldest = _first_season(fantrax, nflverse) if season is not None else None
        before = (merge(fantrax, nflverse, crosswalk, links, season - 1)
                  if oldest is not None and season - 1 >= oldest else None)
        last_list = set(before.newest_ids) if before is not None else set()
    entries, past = _nflverse_entries(nflverse, _scorer_gsis(crosswalk, links), last_list,
                                      through, season, links)
    return MinorEligibility(captures + entries, through, past)
