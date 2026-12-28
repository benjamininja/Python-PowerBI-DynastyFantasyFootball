"""Team stance + risk-threshold inference (decisions #5-#8). Ephemeral --
computed fresh per request, no persistence (decision #12).

Decision #6 originally called for stance inference from "age-curve +
standings" -- no fact_standings/wins table exists in this repo yet
(confirmed 2026-07-17), so stance here is age-curve only until that data
exists; a future ETL source, not a Slice 2 blocker. Cap tightness (decision
#7) is a separate signal feeding risk_threshold, not stance.
"""

from __future__ import annotations

import pandas as pd

import data_access as da
import positional_strength as ps

_STANCE_YOUNG_AGE = 25.0  # avg age on contract below this -> Future-Focused
_STANCE_OLD_AGE = 27.5  # avg age on contract above this -> Contending
_STANCE_YOUNG_AGE_HIGH = 23.0  # below this, the age-curve signal is unambiguous -> high confidence
_STANCE_OLD_AGE_HIGH = 30.0  # above this, same -> high confidence

_RISK_LOW_HIGH = 0.05  # cap_room_pct below this -> "low" threshold, high confidence
_RISK_HIGH_HIGH = 0.40  # cap_room_pct above this -> "high" threshold, high confidence

# Fields that genuinely have no data source yet (no fact_nfl_season_injuries,
# and risk-tolerance inference is an explicit future grill -- see plan
# Round 2 punch list). These are always low-confidence, for every team.
_STATIC_LOW_CONFIDENCE_FIELDS = ["risk_tolerance", "injury_tolerance"]

_CLAIM_EVENT_TYPES = ["claim", "drop"]  # fact_roster_transactions.event_type
_CLAIM_WAIVER = "waiver"  # fact_roster_transactions.claim_method: the claim carried a bid
_CLAIM_FREE_AGENT = "free_agent"  # ...and: it carried none
_CLAIM_ACTIVITY_TOP_SHARE = 1 / 3  # this share of the league, by count -> "active"
_SCORE_PLACES = 9  # an activity score is a mean of shares; round so that equal sums tie


def roster_season() -> str | None:
    """The season of the roster: the newest `season` of fact_fantasy_teams. Every
    activity count takes this season only. None when the table holds none."""
    roster = da.read_parquet("fact_fantasy_teams")
    if "season" not in roster:
        return None
    seasons = roster["season"].dropna()
    return str(seasons.max()) if len(seasons) else None


def league_avg_age(players: str = "contract") -> pd.Series:
    """team_key -> the average age of the team's rostered copies in the set `players`
    ("contract": every copy not on contract FA, a Minor copy included; "all": every
    copy), by dim_nfl_players.birth_date. A team with no copy of a known age is
    absent. The one place the age is worked out: the stance reads the set contract,
    the overview file holds both."""
    roster = ps._pick_players(da.read_parquet("fact_fantasy_teams"), players)
    born = da.read_parquet("dim_nfl_players")[["gsis_id", "birth_date"]]
    born = born.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")
    r = roster[["team_key", "gsis_id"]].merge(born, on="gsis_id", how="inner").dropna(subset=["birth_date"])
    ages = (pd.Timestamp.today().normalize() - pd.to_datetime(r["birth_date"])).dt.days / 365.25
    return ages.groupby(r["team_key"]).mean()


def infer_stance(team_key: str) -> dict:
    avg_age = league_avg_age("contract").get(team_key)
    avg_age = None if avg_age is None or pd.isna(avg_age) else float(avg_age)
    if avg_age is None:
        stance, confidence = "Balanced", "low"
    elif avg_age < _STANCE_YOUNG_AGE_HIGH:
        stance, confidence = "Future-Focused", "high"
    elif avg_age < _STANCE_YOUNG_AGE:
        stance, confidence = "Future-Focused", "medium"
    elif avg_age > _STANCE_OLD_AGE_HIGH:
        stance, confidence = "Contending", "high"
    elif avg_age > _STANCE_OLD_AGE:
        stance, confidence = "Contending", "medium"
    else:
        stance, confidence = "Balanced", "medium"
    return {"stance": stance, "stance_confidence": confidence, "avg_roster_age": avg_age}


def infer_risk_threshold(team_key: str) -> dict:
    """Tighter cap (less remaining_cap_current_yr as a share of
    original_cap) -> lower risk threshold (less room to absorb a
    lopsided trade)."""
    teams = da.teams_with_cap()
    row = teams[teams["team_key"] == team_key]
    if row.empty:
        return {"risk_threshold": "medium", "risk_confidence": "low", "cap_room_pct": None}
    r = row.iloc[0]
    cap_room_pct = (
        float(r["remaining_cap_current_yr"] / r["original_cap"]) if r["original_cap"] else None
    )
    if cap_room_pct is None:
        threshold, confidence = "medium", "low"
    elif cap_room_pct < _RISK_LOW_HIGH:
        threshold, confidence = "low", "high"
    elif cap_room_pct < 0.10:
        threshold, confidence = "low", "medium"
    elif cap_room_pct > _RISK_HIGH_HIGH:
        threshold, confidence = "high", "high"
    elif cap_room_pct > 0.30:
        threshold, confidence = "high", "medium"
    else:
        threshold, confidence = "medium", "medium"
    return {"risk_threshold": threshold, "risk_confidence": confidence, "cap_room_pct": cap_room_pct}


def _league() -> pd.Index:
    return pd.Index(da.read_parquet("dim_fantasy_teams")["team_key"].unique())


def _tiers(counts: pd.Series, idle: pd.Series) -> pd.Series:
    """The one tier rule of every activity signal (owner's decision, 2026-10-11):
    a team with nothing to count (`idle`) is "inactive"; a count at or above that of
    the last team in the top _CLAIM_ACTIVITY_TOP_SHARE of the league is "active",
    every team tied at that count included; the rest are "occasional". The league is
    the index of `counts`."""
    if counts.empty:
        return pd.Series(dtype=object)
    top = max(1, int(len(counts) * _CLAIM_ACTIVITY_TOP_SHARE))
    cut = counts.sort_values(ascending=False).iloc[top - 1]
    return counts.ge(cut).map({True: "active", False: "occasional"}).mask(idle, "inactive")


def _season_window(season_id: str | None) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """[first moment of the season's first day, first moment of the day after its
    last day) from dim_season's fantasy dates, so both days count whole. None when
    the season has no usable row."""
    if season_id is None:
        return None
    seasons = da.read_parquet("dim_season")
    row = seasons[seasons["season_id"] == season_id]
    if row.empty:
        return None
    start = pd.to_datetime(row["season_fantasy_start_date"].iloc[0], errors="coerce")
    end = pd.to_datetime(row["season_fantasy_end_date"].iloc[0], errors="coerce")
    if pd.isna(start) or pd.isna(end):
        return None
    return start.normalize(), end.normalize() + pd.Timedelta(days=1)


def _trade_counts() -> pd.DataFrame:
    """Per team of dim_fantasy_teams, this season: `pieces_out` (rows of
    fact_trade_log whose team_key_from is the team), `pieces_in` (team_key_to) and
    `trade_count` (distinct transaction_id on either side). The season is the
    roster's; a trade belongs to it by its event_date, between the season's first
    and last day. A season with no dates counts no trade."""
    league = _league()
    log = da.read_parquet("fact_trade_log")
    window = _season_window(roster_season())
    if window is None:
        log = log.iloc[0:0]
    else:
        when = pd.to_datetime(log["event_date"], errors="coerce")
        log = log[(when >= window[0]) & (when < window[1])]
    parties = pd.concat([
        log[["transaction_id", "team_key_from"]].set_axis(["transaction_id", "team_key"], axis=1),
        log[["transaction_id", "team_key_to"]].set_axis(["transaction_id", "team_key"], axis=1)])
    return pd.DataFrame({
        "pieces_out": log.groupby("team_key_from").size().reindex(league, fill_value=0),
        "pieces_in": log.groupby("team_key_to").size().reindex(league, fill_value=0),
        "trade_count": parties.groupby("team_key")["transaction_id"].nunique().reindex(league, fill_value=0),
    }).astype(int)


def _claim_counts(method: str) -> pd.Series:
    """Per team of dim_fantasy_teams: its claim and drop rows of this season on the
    roster ledger whose `claim_method` is `method` (see _claim_activity)."""
    season = roster_season()
    ledger = da.read_parquet("fact_roster_transactions")
    moves = ledger[ledger["event_type"].isin(_CLAIM_EVENT_TYPES)
                   & ledger["claim_method"].eq(method).fillna(False).astype(bool)
                   & (ledger["season_id"] == season)]
    return moves.groupby("team_key").size().reindex(_league(), fill_value=0).astype(int)


def league_activity() -> pd.DataFrame:
    """The activity of the whole league, one row per team of dim_fantasy_teams, from
    the roster's season only: the trade counts of _trade_counts, `waiver_moves` and
    `free_agent_moves`, and the team's level.

    The level: each of three counts (trade pieces out plus in, waiver moves, free
    agent moves) gives the team its league rank as a share (ties share their average
    rank); `activity_score` is the mean of the three, so the counts weigh the same and
    a trade weighs by its pieces. No move of any kind is "inactive"; a score at or
    above that of the last team in the top third is "active"; the rest "occasional"."""
    out = _trade_counts()
    out["waiver_moves"] = _claim_counts(_CLAIM_WAIVER)
    out["free_agent_moves"] = _claim_counts(_CLAIM_FREE_AGENT)
    pieces = out["pieces_out"] + out["pieces_in"]
    shares = pd.concat([c.rank(pct=True) for c in (pieces, out["waiver_moves"], out["free_agent_moves"])], axis=1)
    out["activity_score"] = shares.mean(axis=1).round(_SCORE_PLACES)
    out["activity"] = _tiers(out["activity_score"], (pieces + out["waiver_moves"] + out["free_agent_moves"]).eq(0))
    return out


def infer_trade_activity(team_key: str, activity: pd.DataFrame | None = None) -> dict:
    """Real trade-activity signal (Phase A #5): the team's trades of this season
    (fact_trade_log's `transaction_id`, Fantrax's `txSetId`, either side), and the
    pieces it gave (`trade_pieces_out`) and got (`trade_pieces_in`). No asset-identity
    resolution needed: those columns come straight off Fantrax's own `cells` teamId.

    The tier is the team's rank on its pieces out plus in, by the rule of every
    activity signal (_tiers): a trade of 12 pieces weighs like six of 2."""
    counts = _trade_counts() if activity is None else activity
    pieces = counts["pieces_out"] + counts["pieces_in"]
    tier = _tiers(pieces, pieces.eq(0)).get(team_key, "inactive")
    mine = counts.loc[team_key] if team_key in counts.index else None
    trade_count, out, got = (0, 0, 0) if mine is None else (
        int(mine["trade_count"]), int(mine["pieces_out"]), int(mine["pieces_in"]))
    # A count of 0 doesn't distinguish "genuinely inactive owner" from "no
    # attractive offers came their way yet" -- only a nonzero count is a
    # real behavioral signal.
    confidence = "medium" if trade_count > 0 else "low"
    return {
        "trade_activity": tier,
        "trade_activity_confidence": confidence,
        "trade_count": trade_count,
        "trade_pieces_out": out,
        "trade_pieces_in": got,
    }


def _claim_activity(team_key: str, method: str, field: str, counts: pd.Series | None = None) -> dict:
    """One claim-activity signal (#68): the count of this team's claim and
    drop rows on the roster ledger whose `claim_method` is `method`, and the
    team's tier by that count. Read straight off fact_roster_transactions
    (02d has already parsed Fantrax's CLAIM/DROP rows and their bid cell), so
    no raw-JSON re-read.

    A drop made with a claim carries that claim's method, so the pair counts
    twice: it is two roster moves. A drop made on its own has no method and
    counts toward neither signal (owner's decision, 2026-10-11).

    Only the roster's season counts (fact_roster_transactions.season_id). The
    count grows all season and a fixed cut point drifts (4 or more made 18 of 28
    teams "active" five weeks in). The tier is therefore the team's rank inside
    the league (owner's decision, 2026-10-11), by the rule of _tiers. Each signal
    is ranked on its own count. `counts` is the league's counts when the caller
    has them already."""
    counts = _claim_counts(method) if counts is None else counts
    count = int(counts.get(team_key, 0))
    tier = _tiers(counts, counts.eq(0)).get(team_key, "inactive")
    # Same reasoning as trade activity: 0 doesn't distinguish "inactive
    # owner" from "no target worth a move yet".
    confidence = "medium" if count > 0 else "low"
    return {
        f"{field}_activity": tier,
        f"{field}_activity_confidence": confidence,
        f"{field}_count": count,
    }


def infer_waiver_activity(team_key: str, counts: pd.Series | None = None) -> dict:
    """Waiver churn (#68; design from #63): the team's bid claims, the ones
    the league's waiver run executes, and the drops made with them."""
    return _claim_activity(team_key, _CLAIM_WAIVER, "waiver", counts)


def infer_free_agent_activity(team_key: str, counts: pd.Series | None = None) -> dict:
    """Free-agency churn (#68): the team's claims made without a bid, after
    the waiver run, and the drops made with them."""
    return _claim_activity(team_key, _CLAIM_FREE_AGENT, "free_agent", counts)


def low_confidence_fields(profile: dict) -> list[str]:
    """Per-team low-confidence field list (Phase A #6): starts from the
    fields with no data source at all (_STATIC_LOW_CONFIDENCE_FIELDS), then
    adds any inferred field whose own confidence came back "low" for this
    particular team (e.g. no roster/cap row found), so the frontend's
    helper panel reflects this team's actual data gaps, not a fixed list."""
    fields = list(_STATIC_LOW_CONFIDENCE_FIELDS)
    if profile.get("stance_confidence") == "low":
        fields.append("stance")
    if profile.get("risk_confidence") == "low":
        fields.append("risk_threshold")
    if profile.get("trade_activity_confidence") == "low":
        fields.append("trade_activity")
    if profile.get("waiver_activity_confidence") == "low":
        fields.append("waiver_activity")
    if profile.get("free_agent_activity_confidence") == "low":
        fields.append("free_agent_activity")
    return fields


def build_profile(team_key: str, mode: str) -> dict:
    """mode: 'my' or 'counterparty' (decision #8 -- both auto-infer the
    same signals; counterparty additionally reports which fields have no
    data-driven signal, for the frontend's helper panel)."""
    activity = league_activity()
    profile = {
        "team_key": team_key,
        "mode": mode,
        **infer_stance(team_key),
        **infer_risk_threshold(team_key),
        **infer_trade_activity(team_key, activity),
        **infer_waiver_activity(team_key, activity["waiver_moves"]),
        **infer_free_agent_activity(team_key, activity["free_agent_moves"]),
    }
    if mode == "counterparty":
        profile["low_confidence_fields"] = low_confidence_fields(profile)
    return profile
