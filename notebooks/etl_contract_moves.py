"""The commissioners' contract lists (#545): Minor to 1st, Expiring and the
re-sign Decision table. One builder per list over the current Roster State
(`fact_fantasy_teams`), shared by the Review check `minor_contract`, the
`02k` step that publishes `fact_contract_move`, the xlsx, GM Desk (the Contracts
page and the front page) and the bot's `/contract-moves`. Pure functions:
tables in, a frame out."""
from __future__ import annotations

from datetime import date

import pandas as pd

import etl_minor_eligibility as minor_eligibility
from etl_minor_eligibility import MinorEligibility

LIST_MINOR, LIST_EXPIRING, LIST_DECISION = "minor-to-1st", "expiring", "decision"
LISTS = (LIST_MINOR, LIST_EXPIRING, LIST_DECISION)

DUE_NOW, DUE_SOON = "Due now", "Due within 7 days"
SOON_DAYS = 7
SOON_GAMES = (19, 20)

MINOR, FIRST, FA = "Minor", "1st", "FA"
EXPIRING_CONTRACTS = ("X", "6th", "Tag")
TAGGABLE = ("X", "6th")
DECISION_CONTRACTS = ("2nd", FA)

DRAFT_METHODS = frozenset({"startup_draft"})
CLAIM_METHOD, DROP_EVENT, TRADE_EVENT = "claim", "drop", "trade"

COLUMNS = ["list_name", "conference", "division", "team_key", "scorer_id", "gsis_id",
           "player_name", "position", "nfl_team", "contract_now", "move_to", "reason",
           "nfl_games", "roster_slot", "salary", "status"]
DTYPES = {"nfl_games": "Int64", "salary": "float64"}
KEY = ["list_name", "team_key", "scorer_id"]


def empty() -> pd.DataFrame:
    return pd.DataFrame({c: pd.Series(dtype=DTYPES.get(c, "object")) for c in COLUMNS})


def status_for(day: date, deadline: date, soon_days: int = SOON_DAYS) -> str | None:
    """`Due now` after the deadline, `Due within 7 days` up to 7 days before it
    (the deadline day included), nothing earlier."""
    if day > deadline:
        return DUE_NOW
    if (deadline - day).days <= soon_days:
        return DUE_SOON
    return None


def eligibility(fantrax: pd.DataFrame, computed: pd.DataFrame, crosswalk: pd.DataFrame | None = None,
                links: pd.DataFrame | None = None) -> MinorEligibility:
    """The merged minors eligibility the lists and `02d` read (#524): Fantrax's
    newest list stands until nflverse's next capture, then nflverse's count is
    the verdict, a scorer nflverse cannot place keeping the last verdict: Fantrax's,
    or in a season with no Fantrax capture of its own, the last entry of the
    season before (one verdict for every season on file, as `02d` reads it).
    No `crosswalk`: Fantrax's lists alone. An empty `fantrax` gives no entry
    when `computed` is empty too, so the caller must treat that as 'not
    comparable'."""
    return minor_eligibility.merge(fantrax, computed, crosswalk, links)


def nflverse_games(computed: pd.DataFrame, links: pd.DataFrame | None = None) -> pd.Series:
    """newest gsis_id -> career regular-season games on nflverse's newest
    capture (02j), read as the verdict reads it: ids moved through `links`
    (dim_gsis_link), the larger count kept when one player holds two ids."""
    if computed.empty:
        return pd.Series(dtype="int64")
    newest = computed[computed["capture_date"] == computed["capture_date"].max()]
    return minor_eligibility.one_row_per_player(newest, links).set_index("gsis_id")["career_games"]


def roster_copies(roster: pd.DataFrame, teams: pd.DataFrame, players: pd.DataFrame,
                  fantrax: pd.DataFrame, games: pd.Series | None = None,
                  links: pd.DataFrame | None = None) -> pd.DataFrame:
    """One row per rostered copy with team conference/division and the player's
    name, position and NFL team: dim_nfl_players first, Fantrax's own listing
    (its newest capture) for a scorer with no gsis_id, the scorer id last.
    `nfl_games` is nflverse's count for reference, looked up under the player's
    newest gsis_id when `links` (dim_gsis_link) is given."""
    out = roster.merge(teams[["team_key", "conference", "division"]], on="team_key", how="left")
    by_gsis = players.drop_duplicates("gsis_id").set_index("gsis_id")
    by_scorer = (fantrax.sort_values("capture_date", kind="stable")
                 .drop_duplicates("scorer_id", keep="last").set_index("scorer_id")
                 if not fantrax.empty else pd.DataFrame())
    if games is None or games.empty:
        out["nfl_games"] = float("nan")
    else:
        ids = out["gsis_id"]
        if links is not None and not links.empty:
            import etl_helpers
            ids = etl_helpers.current_gsis(ids, links)
        out["nfl_games"] = pd.to_numeric(ids.map(games))
    for col, nfl_col, fx_col in (("player_name", "display_name", "player_name"),
                                 ("position", "position", "position_raw"),
                                 ("nfl_team", "team_abbr", "nfl_team")):
        got = out["gsis_id"].map(by_gsis[nfl_col])
        if fx_col in by_scorer.columns:
            got = got.fillna(out["scorer_id"].map(by_scorer[fx_col]))
        out[col] = got
    out["player_name"] = out["player_name"].fillna(out["scorer_id"])
    return out


def _shape(rows: pd.DataFrame, list_name: str, move_to, reason, status) -> pd.DataFrame:
    if rows.empty:
        return empty()
    out = pd.DataFrame({
        "list_name": list_name,
        "conference": rows["conference"], "division": rows["division"],
        "team_key": rows["team_key"], "scorer_id": rows["scorer_id"], "gsis_id": rows["gsis_id"],
        "player_name": rows["player_name"], "position": rows["position"],
        "nfl_team": rows["nfl_team"], "contract_now": rows["contract_id"],
        "move_to": move_to, "reason": reason,
        "nfl_games": rows["nfl_games"],
        "roster_slot": rows["roster_slot"], "salary": rows["contract_value"],
        "status": status,
    }, index=rows.index)
    return out[COLUMNS].astype(DTYPES)


def _came_in_as_minor(copy_moves: pd.DataFrame, opener) -> bool:
    """One copy's moves (its Conference and player, every season, oldest first)
    and the inbound move that opened its current stint. A trade passes the copy
    on with its contract, so a traded copy is followed back, across seasons, to
    the latest non-trade move that brought it onto a roster; a draft pick came
    in as a Minor; a claim only when the latest drop before it, in the claim's
    own season, was on a Minor (a player on no roster on March 1 is a plain free
    agent, Ben's ruling of 2026-12-26, #553)."""
    origin = opener
    if opener["event_type"] == TRADE_EVENT:
        earlier = copy_moves[(copy_moves["event_seq"] < opener["event_seq"])
                             & copy_moves["event_type"].isin(sorted(DRAFT_METHODS | {CLAIM_METHOD}))]
        if earlier.empty:
            return False
        origin = earlier.iloc[-1]
    if origin["event_type"] in DRAFT_METHODS:
        return True
    if origin["event_type"] != CLAIM_METHOD:
        return False
    drops = copy_moves[(copy_moves["event_type"] == DROP_EVENT)
                       & (copy_moves["season_id"] == origin["season_id"])
                       & (copy_moves["event_seq"] < origin["event_seq"])]
    return not drops.empty and drops.iloc[-1]["contract_id"] == MINOR


def _ledger_stints(teams: pd.DataFrame, ledger: pd.DataFrame):
    """(team -> conference, the ledger's moves in `event_seq` order with their
    Conference, the open stints keyed by (team_key, scorer_id))."""
    import etl_cap as cap
    conference = dict(zip(teams["team_key"], teams["conference"]))
    moves = ledger[ledger["scorer_id"].notna()].assign(
        conference=ledger["team_key"].map(conference)).sort_values("event_seq", kind="stable")
    return conference, moves, cap.open_stints(moves).set_index(["team_key", "scorer_id"])


def ledger_behind(rows: pd.DataFrame, teams: pd.DataFrame, ledger: pd.DataFrame) -> pd.Series:
    """True per roster row on `FA` whose open stint on the ledger holds another
    label (#961). The ledger stands still between hand loads while the roster is
    new every day, so such a copy was claimed again after the ledger's last
    move, and the old stint says nothing about how it came in. A stint with no
    label, or no stint at all, is False: nothing is guessed either way."""
    out = pd.Series(False, index=rows.index)
    if ledger.empty or rows.empty:
        return out
    _, _, stints = _ledger_stints(teams, ledger)
    for i, r in rows[rows["contract_id"] == FA].iterrows():
        key = (r["team_key"], r["scorer_id"])
        if key in stints.index:
            label = stints.loc[key]["contract_id"]
            out[i] = bool(pd.notna(label) and label != FA)
    return out


def came_in_as_minor(rows: pd.DataFrame, teams: pd.DataFrame, ledger: pd.DataFrame) -> pd.Series:
    """True per roster row whose copy came onto a roster the way that earns a
    `Minor` (ADR-0019 amendment 2026-11-14, rules 2 and 5): a startup draft
    pick, or a dropped Minor claimed, even when the copy has since been traded.
    A copy is one player in one Conference, followed across seasons while it
    stays on rosters; moves are ordered by `event_seq`, as `02d` and
    `etl_cap.open_stints` order them. A row with no open stint on the ledger is
    False (nothing is guessed)."""
    out = pd.Series(False, index=rows.index)
    if ledger.empty or rows.empty:
        return out
    conference, moves, stints = _ledger_stints(teams, ledger)
    for i, r in rows.iterrows():
        key = (r["team_key"], r["scorer_id"])
        if key not in stints.index:
            continue
        opener = stints.loc[key]
        mine = moves[(moves["conference"] == conference.get(r["team_key"]))
                     & (moves["scorer_id"] == r["scorer_id"])]
        out[i] = _came_in_as_minor(mine, opener)
    return out


PAST_BY_NFLVERSE = "Past 20 games: nflverse counts the player at "


def _past_by_nflverse(rows: pd.DataFrame, since) -> pd.Series:
    """The reason of each copy nflverse's count puts past 20 games while
    Fantrax's last list (taken on `since`) still held it."""
    def why(games):
        count = "past game 20" if pd.isna(games) else f"{int(games)} games"
        return (f"{PAST_BY_NFLVERSE}{count}; "
                f"Fantrax's last list ({since.date()}) still held the player")
    return rows["nfl_games"].map(why).astype(object)


def minor_counts(lists: pd.DataFrame) -> dict:
    """The Minor to 1st rows counted by what says each one is due: nflverse's
    count past game 20 while Fantrax's last list held the copy, Fantrax's list
    without it, the move back to Minor, and the 7-day heads-up. Counts only."""
    rows = lists[lists["list_name"] == LIST_MINOR]
    due = rows["status"] == DUE_NOW
    to_first = rows["move_to"] == FIRST
    nflverse = rows["reason"].astype(str).str.startswith(PAST_BY_NFLVERSE)
    return {"past 20 games by nflverse": int((due & to_first & nflverse).sum()),
            "past 20 games by Fantrax's list": int((due & to_first & ~nflverse).sum()),
            "to Minor": int((due & ~to_first).sum()),
            "due within 7 days": int((rows["status"] == DUE_SOON).sum())}


def minor_rows(copies: pd.DataFrame, elig: MinorEligibility, teams: pd.DataFrame,
               ledger: pd.DataFrame) -> pd.DataFrame:
    """Minor to 1st, both directions (ADR-0019 decision 4 and Ben's ruling of
    2026-11-14), on the merged eligibility `elig` (Fantrax's newest list, or
    nflverse's count once it is newer: #524).
      - to 1st: on `Minor` and not on the list (past 20 games) is due now; the
        reason names the source that says so. On the list at 19 or 20 nflverse
        games is due within 7 days;
      - to Minor: on the list, on FA or 1st, and the copy came in by a draft or
        as a dropped Minor claimed while eligible. A pure free-agent claim on
        FA is correct and never listed. A copy on FA now whose open stint on
        the ledger holds another label is left out (`ledger_behind`, #961); the
        count is on the result's `attrs["ledger_behind"]`."""
    listed = elig.newest_ids
    on_minor = copies[copies["contract_id"] == MINOR]
    on_list = on_minor["scorer_id"].isin(listed)
    past = on_minor[~on_list]
    by_nflverse = past["scorer_id"].isin(elig.nflverse_past)
    near = on_minor[on_list & on_minor["nfl_games"].isin(SOON_GAMES)]
    wrong = copies[copies["contract_id"].isin([FA, FIRST]) & copies["scorer_id"].isin(listed)]
    wrong = wrong[came_in_as_minor(wrong, teams, ledger)]
    behind = ledger_behind(wrong, teams, ledger)
    wrong = wrong[~behind]
    nflverse_past = past[by_nflverse]
    parts = [
        _shape(past[~by_nflverse], LIST_MINOR, FIRST,
               "Past 20 games: Fantrax no longer lists the player as Minors-eligible", DUE_NOW),
        _shape(nflverse_past, LIST_MINOR, FIRST,
               _past_by_nflverse(nflverse_past, elig.fantrax_through) if len(nflverse_past) else "",
               DUE_NOW),
        _shape(near, LIST_MINOR, FIRST,
               "At 19 or 20 games: still on Minor, moves to 1st once past game 20", DUE_SOON),
        _shape(wrong, LIST_MINOR, MINOR,
               "Eligible and came in as a draft pick or a dropped Minor: belongs on Minor",
               DUE_NOW),
    ]
    out = pd.concat(parts, ignore_index=True) if any(len(p) for p in parts) else empty()
    out.attrs["ledger_behind"] = int(behind.sum())
    return out


def choice_days(window: pd.DataFrame, season_id: str) -> dict:
    """The season's deadline day of each choice kind (`resign`, `fa_keep`) from
    `dim_choice_window`: the day of `deadline_at` on the league's Eastern clock.
    A kind with no row is not in the answer, which means its window is not set."""
    mine = window[window["season_id"] == season_id].dropna(subset=["deadline_at"])
    return {r.choice_kind: pd.Timestamp(r.deadline_at).tz_convert("America/New_York").date()
            for r in mine.itertuples(index=False)}


def season_last_day(periods: pd.DataFrame, season_id: str) -> date | None:
    """The `end_date` of the season's last scoring period in `dim_scoring_period`.
    None when the calendar holds no period for the season."""
    mine = periods[periods["season_id"] == season_id].dropna(subset=["period", "end_date"])
    if mine.empty:
        return None
    return pd.Timestamp(mine.loc[mine["period"].idxmax(), "end_date"]).date()


def expiring_rows(copies: pd.DataFrame, day: date, final_period_end: date | None) -> pd.DataFrame:
    """Every rostered copy on X, 6th or Tag (bylaws 11.4.1). Rows exist only
    inside the status window of the season's final period; no final day means
    nothing is listed."""
    status = None if final_period_end is None else status_for(day, final_period_end)
    rows = copies[copies["contract_id"].isin(EXPIRING_CONTRACTS)]
    if status is None or rows.empty:
        return empty()
    move_to = rows["contract_id"].map(lambda c: "Tag or expire" if c in TAGGABLE else "Expire")
    reason = rows["contract_id"].map(
        lambda c: f"Final year on {c}: tag-eligible at season's end" if c in TAGGABLE
        else "Final year on a Tag: expires at season's end")
    return _shape(rows, LIST_EXPIRING, move_to, reason, status)


def decision_rows(copies: pd.DataFrame, day: date, resign_deadline: date | None,
                  fa_keep_deadline: date | None) -> pd.DataFrame:
    """Every rostered copy on 2nd or FA: the Year-2 re-sign decision (bylaws
    12.2-12.3, the `resign` deadline) and the FA extension decision (5.2, the
    `fa_keep` deadline). Rows run from 7 days before a kind's deadline up to
    the deadline day, and none after it: a decision past the deadline is locked
    and shown on the page, never due (#961). No deadline for a kind means its
    window is not set, and it lists nothing."""
    def status(deadline):
        return None if deadline is None or day > deadline else status_for(day, deadline)
    rows = copies[copies["contract_id"].isin(DECISION_CONTRACTS)].copy()
    rows["_status"] = rows["contract_id"].map(
        lambda c: status(fa_keep_deadline if c == FA else resign_deadline))
    rows = rows[rows["_status"].notna()]
    if rows.empty:
        return empty()
    is_fa = rows["contract_id"] == FA
    move_to = is_fa.map({True: "Keep (X next season), or let go at season's end",
                         False: "Re-sign, or keep to year 3"})
    reason = is_fa.map({True: "FA pickup: keep it by the re-sign deadline, or it returns to the pool at season's end",
                        False: "Year-2 contract: re-sign at the re-sign deadline"})
    return _shape(rows, LIST_DECISION, move_to, reason, rows["_status"])


def build_lists(roster: pd.DataFrame, teams: pd.DataFrame, players: pd.DataFrame,
                fantrax: pd.DataFrame, computed: pd.DataFrame, ledger: pd.DataFrame,
                day: date, resign_deadline: date | None, fa_keep_deadline: date | None,
                final_period_end: date | None,
                links: pd.DataFrame | None = None,
                crosswalk: pd.DataFrame | None = None) -> pd.DataFrame:
    """The three lists as one frame, sorted. An empty frame is a valid answer.
    `crosswalk` (dim_fantrax_crosswalk) lets nflverse's count decide after
    Fantrax's newest list; without it Fantrax's list alone decides. The
    result's `attrs["ledger_behind"]` counts the copies left out of the move
    back to Minor because the ledger is behind the roster (#961)."""
    copies = roster_copies(roster, teams, players, fantrax, nflverse_games(computed, links), links)
    minor = minor_rows(copies, eligibility(fantrax, computed, crosswalk, links), teams, ledger)
    parts = [p for p in (minor, expiring_rows(copies, day, final_period_end),
                         decision_rows(copies, day, resign_deadline, fa_keep_deadline)) if len(p)]
    if parts:
        out = pd.concat(parts, ignore_index=True).sort_values(
            ["list_name", "conference", "team_key", "player_name"], ignore_index=True)[COLUMNS]
    else:
        out = empty()
    out.attrs["ledger_behind"] = minor.attrs["ledger_behind"]
    return out
