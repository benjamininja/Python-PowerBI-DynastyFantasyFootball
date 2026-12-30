"""Parquet access layer for the trade-diagnostic backend.

Reads this repo's published data/ parquet directly (no network). The cap
figures are not computed here: the ETL computes every one once and publishes
it (ADR-0016's #97 amendment), `cap_hit` and `cap_exempt` on fact_fantasy_teams
and one row per team per season on fact_team_cap. The two cap readers below
join those tables under the column names the routers and the front end use.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"


def read_parquet(name: str) -> pd.DataFrame:
    return pd.read_parquet(DATA_DIR / f"{name}.parquet")


_THIS_SEASON = {
    "charged_salary": "active_roster_salary",
    "cap_room": "remaining_cap_current_yr",
    "dead_money": "dead_money",
    "ir_salary": "ir_salary",
    "minors_salary": "minors_salary",
}
_NEXT_SEASON = {
    "cap_room": "remaining_cap_next_yr",
    "dead_money": "dead_money_next_yr",
}


def _season_rows(cap: pd.DataFrame, current: bool, columns: dict[str, str]) -> pd.DataFrame:
    rows = cap[cap["is_current_season"] == current]
    return rows[["team_key", *columns]].rename(columns=columns)


def teams_with_cap() -> pd.DataFrame:
    """dim_fantasy_teams with its two fact_team_cap rows per team beside it.

    The current-season row gives `active_roster_salary` (charged_salary),
    `remaining_cap_current_yr` (cap_room), `dead_money`, `ir_salary` and
    `minors_salary`; the other row gives `remaining_cap_next_yr` and
    `dead_money_next_yr`. Each merge is one-to-one and fills nothing, and the
    dimension's own `original_cap` and `reinvestment_cap` stay. Builds new
    frames, so a memoized read_parquet is never changed in place."""
    teams = read_parquet("dim_fantasy_teams")
    if teams.empty:
        return teams
    cap = read_parquet("fact_team_cap")
    return (
        teams
        .merge(_season_rows(cap, True, _THIS_SEASON), on="team_key",
               how="left", validate="one_to_one")
        .merge(_season_rows(cap, False, _NEXT_SEASON), on="team_key",
               how="left", validate="one_to_one")
    )


def roster_with_cap_hit() -> pd.DataFrame:
    """fact_fantasy_teams as published, with its stored `cap_hit` and
    `cap_exempt`. A copy, so a caller cannot change a memoized frame."""
    return read_parquet("fact_fantasy_teams").copy()


# The league's clock: a league day is a day in this zone. The ETL's own value is
# etl_cap.LEAGUE_TZ (the backend may not import it; a test holds the two equal).
LEAGUE_TZ = "America/New_York"


def dead_money_as_of() -> str | None:
    """The day the Dead Money behind every cap room figure is from: the newest
    `ledger_captured_at` of fact_fantasy_teams (the capture of the transaction
    ledger that the charges are worked out from), as an ISO day on the league's
    Eastern clock, so an evening capture is not shown as the next day. Read from
    the table on each call, never typed. None when no row holds one: a blank date
    is unknown, never a guess."""
    captured = pd.to_datetime(read_parquet("fact_fantasy_teams")["ledger_captured_at"],
                              utc=True, errors="coerce")
    newest = captured.max()
    return None if pd.isna(newest) else newest.tz_convert(LEAGUE_TZ).date().isoformat()


def roster_captured_at(season_id: str | None) -> str | None:
    """The oldest read instant among the season's rows of fact_fantasy_teams: the roster
    is as old as its oldest row. None when no row holds one."""
    roster = read_parquet("fact_fantasy_teams")
    captured = pd.to_datetime(roster.loc[roster["season"] == season_id, "roster_captured_at"],
                              utc=True, errors="coerce").dropna()
    return None if captured.empty else captured.min().isoformat()


def roster_captured_day(season_id: str | None) -> str | None:
    """The day of `roster_captured_at`, as an ISO day on the league's Eastern clock, so an
    evening read is not shown as the next day. The day the rows built from that roster, such
    as fact_rollover_label (#964), are from. None when there is no read time: never a guess."""
    at = roster_captured_at(season_id)
    return None if at is None else pd.Timestamp(at).tz_convert(LEAGUE_TZ).date().isoformat()


MINOR_CONTRACT = "Minor"


def carries_next_season(contract_ids: pd.Series) -> pd.Series:
    """Does each contract have a following year? The rule of the ETL's
    `carries_next_season` (the backend may not import it; a test holds the two
    equal): `Minor`, or a termed contract with contract_year < total_years,
    read from the published dim_contract. An unknown contract does not."""
    terms = read_parquet("dim_contract").set_index("contract_id")
    year = pd.to_numeric(contract_ids.map(terms["contract_year"]))
    total = pd.to_numeric(contract_ids.map(terms["total_years"]))
    termed = (year.notna() & total.notna() & (year < total)).fillna(False).astype(bool)
    return (contract_ids.eq(MINOR_CONTRACT).fillna(False) | termed).astype(bool)


def current_gsis(ids: pd.Series, links: pd.DataFrame) -> pd.Series:
    """`ids` with each id that dim_gsis_link replaced moved to the newest id at the end of its
    chain. An id with no link, and a null, stay. The rule of the ETL's `etl_helpers.current_gsis`
    (the backend may not import it; a test holds the two equal). A loop in the links stops at
    the id where it closes, so the page never hangs on one."""
    step = dict(zip(links["old_gsis_id"], links["new_gsis_id"]))
    if not step:
        return ids.copy()

    def newest(gsis_id):
        seen = {gsis_id}
        while gsis_id in step and step[gsis_id] not in seen:
            gsis_id = step[gsis_id]
            seen.add(gsis_id)
        return gsis_id

    return ids.where(~ids.isin(list(step)), ids.map(newest))


def minor_game_counts() -> tuple[dict[str, int], str | None]:
    """The career games of the newest capture of fact_nfl_minor_eligibility (02j, nflverse) by
    gsis_id, and the day of that capture as an ISO day; `({}, None)` while the table holds no
    capture. Each id is first moved to the newest one (dim_gsis_link), and a player left holding
    two ids in the capture has the larger count. Only the newest capture counts: a player it does
    not hold has no count, never an older one."""
    table = read_parquet("fact_nfl_minor_eligibility")
    days = pd.to_datetime(table["capture_date"], errors="coerce")
    newest = days.max()
    if pd.isna(newest):
        return {}, None
    rows = table[days == newest].dropna(subset=["gsis_id", "career_games"])
    ids = current_gsis(rows["gsis_id"], read_parquet("dim_gsis_link"))
    counts = rows["career_games"].astype(int).groupby(ids).max()
    return {str(g): int(n) for g, n in counts.items()}, newest.date().isoformat()


KEPT_DECISION = "kept"
# The four words of fact_rollover_label.decision (a test holds them equal to the table's check).
ROLLOVER_DECISIONS = (KEPT_DECISION, "let_go", "no_choice", "not_applicable")


def rollover_labels(season_id: str | None) -> pd.DataFrame:
    """The rows of fact_rollover_label of `season_id` (#559), empty for no season. Joined on
    the season: after the rollover the step writes nothing and its rows stay on the season
    that ended."""
    labels = read_parquet("fact_rollover_label")
    if season_id is None:
        return labels.iloc[0:0]
    return labels[labels["season_id"] == season_id]


def has_published_decision(labels: pd.DataFrame) -> bool:
    """Does any row of `labels` hold a decision (one of the four words)? Step 02m writes
    the free agents' rows with an empty decision while the window is open, and when no
    choice was read, so a row that exists is not a decision that is published (#964, F2).
    The one place that says so: the router and the cap room figure both ask it."""
    return bool(labels["decision"].astype("string").str.strip().isin(ROLLOVER_DECISIONS).any())


def next_cap_room_after_kept_free_agents(season_id: str | None) -> dict[str, dict]:
    """Each team's next-season cap room with its kept free agents taken off (#964): the
    published `cap_room` of the team's next season less `salary_next` of its `kept` rows in
    fact_rollover_label, for every team that table holds a row for in `season_id`. A copy
    whose contract already carries next season (`carries_next_season`: `Minor`, or a termed
    contract with a year to come, e.g. a kept player the commissioners relabelled early to
    a label that carries) is left out: next season's cap row counts it already. A contract
    of one year in all, such as `X`, does not carry, so its price comes off.
    A kept copy with no `salary_next` makes `value` None (unknown, never zero) and is
    listed in `unpriced` by scorer_id. A team with no row has no entry, and neither does
    any team while the table is empty, holds no row of the season or holds no decision at
    all (`has_published_decision`): the cap room then stands as it was before the choices.
    Computed here once; the Contracts page prints it and the overview page reads it too."""
    labels = rollover_labels(season_id)
    if labels.empty or not has_published_decision(labels):
        return {}
    cap = read_parquet("fact_team_cap")
    cap = cap[cap["is_current_season"] == False].sort_values("season_id")  # noqa: E712 -- a nullable boolean column
    room = {str(t): v for t, v in zip(cap["team_key"], cap["cap_room"])}
    kept = labels[labels["decision"] == KEPT_DECISION]
    kept = kept[~carries_next_season(kept["contract_now"]).to_numpy()]
    out: dict[str, dict] = {}
    for team_key in sorted(set(labels["team_key"].dropna().astype(str))):
        mine = kept[kept["team_key"] == team_key]
        missing = mine[mine["salary_next"].isna()]
        base = room.get(team_key)
        known = not len(missing) and base is not None and not pd.isna(base)
        out[team_key] = {
            "value": float(base) - float(mine["salary_next"].sum()) if known else None,
            "unpriced": sorted(str(s) for s in missing["scorer_id"]),
        }
    return out


STANCES = ("contending", "balanced", "future")

# Stance primarily selects a ranking *source*: a contending team is buying this
# season's production (DraftSharks' redraft tree), everyone else is buying the
# dynasty asset. There is exactly one dynasty board set, so balanced and future
# read the same boards -- which made them price identically, two of three
# stance chips a visible no-op. Future is therefore differentiated by an age
# tilt below (decision 2026-07-31); it is the one hand-set knob on the player
# side, and picks carry the matching one in pick_value.
_STANCE_RANK_KEYS = {
    "contending": ("dsr_overall_rank",),
    "balanced": ("ds_overall_rank",),
    "future": ("ds_overall_rank",),
}

# Only `future` tilts. Continuous in age rather than bucketed so nobody loses a
# chunk of value overnight on a birthday, and clamped at both ends so the tilt
# can shade a close trade without ever inverting a board's own ordering by more
# than the clamp allows. Pivot 26 = roughly the age at which a dynasty asset
# stops appreciating.
_AGE_PIVOT = 26.0
_AGE_SLOPE = 0.03
_AGE_CLAMP = (0.70, 1.20)
_STANCE_AGE_TILT = {"contending": False, "balanced": False, "future": True}


def _age_multiplier(ages: pd.Series) -> pd.Series:
    """Per-player youth premium for the future stance. Unknown birth_date -> 1.0
    (no tilt): a missing date is ignorance, not evidence that a player is old."""
    tilt = 1 + (_AGE_PIVOT - ages) * _AGE_SLOPE
    return tilt.clip(*_AGE_CLAMP).fillna(1.0)


def _player_ages() -> pd.DataFrame:
    """gsis_id -> age in years, from dim_nfl_players.birth_date."""
    players = read_parquet("dim_nfl_players")[["gsis_id", "birth_date"]].copy()
    born = pd.to_datetime(players["birth_date"], errors="coerce")
    players["age"] = (pd.Timestamp(date.today()) - born).dt.days / 365.25
    return players[["gsis_id", "age"]]


def _latest_overall_ranks(rank_keys: tuple[str, ...]) -> pd.DataFrame:
    """The requested *_overall_rank rows, at each series' own latest snapshot.

    Not a single global max(snapshot_date): the sources refresh on independent
    cadences, so a global max would silently drop every source but the most
    recently scraped one. A series here is (source_name, format, metric_key) --
    the same source ranks several formats, each its own board.
    """
    eav = read_parquet("fact_dynasty_ranking_metrics")
    ranks = eav[eav["metric_key"].isin(rank_keys)].copy()
    if ranks.empty:
        return ranks
    series = ["source_name", "format", "metric_key"]
    newest = ranks.groupby(series)["snapshot_date"].transform("max")
    return ranks[ranks["snapshot_date"] == newest].dropna(subset=["gsis_id"])


def _position_fpts() -> pd.DataFrame:
    """gsis_id -> fantasy points, from the newest Fantrax player-universe
    capture. This is the fallback ordering for players no expert board covers
    (~3% of rostered copies on the dynasty pool, ~8% on redraft, worst at QB)."""
    adp = read_parquet("fact_fantrax_adp")
    adp = adp[adp["capture_date"] == adp["capture_date"].max()]
    adp = adp.dropna(subset=["gsis_id", "fpts"])
    return (
        adp.sort_values("fpts", ascending=False)
        .drop_duplicates("gsis_id")[["gsis_id", "fpts"]]
    )


def position_ceilings() -> pd.DataFrame:
    """position_group -> ceiling (0-100), the cross-position scarcity
    multiplier from dim_position_ceiling's conference-averaged `ALL` row."""
    c = read_parquet("dim_position_ceiling")
    c = c[c["snapshot_date"] == c["snapshot_date"].max()]
    return c[c["conference"] == "ALL"][["position_group", "ceiling"]]


def player_values(stance: str) -> pd.DataFrame:
    """One row per gsis_id: `value` = position ceiling x within-position percentile.

    Columns: gsis_id, position_group, percentile, ceiling, value, is_ranked.

    The percentile is computed **within a position group**, never across a
    whole format pool. That is the fix for the defect this module used to
    have: the old blend ranked a DB against every other DB *and* against every
    WR in the same pool depending on format, then summed offense and IDP
    percentiles as if they were one currency. An 80th-percentile DB and an
    80th-percentile QB are drawn from unrelated pools; only after each is
    multiplied by its position's ceiling are the two numbers comparable.

    Players no board covers fall back to their within-position fantasy-points
    percentile, on the same 0-1 scale, so the tail is ordered by production
    rather than dropped to zero.

    The `future` stance additionally folds `_age_multiplier` into the
    *ranking*: `score = board_percentile * age_tilt`, re-ranked within
    (board, position_group) to a new percentile before the ceiling
    multiply. Folding it in pre-ceiling (rather than post-hoc on the
    finished value) means it cannot push a value past its position's
    ceiling by construction -- no clamp needed. Scoped to the ranked pool
    only; the fpts fallback pool is untouched.
    """
    if stance not in _STANCE_RANK_KEYS:
        raise ValueError(f"unknown stance {stance!r}; expected one of {STANCES}")

    players = read_parquet("dim_nfl_players")[["gsis_id", "position_group"]]
    ceilings = position_ceilings()
    positions = set(ceilings["position_group"])

    ranks = _latest_overall_ranks(_STANCE_RANK_KEYS[stance])
    ranks = ranks.merge(players, on="gsis_id", how="left")
    ranks = ranks[ranks["position_group"].isin(positions)]

    # Percentile within (board, position): each board is scored on its own
    # depth at that position, so a 52-QB board and a 206-WR board contribute
    # equally instead of the deeper board dominating the average.
    board = ["source_name", "format", "metric_key", "position_group"]
    n = ranks.groupby(board)["metric_num"].transform("size")
    # metric_num is a rank -- 1 is best, so invert. Denominator n keeps the
    # last-ranked player just above 0 rather than at it; being ranked at all
    # should outvalue being unranked with the same production.
    place = ranks.groupby(board)["metric_num"].rank(method="min", ascending=True)
    ranks = ranks.assign(percentile=(n - place + 1) / n)

    # future stance: fold the age tilt into the ranking, not the finished
    # value, so a tilt >1.0 can never push a player past its ceiling (ADR-0013
    # decision 5). score = board_percentile * age_tilt, re-ranked within
    # (board, position_group) -- the top scorer is always exactly 1.0 by
    # construction, same as the untilted percentile above.
    if _STANCE_AGE_TILT[stance]:
        ranks = ranks.merge(_player_ages(), on="gsis_id", how="left")
        ranks["score"] = ranks["percentile"] * _age_multiplier(ranks["age"])
        place2 = ranks.groupby(board)["score"].rank(method="min", ascending=False)
        ranks["percentile"] = (n - place2 + 1) / n
        ranks = ranks.drop(columns=["age", "score"])

    ranked = (
        ranks.groupby(["gsis_id", "position_group"], as_index=False)["percentile"]
        .mean()
        .assign(is_ranked=True)
    )

    # Unranked players are ordered among themselves by fantasy points, then
    # compressed into the band *below* the worst ranked player at that
    # position. Ranking them on the open 0-1 scale instead would put the best
    # unranked QB at 1.0 -- ahead of every quarterback the experts actually
    # rated -- because his pool is only the leftovers. The boards run ~900
    # deep, so unranked means deep bench, and the floor is the right ceiling
    # for them.
    floor = (
        ranked.groupby("position_group")["percentile"].min().rename("floor")
    )
    fpts = _position_fpts().merge(players, on="gsis_id", how="left")
    fpts = fpts[fpts["position_group"].isin(positions)]
    fpts = fpts[~fpts["gsis_id"].isin(set(ranked["gsis_id"]))].copy()
    fpts["within"] = fpts.groupby("position_group")["fpts"].rank(pct=True)
    fpts = fpts.merge(floor, on="position_group", how="left")
    fpts["percentile"] = fpts["within"] * fpts["floor"].fillna(1.0)
    fallback = fpts[["gsis_id", "position_group", "percentile"]].assign(is_ranked=False)

    out = pd.concat([ranked, fallback], ignore_index=True)
    out = out.merge(ceilings, on="position_group", how="left")
    out["value"] = out["ceiling"] * out["percentile"]

    return out


def _started_seasons(periods: pd.DataFrame | None) -> set:
    """Seasons whose period 1 has started (start_at in dim_scoring_period)."""
    if periods is None or periods.empty:
        return set()
    first = periods[periods["period"] == 1]
    start = pd.to_datetime(first["start_at"], utc=True)
    return set(first.loc[start <= pd.Timestamp.now(tz="UTC"), "season_id"])


def _skipped_slots(grid: pd.DataFrame, periods: pd.DataFrame | None = None) -> pd.Series:
    """True for each unmade slot of a draft that is over.

    fact_draft_pick holds every slot of a draft, made or not, one grid per
    (draft_season, division_id) with overall_slot running 1..N. No status
    column says a draft is over, so it is read off the grid: the draft is over
    for a division once its last slot is made. Every unmade slot before that
    was skipped for good and is no longer a pick. While the last slot is
    unmade the draft is open and nothing is dropped.

    A second sign: once period 1 of the draft's season has started
    (`periods`, dim_scoring_period) the draft is over whatever its last slot
    says, so a draft whose last slot was itself skipped is no longer open.
    With no such period the first rule stands alone.
    """
    key = [grid["draft_season"], grid["division_id"]]
    last_slot = grid.groupby(key)["overall_slot"].transform("max")
    last_made = (grid["overall_slot"] == last_slot) & grid["is_made"]
    over = last_made.groupby(key).transform("any")
    over = over | grid["draft_season"].isin(_started_seasons(periods))
    return over & ~grid["is_made"]


def _read_periods() -> pd.DataFrame:
    return read_parquet("dim_scoring_period")


def _holder_division(picks: pd.DataFrame, teams: pd.DataFrame) -> pd.Series:
    """The division's name of the team that holds each pick (current_owner)."""
    return picks["current_owner"].map(dict(zip(teams["team_key"], teams["division"])))


def draft_pick_inventory() -> pd.DataFrame:
    """Real fact_draft_pick (completed 2026 startup draft, slotted) + real
    fact_draft_pick_future (2027-2028 rounds 1-5, unslotted -- pre-draft picks
    have no pick_in_round/overall_slot yet). Both are real Fantrax data as of
    2026-07-18 (notebooks/04u_fantrax_public_api.py, getDraftPicks): the
    future table's `current_owner` already reflects any pick-for-pick trades
    executed on-platform. `is_slotted` replaces the old `is_synthetic` flag
    now that nothing here is synthesized.

    An unmade slot of a finished draft is not a pick (see _skipped_slots), so
    it is dropped here, once, and every reader of the inventory agrees: the
    listing, the pick values, the trade check and the export.

    A future pick leaves the list when fact_draft_pick holds a grid of the
    same draft_season and the same division, the division being the name read
    through dim_fantasy_teams from the team that holds the pick (never
    original_owner, which 02d works out from round 1, and never division_id,
    which a renewed league may change). A blank division matches nothing.
    Once period 1 of a season has started none of its future picks is listed.
    """
    periods = _read_periods()
    teams = read_parquet("dim_fantasy_teams")

    real = read_parquet("fact_draft_pick").copy()
    drafted = set(zip(real["draft_season"], _holder_division(real, teams)))
    real = real[~_skipped_slots(real, periods)].reset_index(drop=True)
    real["is_slotted"] = True

    future = read_parquet("fact_draft_pick_future").copy()
    division = _holder_division(future, teams)
    matched = [
        pd.notna(d) and (s, d) in drafted for s, d in zip(future["draft_season"], division)
    ]
    future = future[~pd.Series(matched, index=future.index, dtype=bool)]
    future = future[~future["draft_season"].isin(_started_seasons(periods))]

    return pd.concat([real, future], ignore_index=True)


def player_age(gsis_id: str, players: pd.DataFrame | None = None) -> float | None:
    players = read_parquet("dim_nfl_players") if players is None else players
    row = players[players["gsis_id"] == gsis_id]
    if row.empty or pd.isna(row["birth_date"].iloc[0]):
        return None
    today = pd.Timestamp(date.today())
    return float((today - pd.to_datetime(row["birth_date"].iloc[0])).days / 365.25)
