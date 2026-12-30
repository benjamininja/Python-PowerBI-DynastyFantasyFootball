"""The backend of GM Desk's Contracts page (#868): per team, every rostered copy with its
contract, its position group, the price of the FA choice and the commissioners' moves due on
it, beside the team's cap and dead money.

The ETL computes every figure once and publishes it; this router reads and joins the
published tables and computes none of the cap figures (ADR-0016's #97 amendment): the cap
for this season and the next from fact_team_cap, every dead money charge from
fact_dead_money, the day the dead money is from (#927) and the locked price of the FA choice
from fact_salary_price_list. The helpers that read them were those of the retired choices
and team pages. The Year-2 choice kind (`resign`) is not here: its rule waits for #560.
After the deadline (#964) each copy also carries its published row of fact_rollover_label
(the decision and the expected label and salary of next season), joined on season, team and
scorer_id, and each team the cap room that takes its kept free agents off
(da.next_cap_room_after_kept_free_agents). The page works out neither a label nor a salary.
Computed here and only exported (ADR-0012). No choice and no share state is read: they stay
live under row-level security."""

from __future__ import annotations

from datetime import date

import pandas as pd
from fastapi import APIRouter

import data_access as da
import positional_strength as ps
from routers import assets

router = APIRouter(prefix="/contracts", tags=["contracts"])

# The two lists of fact_contract_move this page shows, in the order a player's moves come
# (the decision list is left out: choice_kind says it). Held equal to the ETL's names by a test.
MOVE_LISTS = ("minor-to-1st", "expiring")
# The window of the ETL's lists: a list opens this many days before its deadline
# (notebooks/etl_contract_moves.SOON_DAYS; the backend may not import it, a test holds the two equal).
SOON_DAYS = 7
# A player is Minor-eligible while his career games are this many or fewer
# (notebooks/02j_nflverse_minor_eligibility.GAMES_LIMIT; the backend may not import it, a test holds the two equal).
GAMES_LIMIT = 20
FA_CONTRACT = "FA"
FIRST_CONTRACT = "1st"
KEPT_CONTRACT = "X"
FA_KIND = "fa_keep"
# The four words of fact_rollover_label.decision, held equal to the table's check by a test.
DECISIONS = da.ROLLOVER_DECISIONS
_LAST = float("inf")

SEASON_FIELDS = ("original_cap", "reinvestment_cap", "charged_salary", "ir_salary",
                 "minors_salary", "dead_money", "cap_room")
ASSUMED_SOURCE = "default"


def _text(value) -> str | None:
    return None if pd.isna(value) else str(value)


def _number(value) -> float | None:
    return None if pd.isna(value) else float(value)


def _instant(value) -> str | None:
    return None if pd.isna(value) else pd.Timestamp(value).isoformat()


def _day(value) -> str | None:
    """The ledger's drop_date is a naive timestamp: the page shows its calendar day
    as written, never shifted by a time zone."""
    return None if pd.isna(value) else pd.Timestamp(value).date().isoformat()


def _price_season(season_id: str | None) -> int | None:
    """The price list's season for the season the roster is in: the list's
    season is a start year and takes effect for the next one, so dim_season's
    season_start_year plus one (the rule scripts/load_contract_choices.py uses)."""
    if season_id is None:
        return None
    seasons = da.read_parquet("dim_season")
    start = seasons.loc[seasons["season_id"] == season_id, "season_start_year"]
    return int(start.iloc[0]) + 1 if len(start) else None


def _prices(price_season: int | None) -> dict[str, float]:
    """scorer_id -> salary for that season. A copy the pull did not hold is
    absent, and so is every copy while the list has no row for the season."""
    if price_season is None:
        return {}
    prices = da.read_parquet("fact_salary_price_list")
    prices = prices[(prices["season"] == price_season) & prices["salary"].notna()]
    return {str(s): float(v) for s, v in zip(prices["scorer_id"], prices["salary"])}


def _names()-> tuple[pd.DataFrame, pd.Series]:
    """The player dimension by gsis_id, and the crosswalk's name by scorer_id: the
    fallback for a drop whose player the dimension does not hold."""
    players = da.read_parquet("dim_nfl_players")[["gsis_id", "display_name", "position"]]
    players = players.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    crosswalk = da.read_parquet("dim_fantrax_crosswalk")[["scorer_id", "player_name"]]
    crosswalk = crosswalk.dropna(subset=["scorer_id", "player_name"]).drop_duplicates("scorer_id")
    return players, crosswalk.set_index("scorer_id")["player_name"]


def _seasons(cap: pd.DataFrame) -> list[dict]:
    rows = cap.sort_values("is_current_season", ascending=False)
    return [{"season_id": str(r.season_id), "is_current_season": bool(r.is_current_season),
             **{field: _number(getattr(r, field)) for field in SEASON_FIELDS}}
            for r in rows.itertuples(index=False)]


def _drops(dead: pd.DataFrame, players: pd.DataFrame, by_scorer: pd.Series) -> list[dict]:
    out = []
    for (_, scorer_id), group in dead.groupby(["transaction_id", "scorer_id"], sort=False):
        first = group.iloc[0]
        known = pd.notna(first["gsis_id"]) and first["gsis_id"] in players.index
        name = _text(players.at[first["gsis_id"], "display_name"]) if known else None
        if name is None:
            name = _text(by_scorer.get(str(scorer_id)))
        charges = group.sort_values("season_id")
        out.append({
            "scorer_id": str(scorer_id),
            "name": name,
            "position": _text(players.at[first["gsis_id"], "position"]) if known else None,
            "drop_date": _day(first["drop_date"]),
            "contract_id": _text(first["contract_id"]),
            "contract_value": _number(first["contract_value"]),
            "assumed": first["contract_source"] == ASSUMED_SOURCE,
            "charges": [{"season_id": str(c.season_id), "cap_hit_pct": _number(c.cap_hit_pct),
                         "dead_money": _number(c.dead_money)} for c in charges.itertuples(index=False)],
        })
    return sorted(out, key=lambda d: (d["drop_date"] or "", d["scorer_id"]))


def _charged(dead: pd.DataFrame, team_key: str, cap: pd.DataFrame) -> pd.DataFrame:
    """The team's charges of the seasons fact_team_cap holds for it, and no other:
    the list and the columns above it are the same two seasons, whatever the date
    (#907 is the backlog item for past seasons). A drop with no charge left has no
    row here, so it is not listed."""
    seasons = set(cap["season_id"])
    return dead[(dead["team_key"] == team_key) & dead["season_id"].isin(seasons)]


def _today() -> pd.Timestamp:
    return pd.Timestamp(date.today())


def _age(birth_date, today: pd.Timestamp) -> int | None:
    """Whole years on `today`; None when the table has no usable date."""
    born = pd.to_datetime(birth_date, errors="coerce")
    if pd.isna(born):
        return None
    return int(today.year - born.year - ((today.month, today.day) < (born.month, born.day)))


def _expiring_opens_on(season_id: str | None) -> str | None:
    """The day the Expiring list opens: the end_date of the season's last scoring period
    of the published calendar minus SOON_DAYS, the window of etl_contract_moves.status_for.
    None when the calendar has no period for the season."""
    if season_id is None:
        return None
    periods = da.read_parquet("dim_scoring_period")
    mine = periods[(periods["season_id"] == season_id)].dropna(subset=["period", "end_date"])
    if mine.empty:
        return None
    end = pd.to_datetime(mine.loc[mine["period"].idxmax(), "end_date"], errors="coerce")
    return None if pd.isna(end) else (end - pd.Timedelta(days=SOON_DAYS)).date().isoformat()


def _first_position(value) -> str | None:
    """The crosswalk's position_raw is the league's eligibility, one or more positions
    comma-separated: the first is the one the copy is listed under."""
    if pd.isna(value):
        return None
    first = str(value).split(",")[0].strip()
    return first or None


def _moves() -> dict[tuple[str, str], list[dict]]:
    moves = da.read_parquet("fact_contract_move")
    moves = moves[moves["list_name"].isin(MOVE_LISTS)].dropna(subset=["team_key", "scorer_id"])
    moves = moves.assign(_order=moves["list_name"].map(MOVE_LISTS.index))
    out: dict[tuple[str, str], list[dict]] = {}
    for row in moves.sort_values("_order", kind="stable").itertuples(index=False):
        out.setdefault((str(row.team_key), str(row.scorer_id)), []).append({
            "list_name": row.list_name, "move_to": _text(row.move_to),
            "reason": _text(row.reason), "status": _text(row.status)})
    return out


def _word(value) -> str | None:
    """A text cell as a word: stripped, and None for a missing or blank one."""
    text = _text(value)
    return None if text is None or not text.strip() else text.strip()


def _rollover(season_id: str | None) -> dict[tuple[str, str], dict]:
    """The published row of each copy of `season_id` in fact_rollover_label (#559), by team
    and scorer_id. Joined on the season too: after the rollover the step writes nothing and its
    rows stay on the season that ended, so a roster of the new season matches none of them.
    A decision outside the table's four words, and a contract_next that dim_contract does not
    hold, are written as empty: the page then says to check by hand, and prints no label it
    cannot vouch for. `action` is the commissioners' instruction; it is kept only where there
    is no decision, which is where the page says to check by hand.
    Is a decision published at all? Step 02m writes the free agents' rows with an empty
    decision while the window is open, and when no choice was read; until one row holds a
    decision (`da.has_published_decision`) a free agent's copy counts as one with no row, and
    that is told here and nowhere else (#964, F2). A copy that is not a free agent depends
    on no decision, so its row stays."""
    labels = da.rollover_labels(season_id).dropna(subset=["team_key", "scorer_id"])
    if labels.empty:
        return {}
    contracts = set(da.read_parquet("dim_contract")["contract_id"].dropna().astype(str))
    out = {}
    for row in labels.itertuples(index=False):
        decision, label = _word(row.decision), _word(row.contract_next)
        decision = decision if decision in DECISIONS else None
        out[(str(row.team_key), str(row.scorer_id))] = {
            "decision": decision,
            "contract_next": label if label in contracts else None,
            "salary_next": _number(row.salary_next),
            "action": _word(row.action) if decision is None else None,
        }
    return out


def _minor_games(contract_id, copy_moves: list[dict], gsis_id, counts: dict[str, int]) -> dict | None:
    """The games of a copy that is on Minor or has a row on the minor-to-1st list: the career games
    played (02j's newest capture, by the newest gsis_id), the limit, and the games left, never below
    zero. A copy with no count has the limit and null played and left, never a zero. Any other
    copy has None. Worked out here so the page adds up nothing."""
    if contract_id != da.MINOR_CONTRACT and not any(m["list_name"] == MOVE_LISTS[0] for m in copy_moves):
        return None
    played = counts.get(gsis_id) if gsis_id is not None else None
    return {"played": played, "limit": GAMES_LIMIT,
            "left": None if played is None else max(0, GAMES_LIMIT - played)}


def _terms() -> dict[str, tuple[int | None, int | None]]:
    """contract_id -> (contract_year, total_years) from the published dim_contract."""
    table = da.read_parquet("dim_contract").dropna(subset=["contract_id"])
    year = pd.to_numeric(table["contract_year"], errors="coerce")
    total = pd.to_numeric(table["total_years"], errors="coerce")
    return {str(c): (None if pd.isna(y) else int(y), None if pd.isna(t) else int(t))
            for c, y, t in zip(table["contract_id"], year, total)}


def _seasons_left(contract_id, terms: dict) -> int | None:
    """The seasons a contract still runs, this one counted: total_years minus contract_year plus 1.
    An FA copy has no term and is on this season only (1). A Minor has no contract year: his three
    seasons start on 1st, so his count is that of the first year of 1st (its total_years). None for
    a contract dim_contract does not hold or holds with no term. Worked out here so the page adds up nothing."""
    if contract_id == FA_CONTRACT:
        return 1
    if contract_id == da.MINOR_CONTRACT:
        year, total = 1, terms.get(FIRST_CONTRACT, (None, None))[1]
    else:
        year, total = terms.get(contract_id, (None, None))
    return None if year is None or total is None or total < year else total - year + 1


def _seasons_if_kept(contract_id, terms: dict) -> int | None:
    """For an FA copy only: the seasons it would hold once kept, this one and the X season. None
    for any other copy, and where dim_contract does not give the X contract a term."""
    if contract_id != FA_CONTRACT:
        return None
    kept = _seasons_left(KEPT_CONTRACT, terms)
    return None if kept is None else _seasons_left(FA_CONTRACT, terms) + kept


def _after_kept(figure: dict | None, players: list[dict]) -> dict | None:
    """The team's entry of da.next_cap_room_after_kept_free_agents, with the name of each
    kept player who has no price (the page names him). None when the table has no row of the team."""
    if figure is None:
        return None
    names = {p["scorer_id"]: p["name"] for p in players}
    return {"value": figure["value"], "unpriced": [names.get(s) for s in figure["unpriced"]]}


def _sort_key(player: dict, order: dict[str, tuple[float, float]]) -> tuple:
    """Offense then defense, by dim_position's two orders; within a position the highest
    price, then the highest salary, then the name, then scorer_id. What is unknown comes last."""
    side, position = order.get(player["position"], (_LAST, _LAST))
    price, salary, name = player["price"], player["salary"], player["name"]
    return (side, position, price is None, -(price or 0.0), salary is None, -(salary or 0.0),
            name is None, name or "", player["scorer_id"])


def _position_sides(groups: list[str]) -> list[dict]:
    """Each roster position (positional_strength._POSITIONS, as routers/overview.py limits its list; the
    other groups of dim_position, OL, ST and Pick, are no button of the page) in display order with its
    side of ball, `offense` or `defense`, from dim_position (the first position_raw alphabetically, as
    _position_sort_order picks its row). The side is null where the table has no column, no value or a
    value that is neither."""
    table = da.read_parquet("dim_position")
    sides: dict[str, str | None] = {}
    if "side_of_ball" in table.columns:
        table = table.sort_values("position_raw", kind="stable").drop_duplicates("position_group")
        for group, side in zip(table["position_group"], table["side_of_ball"]):
            text = None if pd.isna(side) else str(side).strip().lower()
            sides[group] = text if text in ("offense", "defense") else None
    return [{"position": group, "side": sides.get(group)} for group in groups if group in ps._POSITIONS]


def _salary_range(players: list[dict], groups: list[str]) -> dict[str, dict]:
    out = {}
    for group in groups:
        salaries = pd.Series([p["salary"] for p in players
                              if p["position"] == group and p["salary"] is not None], dtype="float64")
        out[group] = ({"low": None, "median": None, "high": None} if salaries.empty else
                      {"low": float(salaries.min()), "median": float(salaries.median()),
                       "high": float(salaries.max())})
    return out


@router.get("/roster")
def contracts() -> dict:
    roster = da.roster_with_cap_hit()
    seasons = roster["season"].dropna()
    season_id = str(seasons.max()) if len(seasons) else None
    price_season = _price_season(season_id)
    price = _prices(price_season)

    teams = da.read_parquet("dim_fantasy_teams")[["team_key", "team_name", "fantrax_team_id", "conference", "division"]]
    game_counts, games_as_of = da.minor_game_counts()
    newest_gsis = da.current_gsis(roster["gsis_id"], da.read_parquet("dim_gsis_link"))
    roster = roster.assign(newest_gsis_id=newest_gsis)
    cap_rows = da.read_parquet("fact_team_cap")
    dead = da.read_parquet("fact_dead_money")

    players, by_scorer = _names()
    detail = da.read_parquet("dim_nfl_players")[["gsis_id", "team_abbr", "birth_date"]]
    detail = detail.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    crosswalk = da.read_parquet("dim_fantrax_crosswalk")[["scorer_id", "position_raw", "nfl_team"]]
    crosswalk = crosswalk.dropna(subset=["scorer_id"]).drop_duplicates("scorer_id").set_index("scorer_id")

    positions = da.read_parquet("dim_position").dropna(subset=["position_raw", "position_group"])
    group_of = positions.drop_duplicates("position_raw").set_index("position_raw")["position_group"]
    sort_order = assets._position_sort_order()
    order = {g: (float(s), float(p)) for g, s, p in zip(
        sort_order.index, sort_order["side_of_ball_sort_order"], sort_order["position_sort_order"])
        if pd.notna(s) and pd.notna(p)}
    groups = sorted(order, key=order.get)
    moves = _moves()
    rollover = _rollover(season_id)
    decided_somewhere = da.has_published_decision(da.rollover_labels(season_id))
    after_kept = da.next_cap_room_after_kept_free_agents(season_id)
    today = _today()
    terms = _terms()

    listed = set(teams["team_key"])
    by_team: dict[str, list[dict]] = {}
    for row in roster.itertuples(index=False):
        if pd.isna(row.team_key) or pd.isna(row.scorer_id) or row.team_key not in listed:
            continue
        scorer_id = str(row.scorer_id)
        known = pd.notna(row.gsis_id) and row.gsis_id in players.index
        listed_as = crosswalk.loc[scorer_id] if scorer_id in crosswalk.index else None
        raw = _text(players.at[row.gsis_id, "position"]) if known else None
        if raw is None and listed_as is not None:
            raw = _first_position(listed_as["position_raw"])
        on_roster = pd.notna(row.gsis_id) and row.gsis_id in detail.index
        nfl_team = _text(detail.at[row.gsis_id, "team_abbr"]) if on_roster else None
        if nfl_team is None and listed_as is not None:
            nfl_team = _text(listed_as["nfl_team"])
        fa = row.contract_id == FA_CONTRACT
        copy_moves = moves.get((str(row.team_key), scorer_id), [])
        published = rollover.get((str(row.team_key), scorer_id)) if decided_somewhere or not fa else None
        decided = published is not None and published["decision"] is not None
        by_team.setdefault(row.team_key, []).append({
            "scorer_id": scorer_id,
            "name": (_text(players.at[row.gsis_id, "display_name"]) if known else None)
                    or _text(by_scorer.get(scorer_id)),
            "position": None if raw is None else _text(group_of.get(raw)),
            "nfl_team": nfl_team,
            "age": _age(detail.at[row.gsis_id, "birth_date"], today) if on_roster else None,
            "contract_id": _text(row.contract_id),
            "salary": _number(row.contract_value),
            "roster_slot": _text(row.roster_slot),
            "price": price.get(scorer_id) if fa else None,
            "choice_kind": FA_KIND if fa else None,
            "moves": copy_moves,
            "due": fa or bool(copy_moves) or decided,
            "rollover": published,
            "minor_games": _minor_games(row.contract_id, copy_moves, _text(row.newest_gsis_id), game_counts),
            "seasons": _seasons_left(row.contract_id, terms),
            "seasons_if_kept": _seasons_if_kept(row.contract_id, terms),
        })

    league = [p for rows in by_team.values() for p in rows]
    out = []
    for team_key, team_name, fantrax_team_id, conference, division in sorted(
            zip(teams["team_key"], teams["team_name"], teams["fantrax_team_id"], teams["conference"],
                teams["division"]), key=lambda team: team[0]):
        mine = cap_rows[cap_rows["team_key"] == team_key]
        current = mine[mine["is_current_season"] == True]  # noqa: E712 -- a nullable boolean column
        out.append({
            "team_key": team_key,
            "team_name": _text(team_name),
            "fantrax_team_id": _text(fantrax_team_id),
            "conference": _text(conference),
            "division": _text(division),
            "roster_captured_at": _instant(current["roster_captured_at"].iloc[0]) if len(current) else None,
            "seasons": _seasons(mine),
            "drops": _drops(_charged(dead, team_key, mine), players, by_scorer),
            "players": sorted(by_team.get(team_key, []), key=lambda p: _sort_key(p, order)),
            "next_cap_room_after_kept": _after_kept(after_kept.get(team_key), by_team.get(team_key, [])),
        })
    return {
        "season_id": season_id,
        "price_season": price_season,
        "dead_money_as_of": da.dead_money_as_of(),
        "rollover_as_of": da.roster_captured_day(season_id) if any(p["rollover"] for p in league) else None,
        "expiring_opens_on": _expiring_opens_on(season_id),
        "minor_games_as_of": games_as_of,
        "salary_range": _salary_range(league, groups),
        "positions": _position_sides(groups),
        "teams": out,
    }
