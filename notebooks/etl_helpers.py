"""
etl_helpers.py — shared helpers for the dynasty fantasy football ETL pipeline.

Single source of truth for league config, name normalization, the player-key
hash, the HTTP session factory, and the rookie-ranking matcher/ingester. The
03x ranking notebooks, 03y/03z (alias + review apply), and the dimension seeds
import from here so the logic exists once.

Import pattern (notebooks run with CWD = repo root):

    import sys
    from pathlib import Path
    for _p in (Path.cwd() / "notebooks", Path.cwd()):
        if (_p / "etl_helpers.py").exists():
            sys.path.insert(0, str(_p)); break
    import etl_helpers as etl
    from etl_helpers import CFG, DATA, REVIEW, TODAY, ALIAS, clean_player_name, ...

Paths (DATA, REVIEW, ALIAS) are anchored to the repo root via LeagueConfig.__post_init__,
so notebooks write to <repo>/data regardless of the CWD they run from.
"""
import contextlib
import csv
import hashlib
import io
import json
import os
import re
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Callable, Collection, Literal, Mapping, NamedTuple, Sequence
from urllib.parse import quote

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from thefuzz import fuzz, process


# Repo root = parent of this file's dir (notebooks/). Used to anchor data paths so
# they resolve to the SAME place no matter the CWD a notebook is run from. Running
# from notebooks/ used to create a stray notebooks/data/ (relative "data" + mkdir).
_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class LeagueConfig:
    """Central config — all league rules live here, nowhere else."""
    draft_year: int = 2026
    total_cap: int = 300_000_000
    num_teams: int = 28
    num_conferences: int = 2
    initial_contract_years: int = 3
    extension_contract_years: int = 3
    fa_minimum_salary: int = 2_000_000
    data_dir: str = "data"
    review_dir: str = "data/review"
    raw_dir: str = "data/raw"
    fuzzy_auto_threshold: int = 90
    fuzzy_review_threshold: int = 70
    # Optional extras used by specific notebooks:
    team_sheet_id: str = "1Fiz_KHH5bexSAHIfL0uVIqgHU6jTgnOmDs86kjR8TZc"
    team_sheet_gid: str = "178660131"
    owner_sheet_gid: str = "1895987887"
    app_roles_sheet_gid: str = "1489461039"
    league_assoc_sheet_gid: str = "294450686"
    # The football league's Fantrax id: the one copy. 04a's LeagueConfig.league_id
    # and 01c's league filter both read it from here, and so do 04m, 04p, 04r and
    # 04u (with raw_dir above).
    fantrax_league_id: str = "v744203wmmvjqzv6"
    # The football league's key in shared.league (ADR-0026 decision 2 as amended
    # 2026-11-26, #675): the League Associations tab's Sport, lowercased, for the row
    # of fantrax_league_id. The access load stops when the tab and this disagree.
    football_league_key: str = "football"
    # The App roles tab's word for every league; the access tables store it as `*`.
    app_roles_all_leagues: str = "_ALL"
    # Table-name handles (crosswalk / alias notebooks reference CFG.<name>):
    fact_name: str = "fact_fantrax_adp"
    crosswalk_name: str = "dim_fantrax_crosswalk"
    nfl_players_name: str = "dim_nfl_players"
    rookie_prospect_name: str = "dim_rookie_prospect"
    alias_name: str = "dim_player_alias"
    close_day_weekday: int = 3
    # The weekday the run's weekly Discord digest is due (Monday = 0; ADR-0015 as
    # amended 2026-11-29 and 2026-12-23, #785, #823): the first daily run on or after it posts.
    digest_weekday: int = 1
    source_check_month: int = 5
    rookie_class_year: int = 2027
    rookie_class_combine_end: str = "2027-03-08"
    rookie_class_draft_end: str = "2027-05-01"

    def rookie_phase(self, on: "date | str") -> str:
        run_date = date.fromisoformat(on) if isinstance(on, str) else on
        if run_date <= date.fromisoformat(self.rookie_class_combine_end):
            return "pre_combine"
        if run_date <= date.fromisoformat(self.rookie_class_draft_end):
            return "post_combine"
        return "post_draft"

    def __post_init__(self):
        # Anchor relative data paths to the repo root → CWD-independent. (Absolute
        # paths, e.g. a Fabric abfss:// path, are left untouched.)
        if not Path(self.data_dir).is_absolute():
            self.data_dir = str(_ROOT / self.data_dir)
        if not Path(self.review_dir).is_absolute():
            self.review_dir = str(_ROOT / self.review_dir)
        if not Path(self.raw_dir).is_absolute():
            self.raw_dir = str(_ROOT / self.raw_dir)

    def path(self, name: str) -> str:
        # Absolute parquet path for a table name (data_dir is repo-root-anchored).
        return f"{self.data_dir}/{name}.parquet"


CFG    = LeagueConfig()
DATA   = Path(CFG.data_dir)
REVIEW = Path(CFG.review_dir)
TODAY  = date.today().isoformat()
ALIAS  = DATA / "dim_player_alias.parquet"   # persistent name->player_key decisions (03y/03z)
DATA.mkdir(exist_ok=True)
REVIEW.mkdir(parents=True, exist_ok=True)

ETL_USER_AGENT = ("MouseratDynastyETL/1.0 "
                  "(+https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/docs/DATA-USE.md)")

DEFAULT_HEADERS = {
    "User-Agent": ETL_USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# ── Name / key helpers ───────────────────────────────────────────────
def clean_player_name(name: str) -> str:
    # Normalize for matching: remove periods, collapse whitespace, lowercase.
    if pd.isna(name):
        return ""
    s = str(name).strip()
    s = s.replace(".", "").replace("\u00a0", " ")
    s = s.replace("\u2018", "'").replace("\u2019", "'").replace("`", "'")
    return " ".join(s.split()).lower()

# Aggressive name normalizer for fuzzy cross-source MATCHING only. Distinct from
# clean_player_name above: that one feeds the deterministic player_key hash and
# must stay byte-stable (changing it rewrites every key seeded in 01). This one
# additionally strips generational suffixes (jr/sr/ii..v) and apostrophes so
# Fantrax / dynasty-source names match the nflverse registry despite inconsistent
# suffix/apostrophe usage. Shared by resolve_dynasty_crosswalk (04h) and the
# Fantrax crosswalk (04z) so the matching rule lives in exactly one place.
_MATCH_SUFFIX = re.compile(r"\b(jr|sr|ii|iii|iv|v)\b")

def clean_name_for_match(name: str) -> str:
    if not isinstance(name, str):
        return ""
    n = name.lower().replace(".", "").replace("'", "").replace("\u2019", "")
    n = _MATCH_SUFFIX.sub("", n)
    return re.sub(r"\s+", " ", n).strip()

# ── Team names -> team ids (#770) ────────────────────────────────────
# Teams change their names often, so a source that names a team only by its
# name resolves it through the crosswalk dim_fantasy_team_alias, then the
# current names of dim_fantasy_teams, and only then by a fuzzy guess, in the
# project's bands: 90 or more is taken, 70 to 89 goes to the owner's list
# with its best guess, under 70 to the list with none, and two teams in one
# band always go to the list. A name is a row in the crosswalk, never an `if`.
TEAM_ALIAS_TABLE = "dim_fantasy_team_alias"
TEAM_NAME_TAKE, TEAM_NAME_REVIEW = CFG.fuzzy_auto_threshold, CFG.fuzzy_review_threshold
TEAM_NAME_REVIEW_PATH = REVIEW / "review_team_names.csv"
TEAM_NAME_REVIEW_COLS = ["name", "rows", "reason", "best_guess_team_key", "best_guess_team_name",
                         "best_guess_score", "fantrax_team_id"]
TEAM_NAME_REASONS = ("two_teams", "no_guess", "guess_70_89", "guess_90")


def clean_team_name(name) -> str:
    """A team name as the crosswalk keys it: trimmed, case-folded, its inner
    spaces collapsed. Anything but text is the empty name."""
    if not isinstance(name, str):
        return ""
    return " ".join(name.split()).casefold()


class TeamNames(NamedTuple):
    """The names that resolve a team with no guess."""
    lookup: dict      # name_clean -> (fantrax_team_id, "crosswalk" | "current")
    ambiguous: set    # name_clean the stored rows give to more than one team
    known: list       # every stored (name_clean, fantrax_team_id), for the fuzzy match


def team_names(teams: pd.DataFrame, aliases: pd.DataFrame | None = None) -> TeamNames:
    """The crosswalk's rows, then the current names of `teams`
    (dim_fantasy_teams). A name they give to two teams is ambiguous for good
    (#819): it resolves to neither. It is judged over every row, so a crosswalk
    row whose team id `teams` no longer holds still makes its name ambiguous;
    such a row neither resolves a name nor seeds a guess."""
    pairs = []
    if aliases is not None:
        pairs += [(n, f, "crosswalk") for n, f in zip(aliases["name_clean"], aliases["fantrax_team_id"])]
    pairs += [(clean_team_name(n), f, "current") for n, f in zip(teams["team_name"], teams["fantrax_team_id"])]
    held = set(teams["fantrax_team_id"])
    ids, lookup = {}, {}
    for name, team_id, origin in pairs:
        if not name or not isinstance(team_id, str) or not team_id:
            continue
        ids.setdefault(name, set()).add(team_id)
        if team_id in held:
            lookup.setdefault(name, (team_id, origin))
    ambiguous = {n for n, found in ids.items() if len(found) > 1}
    return TeamNames({n: v for n, v in lookup.items() if n not in ambiguous}, ambiguous,
                     sorted({(n, t) for n, found in ids.items() for t in found if t in held}))


class TeamMatch(NamedTuple):
    """A fuzzy match of one name. `fantrax_team_id` is set only when the guess
    is taken; `best_guess` is the best team, shown on a list row."""
    fantrax_team_id: str | None
    reason: str                    # one of TEAM_NAME_REASONS
    score: int | None
    best_guess: str | None


def _team_band(score) -> str:
    return "take" if score >= TEAM_NAME_TAKE else "review" if score >= TEAM_NAME_REVIEW else "none"


def match_team_name(name, known) -> TeamMatch:
    """`name` against every (name_clean, fantrax_team_id) in `known` with
    fuzz.token_sort_ratio, each team scored by its best name."""
    clean = clean_team_name(name)
    best = {}
    for candidate, team_id in known:
        score = fuzz.token_sort_ratio(clean, candidate)
        if score > best.get(team_id, -1):
            best[team_id] = score
    ranked = sorted(best.items(), key=lambda kv: (-kv[1], kv[0]))
    if not ranked or _team_band(ranked[0][1]) == "none":
        return TeamMatch(None, "no_guess", None, None)
    team_id, score = ranked[0]
    if len(ranked) > 1 and _team_band(ranked[1][1]) == _team_band(score):
        return TeamMatch(None, "two_teams", int(score), team_id)
    if _team_band(score) == "take":
        return TeamMatch(team_id, "guess_90", int(score), team_id)
    return TeamMatch(None, "guess_70_89", int(score), team_id)


def generate_player_key(name: str, position: str, school: str) -> str:
    # Deterministic 12-char MD5 hash -- matches keys generated in 01.
    raw = f"{clean_player_name(name)}|{str(position).upper().strip()}|{str(school).strip().lower()}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]

def parse_height_to_inches(ht_value) -> float | None:
    """
    Convert any height format to total inches.

    Handles:
      - Already numeric (assume inches if > 12, else feet)
      - "6'2\"" or "6'2" or "6'2"  ->  74
      - '6-2' or '6-02'            ->  74
      - '602' or '510' (NFL compact) ->  72 or 70
      - '6\' 2"' (space after foot) ->  74
      - None / NaN                  ->  None
    """
    if pd.isna(ht_value):
        return None

    # Already a number
    if isinstance(ht_value, (int, float)):
        if ht_value > 12:
            return float(ht_value)  # already inches
        else:
            return float(ht_value) * 12  # feet only

    s = str(ht_value).strip().replace("\\", "").replace('"', '').replace('\u00a0', ' ')

    # Try feet'inches pattern: 6'2, 6' 2
    for sep in ["'", "\u2019"]:
        if sep in s:
            parts = s.split(sep)
            try:
                feet = int(parts[0].strip())
                inches = int(parts[1].strip()) if parts[1].strip() else 0
                return float(feet * 12 + inches)
            except ValueError:
                continue

    # Try feet-inches: 6-2, 6-02
    if "-" in s:
        parts = s.split("-")
        try:
            feet = int(parts[0].strip())
            inches = int(parts[1].strip())
            return float(feet * 12 + inches)
        except ValueError:
            pass

    # Try NFL compact: '602' = 6ft 02in, '510' = 5ft 10in
    if s.isdigit() and len(s) == 3:
        feet = int(s[0])
        inches = int(s[1:])
        if inches < 12:
            return float(feet * 12 + inches)

    # Last resort: try direct numeric
    try:
        val = float(s)
        return val if val > 12 else val * 12
    except ValueError:
        return None

# ── Network ──────────────────────────────────────────────────────────
def _make_session(timeout_sec: int = 30, retries: int = 3, backoff: float = 2.0,
                  allowed_methods: Sequence[str] = ("GET",)) -> requests.Session:
    # Shared session factory: retry on timeout/5xx with exponential backoff.
    # backoff waits: 2s, 4s, 8s between attempts.
    session = requests.Session()
    retry = Retry(
        total=retries,
        backoff_factor=backoff,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=list(allowed_methods),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://",  adapter)
    return session


# Google Sheets read as a service account (#609). The workbook is Restricted, so
# a request with no token gets HTTP 401. The key file lives outside every repo
# and .env names its path; its content is read by google-auth alone.
SHEETS_KEY_ENV = "GOOGLE_SHEETS_KEY_FILE"
SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets.readonly"
SHEETS_API = "https://sheets.googleapis.com/v4/spreadsheets"


class SheetsAuthError(RuntimeError):
    # One line, names SHEETS_KEY_ENV, never a path, key text or upstream message.
    pass


def _sheets_token() -> str:
    import etl_run_log
    key_path = os.environ.get(SHEETS_KEY_ENV) or etl_run_log.env_value(SHEETS_KEY_ENV)
    if not key_path:
        raise SheetsAuthError(f"Sheets sign-in: {SHEETS_KEY_ENV} is not set in .env.")
    try:
        with open(key_path, "rb") as fh:
            fh.read(1)
    except (OSError, ValueError):
        raise SheetsAuthError(
            f"Sheets sign-in: the file named by {SHEETS_KEY_ENV} is missing or unreadable.") from None
    try:
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
    except ImportError:
        raise SheetsAuthError(
            "Sheets sign-in: the google-auth package is not installed (requirements.txt).") from None
    try:
        creds = service_account.Credentials.from_service_account_file(key_path, scopes=[SHEETS_SCOPE])
        creds.refresh(Request())
        token = creds.token
    except json.JSONDecodeError as e:
        raise SheetsAuthError(
            f"Sheets sign-in: Google did not accept the key named by {SHEETS_KEY_ENV} "
            f"(JSONDecodeError at line {int(e.lineno)} column {int(e.colno)}).") from None
    except Exception as e:
        raise SheetsAuthError(
            f"Sheets sign-in: Google did not accept the key named by {SHEETS_KEY_ENV} "
            f"({type(e).__name__}).") from None
    if not token:
        raise SheetsAuthError(f"Sheets sign-in: no token for the key named by {SHEETS_KEY_ENV}.")
    return token


def _sheets_get(session, token: str, url: str, params=None, expect: tuple = ()) -> dict:
    # The one place a Sheets request leaves: refuses an empty token, sends the
    # bearer token on every call, and checks the status and the JSON body. A 200
    # is not success: a body with an `error` key, or without a key in `expect`,
    # stops with the API's error status and no body text.
    if not token:
        raise SheetsAuthError(f"Sheets sign-in: no token, no request sent ({SHEETS_KEY_ENV}).")
    try:
        resp = session.get(url, params=params, timeout=30,
                           headers={"Authorization": f"Bearer {token}"})
    except requests.RequestException as e:
        raise RuntimeError(f"Google Sheets API: request failed ({type(e).__name__})") from None
    if resp.status_code != 200:
        try:
            status = resp.json()["error"]["status"]
        except (ValueError, KeyError, TypeError):
            status = "no status"
        raise RuntimeError(f"Google Sheets API: HTTP {resp.status_code} ({status})")
    try:
        body = resp.json()
    except ValueError:
        raise RuntimeError("Google Sheets API: body is not JSON") from None
    if not isinstance(body, dict):
        raise RuntimeError("Google Sheets API: body is not an object")
    if "error" in body:
        err = body["error"]
        status = err.get("status") if isinstance(err, dict) else None
        raise RuntimeError(f"Google Sheets API: error body ({status if isinstance(status, str) else 'no status'})")
    missing = [k for k in expect if k not in body]
    if missing:
        raise RuntimeError(f"Google Sheets API: body has no {missing}")
    return body


def _a1_col(index: int) -> str:
    letters, n = "", index + 1
    while n:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


class SheetsNumberCells(RuntimeError):
    # A column read as text held cells stored as numbers. One line: the column
    # and the sheet's row numbers, never a cell value.
    def __init__(self, column: str, rows: Sequence[int]):
        self.column, self.rows = column, list(rows)
        super().__init__(f"Google Sheets: {len(self.rows)} cell(s) of column {column} are stored as "
                         f"numbers (rows {', '.join(str(r) for r in self.rows)})")


def _sheet_columns(session, token: str, base: str, tab: str, header: list, names: list[str],
                   unformatted: bool = False) -> list[list]:
    # The named columns' cells, one list each (header cell first), by the values
    # API. `unformatted` asks for the stored values: a text cell arrives as a JSON
    # string and a number cell as a JSON number, so the two can be told apart.
    ranges = []
    for name in names:
        letter = _a1_col(header.index(name))
        ranges.append(("ranges", f"{tab}!{letter}:{letter}"))
    params = ranges + [("majorDimension", "COLUMNS")]
    if unformatted:
        params.append(("valueRenderOption", "UNFORMATTED_VALUE"))
    body = _sheets_get(session, token, f"{base}/values:batchGet", params, expect=("valueRanges",))
    cols = [(vr.get("values") or [[]])[0] for vr in body["valueRanges"]]
    if len(cols) != len(names):
        raise RuntimeError("Google Sheets API: reply has a different number of columns than asked")
    return cols


def read_sheet_tab(sheet_id: str, gid: str, columns: Sequence[str],
                   optional: Sequence[str] = (), *, text: Sequence[str] = (),
                   token: str | None = None, session=None) -> pd.DataFrame:
    # One tab of a Google Sheet as a DataFrame, signed in as the service account
    # with the read-only scope. Only the named columns leave the sheet: the tab's
    # header row is read to find them, then just their columns. A required
    # column absent from the header is left out, so the caller's own column
    # check raises as it did on the CSV download. Values are the displayed text,
    # run through pd.read_csv so dtypes and blanks match that download.
    # `text` names columns that must be text: they are read by their stored
    # values and kept as strings exactly as stored (a long id is never parsed as a
    # number), and a cell stored as a number raises SheetsNumberCells. Without
    # `text` the read is the one 01c has always made.
    token = _sheets_token() if token is None else token
    session = _make_session() if session is None else session
    base = f"{SHEETS_API}/{sheet_id}"
    meta = _sheets_get(session, token, base, {"fields": "sheets.properties(sheetId,title)"},
                       expect=("sheets",))
    title = next((s["properties"]["title"] for s in meta.get("sheets", [])
                  if str(s["properties"].get("sheetId")) == str(gid)), None)
    if title is None:
        raise RuntimeError(f"Google Sheets API: no tab with gid {gid}")
    tab = "'" + title.replace("'", "''") + "'"
    head = _sheets_get(session, token, f"{base}/values/{quote(tab + '!1:1', safe='')}",
                       expect=("range",))
    header = (head.get("values") or [[]])[0]
    wanted = [c for c in dict.fromkeys([*columns, *optional]) if c in header]
    if not wanted:
        return pd.DataFrame()
    as_text = [c for c in wanted if c in text]
    by_name = {}
    plain = [c for c in wanted if c not in as_text]
    if plain:
        by_name.update(zip(plain, _sheet_columns(session, token, base, tab, header, plain)))
    if as_text:
        stored = _sheet_columns(session, token, base, tab, header, as_text, unformatted=True)
        for name, cells in zip(as_text, stored):
            numbers = [i + 1 for i, v in enumerate(cells) if i > 0 and not isinstance(v, str)]
            if numbers:
                raise SheetsNumberCells(name, numbers)
            by_name[name] = cells
    cols = [by_name[c] for c in wanted]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(wanted)
    for i in range(1, max(len(c) for c in cols)):
        writer.writerow([c[i] if i < len(c) else "" for c in cols])
    buf.seek(0)
    return pd.read_csv(buf, dtype={c: str for c in as_text} or None)


FANTRAX_PUBLIC_API = "https://www.fantrax.com/fxea/general"
FANTRAX_PUBLIC_UA = ETL_USER_AGENT

# Since 2026-12-16 every fxea call needs an API key (#849). One single-league key
# per league, each a secret of the etl environment named FANTRAX_API_KEY_<LEAGUE>,
# <LEAGUE> being the league key upper-cased. A second league adds one entry to each
# table below and its own secret; the request code does not change. getPlayerIds
# names no league, so its sport picks the league whose key it takes (a
# single-league key covers it).
FANTRAX_API_KEY_ENV = "FANTRAX_API_KEY_{league}"
FANTRAX_LEAGUE_KEYS = {CFG.fantrax_league_id: CFG.football_league_key}
FANTRAX_SPORT_LEAGUE_KEYS = {"NFL": CFG.football_league_key}


class FantraxPublicError(RuntimeError):
    # A RuntimeError with a `kind`, so a reader that must keep its log public
    # (04u) can tell the four causes apart without printing the message:
    # no_key (no key set up, or an empty one), refused (HTTP not 200 or an
    # `error` body), no_answer (the request raised), unreadable (not JSON, not
    # an object, the key in the body, a missing `expect` key).
    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind = kind


def fantrax_api_key_env(league_id: str | None, sport: str | None = None) -> str:
    # The name of the environment variable that holds the key for the league
    # read, or for the sport when a call names no league. Raises, naming no
    # value, when no league is known for it.
    league = FANTRAX_LEAGUE_KEYS.get(league_id) if league_id else FANTRAX_SPORT_LEAGUE_KEYS.get(sport)
    if not league:
        raise FantraxPublicError("no_key", "Fantrax public: no API key is set up for "
                                 + (f"league {league_id}" if league_id else f"sport {sport}")
                                 + "; add the league to FANTRAX_LEAGUE_KEYS in etl_helpers.py")
    return FANTRAX_API_KEY_ENV.format(league=league.upper())


def fantrax_api_key_names() -> frozenset[str]:
    # Every API key name the league tables above can produce: the only FANTRAX_
    # names a scheduled workflow may hold (the #760 guard tests read this).
    leagues = {*FANTRAX_LEAGUE_KEYS.values(), *FANTRAX_SPORT_LEAGUE_KEYS.values()}
    return frozenset(FANTRAX_API_KEY_ENV.format(league=league.upper()) for league in leagues)


def _fantrax_api_key(league_id: str | None, sport: str | None) -> str:
    name = fantrax_api_key_env(league_id, sport)
    key = os.environ.get(name, "").strip()
    if not key:
        import etl_run_log
        key = (etl_run_log.env_value(name) or "").strip()
    if not key:
        raise FantraxPublicError("no_key", f"Fantrax public: the API key is not set. Set the environment variable {name} "
                                 "(a secret of the etl environment on the scheduled run) or put it in .env "
                                 "(a run by hand) and run again")
    return key


def fantrax_public_get(method: str, league_id: str | None, expect: tuple = (),
                       timeout_sec: int = 30, **params) -> dict:
    # Fantrax's public REST API (fxea/general). Every call carries the league's
    # API key (see FANTRAX_LEAGUE_KEYS), sent as `apiKey` in a POST JSON body and
    # never in the URL, so no URL, log or error text holds it. The other parameters
    # go in the query as before and are repeated in the body. Every error comes
    # back as HTTP 200 with an `error` object, so the body is checked too:
    # raises on a non-200, an `error` body, or a body missing any `expect` key.
    # A league-free method (getPlayerIds) passes league_id None. A missing key
    # stops here, before any request. Every message raised is scrubbed of the key.
    key = _fantrax_api_key(league_id, params.get("sport"))
    query = ({"leagueId": league_id} if league_id else {}) | params

    def fail(kind: str, message: str) -> FantraxPublicError:
        return FantraxPublicError(kind, message.replace(key, "<key>"))

    try:
        resp = _make_session(allowed_methods=("GET", "POST")).post(
            f"{FANTRAX_PUBLIC_API}/{method}", params=query, json=query | {"apiKey": key},
            headers={"User-Agent": FANTRAX_PUBLIC_UA}, timeout=timeout_sec)
    except requests.RequestException as e:
        raise fail("no_answer", f"Fantrax public {method}: request failed ({type(e).__name__})") from None
    if resp.status_code != 200:
        raise fail("refused", f"Fantrax public {method}: HTTP {resp.status_code}")
    try:
        body = resp.json()
    except ValueError:
        raise fail("unreadable", f"Fantrax public {method}: body is not JSON") from None
    if not isinstance(body, dict) or "error" in body:
        raise fail("refused" if isinstance(body, dict) else "unreadable",
                   f"Fantrax public {method}: error body "
                   f"({body.get('error') if isinstance(body, dict) else type(body).__name__})")
    if key in json.dumps(body):
        raise fail("unreadable", f"Fantrax public {method}: the response holds the API key; it is not returned or saved")
    missing = [k for k in expect if k not in body]
    if missing:
        raise fail("unreadable", f"Fantrax public {method}: body has no {missing}")
    return body


# getPlayerIds (fxea, sport=NFL) is the Fantrax identity source of the crosswalk
# (#519, #429). A record is {fantraxId, name, position, team?, ...ids}. Team
# defense rows carry `teamName` and a `#` id, and a position code from
# NON_PLAYER_POSITIONS; the team-level codes TK and TQB carry neither mark, so
# only their position code drops them. A player with no NFL team has team "(N/A)".
# The feed writes `name` surname first ("Surname, Given"); the crosswalk holds
# "Given Surname". `position` is the player's NFL position, not the league's
# eligibility, so it is kept as nfl_position and never written to position_raw.
PLAYER_ID_COLUMNS = ["scorer_id", "player_name", "nfl_position", "nfl_team"]
NON_PLAYER_POSITIONS = frozenset({"Tm", "DST", "TO", "TmD", "ST", "TK", "TQB"})
NAME_SUFFIXES = frozenset({"jr", "sr", "ii", "iii", "iv", "v"})
NO_TEAM = "(N/A)"
MIN_PLAYER_IDS = 1000


def given_first_name(name: str) -> str | None:
    # "Surname, Given" -> "Given Surname". Only the plain shape is turned round:
    # exactly one comma, text on both sides, and no suffix token (Jr, Sr, II...)
    # in either part. Any other shape returns None, because where a suffix goes
    # is a choice this step does not make; the row keeps the name it has.
    parts = [p.strip() for p in name.split(",")]
    if len(parts) != 2 or not all(parts):
        return None
    if {t.strip(".").lower() for t in " ".join(parts).split()} & NAME_SUFFIXES:
        return None
    return f"{parts[1]} {parts[0]}"


def parse_player_ids(body: dict, minimum: int = MIN_PLAYER_IDS) -> pd.DataFrame:
    # One row per player record of a getPlayerIds body, as PLAYER_ID_COLUMNS.
    # player_name is the given-first form, or None when given_first_name leaves
    # the record's name alone. Raises on a record that is not an object, one
    # missing its id, name or position, an id that differs from its key, or a
    # body with fewer than `minimum` players.
    rows = []
    for key, rec in body.items():
        if not isinstance(rec, dict):
            raise RuntimeError("Fantrax public getPlayerIds: a record is not an object")
        missing = [f for f in ("fantraxId", "name", "position") if not isinstance(rec.get(f), str) or not rec[f]]
        if missing:
            raise RuntimeError(f"Fantrax public getPlayerIds: a record has no {missing}")
        if rec["fantraxId"] != key:
            raise RuntimeError("Fantrax public getPlayerIds: a record's fantraxId differs from its key")
        if "teamName" in rec or "#" in key or rec["position"] in NON_PLAYER_POSITIONS:
            continue
        rows.append({"scorer_id": key, "player_name": given_first_name(rec["name"]),
                     "nfl_position": rec["position"], "nfl_team": rec.get("team") or NO_TEAM})
    if len(rows) < minimum:
        raise RuntimeError(f"Fantrax public getPlayerIds: {len(rows)} player rows, "
                           f"fewer than the {minimum} a full response holds")
    return pd.DataFrame(rows, columns=PLAYER_ID_COLUMNS)


def fantrax_player_ids(raw_path: str | Path | None = None, minimum: int = MIN_PLAYER_IDS) -> pd.DataFrame:
    # The Fantrax player identity rows (PLAYER_ID_COLUMNS) from getPlayerIds,
    # fetched live, or read from a saved copy of the response when raw_path is given.
    if raw_path is not None:
        body = json.loads(Path(raw_path).read_text(encoding="utf-8"))
        if not isinstance(body, dict) or "error" in body:
            raise RuntimeError("Fantrax public getPlayerIds: the saved file is not a player-id body")
    else:
        body = fantrax_public_get("getPlayerIds", None, sport="NFL")
    return parse_player_ids(body, minimum)


def apply_player_ids(universe: pd.DataFrame, ids: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    # Replace player_name and nfl_team of every universe row whose scorer_id
    # getPlayerIds knows. position_raw is the league's eligibility, which the
    # call does not carry, so it, is_rookie and every row the call does not know
    # stay as they are. A row whose id frame has no name (given_first_name left
    # it alone) keeps its own name. Returns the new frame and counts.
    ident = ids.drop_duplicates("scorer_id").set_index("scorer_id")
    hit = universe["scorer_id"].isin(ident.index)
    out = universe.copy()
    out.loc[hit, "nfl_team"] = out.loc[hit, "scorer_id"].map(ident["nfl_team"])
    new_name = out["scorer_id"].map(ident["player_name"])
    named = hit & new_name.notna()
    out.loc[named, "player_name"] = new_name[named]
    return out, {"from_player_ids": int(hit.sum()), "not_in_player_ids": int((~hit).sum()),
                 "name_kept": int((hit & ~named).sum())}

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def _parse_rank_date(raw: str | None, capture_date: str | None = None) -> str | None:
    # Parse the source-published "last updated" date into ISO format.
    # A source may publish month/day with no year ("5/16"); that form needs
    # capture_date, and takes its year, or the year before when the date would
    # fall after capture_date. Returns None if raw is empty. A value no format
    # matches comes back as-is, and ingest_ranking_source refuses it.
    if raw is None or pd.isna(raw) or not str(raw).strip():
        return None
    raw = str(raw).strip()
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    m = re.fullmatch(r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),\s*(\d{4})\.?", raw)
    if m:
        try:
            return datetime.strptime(f"{m.group(1)[:3]} {m.group(2)}, {m.group(3)}", "%b %d, %Y").date().isoformat()
        except ValueError:
            pass
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})", raw)
    if m and capture_date and _ISO_DATE.match(str(capture_date)):
        cap = date.fromisoformat(str(capture_date))
        for year in (cap.year, cap.year - 1):
            try:
                d = date(year, int(m.group(1)), int(m.group(2)))
            except ValueError:
                continue
            if d <= cap:
                return d.isoformat()
    return raw

# ── Class year of a rookie source, and the repair of a stored one (#1079) ──
ROOKIE_CLASS_SOURCES = ("WalterFootball",)


def rookie_class_year(source_name: str) -> int:
    """The class a rookie source's lists are of: WalterFootball (every
    `WalterFootball_*` page) ranks the class in `CFG.rookie_class_year`; every
    other source (DraftSharks' rookie boards, the manual lists) keeps
    `CFG.draft_year`, as its notebooks passed before."""
    if str(source_name).strip().startswith(ROOKIE_CLASS_SOURCES):
        return CFG.rookie_class_year
    return CFG.draft_year


def repair_prospect_draft_year(prospects: pd.DataFrame, rankings: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """`dim_rookie_prospect` with the class put right where it is wrong: a
    prospect whose rows in `fact_rookie_rankings` are all of one `draft_year`
    takes that year as his own. A prospect with rows of two classes or with
    none is left as he is, and so is one whose `source` is `nflverse_combine`:
    the combine a player took part in fixes his class, a ranking page does not.
    Returns the frame and how many prospects changed."""
    if prospects is None or rankings is None or not len(prospects) or not len(rankings):
        return prospects, 0
    years = rankings.dropna(subset=["draft_year"]).groupby("player_key")["draft_year"].agg(["nunique", "first"])
    years = years[years["nunique"] == 1]["first"]
    want = prospects["player_key"].map(years)
    if "source" in prospects.columns:
        free = ~prospects["source"].astype(str).str.strip().eq("nflverse_combine")
    else:
        free = pd.Series(True, index=prospects.index)
    wrong = free & want.notna() & prospects["draft_year"].ne(want)
    if not wrong.any():
        return prospects, 0
    fixed = prospects.copy()
    fixed["draft_year"] = fixed["draft_year"].astype("Float64")
    fixed.loc[wrong, "draft_year"] = want[wrong].astype("Float64")
    fixed["draft_year"] = fixed["draft_year"].astype(prospects["draft_year"].dtype)
    return fixed, int(wrong.sum())


# ── Rookie-ranking matcher + ingester (canonical, alias-aware) ───────
def add_players_from_source(
    new_players_df: pd.DataFrame,
    source_name: str,
    draft_year: int = CFG.draft_year,
    auto_threshold: int = CFG.fuzzy_auto_threshold,
    review_threshold: int = CFG.fuzzy_review_threshold,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    # Fuzzy-match new player names against dim_rookie_prospect.
    # Returns (updated_dim_rookie_prospect, review_df).
    # new_players_df must have: player_name; optionally position_raw, school_raw.
    # NOTE: review_df is returned to caller -- file write is the caller's responsibility.
    dim_rp     = read_table("dim_rookie_prospect")
    pos_map    = read_table("dim_position")
    school_map = read_table("dim_school")

    existing_names  = dim_rp["player_name_clean"].tolist()
    existing_lookup = dict(zip(dim_rp["player_name_clean"], dim_rp["player_key"]))

    # Persistent decisions: (name_clean, position_raw) already resolved in a prior
    # review -> never ask again (dim_player_alias, built by 03y, appended by 03z).
    alias_keys = set()
    if table_exists("dim_player_alias"):
        _al = read_table("dim_player_alias")
        alias_keys = set(zip(_al["name_clean"], _al["position_raw"]))

    new_rows, review_rows, auto_alias_rows = [], [], []
    auto_matched = already_exists = alias_resolved = 0

    for _, row in new_players_df.iterrows():
        name_clean = clean_player_name(row["player_name"])
        pos_key    = str(row.get("position_raw", "")).upper().strip()

        if name_clean in existing_lookup:
            already_exists += 1
            continue

        # Already decided in a past review -> skip silently (no repeat review).
        if (name_clean, pos_key) in alias_keys:
            alias_resolved += 1
            continue

        best_match, score = ("", 0)
        if existing_names:
            best_match, score = process.extractOne(
                name_clean, existing_names, scorer=fuzz.token_sort_ratio
            )

        if score >= auto_threshold:
            # High-confidence auto-link. Record the alias so (a) ingest can attribute
            # this variant's ranking to the matched player_key instead of dropping it,
            # and (b) future runs skip it. Same fix as a manual "match" decision.
            auto_matched += 1
            mkey = existing_lookup.get(best_match, "")
            if mkey:
                auto_alias_rows.append({
                    "name_clean": name_clean, "position_raw": pos_key,
                    "player_key": mkey, "decision": "auto",
                    "source_example": source_name, "decided_date": TODAY,
                })
        elif score >= review_threshold:
            review_rows.append({
                "new_name":        row["player_name"],
                "new_name_clean":  name_clean,
                "new_position":    row.get("position_raw", ""),
                "new_school":      row.get("school_raw", ""),
                "best_match_name": best_match,
                "best_match_key":  existing_lookup.get(best_match, ""),
                "fuzzy_score":     score,
                "action":          "",  # fill: "match" or "new"
                "source":          source_name,
            })
        else:
            # New prospect -- add to dim_rookie_prospect
            pos_raw    = str(row.get("position_raw", "")).upper().strip()
            school_raw = str(row.get("school_raw", "")).strip()
            pos_match  = pos_map[pos_map["position_raw"] == pos_raw]
            sch_match  = school_map[school_map["school_raw"] == school_raw]
            pkey       = generate_player_key(row["player_name"], pos_raw, school_raw)
            new_rows.append({
                "player_key":        pkey,
                "player_name":       row["player_name"],
                "player_name_clean": name_clean,
                "position_raw":      pos_raw,
                "position_detail":   pos_match["position_detail"].iloc[0] if len(pos_match) else None,
                "position_group":    pos_match["position_group"].iloc[0]  if len(pos_match) else None,
                "side_of_ball":      pos_match["side_of_ball"].iloc[0]    if len(pos_match) else None,
                "fantasy_relevant":  pos_match["fantasy_relevant"].iloc[0] if len(pos_match) else False,
                "school_raw":        school_raw,
                "school_canonical":  sch_match["school_canonical"].iloc[0] if len(sch_match) else school_raw,
                "conference":        sch_match["conference"].iloc[0]       if len(sch_match) else "Unknown",
                "height_inches":     None,
                "weight":            None,
                "pfr_id":            None,
                "cfb_id":            None,
                "gsis_id":           pd.NA,
                "draft_year":        draft_year,
                "source":            source_name,
                "added_date":        TODAY,
            })
            existing_names.append(name_clean)
            existing_lookup[name_clean] = pkey

    if new_rows:
        dim_rp = pd.concat([dim_rp, pd.DataFrame(new_rows)], ignore_index=True)
        dim_rp = dim_rp.drop_duplicates(subset=["player_key"])
        write_table("dim_rookie_prospect", dim_rp)

    # Persist auto-matches to the alias (append + dedup on the (name_clean, pos) key).
    if auto_alias_rows:
        aa = pd.DataFrame(auto_alias_rows)
        if table_exists("dim_player_alias"):
            aa = pd.concat([read_table("dim_player_alias"), aa], ignore_index=True)
        aa = aa.drop_duplicates(subset=["name_clean", "position_raw"], keep="last")
        write_table("dim_player_alias", aa)

    review_df = pd.DataFrame(review_rows) if review_rows else pd.DataFrame()

    print(f"Source: {source_name}")
    print(f"  Already in dim_rookie_prospect : {already_exists}")
    print(f"  Resolved via alias (no re-ask)  : {alias_resolved}")
    print(f"  Auto-matched (>={auto_threshold}) + aliased  : {auto_matched}")
    print(f"  New prospects added             : {len(new_rows)}")
    print(f"  Needs manual review             : {len(review_rows)}")

    return dim_rp, review_df

def ingest_ranking_source(
    rankings_df: pd.DataFrame,
    source_name: str,
    source_site: str,
    phase: str,
    draft_year: int = CFG.draft_year,
    capture_date: str = TODAY,
    rank_date: str | None = None,
) -> pd.DataFrame:
    # Append one row per player to fact_rookie_rankings for a given source + phase.
    # Call add_players_from_source() first to ensure all players are in dim_rookie_prospect.
    # Players pending review (not yet in dim_rookie_prospect) are logged as unmatched and skipped.
    #
    # rankings_df required columns: player_name, global_rank
    # rankings_df optional columns: positional_rank, grade

    valid_phases = {"pre_combine", "post_combine", "post_draft"}
    if phase not in valid_phases:
        raise ValueError(f"phase must be one of {valid_phases}")

    rank_date = _parse_rank_date(rank_date, capture_date)
    if rank_date is not None and not _ISO_DATE.match(rank_date):
        raise ValueError(f"{source_name}: rank_date {rank_date!r} is not YYYY-MM-DD")

    dim_rp = read_table("dim_rookie_prospect")
    name_to_key = dict(zip(dim_rp["player_name_clean"], dim_rp["player_key"]))
    key_to_pfr  = dict(zip(dim_rp["player_key"],        dim_rp["pfr_id"]))

    # Fold in alias decisions so a matched name-variant (X resolved to prospect Y)
    # attributes its ranking to Y's player_key instead of being dropped as unmatched.
    # setdefault: real dim_rookie_prospect names always win over an alias.
    if table_exists("dim_player_alias"):
        _al = read_table("dim_player_alias")
        for _nc, _pk in zip(_al["name_clean"], _al["player_key"]):
            name_to_key.setdefault(_nc, _pk)

    dim_nfl = read_table("dim_nfl_players")
    pfr_to_gsis = pfr_to_gsis_map(dim_nfl)

    rows, unmatched = [], []
    for _, row in rankings_df.iterrows():
        name_clean = clean_player_name(row["player_name"])
        pkey = name_to_key.get(name_clean)

        if pkey is None:
            unmatched.append(row["player_name"])
            continue

        pfr_id  = key_to_pfr.get(pkey)
        gsis_id = pfr_to_gsis.get(pfr_id) if pfr_id else None

        rows.append({
            "player_key":      pkey,
            "gsis_id":         gsis_id,
            "source_name":     source_name,
            "source_site":     source_site,
            "phase":           phase,
            "draft_year":      draft_year,
            "global_rank":     row.get("global_rank"),
            "positional_rank": row.get("positional_rank"),
            "grade":           row.get("grade"),
            "capture_date":    capture_date,
            "rank_date":       rank_date,
        })

    if unmatched:
        print(f"  WARN: {len(unmatched)} players pending review -- re-run after apply_review_decisions():")
        for name in unmatched[:10]:
            print(f"    {name}")
        if len(unmatched) > 10:
            print(f"    ... and {len(unmatched) - 10} more")

    new_df = pd.DataFrame(rows)
    if new_df.empty:
        print("  No rows to append.")
        return new_df

    new_df["global_rank"]     = new_df["global_rank"].astype("Int64")
    new_df["positional_rank"] = new_df["positional_rank"].astype("Int64")
    new_df["draft_year"]      = new_df["draft_year"].astype("Int64")
    new_df["rank_date"]       = new_df["rank_date"].where(new_df["rank_date"].notna(), other=None)

    existing = read_table("fact_rookie_rankings")
    if {"rank_date", "capture_date"} <= set(existing.columns):
        existing["rank_date"] = [_parse_rank_date(rd, cd) for rd, cd in zip(existing["rank_date"], existing["capture_date"])]
        _bad = sorted({v for v in existing["rank_date"].dropna() if not _ISO_DATE.match(v)})
        if _bad:
            raise ValueError(f"fact_rookie_rankings holds rank_date values that are not YYYY-MM-DD: {_bad[:5]}")
    combined = pd.concat([existing, new_df], ignore_index=True)
    _DEDUP   = ["player_key", "source_name", "phase", "draft_year"]
    # rank_date travels with the ranks: the newest run's row wins, date included.
    combined = combined.drop_duplicates(subset=_DEDUP, keep="last")
    write_table("fact_rookie_rankings", combined)

    print(f"  Ingested: {len(rows)} rows | source={source_name} | site={source_site} | phase={phase}")
    print(f"  fact_rookie_rankings total: {len(combined)}")
    return new_df

# ── Review queues in the store (#784) ────────────────────────────────

QUEUE_STAMPS = ("created_at", "resolved_at", "resolution")
GUESS_CHANGED = "guess_changed"
REFUSED_MARK = "refused:"
QUEUE_GUESS = {
    "review_fuzzy_matches": ("best_match_key",),
    "review_fantrax_crosswalk": ("gsis_id", "player_key"),
    "review_dynasty_crosswalk": ("gsis_id", "player_key"),
}


def review_stamp(when=None) -> pd.Timestamp:
    """`when` (default now) as a UTC stamp to the second: the filing clock of
    the review tables. A naive value is taken as UTC."""
    stamp = pd.Timestamp.now(tz="UTC") if when is None else pd.Timestamp(when)
    if stamp.tzinfo is None:
        stamp = stamp.tz_localize("UTC")
    return stamp.tz_convert("UTC").floor("s")


REVIEW_WRITE_TRIES = 3


def open_review_rows(df: pd.DataFrame | None, key: Sequence[str]) -> set[tuple]:
    """The open rows (no resolved_at) of a review table, as (key..., created_at)
    text tuples: what a filing was built from."""
    if df is None or not len(df):
        return set()
    held = df[df["resolved_at"].isna()]
    return set(map(tuple, held[[*key, "created_at"]].astype(str).to_numpy()))


def upsert_if_open_unchanged(name: str, batch: pd.DataFrame, key: Sequence[str],
                             built_from: set[tuple]) -> bool:
    """Upsert `batch` into the review table `name` only if its open rows are
    still `built_from`. Under Postgres the lock, the read, the comparison and
    the upsert are one transaction (`write_table_checked`), so two filings
    that overlap never both write from one read. False when the open rows
    moved: the caller reads again and rebuilds."""
    reads = {name: [*key, "created_at", "resolved_at"]}
    checked = write_table_checked(name, batch, reads=reads, check=lambda frames: (
        [] if open_review_rows(frames[name], key) == built_from else ["open rows moved"]))
    return not checked.problems


def file_queue(name: str, rows: pd.DataFrame, key: Sequence[str], *,
               within: Mapping[str, Collection] | None = None, now=None) -> dict:
    """File the rows a review queue raised this run into its table `name`
    (ADR-0015 decision 5; the lifecycle of ADR-0008 decision 8).

    One open row per `key`. A row raised again with the same guess (the ids of
    QUEUE_GUESS) keeps its created_at and takes the new fields, score and
    method included, except a filled `action`, which an empty one never wipes,
    and a mark `refused:<decision_id>:<code>` in `resolution`, which the apply
    step left there to say why a decision could not be used (#1106) and which
    only the apply step or a change of guess removes. An open row holds no other
    `resolution`.
    A row raised again with a different guess is stamped resolved_at,
    resolution GUESS_CHANGED and filed anew with a new created_at (ADR-0015
    decision 5), so a decision made on `(key, created_at)` never reaches
    another guess. An open row not raised again is stamped resolved_at,
    resolution 'cleared', but only inside `within` ({column: values}; default
    the whole table), so a source that did not run clears nothing. An empty
    string is stored as null. Writes only the rows it touched, and only if the
    open rows are still those it read (`upsert_if_open_unchanged`); else it
    reads again, up to REVIEW_WRITE_TRIES times. Returns
    {opened, repeated, cleared, changed, open}; a changed guess counts in both
    `changed` and `opened`."""
    now = review_stamp(now)
    for _ in range(REVIEW_WRITE_TRIES):
        stored = read_table(name) if table_exists(name) else empty_frame(_table_entry(name))
        batch, stats = _queue_batch(name, stored, rows, key, within, now)
        if batch is None or upsert_if_open_unchanged(name, batch, key, open_review_rows(stored, key)):
            return stats
    raise StorageError(f"{name}: its open rows changed under {REVIEW_WRITE_TRIES} filings in a row; "
                       f"nothing filed")


def _queue_batch(name, stored, rows, key, within, now):
    """`file_queue`'s rows to write (None for none) and its counts, built from
    the stored table `stored`."""
    columns = [c["name"] for c in _table_entry(name)["columns"]]
    fields = [c for c in columns if c not in QUEUE_STAMPS]
    held = stored[stored["resolved_at"].isna()]
    guess = [c for c in QUEUE_GUESS.get(name, ()) if c in fields]

    def keys(df):
        return [tuple(map(str, k)) for k in df[list(key)].itertuples(index=False, name=None)]

    def ids(df):
        return [tuple("" if pd.isna(v) else str(v) for v in r)
                for r in df[guess].itertuples(index=False, name=None)]

    rows = rows.reindex(columns=fields).astype(object)
    rows = rows.mask(rows.eq("")).drop_duplicates(subset=list(key), keep="first").reset_index(drop=True)
    raised = keys(rows)
    held_keys = keys(held)
    first = dict(zip(held_keys, held["created_at"]))
    held_ids = dict(zip(held_keys, ids(held))) if guess else {}
    moved = {k for k, g in zip(raised, ids(rows) if guess else []) if k in held_ids and held_ids[k] != g}
    if "action" in fields:
        decided = dict(zip(held_keys, held["action"]))
        rows["action"] = [None if k in moved else (decided.get(k) if pd.isna(a) else a)
                          for a, k in zip(rows["action"], raised)]

    def filed_at(k):
        if k in moved:
            return max(now, first[k] + pd.Timedelta(seconds=1))
        return first.get(k, now)

    rows["created_at"] = pd.Series([filed_at(k) for k in raised], dtype="datetime64[us, UTC]")
    rows["resolved_at"] = pd.Series(pd.NaT, index=rows.index, dtype="datetime64[us, UTC]")
    marked = {k: m for k, m in zip(held_keys, held["resolution"])
              if isinstance(m, str) and m.startswith(REFUSED_MARK)}
    rows["resolution"] = [None if k in moved else marked.get(k) for k in raised]

    seen = set(raised)
    gone = held[pd.Series([k not in seen for k in held_keys], index=held.index, dtype=bool)]
    for col, values in (within or {}).items():
        gone = gone[gone[col].isin(list(values))]
    gone = gone.assign(resolved_at=now, resolution="cleared")
    reopened = held[pd.Series([k in moved for k in held_keys], index=held.index, dtype=bool)]
    reopened = reopened.assign(resolved_at=now, resolution=GUESS_CHANGED)

    touched = [f[columns] for f in (rows, gone, reopened) if len(f)]
    opened = sum(k not in first or k in moved for k in raised)
    stats = {"opened": opened, "repeated": len(raised) - opened, "cleared": len(gone),
             "changed": len(reopened),
             "open": len(held) - len(gone) - len(reopened) + opened}
    return (pd.concat(touched, ignore_index=True) if touched else None), stats


def open_queue_rows(name: str) -> int:
    """The open rows (no resolved_at) of the review table `name`; 0 when it
    holds none."""
    if not table_exists(name):
        return 0
    return int(read_table(name, ["resolved_at"])["resolved_at"].isna().sum())


# ── Review file writer ───────────────────────────────────────────────

def append_review(reviews: list, sources: Collection[str] | None = None) -> None:
    """File per-source review frames into ops.review_fuzzy_matches (#784).
    Decisions come from the review queue page and are applied by 03z (#789);
    no CSV is written or read. Only the rows of `sources` (default: the sources
    the frames hold) can clear there, so pass every source that was matched
    this run, flagged or not."""
    raised = (pd.concat(reviews, ignore_index=True) if reviews
              else pd.DataFrame(columns=["new_name", "source"]))
    scope = set(raised["source"]) if sources is None else set(sources)
    if scope:
        filed = file_queue("review_fuzzy_matches", raised, ["new_name", "source"],
                           within={"source": scope})
        print(f"Review table ops.review_fuzzy_matches: {filed['open']} open "
              f"({filed['opened']} new, {filed['cleared']} cleared, {filed['changed']} guess changed)")
    if not reviews:
        print("No fuzzy review items — all players matched cleanly.")


def resolve_dynasty_crosswalk(identities, overrides=None,
                              auto_threshold=90, review_threshold=70, today=None):
    """Resolve dynasty-source player identities to registry keys for
    `dim_dynasty_crosswalk`. Single matcher shared by every section-04 dynasty
    source notebook (04h, ...) — do not re-implement per notebook.

    identities: DataFrame with columns source, source_player_id, player_name,
        position_raw, nfl_team.
    overrides:  optional {source_player_id: gsis_id} manual fixes (nickname vets,
        e.g. KTC 'Gabriel Davis' -> Gabe Davis). source_player_id compared as str.
        The value "new" (OVERRIDE_NEW) says the player is in no registry: no
        gsis_id, match_method "new". It stops the fuzzy guess the person
        refused, and gives way to an exact cleaned-name match: the resolver
        files only review and unmatched rows, so a name that matches exactly now
        is a player the registry has gained since. A manual id has no such end:
        it stays until a notebook's own override replaces it.
        `stored_manual_overrides` reads the decisions kept on the stored
        crosswalk's own rows back into this form.

    Returns a crosswalk DataFrame keyed (source, source_player_id):
        source, source_player_id, source_player_name, source_position, source_team,
        gsis_id, player_key, match_method, match_score, resolved_date.
    gsis_id is the newest id of its chain (`current_gsis`), after overrides and
    name matching alike.

    Matching mirrors the Fantrax crosswalk (04z): exact cleaned-name vs
    dim_nfl_players.display_name -> disambiguate by position / ACT / recency ->
    fuzzy >= auto_threshold (review_threshold..auto -> 'review', else 'unmatched').
    player_key from dim_rookie_prospect (rookie fallback); if no gsis but a
    player_key matches, method='rookie' (resolved, not a review item).
    """
    overrides = {str(k): v for k, v in (overrides or {}).items()}
    today = today or date.today().isoformat()
    _clean = clean_name_for_match  # shared match-normalizer (see top of module)

    npl = read_table("dim_nfl_players").copy()
    rp = read_table("dim_rookie_prospect").copy()
    npl["name_clean"] = npl["display_name"].map(_clean)
    rp["name_clean"] = rp["player_name"].map(_clean)
    rp_lookup = (rp.dropna(subset=["name_clean"]).drop_duplicates("name_clean")
                   .set_index("name_clean")["player_key"].to_dict())
    npl_by_name = {n: g for n, g in npl.groupby("name_clean")}
    npl_names = list(npl_by_name.keys())

    def _disambig(cands, pos):
        df = cands
        live = df[df["status"] != DROPPED_STATUS]
        if len(live):
            df = live
        if pos:
            m = (df["position"].str.upper() == pos) | (df["position_group"].str.upper() == pos)
            if m.any():
                df = df[m]
        if (df["status"] == "ACT").any():
            df = df[df["status"] == "ACT"]
        if "entry_year" in df and df["entry_year"].notna().any():
            df = df.sort_values("entry_year", ascending=False)
        return df.iloc[0]

    recs = []
    for r in identities.itertuples(index=False):
        spid = str(r.source_player_id)
        cn = _clean(r.player_name)
        pos = re.sub(r"\d+", "", str(r.position_raw)).upper().strip()  # 'QB1' -> 'QB'
        gsis, method, score = None, "unmatched", 0
        if spid in overrides and not (overrides[spid] == OVERRIDE_NEW and cn in npl_by_name):
            if overrides[spid] == OVERRIDE_NEW:
                method, score = "new", 100
            else:
                gsis, method, score = overrides[spid], "manual", 100
        elif cn in npl_by_name:
            cands = npl_by_name[cn]
            pick = cands.iloc[0] if len(cands) == 1 else _disambig(cands, pos)
            gsis = pick["gsis_id"]
            method, score = ("exact" if len(cands) == 1 else "exact+disambig"), 100
        elif npl_names:
            best_name, sc = process.extractOne(cn, npl_names, scorer=fuzz.token_sort_ratio)
            score = int(sc)
            if sc >= auto_threshold:
                gsis, method = _disambig(npl_by_name[best_name], pos)["gsis_id"], "fuzzy"
            elif sc >= review_threshold:
                method = "review"
        pkey = rp_lookup.get(cn)
        if gsis is None and pkey is not None and method in ("review", "unmatched"):
            method = "rookie"   # resolved via rookie registry — not a review item
        recs.append({
            # source_uid = single-column surrogate (source_player_id is NOT unique
            # across sources — slugs collide DS/FP). Use this for PBI relationships.
            "source_uid": f"{r.source}|{spid}",
            "source": r.source, "source_player_id": spid,
            "source_player_name": r.player_name, "source_position": r.position_raw,
            "source_team": getattr(r, "nfl_team", None),
            "gsis_id": gsis, "player_key": pkey,
            "match_method": method, "match_score": score, "resolved_date": today,
        })
    out = pd.DataFrame.from_records(recs)
    if len(out):
        out["gsis_id"] = current_gsis(out["gsis_id"])
    return out


def stored_manual_overrides(crosswalk, source=None) -> dict:
    """The decisions kept on the stored `dim_dynasty_crosswalk`'s own rows, as
    the `overrides` of `resolve_dynasty_crosswalk` (#789): `{source_player_id:
    gsis_id}` for every row whose `match_method` is `manual` and has an id, and
    `{source_player_id: "new"}` for every `new` row. A run reads these first, so
    a decision the review apply wrote survives the rebuild. `source` limits it to
    one source (04h rebuilds its own). A notebook's own
    `MANUAL_OVERRIDES` is merged over this result by the caller (`{**stored,
    **notebook}`): it can only be the later fix. None or an empty frame gives {}."""
    if crosswalk is None or not len(crosswalk):
        return {}
    rows = crosswalk
    if source is not None:
        rows = rows[rows["source"] == source]
    out = {}
    for r in rows.itertuples(index=False):
        spid = str(r.source_player_id)
        if r.match_method == "new":
            out[spid] = OVERRIDE_NEW
        elif r.match_method == "manual" and not pd.isna(r.gsis_id) and str(r.gsis_id).strip():
            out[spid] = str(r.gsis_id).strip()
    return out


# ---- Dynasty metrics: shared vocabulary (single source of truth) -------------
# Source -> metric_key prefix. The refactor's load-bearing invariant is that each
# metric_key maps to exactly ONE source (so SourceName lives on Dim_DynastyMetric),
# which means rank keys must be source-prefixed. Adding a source = one entry here.
SOURCE_PREFIX = {"DynastySharks": "ds"}

# metric_keys where 0 is an upstream "no value recorded" sentinel, not a real
# measurement. Empty: no remaining source writes one. A source that does adds
# its metric_key here, so every producer/consumer drops the same zeros.
ZERO_IS_MISSING = set()


def fold_ranks_long(df, source_col="source_name",
                    rank_cols=("overall_rank", "positional_rank"),
                    id_cols=("source_name", "source_player_id", "format", "source_uid"),
                    prefix=None):
    """Melt wide overall/positional rank columns into source-prefixed EAV rows
    (metric_key/metric_num/metric_text), the shape the single dynasty fact expects.
    `metric_key` becomes e.g. ``ds_overall_rank`` via SOURCE_PREFIX. Rows with a
    null rank are dropped. Shared by the dynasty source notebooks so the fold lives in one place.

    `prefix` overrides the SOURCE_PREFIX lookup with a literal. Needed when one
    source publishes more than one ranking tree and each tree needs its own
    metric_keys: DraftSharks ships a dynasty board and a redraft board (04h),
    which land as ``ds_*`` and ``dsr_*`` under the single source_name
    "DynastySharks". That keeps the functional dependency the model relies on —
    each metric_key maps to exactly ONE source_name, so source can live on
    dim_dynasty_metric rather than on the fact.
    """
    long = df.melt(id_vars=list(id_cols), value_vars=list(rank_cols),
                   var_name="metric_key", value_name="metric_num").dropna(subset=["metric_num"])
    pre = prefix if prefix is not None else long[source_col].map(SOURCE_PREFIX)
    long["metric_key"] = pre + "_" + long["metric_key"]
    long["metric_num"] = long["metric_num"].astype(float)
    long["metric_text"] = None
    return long


# ---------------------------------------------------------------------------
# Storage seam (ADR-0014, #77)
# ---------------------------------------------------------------------------
# Every dim/fact table is read and written through `read_table` /
# `write_table`, by table NAME. docs/data_model.yml is the schema: a table
# must be declared there, and its columns, dtypes and grain are what the seam
# checks a write against. ETL_STORAGE picks the backend: parquet (the
# default, below) or postgres (the sibling module etl_storage_pg, imported
# when first used, the URL in SUPABASE_DB_URL). Call sites do not change.
#
# Guards, in every write mode:
# - schema: the batch's columns are exactly the table's declared columns.
#   Each column is cast to its declared dtype (str / string / object are one
#   text family and are left alone). A tz-aware column is refused unless the
#   registry declares that column tz-aware; it is never converted silently.
# - grain: the batch is non-null and unique on the declared grain. The seam
#   raises; it does not dedup. Callers dedup explicitly.
# - atomic: the file is written beside the table and moved into place, so a
#   crash mid-write cannot truncate a published table.
WriteMode = Literal["replace", "replace_partition", "upsert"]
REGISTRY_PATH = _ROOT / "docs" / "data_model.yml"
_TEXT_DTYPES = ("str", "string", "object")
# An `object` column has held no value yet; its `sql_type` says what it will
# hold. Numbers may land in one of these (the registry is updated after).
_NUMERIC_SQL_TYPES = ("integer", "double precision")
_registry_cache: dict = {}


class StorageError(ValueError):
    """A read or write the seam refuses: an undeclared table, or a batch that
    breaks the table's declared columns, dtypes or grain."""


class TableNotFound(StorageError, FileNotFoundError):
    """The table is declared but holds no data yet."""


class LockWaitTimeout(StorageError):
    """A write waited past the database's lock_timeout for another writer
    (#451). The message names the table and the wait, never a value."""


def _registry() -> dict:
    """docs/data_model.yml tables by name, reloaded when the file changes."""
    import yaml
    path = Path(REGISTRY_PATH)
    stamp = (str(path), path.stat().st_mtime_ns)
    if _registry_cache.get("stamp") != stamp:
        with path.open(encoding="utf-8") as fh:
            tables = yaml.safe_load(fh).get("tables") or []
        _registry_cache.update(stamp=stamp, tables={t["name"]: t for t in tables})
    return _registry_cache["tables"]


def _table_entry(name: str) -> dict:
    entry = _registry().get(name)
    if entry is None:
        raise StorageError(f"{name}: not declared in {Path(REGISTRY_PATH).name}")
    return entry


def is_private(entry: dict) -> bool:
    """A `tables` entry whose schema is not football is private (#93 brief 6):
    the seam reads and writes it, nothing publishes it."""
    return (entry.get("schema") or "football") != "football"


def published_names() -> list[str]:
    """The registry tables that make up the published snapshot."""
    return sorted(name for name, entry in _registry().items() if not is_private(entry))


def table_grain(entry: dict) -> list[str]:
    """A registry entry's key columns: `pk` once #108 adds it, else `grain`
    ("col" or "(a, b, c)")."""
    pk = entry.get("pk")
    if pk:
        return [pk] if isinstance(pk, str) else list(pk)
    return [c.strip() for c in str(entry["grain"]).strip("()").split(",") if c.strip()]


def _table_path(name: str) -> Path:
    return Path(CFG.data_dir) / f"{name}.parquet"


def _cast(values: pd.Series, declared: str) -> pd.Series:
    """`values` as the registry dtype. An object column of numbers and pd.NA
    (rows built one dict at a time) goes through to_numeric: astype cannot
    turn pd.NA into a float."""
    try:
        return values.astype(declared)
    except (TypeError, ValueError):
        if str(values.dtype) != "object" or not pd.api.types.is_numeric_dtype(pd.Series(dtype=declared)):
            raise
        return pd.to_numeric(values).astype(declared)


def _coerce(df: pd.DataFrame, entry: dict) -> pd.DataFrame:
    """Cast each declared column of `df` to its registry dtype."""
    out = df
    for col in entry.get("columns") or []:
        name, declared = col["name"], str(col["dtype"])
        if name not in out.columns:
            continue
        real = str(out[name].dtype)
        if real == declared or (declared in _TEXT_DTYPES and real in _TEXT_DTYPES):
            continue
        real_tz = getattr(out[name].dtype, "tz", None) is not None
        if real_tz != ("," in declared):                # "datetime64[us, UTC]"
            raise StorageError(f"{entry['name']}.{name}: {real} given, {declared} declared -- "
                               f"the seam never converts a timestamp's time zone")
        if declared in _TEXT_DTYPES:
            first_numbers = (col.get("sql_type") in _NUMERIC_SQL_TYPES
                             and pd.api.types.is_numeric_dtype(out[name]))
            if out[name].notna().any() and not first_numbers:
                raise StorageError(f"{entry['name']}.{name}: {real} given, text declared")
            continue                                    # an all-null column of another type
        try:
            if out is df:
                out = df.copy()
            out[name] = _cast(out[name], declared)
        except (TypeError, ValueError) as exc:
            raise StorageError(f"{entry['name']}.{name}: cannot cast {real} to {declared} "
                               f"({type(exc).__name__}; {len(out)} row(s); values withheld)") from exc
    return out


def _check_batch(df: pd.DataFrame, entry: dict) -> pd.DataFrame:
    """The schema and grain guards. Returns the batch cast to the registry."""
    name = entry["name"]
    declared = [c["name"] for c in entry.get("columns") or []]
    if set(df.columns) != set(declared) or len(df.columns) != len(declared):
        raise StorageError(
            f"{name}: columns do not match the registry -- missing "
            f"{sorted(set(declared) - set(df.columns))}, undeclared "
            f"{sorted(set(df.columns) - set(declared))}")
    df = _coerce(df, entry)
    grain = table_grain(entry)
    nulls = int(df[grain].isna().any(axis=1).sum())
    dupes = int(df.duplicated(subset=grain).sum())
    if nulls or dupes:
        raise StorageError(f"{name}: batch breaks the grain {tuple(grain)} -- {nulls} row(s) "
                           f"with a null key, {dupes} repeated key(s). Dedup before the write.")
    return df


def without_dropped_columns(df: pd.DataFrame, entry: dict) -> pd.DataFrame:
    """`df`, a published table as the snapshot holds it, without each column
    the table's own `drops:` entry names (#686). For a load of the snapshot into
    the store only: the snapshot is behind the registry until the next export,
    and `_check_batch` still refuses the column on every pipeline write. Prints
    one line per column left out (table, column, ticket). Any other column is
    left for `_check_batch` to judge."""
    left = [d for d in entry.get("drops") or [] if d["column"] in df.columns]
    for drop in left:
        print(f"[drops] {entry['name']}: column {drop['column']} left out of the load "
              f"(its drops: entry, #{drop['ticket']})")
    return df.drop(columns=[d["column"] for d in left]) if left else df


def _check_write_args(mode: str, keys, partition) -> None:
    if mode not in ("replace", "replace_partition", "upsert"):
        raise StorageError(f"unknown write mode {mode!r}")
    if mode == "replace_partition" and (keys is None) == (partition is None):
        raise StorageError("replace_partition takes exactly one of keys= / partition=")
    if mode != "replace_partition" and partition is not None:
        raise StorageError(f"partition= is for replace_partition, not {mode}")
    if partition is not None and not partition:
        raise StorageError("partition= names no column; an empty partition would match every row")


def _backend():
    """The Postgres backend module when ETL_STORAGE=postgres, else None (parquet)."""
    kind = os.environ.get("ETL_STORAGE") or "parquet"
    if kind == "parquet":
        return None
    if kind != "postgres":
        raise StorageError(f"ETL_STORAGE={kind!r}: expected parquet or postgres")
    import sys
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import etl_storage_pg
    return etl_storage_pg


def _write_parquet(path: Path, df: pd.DataFrame, mode: str, keys, partition,
                   entry: dict) -> pd.DataFrame:
    """The parquet backend: check `df` against the registry `entry`, apply
    `mode` against the file at `path`, write it atomically and return the
    table as written."""
    path = Path(path)
    _check_write_args(mode, keys, partition)
    df = _check_batch(df, entry)
    if mode == "upsert" and keys is None:
        keys = table_grain(entry)

    if mode != "replace" and path.exists():
        old = pd.read_parquet(path)
        if mode == "upsert":
            df = (pd.concat([old, df], ignore_index=True)
                  .drop_duplicates(subset=list(keys), keep="last").reset_index(drop=True))
        else:
            if partition is not None:
                mask = pd.Series(True, index=old.index)
                for col, values in partition.items():
                    mask &= old[col].isin(list(values))
            else:
                cols = list(keys)
                wanted = set(map(tuple, df[cols].drop_duplicates().to_numpy()))
                mask = old[cols].apply(tuple, axis=1).isin(wanted)
            df = pd.concat([old[~mask], df], ignore_index=True)

    tmp = path.with_name(path.name + ".tmp")
    df.to_parquet(tmp, index=False)
    os.replace(tmp, path)
    return df


_capture_dir: Path | None = None


@contextlib.contextmanager
def capturing(directory):
    """Capture mode (#93, the owner's comparison check): inside it `write_table`
    writes nothing to the store. It applies the write, in the mode asked, to a
    parquet copy in `directory` (seeded from the stored table for a merge
    mode), and `read_table` / `table_exists` see that copy once it exists, so a
    step reads back what it wrote. `read_stored` still reads the store. Leaving
    the block ends the mode; the files stay for the caller to read."""
    global _capture_dir
    if _capture_dir is not None:
        raise StorageError("capture mode is already on")
    _capture_dir = Path(directory)
    try:
        yield _capture_dir
    finally:
        _capture_dir = None


def captured_path(name: str, directory=None) -> Path:
    return Path(directory if directory is not None else _capture_dir) / f"{name}.parquet"


def read_captured(name: str, directory) -> pd.DataFrame:
    """The table `name` as a capture left it in `directory`, cast to the registry."""
    return _coerce(pd.read_parquet(captured_path(name, directory)), _table_entry(name))


def _captured(name: str) -> bool:
    return _capture_dir is not None and captured_path(name).exists()


def _capture_write(name: str, df: pd.DataFrame, mode: str, keys, partition, entry: dict) -> int:
    _check_write_args(mode, keys, partition)
    path = captured_path(name)
    if mode != "replace" and not path.exists():
        try:
            stored = read_stored(name)
        except TableNotFound:
            stored = None
        if stored is not None and len(stored):
            stored = without_dropped_columns(stored, entry)
            _write_parquet(path, _coerce(stored, entry), "replace", None, None, entry)
    return len(_write_parquet(path, df, mode, keys, partition, entry))


def table_exists(name: str) -> bool:
    """Is the declared table `name` there to read?"""
    entry = _table_entry(name)
    if _captured(name):
        return True
    pg = _backend()
    if pg is not None:
        try:
            return pg.has_rows(entry)
        except pg.WriteRefused as exc:
            raise StorageError(f"{name}: {exc}") from exc
    return _table_path(name).exists()


def read_table(name: str, columns: Sequence[str] | None = None) -> pd.DataFrame:
    """The whole table `name` (or a column projection), dtypes cast to the
    docs/data_model.yml registry. Raises TableNotFound if it holds no data.
    Under Postgres the rows come ordered by primary key, the columns in
    registry order, and a table with no rows holds no data."""
    entry = _table_entry(name)
    if _captured(name):
        df = pd.read_parquet(captured_path(name), columns=list(columns) if columns is not None else None)
        return _coerce(df, entry)
    pg = _backend()
    if pg is not None:
        try:
            df = pg.read(entry, columns)
        except pg.WriteRefused as exc:
            raise StorageError(f"{name}: {exc}") from exc
        if df is None:
            raise TableNotFound(f"{name}: no rows in the database")
        return _coerce(df, entry)
    path = _table_path(name)
    if not path.exists():
        raise TableNotFound(f"{name}: no data at {path}")
    df = pd.read_parquet(path, columns=list(columns) if columns is not None else None)
    return _coerce(df, entry)


def source_available() -> bool:
    """Is there a database to read a source table from (ETL_STORAGE=postgres)?"""
    return _backend() is not None


def _source_columns(schema: str, name: str) -> list[str]:
    """The declared column names of `schema.name`, a table of docs/data_model.yml's
    `tables` or `other_tables` outside the football schema; StorageError if it
    is not declared."""
    import yaml
    with Path(REGISTRY_PATH).open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    for section in ("tables", "other_tables"):
        for entry in data.get(section) or []:
            if entry["name"] == name and entry.get("schema") == schema:
                return [c["name"] for c in entry["columns"]]
    raise StorageError(f"{schema}.{name}: not declared in {Path(REGISTRY_PATH).name}")


def read_source(schema: str, name: str, columns: Sequence[str] | None = None) -> pd.DataFrame:
    """A table another writer owns, in schema `app` or `ops`, read as the
    seam's database role (#962). The role's row-level security decides which
    rows come back, and this adds no filter of its own. The columns come in
    the order asked, or the registry's; each is typed by its `sql_type`
    (text and uuid as str, timestamptz as datetime64[us, UTC], double
    precision and integer as float64). Rows by primary key.

    Raises StorageError under parquet (the source is the database alone) and
    TableNotFound when the role sees no rows. Never writes. `columns` should
    leave out what the caller must not hold, as `read_table`'s projection does."""
    known = _source_columns(schema, name)
    wanted = known if columns is None else list(columns)
    unknown = [c for c in wanted if c not in known]
    if unknown:
        raise StorageError(f"{schema}.{name}: no such column {unknown}")
    pg = _backend()
    if pg is None:
        raise StorageError(f"{schema}.{name}: read from the database only; ETL_STORAGE is not postgres")
    try:
        df = pg.read_source(schema, name, wanted)
    except pg.WriteRefused as exc:
        raise StorageError(f"{schema}.{name}: {exc}") from exc
    if df is None:
        raise TableNotFound(f"{schema}.{name}: no rows visible to the database role")
    return df


def empty_frame(entry: dict) -> pd.DataFrame:
    """No rows, the registry's columns and dtypes: what an empty table reads as
    where a parquet file with no rows would."""
    return pd.DataFrame({c["name"]: pd.Series(dtype=str(c["dtype"])) for c in entry["columns"]})


def read_stored(name: str, data_dir: Path | str | None = None) -> pd.DataFrame:
    """The table `name` exactly as the store holds it: no cast and no registry
    lookup. For the checks that compare the store with the registry (the
    Table Gates in etl_checks, check_data_model); ETL code calls `read_table`.
    `data_dir` points a check at another copy of the store: a folder of parquet
    files, under either backend. Under ETL_STORAGE=postgres and with no
    `data_dir` the store is the database, read through the type map (the
    registry's dtypes, rows by primary key); a table with no rows is an empty
    frame, as an empty parquet file is."""
    pg = _backend() if data_dir is None else None
    if pg is not None:
        entry = _table_entry(name)
        try:
            df = pg.read(entry)
        except pg.WriteRefused as exc:
            raise StorageError(f"{name}: {exc}") from exc
        return empty_frame(entry) if df is None else _coerce(df, entry)
    path = _table_path(name) if data_dir is None else Path(data_dir) / f"{name}.parquet"
    if not path.exists():
        raise TableNotFound(f"{name}: no data at {path}")
    return pd.read_parquet(path)


def write_table(name: str, df: pd.DataFrame, *, mode: WriteMode = "replace",
                keys: Sequence[str] | None = None,
                partition: Mapping[str, Collection] | None = None) -> int:
    """Write `df` to the table `name`; return the table's row count after.

    replace            table := df
    replace_partition  delete the rows matching the partition, then insert df.
                         keys=cols        -> the distinct df[cols] tuples
                         partition={c: v} -> an explicit value set; works with
                                             an empty df (clears the slice)
                         Exactly one of the two. There is no default.
    upsert             insert-or-replace rows on `keys` (default: the registry
                         grain); other rows untouched.
    """
    entry = _table_entry(name)
    if _capture_dir is not None:
        return _capture_write(name, df, mode, keys, partition, entry)
    pg = _backend()
    if pg is None:
        return len(_write_parquet(_table_path(name), df, mode, keys, partition, entry))
    _check_write_args(mode, keys, partition)
    df = _check_batch(df, entry)
    if mode == "upsert" and keys is None:
        keys = table_grain(entry)
    try:
        return pg.write(entry, df, mode, keys, partition)
    except pg.WriteRefused as exc:
        raise StorageError(f"{name}: {exc}") from exc


class Checked(NamedTuple):
    """What `write_table_checked` did: the problems the check found (empty when
    the row was written) and the table's row count after (None when nothing was)."""
    problems: list[str]
    total: int | None


def write_table_checked(name: str, df: pd.DataFrame, *,
                        reads: Mapping[str, Sequence[str] | None],
                        check: Callable[[dict[str, pd.DataFrame | None]], list[str]],
                        mode: str = "upsert") -> Checked:
    """Write `df` into `name` only if `check` finds no problem (#451).

    `mode` is "upsert" (insert-or-replace on the registry grain, the default)
    or "replace" (the whole table := df, #879). `reads` maps each table the
    check needs to a column projection (None = all columns). `check` gets
    `{table: frame}`, cast to the registry as `read_table` casts, with None for
    a table that holds no rows, and returns the problems as a list of strings;
    it must not write.

    Under Postgres the lock on `name`, the reads, the check and the write are
    ONE transaction: a second writer waits (LockWaitTimeout past the database's
    lock_timeout) and then checks against the first writer's committed rows. A
    problem rolls back and the table is as it was. Under parquet, or in capture
    mode, the reads, the check and the write run in turn with no lock; a
    problem writes nothing.
    """
    if mode not in ("upsert", "replace"):
        raise StorageError(f"a checked write takes upsert or replace, not {mode!r}")
    entry = _table_entry(name)
    pg = None if _capture_dir is not None else _backend()
    if pg is None:
        stored = {}
        for table, columns in reads.items():
            _table_entry(table)
            stored[table] = read_table(table, columns) if table_exists(table) else None
        problems = list(check(stored))
        if problems:
            return Checked(problems, None)
        return Checked([], write_table(name, df, mode=mode))
    df = _check_batch(df, entry)
    entries = {table: (_table_entry(table), None if columns is None else list(columns))
               for table, columns in reads.items()}

    def cast_then_check(raw):
        return check({table: None if frame is None else _coerce(frame, entries[table][0])
                      for table, frame in raw.items()})

    try:
        problems, total = pg.write_checked(entry, df, table_grain(entry), entries, cast_then_check, mode)
    except pg.LockTimeout as exc:
        raise LockWaitTimeout(f"{name}: {exc}") from exc
    except pg.WriteRefused as exc:
        raise StorageError(f"{name}: {exc}") from exc
    return Checked(problems, total)


class Applied(NamedTuple):
    """What a review planner returns: the writes to make (`(registry entry or
    table name, frame, mode, keys)`), the review rows to stamp, and its report."""
    writes: list
    stamps: pd.DataFrame
    report: dict


DECISION_SOURCE = ("app", "review_decision")


def apply_review(name: str, planner: Callable, reads: Mapping[str, Sequence[str] | None], *,
                 decisions: pd.DataFrame | None = None, now=None) -> Applied:
    """Apply the decisions on the review table `name` (#789).

    `planner(rows, live, stored, now)` is pure: `rows` is the whole review
    table, `live` the table `app.review_decision` as stored (withdrawn rows
    included), `stored` the tables of `reads` (`{table: columns or None}`),
    each None when it holds no rows. It returns `Applied`. Under Postgres the
    whole thing is ONE transaction (`etl_storage_pg.apply_decided`): the open
    rows are locked FOR UPDATE, then the decisions and `stored` are read, then
    the planner's writes and the review rows' stamps are made, so a decision
    withdrawn before the lock is not applied and one withdrawn after it is
    refused by the database. Under parquet the decisions are in no file:
    pass `decisions` (a test or a local look) or StorageError is raised."""
    review = _table_entry(name)
    when = review_stamp(now)
    entries = {t: (_table_entry(t), None if cols is None else list(cols)) for t, cols in reads.items()}

    def plan(rows, live, stored) -> Applied:
        rows = empty_frame(review) if rows is None else _coerce(rows, review)
        stored = {t: None if f is None else _coerce(f, entries[t][0]) for t, f in stored.items()}
        made = planner(rows, live, stored, when)
        writes = [(e, _check_batch(f, e), m, k or table_grain(e)) for e, f, m, k in made.writes]
        return Applied(writes, _check_batch(made.stamps, review), made.report)

    pg = None if _capture_dir is not None else _backend()
    if pg is None:
        if decisions is None:
            raise StorageError(f"{name}: the decisions are in the database only; ETL_STORAGE is not postgres")
        rows = read_table(name) if table_exists(name) else None
        stored = {t: (read_table(t, c) if table_exists(t) else None) for t, (_, c) in entries.items()}
        made = plan(rows, decisions, stored)
        for entry, frame, mode, keys in made.writes:
            write_table(entry["name"], frame, mode=mode, keys=keys)
        if len(made.stamps):
            write_table(name, made.stamps, mode="upsert")
        return made

    try:
        return pg.apply_decided(review, entries, plan, DECISION_SOURCE)
    except pg.LockTimeout as exc:
        raise LockWaitTimeout(f"{name}: {exc}") from exc
    except pg.WriteRefused as exc:
        raise StorageError(f"{name}: {exc}") from exc


OVERRIDE_NEW = "new"


def crosswalk_override_issues(scorer_id: str, gsis_id: str, replace: bool, crosswalk: pd.DataFrame,
                              players: pd.DataFrame, overrides: pd.DataFrame,
                              links: pd.DataFrame | None = None) -> list[tuple[str, str]]:
    """The problems with recording `gsis_id` (or "new") for the Fantrax
    `scorer_id`, given the stored tables, as `(kind, message)`: `kind` is a fixed
    sentence that holds no value of a row (the apply step's run log is public),
    `message` names the ids for a person who typed them. Empty when the override
    row may be written. The ids must already have passed their shape check."""
    def newest(ids: pd.Series) -> pd.Series:
        return ids.copy() if links is None else current_gsis(ids, links)

    problems = []
    if scorer_id not in set(crosswalk["scorer_id"]):
        problems.append(("the scorer_id is not in dim_fantrax_crosswalk",
                         f"scorer_id {scorer_id} is not in dim_fantrax_crosswalk"))
    if gsis_id != OVERRIDE_NEW:
        known = set(players["gsis_id"]) | (set(links["old_gsis_id"]) if links is not None else set())
        if gsis_id not in known:
            problems.append((f"the gsis_id is not in dim_nfl_players and is not {OVERRIDE_NEW}",
                             f"gsis_id {gsis_id} is not in dim_nfl_players and is not {OVERRIDE_NEW}"))
        else:
            target = newest(pd.Series([gsis_id])).iat[0]
            for table, frame in (("dim_fantrax_crosswalk", crosswalk), ("dim_fantrax_crosswalk_override", overrides)):
                other = frame[(frame["scorer_id"] != scorer_id) & frame["gsis_id"].notna()]
                mine = newest(other["gsis_id"]) == target
                for sid in sorted(set(other.loc[mine, "scorer_id"])):
                    problems.append((f"the gsis_id is already claimed by another scorer_id in {table}",
                                     f"gsis_id {gsis_id} is already claimed by scorer_id {sid} in {table}"))
    if scorer_id in set(overrides["scorer_id"]) and not replace:
        problems.append(("the scorer_id already has an override",
                         f"scorer_id {scorer_id} already has an override; tick replace to change it"))
    return problems


def crosswalk_override_problems(scorer_id: str, gsis_id: str, replace: bool, crosswalk: pd.DataFrame,
                                players: pd.DataFrame, overrides: pd.DataFrame,
                                links: pd.DataFrame | None = None) -> list[str]:
    """The messages of `crosswalk_override_issues`; empty when the override row
    may be written. The one check of the Record a crosswalk override workflow and
    of the apply step of the review queue (#789)."""
    return [message for _, message in crosswalk_override_issues(
        scorer_id, gsis_id, replace, crosswalk, players, overrides, links)]


def write_tables_once(frames: Mapping[str, pd.DataFrame]) -> dict[str, int]:
    """First fill of several empty tables, all or nothing (#93, the one-time
    loader). Each batch is checked against the registry first. Under Postgres
    every insert, and the check that no target holds a row, run in ONE
    transaction with the tables locked; a refusal anywhere leaves every table
    empty. Under parquet the files written so far are removed on a failure.
    Raises StorageError, naming the tables that hold rows. Returns the rows
    each table holds."""
    batches = {}
    for name, df in frames.items():
        entry = _table_entry(name)
        batches[name] = (entry, _check_batch(df, entry))
    pg = _backend()
    if pg is not None:
        try:
            return pg.write_all_empty(batches)
        except pg.WriteRefused as exc:
            raise StorageError(str(exc)) from exc
    held = [name for name in batches if _table_path(name).exists()]
    if held:
        raise StorageError(f"{', '.join(held)} already hold rows")
    written = []
    try:
        for name, (entry, df) in batches.items():
            _write_parquet(_table_path(name), df, "replace", None, None, entry)
            written.append(name)
    except BaseException:
        for name in written:
            _table_path(name).unlink(missing_ok=True)
        raise
    return {name: len(df) for name, (_, df) in batches.items()}


LEAGUE_TZ = "America/New_York"


def league_date(day=None) -> date:
    """`day` as a day on the league's Eastern clock. A tz-aware stamp is
    converted, a plain date or naive stamp is taken as is, None is now."""
    stamp = pd.Timestamp.now(tz="UTC") if day is None else pd.Timestamp(day)
    if stamp.tzinfo is not None:
        stamp = stamp.tz_convert(LEAGUE_TZ).tz_localize(None)
    return stamp.date()


LEAGUEINFO_RAW = "fantrax_public_leagueinfo.json"


def season_id_of(info: dict) -> str:
    """The season id of a Fantrax getLeagueInfo reply: `seasonYear` 2026 is
    `2026-2027`."""
    year = int(info["seasonYear"])
    return f"{year}-{year + 1}"


def season_spans(season_dim: pd.DataFrame) -> list[tuple]:
    """dim_season -> [(fantasy start, fantasy end, season_id)]."""
    return [(pd.Timestamp(r.season_fantasy_start_date),
             pd.Timestamp(r.season_fantasy_end_date), r.season_id)
            for r in season_dim.itertuples()]


def season_id_for(dt, spans):
    """Event datetime -> league season_id, read straight off dim_season's own
    fantasy-year span (2026-03-01..2027-02-28). Replaces an earlier month>=8
    heuristic that mis-filed the June/July startup-era trades under
    "2025-2026" -- a season that doesn't exist in dim_season at all."""
    if pd.isna(dt):
        return pd.NA
    d = pd.Timestamp(dt).normalize()
    for start, end, sid in spans:
        if start <= d <= end:
            return sid
    return pd.NA


class CalendarUnreadable(RuntimeError):
    """dim_scoring_period cannot be read, so no week can be named."""


def stored_scoring_periods() -> pd.DataFrame | None:
    """`dim_scoring_period` as stored, or None where it cannot be read (no
    table, or a read error). A warning line says why; the caller decides what
    an unreadable calendar means (ADR-0020: no week, no guess)."""
    try:
        return read_table("dim_scoring_period")
    except Exception as exc:
        first = (str(exc).splitlines() or [""])[0]
        print(f"[warn] dim_scoring_period not read ({type(exc).__name__}): {first}")
        return None


def scoring_period_on(day=None, periods: pd.DataFrame | None = None) -> pd.Series | None:
    """The `dim_scoring_period` row holding `day`, or None off season.

    A tz-aware stamp (and None, which is now) is placed by the exact bounds,
    `start_at <= t < end_at`. A plain date is placed by Eastern days,
    `start_date <= day <= end_date`, and the turnover Thursday, which is the
    end of one period and the start of the next, belongs to the one ending:
    a morning run that day still sees it in play. `periods` is a frame to
    place the day in; without it the stored table is read, and a missing or
    empty table is off season."""
    if periods is None:
        periods = stored_scoring_periods()
    if periods is None or periods.empty:
        return None
    stamp = pd.Timestamp.now(tz="UTC") if day is None else pd.Timestamp(day)
    if stamp.tzinfo is not None:
        hit = periods[(periods["start_at"] <= stamp) & (stamp < periods["end_at"])]
    else:
        stamp = stamp.normalize()
        hit = periods[(periods["start_date"] <= stamp) & (stamp <= periods["end_date"])]
    if hit.empty:
        return None
    return hit.sort_values(["start_date", "period"]).iloc[0]


def stamp_period(dates: pd.Series, periods: pd.DataFrame) -> pd.Series:
    """The Scoring Period each date falls in: `start_date` <= date <
    `end_date` (a period ends on the day the next one starts). Empty where
    the date is missing or inside no period."""
    days = pd.to_datetime(dates).dt.normalize()
    out = pd.Series(pd.NA, index=dates.index, dtype="Int64")
    for p in periods.itertuples():
        out[(days >= p.start_date) & (days < p.end_date)] = p.period
    return out


class Week(NamedTuple):
    """One week of the league's calendar, defined once (ADR-0020 decisions 2,
    4 and 7).

    key        `<season_id>-p<NN>` in season (a playoff period too), the ISO
               week `<year>-W<NN>` off season. Stored in ops.etl_run_log.
    anchor     the `snapshot_date` the week's rows carry: the period's end date
               in season, the ISO week's Sunday off season.
    close_day  the day after the period ends in season; off season the
               `close_day_weekday` of the ISO week.
    mode       "period" or "weekday".
    """
    key: str
    anchor: date
    close_day: date
    mode: str
    is_playoff: bool


ONE_DAY = timedelta(days=1)


def _period_week(row) -> Week:
    end = pd.Timestamp(row["end_date"]).date()
    return Week(f"{row['season_id']}-p{int(row['period']):02d}", end, end + ONE_DAY,
                "period", bool(row["is_playoff"]))


def _iso_week(day: date, weekday: int) -> Week:
    year, number, _ = day.isocalendar()
    monday = day - timedelta(days=day.weekday())
    return Week(f"{year}-W{number:02d}", monday + timedelta(days=6),
                monday + timedelta(days=weekday), "weekday", False)


def week_of(day=None, periods: pd.DataFrame | None = None,
            close_day_weekday: int | None = None) -> Week | None:
    """The week `day` falls in, placed as `scoring_period_on` places it: the
    Scoring Period holding it in season, else its ISO week. `day` None is now.
    `periods` and `close_day_weekday` default to the stored table and
    `CFG.close_day_weekday`.

    None when the calendar cannot be read (no table, or an empty one): the
    helper never guesses an ISO week then (owner, 2026-11-06)."""
    if periods is None:
        periods = stored_scoring_periods()
    if periods is None or periods.empty:
        return None
    hit = scoring_period_on(day, periods)
    if hit is not None:
        return _period_week(hit)
    weekday = CFG.close_day_weekday if close_day_weekday is None else close_day_weekday
    return _iso_week(league_date(day), weekday)


OWED, NOT_YET, COVERED, UNREADABLE = "owed", "not_yet", "covered", "unreadable"


class Owed(NamedTuple):
    """What the close_day steps owe on a day: the `week`, or no week and the
    `reason` (not_yet, covered or unreadable) so the caller can tell a quiet
    day from a calendar it must warn about."""
    week: Week | None
    reason: str


def close_state(day=None, periods: pd.DataFrame | None = None,
                close_day_weekday: int | None = None) -> Owed:
    """The week whose Close Day is the latest on or before `day`: the week the
    close_day steps owe on `day`, or why none is.

    - unreadable: no calendar (no table, an empty one). No week, no ISO guess.
    - Inside the calendar (the first start through the last Close Day): the
      latest period whose end date + 1 is on or before `day`; not_yet before
      the first.
    - Before the calendar: the ISO week of the latest `close_day_weekday`
      (Monday = 0) on or before `day`. Going into preseason needs no rule.
    - After the calendar: the same ISO week, unless its Close Day falls on or
      before the last period's Close Day. That week is covered by the last
      period's run (owner, 2026-11-06): no week, reason covered."""
    today = league_date(day)
    if periods is None:
        periods = stored_scoring_periods()
    if periods is None or periods.empty:
        return Owed(None, UNREADABLE)
    rows = periods.sort_values(["start_date", "end_date"])
    first = pd.Timestamp(rows["start_date"].iloc[0]).date()
    last_close = pd.Timestamp(rows["end_date"].iloc[-1]).date() + ONE_DAY
    if first <= today <= last_close:
        closed = rows[rows["end_date"].map(lambda d: pd.Timestamp(d).date() + ONE_DAY) <= today]
        return Owed(None, NOT_YET) if closed.empty else Owed(_period_week(closed.iloc[-1]), OWED)
    weekday = CFG.close_day_weekday if close_day_weekday is None else close_day_weekday
    week = _iso_week(today - timedelta(days=(today.weekday() - weekday) % 7), weekday)
    if today > last_close and week.close_day <= last_close:
        return Owed(None, COVERED)
    return Owed(week, OWED)


def closed_week(day=None, periods: pd.DataFrame | None = None,
                close_day_weekday: int | None = None) -> Week | None:
    """`close_state(...).week`: the week the close_day steps owe, else None."""
    return close_state(day, periods, close_day_weekday).week


def week_anchor(day=None, periods: pd.DataFrame | None = None) -> date:
    """The `snapshot_date` of the week `day` falls in (`week_of(...).anchor`).
    Every run of a week gets the same date, so `replace_partition` on it
    overwrites the week's slice in place. Raises CalendarUnreadable where
    there is no week to name: a snapshot is never keyed on a guess."""
    week = week_of(day, periods)
    if week is None:
        raise CalendarUnreadable("dim_scoring_period cannot be read: no week anchor for the snapshot")
    return week.anchor


DROPPED_STATUS = "DROPPED"


def pfr_to_gsis_map(dim_nfl: pd.DataFrame) -> dict:
    """pfr_id -> gsis_id from dim_nfl_players, each pfr_id paired with its own
    row's gsis_id. A pfr_id on a live row and a DROPPED row gives the live id,
    whichever comes last; with no live row it gives the DROPPED row's id."""
    pairs = dim_nfl.dropna(subset=["pfr_id", "gsis_id"])
    dropped = pairs["status"] == DROPPED_STATUS
    ordered = pd.concat([pairs[dropped], pairs[~dropped]])
    return dict(zip(ordered["pfr_id"], ordered["gsis_id"]))


def referenced_ids(name: str, key: str = "gsis_id") -> set:
    """Every id held by a stored table, other than `name`, in any registry
    column whose name contains the stem of `key` (`gsis` for `gsis_id`, so
    `new_gsis_id` counts too). Found from the registry, read through the
    seam; a declared table with no data holds nothing. A private table is not
    walked: it is no fact, every id it holds already reaches a published table,
    and the overrides table also holds the literal `new`."""
    stem = key.removesuffix("_id")
    ids: set = set()
    for other, entry in _registry().items():
        if other == name or is_private(entry) or not table_exists(other):
            continue
        cols = [c["name"] for c in entry.get("columns", []) if stem in c["name"]]
        if cols:
            frame = read_table(other, cols)
            for col in cols:
                ids.update(frame[col].dropna())
    return ids


def keep_dropped_ids(name: str, fresh: pd.DataFrame, key: str = "gsis_id") -> pd.DataFrame:
    """`fresh` plus every stored row of table `name` whose `key` is not in `fresh`
    and is held by another table's `key` column (#300 D4).

    A person nflverse stops returning keeps the id other tables point at; a
    row nothing points at goes. Kept rows follow the fresh rows, keep their
    stored values and take status DROPPED; a fresh row always wins on a shared
    id. Reads through the seam; no stored table keeps nothing."""
    if not table_exists(name):
        return fresh
    stored = read_table(name)
    absent = stored[~stored[key].isin(fresh[key])]
    kept = absent[absent[key].isin(referenced_ids(name, key))].reindex(columns=fresh.columns).copy()
    if kept.empty:
        return fresh
    kept["status"] = DROPPED_STATUS
    return pd.concat([fresh, kept], ignore_index=True)


GSIS_LINK_TABLE = "dim_gsis_link"
GSIS_LINK_COLUMNS = ["old_gsis_id", "new_gsis_id", "method", "decided_date"]
GSIS_LINK_AGREE_IDS = ("esb_id", "espn_id", "pfr_id", "nfl_id", "otc_id")


def _gsis_link_map(links: pd.DataFrame) -> dict:
    """old_gsis_id -> the newest id at the end of its chain. A loop raises."""
    step = dict(zip(links["old_gsis_id"], links["new_gsis_id"]))
    newest = {}
    for old in step:
        seen, cur = {old}, step[old]
        while cur in step:
            if cur in seen:
                raise ValueError(f"{GSIS_LINK_TABLE}: the links starting at {old!r} loop")
            seen.add(cur)
            cur = step[cur]
        newest[old] = cur
    return newest


def derive_gsis_links(players: pd.DataFrame, stored: pd.DataFrame | None = None,
                      decided: str | None = None) -> pd.DataFrame:
    """The stored links plus one row for each DROPPED id of `players` that
    meets the rule (#300 D1): it shares a smart_id with exactly one live row
    and no other DROPPED id without a link does, both have the same non-null
    entry_year, no id both rows hold disagrees, and the live id is not already
    the target of a stored link. Birth date and name are not conditions.

    A stored link is kept as it is: never re-derived, never removed. A loop in
    the result raises."""
    stored = (pd.DataFrame(columns=GSIS_LINK_COLUMNS) if stored is None
              else stored[GSIS_LINK_COLUMNS])
    decided = decided or TODAY
    dropped = players["status"] == DROPPED_STATUS
    has_smart = players["smart_id"].notna()
    live = players[~dropped & has_smart].drop_duplicates("smart_id", keep=False)
    live = live.set_index("smart_id")
    todo = players[dropped & has_smart & ~players["gsis_id"].isin(stored["old_gsis_id"])]
    todo = todo.drop_duplicates("smart_id", keep=False)
    taken = set(stored["new_gsis_id"])
    agree = [c for c in GSIS_LINK_AGREE_IDS if c in players.columns]
    rows = []
    for old in todo.itertuples(index=False):
        if old.smart_id not in live.index:
            continue
        new = live.loc[old.smart_id]
        if new["gsis_id"] in taken:
            continue
        if pd.isna(old.entry_year) or pd.isna(new["entry_year"]) or old.entry_year != new["entry_year"]:
            continue
        if any(pd.notna(getattr(old, c)) and pd.notna(new[c]) and getattr(old, c) != new[c]
               for c in agree):
            continue
        taken.add(new["gsis_id"])
        rows.append((old.gsis_id, new["gsis_id"], "smart_id", decided))
    added = pd.DataFrame(rows, columns=GSIS_LINK_COLUMNS).sort_values("old_gsis_id")
    links = pd.concat([stored, added], ignore_index=True) if len(added) else stored.reset_index(drop=True)
    _gsis_link_map(links)
    return links


def current_gsis(ids: pd.Series, links: pd.DataFrame | None = None) -> pd.Series:
    """`ids` with each linked old id replaced by its newest id. An id with no
    link, and a null, stay as they are. `links` defaults to the stored
    dim_gsis_link; with none stored nothing changes."""
    if links is None:
        links = read_table(GSIS_LINK_TABLE) if table_exists(GSIS_LINK_TABLE) else None
    if links is None or links.empty:
        return ids.copy()
    newest = _gsis_link_map(links)
    return ids.where(~ids.isin(list(newest)), ids.map(newest))


REKEY_COMPOSITE_TABLE = "fact_dynasty_ranking_metrics"
REKEY_COMPOSITE = "Composite"
REKEY_COMPOSITE_PREFIX = REKEY_COMPOSITE + "|"


class RekeyRefused(Exception):
    """A table's remap would break a check; the table is left as it is."""


def _move_gsis_ids(name: str, df: pd.DataFrame, move: Callable[[pd.Series], pd.Series]) -> pd.DataFrame:
    """`df` with `move` applied to every id column of table `name`: gsis_id and,
    on the Composite rows of fact_dynasty_ranking_metrics, source_player_id and
    the id after "Composite|" in source_uid, as 04y builds them. Only id
    columns change. The one place both directions of a remap go through."""
    out = df.copy()
    out["gsis_id"] = move(out["gsis_id"])
    if name == REKEY_COMPOSITE_TABLE:
        comp = out["source_name"] == REKEY_COMPOSITE
        out.loc[comp, "source_player_id"] = move(out.loc[comp, "source_player_id"])
        uid = out.loc[comp, "source_uid"]
        tagged = uid.str.startswith(REKEY_COMPOSITE_PREFIX)
        moved = REKEY_COMPOSITE_PREFIX + move(uid.str[len(REKEY_COMPOSITE_PREFIX):])
        out.loc[comp, "source_uid"] = uid.where(~tagged, moved)
    return out


def rekey_frame(name: str, df: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """`df` with each old gsis_id of dim_gsis_link `links` replaced by its newest
    id (#639). Only id columns change; see `_move_gsis_ids`."""
    return _move_gsis_ids(name, df, lambda ids: current_gsis(ids, links))


def rekey_id_columns(name: str) -> list[str]:
    cols = ["gsis_id"]
    return cols + ["source_player_id", "source_uid"] if name == REKEY_COMPOSITE_TABLE else cols


def _changed_cells(before: pd.DataFrame, after: pd.DataFrame, col: str) -> int:
    same = (before[col] == after[col]) | (before[col].isna() & after[col].isna())
    return int((~same).sum())


def _orphans(df: pd.DataFrame, valid: set) -> int:
    return int((~df["gsis_id"].dropna().isin(valid)).sum())


def _split_rows(df: pd.DataFrame) -> int:
    comp = df[df["source_name"] == REKEY_COMPOSITE]
    agree = (comp["source_player_id"] == comp["gsis_id"]) & \
            (comp["source_uid"] == REKEY_COMPOSITE_PREFIX + comp["gsis_id"].astype(str))
    return int((~agree).sum())


def rekey_check(name: str, before: pd.DataFrame, after: pd.DataFrame, valid: set,
                links: pd.DataFrame) -> dict:
    """The checks of a remap, before any write. Raises RekeyRefused when a
    column other than the id columns changed, the registry key would break
    (null or shared), a gsis_id would newly miss dim_nfl_players (`valid`), or
    a Composite row would newly disagree with itself. Returns counts only."""
    assert list(after.columns) == list(before.columns) and len(after) == len(before)
    ids = rekey_id_columns(name)
    rest = [c for c in before.columns if c not in ids]
    if not after[rest].equals(before[rest]):
        raise RekeyRefused(f"{name}: a column other than the id columns changed")
    key = table_grain(_table_entry(name))
    nulls = int(after[key].isna().any(axis=1).sum())
    dupes = int(after.duplicated(subset=key, keep=False).sum())
    if nulls or dupes:
        raise RekeyRefused(f"{name}: key {tuple(key)} would break -- {nulls} row(s) with a null key, "
                           f"{dupes} row(s) sharing a key")
    orphans_before, orphans_after = _orphans(before, valid), _orphans(after, valid)
    if orphans_after > orphans_before:
        raise RekeyRefused(f"{name}: gsis_id missing from dim_nfl_players would rise "
                           f"{orphans_before} -> {orphans_after}")
    if name == REKEY_COMPOSITE_TABLE:
        split_before, split_after = _split_rows(before), _split_rows(after)
        if split_after > split_before:
            raise RekeyRefused(f"{name}: Composite rows whose three id columns disagree would rise "
                               f"{split_before} -> {split_after}")
    return {"orphans": (orphans_before, orphans_after),
            "still_old": int(after["gsis_id"].isin(set(links["old_gsis_id"])).sum()),
            "changed": {c: _changed_cells(before, after, c) for c in ids}}


def gsis_id_tables() -> list[str]:
    """The published tables that hold a gsis_id column and data (#639): the
    tables tests/test_gsis_current.py scans, less dim_nfl_players, which keeps
    its DROPPED rows by design, and less the private tables, which nothing
    publishes (their ids reach a published table)."""
    return sorted(n for n, e in _registry().items()
                  if n != "dim_nfl_players" and not is_private(e)
                  and "gsis_id" in [c["name"] for c in e.get("columns", [])]
                  and table_exists(n))


def rekey_gsis_tables(only: Sequence[str] | None = None, dry_run: bool = False,
                      undo: dict | None = None) -> dict:
    """Put every old gsis_id of the stored tables on its newest id (#639): the
    one place the remap is done, for the pipeline after its steps and for
    scripts/rekey_gsis_history.py. `only` limits it to those of
    `gsis_id_tables()`. A table is read whole only when its gsis_id column
    holds an old id, checked with `rekey_check`, and written through the seam
    only then; a table whose check refuses (a key that would break, or a loop
    in the links) stays as it is and is listed in "refused". It reads the
    stored dim_gsis_link and dim_nfl_players: the caller decides whether those
    publish. `undo`, when given, receives each written table's rows as they
    were, so a caller can put them back.

    Returns {"changed": [table], "refused": {table: reason}, "stats": {table:
    counts}}. Counts and names only, never an id."""
    out: dict = {"changed": [], "refused": {}, "stats": {}}
    if not table_exists(GSIS_LINK_TABLE):
        return out
    links = read_table(GSIS_LINK_TABLE)
    names = [n for n in gsis_id_tables() if only is None or n in set(only)]
    if links.empty or not names:
        return out
    try:
        _gsis_link_map(links)
    except ValueError:
        out["refused"] = {n: f"{n}: the links in {GSIS_LINK_TABLE} loop" for n in names}
        return out
    valid = set(read_table("dim_nfl_players")["gsis_id"].dropna())
    return _remap_tables(names, set(links["old_gsis_id"]),
                         lambda name, df: rekey_frame(name, df, links), links, valid, dry_run, undo)


def _remap_tables(names: list[str], moving: set,
                  remap: Callable[[str, pd.DataFrame], pd.DataFrame], links: pd.DataFrame,
                  valid: set, dry_run: bool, undo: dict | None) -> dict:
    """The loop both directions share: a table of `names` whose gsis_id column
    holds an id of `moving` is read whole, remapped, checked with `rekey_check`
    and written through the seam only when its id columns change; a refused
    table stays as it is. Returns the dict of `rekey_gsis_tables`."""
    out: dict = {"changed": [], "refused": {}, "stats": {}}
    for name in names:
        if not moving & set(read_table(name, ["gsis_id"])["gsis_id"].dropna()):
            continue
        before = read_table(name)
        try:
            after = remap(name, before)
            stats = rekey_check(name, before, after, valid, links)
        except RekeyRefused as exc:
            out["refused"][name] = str(exc)
            continue
        out["stats"][name] = stats
        if any(stats["changed"].values()):
            if not dry_run:
                if undo is not None:
                    undo[name] = before
                write_table(name, after)
            out["changed"].append(name)
    return out


def unpublished_gsis_links(stored: pd.DataFrame, published: pd.DataFrame | None) -> pd.DataFrame:
    """The rows of the stored dim_gsis_link `stored` that the published one
    does not hold, matched on (old_gsis_id, new_gsis_id) (#697). With no
    published table every stored row is unpublished."""
    stored = stored[GSIS_LINK_COLUMNS].reset_index(drop=True)
    if published is None or published.empty:
        return stored
    have = set(zip(published["old_gsis_id"], published["new_gsis_id"]))
    kept = [pair not in have for pair in zip(stored["old_gsis_id"], stored["new_gsis_id"])]
    return stored[kept].reset_index(drop=True)


def _published_ends(unpublished: pd.DataFrame) -> dict:
    """new_gsis_id of an unpublished link -> the id the published snapshot
    knew, found by walking back along unpublished links until the id is no
    unpublished link's new id. A loop raises ValueError."""
    back = dict(zip(unpublished["new_gsis_id"], unpublished["old_gsis_id"]))
    ends = {}
    for new in back:
        seen, cur = {new}, back[new]
        while cur in back:
            if cur in seen:
                raise ValueError(f"{GSIS_LINK_TABLE}: the links ending at {new!r} loop")
            seen.add(cur)
            cur = back[cur]
        ends[new] = cur
    return ends


def put_back_gsis_tables(unpublished: pd.DataFrame, valid: set,
                         only: Sequence[str] | None = None, dry_run: bool = False) -> dict:
    """Put every id that is the new id of an `unpublished` link row (see
    `unpublished_gsis_links`) back on the id the published rows knew (#697): the
    inverse of `rekey_gsis_tables`, for a run whose `nflverse` Chain does not
    publish, so its link row and `dim_nfl_players` go back to HEAD. An in-step
    writer (04z, the dynasty crosswalk) that already applied the link
    otherwise leaves a table that publishes on an id the published
    `dim_nfl_players` lacks. `valid` is the published dim_nfl_players gsis_ids;
    `only`, `dry_run` and the checks are those of `rekey_gsis_tables`.

    Returns the same dict. Counts and names only, never an id."""
    out: dict = {"changed": [], "refused": {}, "stats": {}}
    names = [n for n in gsis_id_tables() if only is None or n in set(only)]
    if unpublished.empty or not names:
        return out
    try:
        ends = _published_ends(unpublished)
    except ValueError:
        out["refused"] = {n: f"{n}: the links in {GSIS_LINK_TABLE} loop" for n in names}
        return out

    def move(ids: pd.Series) -> pd.Series:
        return ids.where(~ids.isin(list(ends)), ids.map(ends))

    return _remap_tables(names, set(ends), lambda name, df: _move_gsis_ids(name, df, move),
                         unpublished, valid, dry_run, None)


PRICE_LIST_TABLE = "fact_salary_price_list"


def price_list(season: int | None = None) -> pd.Series:
    """The yearly price list (#554) as salary by scorer_id, for `season` (the
    season the prices take effect for) or, with none given, the newest one
    stored. A player the pull did not hold is absent: the caller decides what
    that means. Raises TableNotFound when the table, or that season, holds no
    row."""
    prices = read_table(PRICE_LIST_TABLE)
    if season is None:
        if prices.empty:
            raise TableNotFound(f"{PRICE_LIST_TABLE}: no rows")
        season = int(prices["season"].max())
    prices = prices[prices["season"] == season]
    if prices.empty:
        raise TableNotFound(f"{PRICE_LIST_TABLE}: no rows for season {season}")
    return prices.set_index("scorer_id")["salary"].sort_index()


def classify_draft_type(rounds: pd.Series, threshold: int = 5) -> pd.Series:
    """Per write-batch draft_type ("Startup" vs "Rookie"): a startup draft runs
    many more rounds than an annual rookie draft (this league: 35 vs 5), so the
    batch's own max round count is a reliable, season-literal-free signal — also
    covers future one-off "abandoned team" re-startup drafts without a maintained
    exception list."""
    label = "Startup" if rounds.max() > threshold else "Rookie"
    return pd.Series(label, index=rounds.index)


def expand_snake_draft_order(round1_order: pd.DataFrame, total_rounds: int) -> pd.DataFrame:
    """round1_order: (division_id, pick_in_round, team_key), one row per round-1
    slot -- taken as the draft order by definition. Returns one row per
    (division_id, round, pick_in_round) -> team_key, alternating direction each
    round (snake)."""
    frames = []
    for rnd in range(1, total_rounds + 1):
        block = round1_order.copy()
        block["round"] = rnd
        block["pick_in_round"] = (
            block["pick_in_round"] if rnd % 2 == 1
            else (block["pick_in_round"].max() + 1 - block["pick_in_round"])
        )
        frames.append(block)
    return pd.concat(frames, ignore_index=True)[
        ["division_id", "round", "pick_in_round", "team_key"]
    ]


def write_dynasty_review(crosswalk):
    """File ALL unresolved rows across the full crosswalk (source-agnostic, so no
    notebook clobbers another's rows) into ops.review_dynasty_crosswalk (#784),
    where a row no longer unresolved clears and one whose guess changed opens
    anew. The decisions come from the review queue page (#789); no CSV is
    written. Returns the unresolved count."""
    unresolved = crosswalk[crosswalk["match_method"].isin(["review", "unmatched"])].copy()
    file_queue("review_dynasty_crosswalk", unresolved, ["source_uid"])
    return len(unresolved)
