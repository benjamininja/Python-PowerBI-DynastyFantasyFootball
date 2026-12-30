"""The expected 2027-28 label and salary of each rostered copy (#559, ADR-0024
decisions 1, 2, 3, 6 and 7), the rows of `fact_rollover_label` that the page
for the commissioners shows (#964) and the check after the rollover reads (#963).

Fantrax stays the record: nothing here changes a contract, it says what each
copy should read once the commissioners have relabelled it. The rule covers the
2027 boundary only. Pure functions: tables in, a frame out.
"""
from __future__ import annotations

import math
from datetime import date

import pandas as pd

import etl_cap as cap
import etl_minor_eligibility as minor_eligibility
from etl_minor_eligibility import MinorEligibility

ROLLOVER_SEASON = "2026-2027"
# The first draft of the year 2027: a Dispersal Draft in May if one is held, else the Rookie Draft in
# June. From this day a player's first move left in the ledger tells how he left the pool: a claim is
# looked at, a draft or an auction is not, and with no move in the ledger a copy can't be told
# (#1004, #1194; Ben, https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/561#issuecomment-8099360282).
FIRST_DRAFT_2027 = date(2027, 5, 1)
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
ACT_UNREAD = "Check by hand: the ledger of moves does not reach the keep deadline, so who was on the team then is unknown"
ACT_KEPT_ELSEWHERE = "Check by hand: another team of this Conference kept this player"
ACT_BACK_TO_POOL = "Check by hand: expected back in the pool, the roster shows {label}"
ACT_DONE = "Done: the roster already shows the expected label and salary"
ACT_NO_SALARY = "Check by hand: no salary is stored for this copy to compare with the roster's"
ACT_DIFFERS = "Check by hand: expected {expected}, the roster shows {label}"
ACT_DIFFERS_SALARY = "Check by hand: the roster shows the expected {label} label at another salary than expected"
ACT_NO_CHOICES = "Check by hand: the keep deadline has passed and no keep choice of the season can be read"
ACT_NO_LIST = "Check by hand: no Minors eligibility list says if the player is past game 20"
ACT_OTHER = "Check by hand: no rule for a {label} contract at this rollover"

COLUMNS = ["season_id", "team_key", "scorer_id", "gsis_id", "contract_now", "salary_now",
           "contract_was", "salary_was", "decision", "contract_next", "salary_next", "action"]
KEY = ["season_id", "team_key", "scorer_id"]
DTYPES = {"salary_now": "float64", "salary_was": "float64", "salary_next": "float64"}
RULED = (FIRST, MINOR, FA)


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


def on_team_at(ledger: pd.DataFrame, deadline) -> set | None:
    """The (team_key, scorer_id) of every copy with an open stint in the ledger's
    moves up to the deadline, or None where the ledger cannot say: no rows, or
    a newest move before the deadline. `event_date` has no zone and is on the
    league's New York clock, so the UTC deadline is read on that clock."""
    if ledger.empty:
        return None
    stamp = pd.Timestamp(deadline)
    if stamp.tzinfo is None:
        stamp = stamp.tz_localize("UTC")
    cutoff = stamp.tz_convert(cap.LEAGUE_TZ).tz_localize(None)
    day = pd.to_datetime(ledger["event_date"])
    if not day.max() >= cutoff:
        return None
    moves = ledger[(day <= cutoff) & ledger["scorer_id"].notna()]
    stints = cap.open_stints(moves)
    return set(zip(stints["team_key"], stints["scorer_id"]))


def kept_by_conference(choices: pd.DataFrame, teams: pd.DataFrame, season_id: str) -> dict:
    """scorer_id -> the (team_key, conference) of each team whose stored
    `fa_keep` choice for the player is `keep`."""
    conference = dict(zip(teams["team_key"], teams["conference"]))
    rows = choices[(choices["season_id"] == season_id) & (choices["choice_kind"] == KEEP_KIND)
                   & (choices["choice"] == "keep")]
    out: dict = {}
    for team, scorer in zip(rows["team_key"], rows["scorer_id"]):
        out.setdefault(scorer, []).append((team, conference.get(team)))
    return out


def _row(copy, decision, contract_next, salary_next, action, was=(None, None)) -> dict:
    return {"season_id": copy.season, "team_key": copy.team_key, "scorer_id": copy.scorer_id,
            "gsis_id": copy.gsis_id, "contract_now": copy.contract_id, "salary_now": copy.contract_value,
            "contract_was": was[0], "salary_was": was[1],
            "decision": decision, "contract_next": contract_next, "salary_next": salary_next,
            "action": action}


def stored_memory(stored: pd.DataFrame | None, season_id: str) -> dict:
    """(team_key, scorer_id) -> (contract_was, salary_was) of every row the table
    already holds for the season. Nothing else of a stored row is read: what the
    copy was is the table's own memory, and an input that cannot be read costs
    one day's row, never the copy's history."""
    if stored is None or stored.empty:
        return {}
    rows = stored[stored["season_id"] == season_id]
    return {(t, s): (None if pd.isna(c) else c, None if pd.isna(p) else float(p))
            for t, s, c, p in zip(rows["team_key"], rows["scorer_id"], rows["contract_was"], rows["salary_was"])}


def build(roster: pd.DataFrame, ledger: pd.DataFrame, teams: pd.DataFrame, window: pd.DataFrame,
          choices: pd.DataFrame, prices: pd.Series, elig: MinorEligibility, now: pd.Timestamp,
          stored: pd.DataFrame | None = None, season_id: str = ROLLOVER_SEASON) -> pd.DataFrame:
    """One row per rostered copy of `season_id`. `ledger` is
    `fact_roster_transactions`, `teams` is `dim_fantasy_teams` and `stored` the
    rows this table already holds: a copy relabelled before the rollover keeps
    its row, and what is expected of it still follows the keep choice, the
    price list and the eligibility list. The counts of what the rule could not place are
    on `attrs["counts"]`; they hold no value."""
    copies = roster[roster["season"] == season_id]
    deadline = keep_deadline(window, season_id)
    window_open = deadline is None or now < deadline
    on_team = None if window_open else on_team_at(ledger, deadline)
    kept_choice = choices[(choices["season_id"] == season_id) & (choices["choice_kind"] == KEEP_KIND)]
    made = {(t, s): c for t, s, c in zip(kept_choice["team_key"], kept_choice["scorer_id"],
                                         kept_choice["choice"])}
    kept_elsewhere = kept_by_conference(choices, teams, season_id)
    conference = dict(zip(teams["team_key"], teams["conference"]))
    memory = stored_memory(stored, season_id)
    listed = elig.newest_ids
    has_list = bool(elig.captures)
    choices_unread = not window_open and not made
    counts = {"other label": 0, "no price": 0, "ledger unread": 0, "no minors list": 0, "window open": 0,
              "choices unread": 0, "kept elsewhere": 0}
    relabelled = {"as expected": 0, "to check by hand": 0}
    choice_not_fa = 0

    def as_label(copy, label: str, salary) -> dict:
        """The row of a copy that still shows `label` at `salary`, by the
        ticket's rule for that label."""
        if label == FIRST:
            return _row(copy, None, SECOND, salary, ACT_SECOND)
        if label == MINOR:
            if not has_list:
                counts["no minors list"] += 1
                return _row(copy, None, None, None, ACT_NO_LIST)
            if copy.scorer_id in listed:
                return _row(copy, None, MINOR, salary, ACT_STAY)
            return _row(copy, None, SECOND, salary, ACT_SECOND)
        return _free_agent(copy, window_open, choices_unread, made, on_team, kept_elsewhere, conference,
                           prices, counts)

    rows = []
    for copy in copies.itertuples(index=False):
        key, label = (copy.team_key, copy.scorer_id), copy.contract_id
        if label in RULED:
            was = (label, copy.contract_value)
        else:
            was = memory.get(key, (None, None))
        has_choice = key in made
        counts_as = FA if has_choice else was[0]
        if has_choice and label != FA:
            choice_not_fa += 1
        if counts_as is None:
            counts["other label"] += 1
            rows.append(_row(copy, None, None, None, ACT_OTHER.format(label=label), was))
            continue
        row = as_label(copy, counts_as, was[1] if counts_as != FA else None)
        row["contract_was"], row["salary_was"] = was
        if label != counts_as:
            row["action"] = _against_roster(copy, row, counts_as)
            relabelled["as expected" if row["action"] == ACT_DONE else "to check by hand"] += 1
        rows.append(row)
    out = pd.DataFrame(rows, columns=COLUMNS) if rows else empty()
    out = out.astype({c: t for c, t in DTYPES.items()})
    out.attrs["counts"] = counts
    out.attrs["relabelled"] = relabelled
    out.attrs["choice_not_fa"] = choice_not_fa
    return out


def salary_matches(shown, expected) -> bool:
    """The roster's salary against an expected one, to the cent. A salary the
    roster does not show never matches."""
    return bool(pd.notna(shown) and math.isclose(shown, expected, rel_tol=0, abs_tol=0.005))


def _judge(copy, label_next, salary_next, no_salary=ACT_NO_PRICE) -> str:
    """What the roster's label and salary say against an expected label and
    salary. An expected label with no expected salary never says done: for a
    kept player with no 2027 price the salary is set by hand (`no_salary`), for
    any other copy it is a row to check by hand."""
    if copy.contract_id != label_next:
        return ACT_DIFFERS.format(expected=label_next, label=copy.contract_id)
    if salary_next is None or pd.isna(salary_next):
        return no_salary
    if not salary_matches(copy.contract_value, salary_next):
        return ACT_DIFFERS_SALARY.format(label=copy.contract_id)
    return ACT_DONE


def _against_roster(copy, row: dict, counts_as: str) -> str:
    """The action of a copy whose roster label is not the one it counts as
    (`FA` where its own team has a stored choice, else `contract_was`): the
    expected label and salary of the row against what the roster shows."""
    if row["contract_next"] is not None:
        return _judge(copy, row["contract_next"], row["salary_next"],
                      ACT_NO_PRICE if counts_as == FA else ACT_NO_SALARY)
    if row["decision"] in (LET_GO, NO_CHOICE, NOT_APPLICABLE):
        return ACT_BACK_TO_POOL.format(label=copy.contract_id)
    return row["action"]


def _free_agent(copy, window_open: bool, choices_unread: bool, made: dict, on_team: set | None,
                kept_elsewhere: dict, conference: dict, prices: pd.Series, counts: dict) -> dict:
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
    home = conference.get(copy.team_key)
    if home is not None and any(team != copy.team_key and conf == home
                                for team, conf in kept_elsewhere.get(copy.scorer_id, ())):
        counts["kept elsewhere"] += 1
        return _row(copy, None, None, None, ACT_KEPT_ELSEWHERE)
    if on_team is None:
        counts["ledger unread"] += 1
        return _row(copy, None, None, None, ACT_UNREAD)
    decision = NO_CHOICE if (copy.team_key, copy.scorer_id) in on_team else NOT_APPLICABLE
    return _row(copy, decision, None, None, ACT_RELEASE)


def eligibility(fantrax: pd.DataFrame, computed: pd.DataFrame, crosswalk: pd.DataFrame | None = None,
                links: pd.DataFrame | None = None) -> MinorEligibility:
    """The minors eligibility the other readers use, from `etl_minor_eligibility`
    alone."""
    return minor_eligibility.merge(fantrax, computed, crosswalk, links)
