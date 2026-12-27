"""The expected 2027-28 label and salary of each rostered copy (#559, ADR-0024
decisions 1, 2, 3, 6 and 7), the rows of `fact_rollover_label` that the page
for the commissioners shows (#964) and the check after the rollover reads (#963).

Fantrax stays the record: nothing here changes a contract, it says what each
copy should read once the commissioners have relabelled it. The rule covers the
2027 boundary only. Pure functions: tables in, a frame out.
"""
from __future__ import annotations

import pandas as pd

import etl_minor_eligibility as minor_eligibility
from etl_minor_eligibility import MinorEligibility

ROLLOVER_SEASON = "2026-2027"
KEEP_KIND = "fa_keep"

MINOR, FIRST, SECOND, FA, X = "Minor", "1st", "2nd", "FA", "X"
KEPT, LET_GO, NO_CHOICE, NOT_APPLICABLE = "kept", "let_go", "no_choice", "not_applicable"
DECISIONS = (KEPT, LET_GO, NO_CHOICE, NOT_APPLICABLE)

ACT_SECOND = "Relabel to 2nd at the same salary"
ACT_STAY = "No change: stays Minor at the same salary"
ACT_KEPT = "Relabel to X at the 2027 price"
ACT_RELEASE = "Release to the pool before Mar 1"
ACT_OPEN = "Wait: the FA keep window is still open"
ACT_NO_PRICE = "Relabel to X; no 2027 price is listed, set the salary by hand"
ACT_UNREAD = "Check by hand: the roster of the deadline's Scoring Period cannot be read"
ACT_NO_CHOICES = "Check by hand: the keep deadline has passed and no keep choice of the season can be read"
ACT_NO_LIST = "Check by hand: no Minors eligibility list says if the player is past game 20"
ACT_OTHER = "Check by hand: no rule for a {label} contract at this rollover"

COLUMNS = ["season_id", "team_key", "scorer_id", "gsis_id", "contract_now", "salary_now",
           "decision", "contract_next", "salary_next", "action"]
KEY = ["season_id", "team_key", "scorer_id"]
DTYPES = {"salary_now": "float64", "salary_next": "float64"}


def empty() -> pd.DataFrame:
    return pd.DataFrame({c: pd.Series(dtype=DTYPES.get(c, "object")) for c in COLUMNS})


def price_season(season_id: str) -> int:
    """The season the prices take effect for, as a start year: 2027 for 2027-28,
    the year the roster's season ends."""
    return int(season_id.split("-")[1])


def keep_deadline(window: pd.DataFrame, season_id: str):
    """The `fa_keep` deadline of the season, or None where the table holds none."""
    rows = window[(window["season_id"] == season_id) & (window["choice_kind"] == KEEP_KIND)]
    return None if rows.empty else pd.Timestamp(rows["deadline_at"].iloc[0])


def deadline_period(periods: pd.DataFrame, season_id: str, deadline) -> int | None:
    """The last Scoring Period of the season that ended at or before the
    deadline, or None when none did. A period's roster shows every move
    effective in that period or earlier, so this one holds no move made after
    the deadline: the period that holds the deadline instant holds a week of
    them."""
    rows = periods[(periods["season_id"] == season_id) & (periods["end_at"] <= deadline)]
    return None if rows.empty else int(rows["period"].max())


def on_fa_in_period(roster_state: pd.DataFrame, season_id: str, period: int | None) -> set | None:
    """The (team_key, scorer_id) of every copy on FA in that period of Roster
    State, or None when the period is unknown or holds no row."""
    if period is None:
        return None
    rows = roster_state[(roster_state["season_id"] == season_id) & (roster_state["period"] == period)]
    if rows.empty:
        return None
    return set(map(tuple, rows.loc[rows["contract_id"] == FA, ["team_key", "scorer_id"]].to_numpy().tolist()))


def _row(copy, decision, contract_next, salary_next, action) -> dict:
    return {"season_id": copy.season, "team_key": copy.team_key, "scorer_id": copy.scorer_id,
            "gsis_id": copy.gsis_id, "contract_now": copy.contract_id, "salary_now": copy.contract_value,
            "decision": decision, "contract_next": contract_next, "salary_next": salary_next,
            "action": action}


def build(roster: pd.DataFrame, roster_state: pd.DataFrame, periods: pd.DataFrame,
          window: pd.DataFrame, choices: pd.DataFrame, prices: pd.Series,
          elig: MinorEligibility, now: pd.Timestamp, season_id: str = ROLLOVER_SEASON) -> pd.DataFrame:
    """One row per rostered copy of `season_id`. The counts of what the rule
    could not place are on `attrs["counts"]`; they hold no value."""
    copies = roster[roster["season"] == season_id]
    deadline = keep_deadline(window, season_id)
    window_open = deadline is None or now < deadline
    period = None if window_open else deadline_period(periods, season_id, deadline)
    fa_then = None if window_open else on_fa_in_period(roster_state, season_id, period)
    kept_choice = choices[(choices["season_id"] == season_id) & (choices["choice_kind"] == KEEP_KIND)]
    made = {(t, s): c for t, s, c in zip(kept_choice["team_key"], kept_choice["scorer_id"],
                                         kept_choice["choice"])}
    listed = elig.newest_ids
    has_list = bool(elig.captures)
    choices_unread = not window_open and not made
    counts = {"other label": 0, "no price": 0, "period unread": 0, "no minors list": 0, "window open": 0,
              "choices unread": 0}
    rows = []
    for copy in copies.itertuples(index=False):
        salary, label = copy.contract_value, copy.contract_id
        if label == FIRST:
            rows.append(_row(copy, None, SECOND, salary, ACT_SECOND))
        elif label == MINOR:
            if not has_list:
                counts["no minors list"] += 1
                rows.append(_row(copy, None, None, None, ACT_NO_LIST))
            elif copy.scorer_id in listed:
                rows.append(_row(copy, None, MINOR, salary, ACT_STAY))
            else:
                rows.append(_row(copy, None, SECOND, salary, ACT_SECOND))
        elif label == FA:
            rows.append(_free_agent(copy, window_open, choices_unread, made, fa_then, prices, counts))
        else:
            counts["other label"] += 1
            rows.append(_row(copy, None, None, None, ACT_OTHER.format(label=label)))
    out = pd.DataFrame(rows, columns=COLUMNS) if rows else empty()
    out = out.astype({c: t for c, t in DTYPES.items()})
    out.attrs["counts"] = counts
    out.attrs["period"] = period
    return out


def _free_agent(copy, window_open: bool, choices_unread: bool, made: dict, fa_then: set | None,
                prices: pd.Series, counts: dict) -> dict:
    if window_open:
        counts["window open"] += 1
        return _row(copy, None, None, None, ACT_OPEN)
    if choices_unread:
        counts["choices unread"] += 1
        return _row(copy, None, None, None, ACT_NO_CHOICES)
    choice = made.get((copy.team_key, copy.scorer_id))
    if choice == "keep":
        price = prices.get(copy.scorer_id)
        if price is None or pd.isna(price):
            counts["no price"] += 1
            return _row(copy, KEPT, X, None, ACT_NO_PRICE)
        return _row(copy, KEPT, X, float(price), ACT_KEPT)
    if choice == "let_go":
        return _row(copy, LET_GO, None, None, ACT_RELEASE)
    if fa_then is None:
        counts["period unread"] += 1
        return _row(copy, None, None, None, ACT_UNREAD)
    decision = NO_CHOICE if (copy.team_key, copy.scorer_id) in fa_then else NOT_APPLICABLE
    return _row(copy, decision, None, None, ACT_RELEASE)


def eligibility(fantrax: pd.DataFrame, computed: pd.DataFrame, crosswalk: pd.DataFrame | None = None,
                links: pd.DataFrame | None = None) -> MinorEligibility:
    """The minors eligibility the other readers use, from `etl_minor_eligibility`
    alone."""
    return minor_eligibility.merge(fantrax, computed, crosswalk, links)
