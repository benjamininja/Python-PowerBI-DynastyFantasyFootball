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


def _scorer_gsis(crosswalk: pd.DataFrame, links) -> pd.DataFrame:
    """(scorer_id, gsis_id) pairs, each gsis_id moved to its newest id when
    `links` (dim_gsis_link) is given, so it matches what 02j stores."""
    pairs = crosswalk.dropna(subset=["gsis_id"])[["scorer_id", "gsis_id"]].drop_duplicates()
    if links is not None and not links.empty:
        import etl_helpers
        pairs = pairs.assign(gsis_id=etl_helpers.current_gsis(pairs["gsis_id"], links))
    return pairs


def _nflverse_entries(nflverse: pd.DataFrame, pairs: pd.DataFrame, last_list: set,
                      after, season) -> tuple[list, frozenset]:
    """One entry per nflverse capture day after `after` (None: every day), and
    the scorers `last_list` holds that the newest of those days counts past the
    limit."""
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
        cap = cap.drop_duplicates("gsis_id", keep="last")
        placed = set(pairs.loc[pairs["gsis_id"].isin(cap["gsis_id"]), "scorer_id"])
        eligible_gsis = cap.loc[cap["eligible"].astype(bool), "gsis_id"]
        counted = set(pairs.loc[pairs["gsis_id"].isin(eligible_gsis), "scorer_id"])
        entries.append((day, counted | (last_list - placed)))
        past = frozenset((last_list & placed) - counted)
    return entries, past


def merge(fantrax, nflverse=None, crosswalk=None, links=None, season=None) -> MinorEligibility:
    """The merged eligibility. `fantrax` is fact_minor_eligibility, `nflverse`
    fact_nfl_minor_eligibility, `crosswalk` dim_fantrax_crosswalk and `links`
    dim_gsis_link. Without nflverse or the crosswalk the result is Fantrax's
    lists alone. Without any Fantrax capture there is no last list to carry, so
    the entries are nflverse's alone."""
    captures = fantrax_captures(fantrax, season)
    through = captures[-1][0] if captures else None
    if nflverse is None or nflverse.empty or crosswalk is None:
        return MinorEligibility(captures, through, frozenset())
    last_list = set(captures[-1][1]) if captures else set()
    entries, past = _nflverse_entries(nflverse, _scorer_gsis(crosswalk, links), last_list,
                                      through, season)
    return MinorEligibility(captures + entries, through, past)
