# %% [markdown]
# # 04a_fantrax_weekly_scrape  (parsers and config; no sign-in)
#
# **Retired 2026-12-26 (#857) — the sign-in and browser capture.** Since
# 2026-11-28 nothing signs in to Fantrax (#760). The Playwright scraper, its
# login and second-factor code, and the `--backfill-gp` / `--rebuild-week`
# command line are removed. What stays turns saved Players-grid JSON into the
# `fact_fantrax_adp` shape (`player_stats_to_frame`, `check_universe`,
# `load_fact`), plus the config and the week label other scripts read.
#
# **Retired 2026-07-31 — the `getDraftRanks` board.** Fantrax kills that method
# once the startup draft completes ("The draft has already been completed"), and
# its parser (`extract_ranked_board`) was asymmetric anyway: it kept offense only
# where Fantrax's *global* (offense-only, redraft) ADP was non-null while keeping
# every rostered IDP, so the fact carried 39 QBs / 38 TEs against a true universe
# of 119 / 192. The Players grid applies one active-roster filter to both sides
# of the ball. `extract_ranked_board` / `board_to_frame` survive for replay of
# archived raw JSON only.
#
# **Read by:** `scripts/run_pipeline.py` (`CFG`, `derive_week_label`), `04s`
# and `04v` (`CFG`), `04v` (`resolve_season_or_projection`, `_cell_num`). `04m`, `04p`, `04r` and `04u` read `etl_helpers.CFG`, not this
# file's.
#
# **Truncation alarm:** `check_universe` gates a load on per-position minimums
# (`MIN_ACTIVE_BY_POS`). A short pull is refused — a truncated offense pool
# silently corrupts every value-over-replacement computation downstream.
#
# **Identity:** rows key on Fantrax `scorer_id`; `gsis_id` / `player_key` are joined
# from dim_fantrax_crosswalk (built by 04z). `age` is derived from dim_nfl_players
# via the crosswalk gsis_id — it's a registry attribute, not a board field.

# %%
# ---- Setup & Config ---------------------------------------------------------
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
import re
import sys

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd()):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_helpers as etl


@dataclass
class LeagueConfig:
    """Central config — Fantrax API, scheduling. Edit here only."""
    # --- Fantrax API (recovered from HAR) ---
    league_id: str = etl.LeagueConfig.fantrax_league_id
    endpoint: str = "https://www.fantrax.com/fxpa/req"
    # Stat timeframe is phase-aware (see resolve_season_or_projection):
    # preseason runs capture the season projection; once Week 1 completes,
    # in-season runs capture year-to-date actuals (real FPts + games played).
    projection_code: str = "PROJECTION_0_23l_SEASON"   # "Projected - Season"
    ytd_code: str = "SEASON_23l_YEAR_TO_DATE"          # "Reg Season - YTD"
    ui_version: int = 3
    api_version: str = "186.3.22"         # 'v' field; bump when Fantrax updates UI (STALE_CLIENT pageError)
    timezone: str = "America/Chicago"
    # refUrl for the RETIRED getDraftRanks call. Kept only so the dead code still
    # reads coherently; nothing live sends it.
    ref_url: str = (
        f"https://www.fantrax.com/fantasy/league/{etl.LeagueConfig.fantrax_league_id}/draft-ranking;"
        "seasonOrProjection=SEASON_23l_YEAR_TO_DATE?sortKey=ADP&sortDir=-1"
        "&rookie=false&view=RANKING&groupId=1010&posId="
    )
    # refUrl for the Players-grid call (getPlayerStats): the page the grid is
    # rendered from.
    players_ref_url: str = (
        f"https://www.fantrax.com/fantasy/league/{etl.LeagueConfig.fantrax_league_id}/players;"
        "statusOrTeamFilter=ALL;miscDisplayType=1;pageNumber=1"
    )
    # --- Scheduling / week derivation ---
    snapshot_season: int = 2026
    week1_thursday: str = "2026-09-10"        # TODO verify 2026 NFL Week-1 Thursday
    snapshot_week: int | str | None = None    # None=auto; int 1-18; or "PRE"
    preseason_label: str = "PRE"              # any run before Week-1 completes
    # --- Local paths ---
    data_dir: str = "data"
    raw_dir: str = "data/raw"
    fact_name: str = "fact_fantrax_adp"   # parquet fact: weekly ADP/salary snapshots
    crosswalk_name: str = "dim_fantrax_crosswalk"   # scorer_id -> gsis_id/player_key (built by 04z)
    # --- Players-grid pull (getPlayerStats): real season actuals incl. GP ---
    players_page_size: int = 500
    players_misc_display: str = "1"                          # detailed view -> splits + GP
    players_pos_groups: tuple = ("FOOTBALL_OFFENSE", "FOOTBALL_DEFENSE")
    # timeframeTypeCode for the grid. The projection vs actuals choice is
    # carried by seasonOrProjection, not by this -- YEAR_TO_DATE is what the
    # UI sends for both.
    grid_timeframe: str = "YEAR_TO_DATE"
    # --- Heuristics ---
    min_expected_rows: int = 50

    def __post_init__(self):
        # Anchor relative paths to the repo root (parent of notebooks/) so the
        # script reads <repo>/data regardless of the CWD it's launched from
        # (Task Scheduler, notebooks/, repo root). Absolute paths pass through.
        # __file__ is undefined when the source is exec'd as a code string, so
        # fall back to CWD-based discovery (find the dir containing notebooks/).
        _f = globals().get("__file__")
        if _f:
            _root = Path(_f).resolve().parent.parent
        else:
            _cwd = Path.cwd()
            _root = _cwd.parent if _cwd.name == "notebooks" else _cwd
        for _attr in ("data_dir", "raw_dir"):
            _v = getattr(self, _attr)
            if not Path(_v).is_absolute():
                setattr(self, _attr, str(_root / _v))


CFG = LeagueConfig()


# %%
# ---- Week derivation --------------------------------------------------------
def derive_week_label(cfg: LeagueConfig, run_dt: date | None = None) -> str:
    """
    Map a run date to a week LABEL: cfg.preseason_label ("PRE") for any run
    before the Monday after Week 1's Thursday, else the zero-padded Scoring
    Period holding the run, from dim_scoring_period (ADR-0020 decision 8).

    From the switch date on the label is the Scoring Period, which turns over
    on a Thursday evening, not the Monday turnover earlier rows carry. Where
    no period holds the run (the table is missing, or the season is over) it
    falls back to that Monday count, "01".."18". The PRE cutoff is unchanged,
    so run_pipeline.derive_phase gives the same phase for every date.
    Override with cfg.snapshot_week ("PRE" or an int).
    """
    if cfg.snapshot_week is not None:
        wk = cfg.snapshot_week
        return wk if isinstance(wk, str) else f"{wk:02d}"
    week1_monday = datetime.strptime(cfg.week1_thursday, "%Y-%m-%d").date() + timedelta(days=4)
    if (run_dt or etl.league_date()) < week1_monday:
        return cfg.preseason_label
    period = etl.scoring_period_on(run_dt)
    if period is not None:
        return f"{int(period['period']):02d}"
    weeks = ((run_dt or etl.league_date()) - week1_monday).days // 7 + 1
    return f"{max(1, min(18, weeks)):02d}"


def resolve_season_or_projection(cfg: LeagueConfig, run_dt: date | None = None) -> str:
    """
    Phase-aware stat timeframe. Preseason (week label == preseason_label) ->
    season projection (projected FPts/FP-G/GP); in-season -> year-to-date
    actuals. This drives what getDraftRanks returns in statsAll[2]/[3].
    """
    week = derive_week_label(cfg, run_dt)
    return cfg.projection_code if week == cfg.preseason_label else cfg.ytd_code


# %%
# Fallback defensive codes if dim_position isn't seeded yet (fresh clone /
# scheduled run before the dimension exists).
_IDP_POS_FALLBACK = {"DL", "LB", "DB", "EDGE", "CB", "S", "DT", "DE", "OLB", "ILB", "SS", "FS"}


def _idp_positions(cfg: LeagueConfig) -> set:
    """
    Defensive position codes, sourced from dim_position (single source of truth)
    so a new defensive code added there is picked up automatically. The hardcoded
    fallback is a strict subset, used only when dim_position.parquet is absent.
    """
    if etl.table_exists("dim_position"):
        try:
            dp = etl.read_table("dim_position")
            codes = set(dp.loc[dp["side_of_ball"] == "Defense", "position_raw"].str.upper())
            if codes:
                return codes
        except Exception as e:
            print(f"[warn] could not read dim_position ({e}); using IDP fallback set")
    return set(_IDP_POS_FALLBACK)


# Resolved once at import; offense/IDP split in extract_ranked_board uses it.
_IDP_POS = _idp_positions(CFG)


def _is_idp(scorer: dict) -> bool:
    """True if all eligible positions are defensive (IDP)."""
    raw_pos = re.sub(r"<[^>]+>", "", scorer.get("posShortNames", ""))
    return bool(raw_pos) and all(p.strip() in _IDP_POS for p in raw_pos.split(","))


def extract_ranked_board(raw: dict) -> list[dict]:
    """
    RETIRED 2026-07-31 — unreachable, and it was silently lossy.

    Dead because `getDraftRanks` itself is dead: once the startup draft
    completed, Fantrax answers it with "The draft has already been completed,
    thus you can no longer access this page" (see
    data/raw/fantrax_draftranks_2026_wkPRE.json). Nothing can call this.

    It was also asymmetric, which is why fact_fantrax_adp shipped a truncated
    offense universe for two months: offense survives the filter below only if
    it has a non-null Fantrax GLOBAL ADP -- and that ADP is offense-only
    redraft demand, ~282 players -- while IDP survives on active-roster status
    alone. Result: 1,374 IDP + 282 offense, i.e. 39 QBs and 38 TEs against a
    true active-roster universe of 119 and 192. Any value-over-replacement
    computation on that is nonsense for offense and fine for IDP.

    The live replacement is the Players grid (`getPlayerStats`) via
    player_stats_to_frame, which applies the SAME active-roster filter to both
    sides of the ball.

    Original docstring follows.

    Return the full board for this league: offense players with non-null ADP
    (Fantrax global ADP is offense-only) PLUS IDP players on real NFL rosters.

    IDP players have null ADP/percentOwned — Fantrax's global ADP reflects
    offense-only leagues. We still need them for salary, bye, Rk, and in-season
    FPts/FP/G. Filter: teamShortName != '(N/A)' identifies active-roster IDP
    players; '(N/A)' = cut/retired/unsigned.

    statsAll order: [bye, salary, score, fptsPerGame, adp, percentOwned].
    Offense rows sorted by ADP ascending; IDP rows appended (ADP null, no sort).
    """
    rows = raw["responses"][0]["data"]["fullStats"]

    offense = [r for r in rows
               if r.get("statsAll") and r["statsAll"][4] is not None
               and not _is_idp(r["scorer"])]
    offense.sort(key=lambda r: r["statsAll"][4])

    idp = [r for r in rows
           if _is_idp(r["scorer"])
           and r["scorer"].get("teamShortName", "(N/A)") != "(N/A)"]

    return offense + idp


# %%
# ---- Parse + load (board -> weekly parquet fact) ----------------------------
def _load_crosswalk(cfg: LeagueConfig) -> dict:
    """
    scorer_id -> (gsis_id, player_key) from dim_fantrax_crosswalk, if built.
    Missing file (first ever run) -> empty map; new scorer_ids stay null until
    04z_fantrax_crosswalk is (re)run to resolve them.
    """
    if not etl.table_exists(cfg.crosswalk_name):
        return {}
    xw = etl.read_table(cfg.crosswalk_name)
    return {r.scorer_id: (r.gsis_id, r.player_key) for r in xw.itertuples()}


def _fpts_rank(scored) -> dict:
    """
    (scorer_id, fpts) pairs -> {scorer_id: 1-based rank}, FPts descending: the
    shape of Fantrax's "Rk" (ranking based on fantasy points among all players).
    Players with no FPts are unranked (absent from the map -> null Rk). Ties keep
    input order.
    """
    ranked = sorted((p for p in scored if p[1] is not None and p[1] > 0),
                    key=lambda p: p[1], reverse=True)
    return {sid: i + 1 for i, (sid, _) in enumerate(ranked)}


def _overall_rank_map(raw: dict) -> dict:
    """
    Reproduce Fantrax's "Rk" for the draft-ranks board: rank the entire scorer
    pool by FPts (statsAll[2]) via _fpts_rank. In-season this is YTD-actual
    rank; preseason it's projected.
    """
    rows = raw["responses"][0]["data"]["fullStats"]
    return _fpts_rank((r["scorer"]["scorerId"], r["statsAll"][2])
                      for r in rows if r.get("statsAll"))


def _age_map(cfg: LeagueConfig, gsis_ids: set, as_of: date) -> dict:
    """
    gsis_id -> integer age (whole years) as of `as_of`, from
    dim_nfl_players.birth_date. Age is a player attribute (lives in the registry),
    not a Fantrax-board field — so we derive it via the crosswalk gsis_id rather
    than scraping a second endpoint. Missing registry/birth_date -> no entry.
    """
    if not etl.table_exists("dim_nfl_players"):
        return {}
    dp = etl.read_table("dim_nfl_players", columns=["gsis_id", "birth_date"])
    dp = dp[dp["gsis_id"].isin(gsis_ids) & dp["birth_date"].notna()]
    bd = pd.to_datetime(dp["birth_date"], errors="coerce")
    out = {}
    for gid, b in zip(dp["gsis_id"], bd):
        if pd.isna(b):
            continue
        out[gid] = as_of.year - b.year - ((as_of.month, as_of.day) < (b.month, b.day))
    return out


def board_to_frame(raw: dict, cfg: LeagueConfig = CFG) -> pd.DataFrame:
    """
    Flatten the ranked board into the fact_fantrax_adp shape.

    Grain: one row per scorer_id x season x week. FKs gsis_id / player_key come
    from dim_fantrax_crosswalk when present (null for unresolved scorer_ids — run
    04z to extend the crosswalk).

    statsAll order: [bye, salary, fpts, fpts_per_game, adp, percent_owned].
    Phase-aware: fpts/fpts_per_game are season projections preseason, YTD actuals
    in-season (see resolve_season_or_projection). overall_rank reproduces Fantrax's
    "Rk"; age is derived from dim_nfl_players via the crosswalk gsis_id.
    """
    week = derive_week_label(cfg)
    today = date.today()
    today_iso = today.isoformat()
    xwalk = _load_crosswalk(cfg)
    rank_map = _overall_rank_map(raw)
    board = extract_ranked_board(raw)

    gsis_ids = {g for g, _ in (xwalk.get(r["scorer"]["scorerId"], (None, None)) for r in board) if g}
    age_map = _age_map(cfg, gsis_ids, today)

    recs = []
    for r in board:
        s = r["scorer"]
        sid = s["scorerId"]
        gsis, pkey = xwalk.get(sid, (None, None))
        stats = r["statsAll"]
        recs.append({
            "scorer_id":       sid,
            "season":          cfg.snapshot_season,
            "week":            week,
            "capture_date":    today_iso,
            "player_name":     s.get("name"),
            "position_raw":    re.sub(r"<[^>]+>", "", s.get("posShortNames", "")).strip(),
            "nfl_team":        s.get("teamShortName"),
            "is_rookie":       bool(s.get("rookie")),
            "overall_rank":    rank_map.get(sid),         # Fantrax "Rk" (by FPts, all players)
            "adp":             stats[4],
            "salary":          r.get("salary"),
            "percent_drafted": r.get("percentDrafted"),
            "fpts":            stats[2],                  # total fantasy points
            "fpts_per_game":   stats[3],                  # FP/G
            "games_played":    None,                      # not on the draft-ranks board
            "age":             age_map.get(gsis),         # from dim_nfl_players (via crosswalk)
            "gsis_id":         gsis,   # FK -> dim_nfl_players (via crosswalk)
            "player_key":      pkey,   # FK -> dim_rookie_prospect (via crosswalk)
        })
    return pd.DataFrame.from_records(recs)


def _cell_num(x):
    """Fantrax cell content -> float | None. Handles '1,234', '27.31', '78%', '-'."""
    if x is None:
        return None
    x = str(x).replace(",", "").replace("%", "").strip()
    if x in ("", "-"):
        return None
    try:
        return float(x)
    except ValueError:
        return None


def player_stats_to_frame(responses: list, cfg: LeagueConfig,
                          season: int, week: str) -> pd.DataFrame:
    """
    Flatten paginated getPlayerStats pages into the fact_fantrax_adp shape (same
    columns as board_to_frame, with games_played populated). Columns are read by
    header shortName (not fixed index) since splits differ by position group.

    Filter: active NFL roster only (teamShortName != '(N/A)'). Dual-eligible
    players appear in both position-group pulls -> first occurrence wins.
    overall_rank is Fantrax's global scorer.rank when the pull serves one. BY_DATE
    pulls carry no Rk at all, so there it is derived from that
    pull's FPts over the whole pool (_fpts_rank; zero-FPts players stay null).
    Age comes straight from the grid's Age column (always present here, unlike
    the draft-ranks board).
    """
    today = date.today().isoformat()
    xwalk = _load_crosswalk(cfg)
    recs, seen, pool = [], set(), []
    for resp in responses:
        d = resp["responses"][0]["data"]
        hdr = {c.get("shortName"): i for i, c in enumerate(d["tableHeader"]["cells"])}
        for r in d.get("statsTable", []):
            s = r["scorer"]
            sid = s["scorerId"]
            if sid in seen:
                continue
            seen.add(sid)
            cells = r["cells"]

            def col(name):
                i = hdr.get(name)
                return cells[i].get("content") if (i is not None and i < len(cells)) else None

            fpts = _cell_num(col("FPts"))
            pool.append((sid, fpts))        # whole pool, before the active filter
            if s.get("teamShortName", "(N/A)") == "(N/A)":
                continue
            gsis, pkey = xwalk.get(sid, (None, None))
            age = _cell_num(col("Age"))
            gp = _cell_num(col("GP"))
            recs.append({
                "scorer_id":       sid,
                "season":          season,
                "week":            week,
                "capture_date":    today,
                "player_name":     s.get("name"),
                "position_raw":    re.sub(r"<[^>]+>", "", s.get("posShortNames", "")).strip(),
                "nfl_team":        s.get("teamShortName"),
                "is_rookie":       bool(s.get("rookie")),
                "overall_rank":    s.get("rank"),
                "adp":             _cell_num(col("ADP")),
                "salary":          _cell_num(col("Sal")),
                "percent_drafted": _cell_num(col("%D")),
                "fpts":            fpts,
                "fpts_per_game":   _cell_num(col("FP/G")),
                "games_played":    int(gp) if gp is not None else None,
                "age":             int(age) if age is not None else None,
                "gsis_id":         gsis,
                "player_key":      pkey,
            })
    # No Rk served (BY_DATE): rank the whole pool by this pull's FPts instead.
    # All-or-nothing per pull, so one partition never mixes Fantrax's scale with
    # the derived one.
    if not any(rec["overall_rank"] is not None for rec in recs):
        derived = _fpts_rank(pool)
        for rec in recs:
            rec["overall_rank"] = derived.get(rec["scorer_id"])
    return pd.DataFrame.from_records(recs)


def load_fact(df: pd.DataFrame, cfg: LeagueConfig = CFG) -> str:
    """
    Write this week's snapshot to the fact with replace-by-(season, week):
    each run scrapes the whole board for the current week, so the storage seam
    drops any existing rows for the (season, week) pairs in `df` and appends the
    fresh ones. This is truly idempotent (no orphan rows left behind when the
    board composition shifts between runs), unlike a plain key-level
    drop_duplicates.
    """
    # Safety net for a scorer repeated inside the batch (the seam refuses one).
    df = df.drop_duplicates(subset=["scorer_id", "season", "week"], keep="last")
    etl.write_table(cfg.fact_name, df, mode="replace_partition", keys=("season", "week"))
    return f"{cfg.data_dir}/{cfg.fact_name}.parquet"


# %%
# ---- Truncation alarm -------------------------------------------------------
# Minimum active-roster rows per position group expected from the Players grid,
# used as a truncation alarm. Floors, not targets -- ~90% of the in-season
# (53-man) universe, the smallest of the year: 2026 wk01 grid QB 107, RB 189,
# WR 306, TE 184, DL 428, LB 362, DB 464 (offseason 90-man grids run ~14%
# larger, e.g. 2025 YTD WR 386 / DB 562). If a pull comes in under these, the
# response was filtered or paged short and MUST NOT be loaded: a truncated
# offense pool (3-5x short) is exactly the bug that retired extract_ranked_board.
MIN_ACTIVE_BY_POS = {"QB": 95, "RB": 170, "WR": 275, "TE": 165,
                     "DL": 380, "LB": 325, "DB": 420}


def check_universe(df: pd.DataFrame, minimums: dict = None) -> dict:
    """Per-position active-roster counts + a pass/fail verdict per position.

    position_raw carries multi-eligibility strings ("DL,LB", "WR,DB"); count a
    player under every position they're eligible at, since that's how they're
    available to a roster slot.
    """
    minimums = MIN_ACTIVE_BY_POS if minimums is None else minimums
    counts = (df["position_raw"].fillna("").str.split(",")
              .explode().str.strip().value_counts().to_dict())
    return {p: (counts.get(p, 0), n, counts.get(p, 0) >= n)
            for p, n in sorted(minimums.items())}


if __name__ == "__main__":
    raise SystemExit("04a_fantrax_weekly_scrape.py no longer scrapes (#857): it signed in to "
                     "Fantrax, and nothing does since 2026-11-28 (#760). It holds the parsers "
                     "and the config other scripts import.")
