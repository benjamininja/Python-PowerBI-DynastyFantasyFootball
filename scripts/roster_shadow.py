"""The daily capture of every roster, kept and never overwritten (#551, brief 3).

    roster_shadow.py --since <the instant the run began, ISO 8601>

The run's hook (`run_pipeline.run_roster_shadow`, outside every Chain) starts this
after the Chains' steps. It reads the two public replies the run just saved:

- the current roster, the highest-numbered `fantrax_public_rosters_*.json` that
  04r keeps (04r's `newest_reply`, `check_reply` and `rosters_to_state`), and
- the league info, `fantrax_public_leagueinfo.json`, which 04p stamps.

and writes one capture to `ops.fact_roster_capture` through `etl.write_table`
(mode upsert, on the table's key): every rostered copy, and every copy the newest
earlier capture holds on a team, or with no team and a pool status other than FA,
that is on no roster now. A copy on no roster has an empty `team_key` and the
status of the league reply (empty where that reply does not list him, or lists him
with no status; a line counts the second). Nothing is ever deleted, and the same
replies twice add no row.

A reply that is missing, has no `captured_at` stamp or is stamped before `--since`
is not of this run: nothing is written, one line names the reply, and the step
passes. A reply that cannot be read (a team of `dim_fantasy_teams` lacking, a
player listed twice in a Conference, on one team or two, a division no team maps
to a Conference, a Conference in which no listed player has a status, an empty
division included, another shape, a day no `dim_season` span holds) writes nothing
and the step fails, naming the fault and a count.

`season_id` is the `dim_season` season of `capture_date`, never the season a reply
names. ADR-0024's season hold does not stop a capture; where the league reply's
season is not the capture's, a line says so.

Every line this script prints starts with `[shadow]` and holds counts only: never
a name, an id or a row value, since the run's log is public. A pool status of one to
four capital letters is printed as served, any other text as "other text". It exits 0 when it
wrote or had nothing of this run to read, 1 on a fault.
"""
import argparse
import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl  # noqa: E402
import etl_roster_diff as diff  # noqa: E402
from etl_helpers import CFG  # noqa: E402

roster = importlib.import_module("04r_fantrax_roster_state")
league = importlib.import_module("04p_fantrax_league_info")

PREFIX = "[shadow]"
TABLE = "fact_roster_capture"
COLUMNS = diff.CAPTURE_COLS + ["pool_captured_at"]
PREVIOUS_COLUMNS = ["captured_at", "conference", "scorer_id", "team_key", "pool_status"]
KEY = ["captured_at", "conference", "scorer_id"]
NOT_LISTED = "not listed"
NO_STATUS = "listed without a status"
OTHER_TEXT = "other text"
STATUS_CODE = re.compile(r"[A-Z]{1,4}")


class Stop(Exception):
    """A fault that writes nothing and fails the step. Its text holds a count and
    the name of a reply or a table, never a value."""


def say(line: str) -> None:
    print(f"{PREFIX} {line}")


def stamp_of(body: dict) -> pd.Timestamp | None:
    """The `captured_at` of a saved reply as a UTC instant, or None when it has no
    stamp or the stamp is not a time."""
    raw = body.get("captured_at")
    if not raw:
        return None
    try:
        stamp = pd.Timestamp(raw)
    except (TypeError, ValueError):
        return None
    if pd.isna(stamp):
        return None
    return stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")


def of_this_run(body: dict | None, since: pd.Timestamp) -> tuple[pd.Timestamp | None, str | None]:
    """(the reply's stamp, None) when it is of this run, else (None, why):
    `missing`, `no stamp` or `stamped before this run began`."""
    if body is None:
        return None, "missing"
    stamp = stamp_of(body)
    if stamp is None:
        return None, "no stamp"
    if stamp < since:
        return None, "stamped before this run began"
    return stamp, None


def read_league_reply(raw_dir) -> dict | None:
    path = Path(raw_dir) / etl.LEAGUEINFO_RAW
    if not path.exists():
        return None
    try:
        body = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Stop("league reply (1 file) cannot be read as JSON; nothing written") from None
    if not isinstance(body, dict):
        raise Stop("league reply (1 file) is not an object; nothing written")
    return body


def read_roster_reply(raw_dir) -> dict | None:
    try:
        found = roster.newest_reply(raw_dir)
    except (OSError, ValueError):
        raise Stop("roster reply (1 file) cannot be read as JSON; nothing written") from None
    return None if found is None else found[1]


def odd_team_entries(body) -> tuple[int, int]:
    """(the roster entries that are not an object with a list of rosterItems, all
    entries) of a roster reply, for a stop's count. (0, 0) where there are none."""
    rosters = body.get("rosters") if isinstance(body, dict) else None
    if not isinstance(rosters, dict):
        return 0, 0
    odd = sum(not (isinstance(e, dict) and isinstance(e.get("rosterItems") or [], list)) for e in rosters.values())
    return odd, len(rosters)


def conference_of_division(info: dict, teams: pd.DataFrame) -> dict[str, str]:
    """Each division name of `teamInfo`, trimmed, to its Conference through
    dim_fantasy_teams (04p's own parse: one division to one Conference)."""
    try:
        found = league.parse_divisions(info, teams, "")
    except (ValueError, KeyError, TypeError, AttributeError):
        listed = info.get("teamInfo")
        raise Stop(f"league reply: teamInfo ({len(listed) if hasattr(listed, '__len__') else 0} team(s)) does not "
                   "give each Conference one division through dim_fantasy_teams; nothing written") from None
    return dict(zip(found["division_name"], found["conference"]))


def pool_statuses(info: dict, conferences: dict[str, str]) -> tuple[dict[tuple[str, str], str | None], int]:
    """`playerInfo` as ({(Conference, scorer_id): status}, the number of listed
    players with no status). A division is matched to a Conference by its
    trimmed name against `teamInfo`'s. A listed player with no status, a null
    one or a blank one is kept with status None and counted (the roster reply,
    not this one, says where a copy stands). Any other shape stops the step with
    a count: not an object, a division no team names, two keys that trim to one
    name, a Conference with no division, a row that is not an object or whose
    status is not text, and a Conference in which no listed player has a status
    (an empty division included)."""
    pool = info.get("playerInfo")
    if not isinstance(pool, dict) or not pool:
        raise Stop(f"league reply: playerInfo is missing or empty ({len(pool) if isinstance(pool, dict) else 0} "
                   "division(s)); nothing written")
    trimmed = {}
    odd = 0
    for name, players in pool.items():
        key = str(name).strip()
        if key in trimmed or key not in conferences or not isinstance(players, dict):
            odd += 1
            continue
        trimmed[key] = players
    lacking = len(set(conferences) - set(trimmed))
    if odd or lacking:
        raise Stop(f"league reply: playerInfo has {odd} division(s) that are repeated, unknown to teamInfo "
                   f"or not an object, and lacks {lacking} Conference(s); nothing written")
    out: dict[tuple[str, str], str | None] = {}
    bad = without = blank = 0
    for name, players in trimmed.items():
        labelled = 0
        for scorer_id, entry in players.items():
            status = entry.get("status") if isinstance(entry, dict) else 0
            if isinstance(status, str) and status.strip():
                out[(conferences[name], str(scorer_id))] = status
                labelled += 1
            elif status is None or isinstance(status, str):
                out[(conferences[name], str(scorer_id))] = None
                without += 1
            else:
                bad += 1
        blank += not labelled
    if bad:
        raise Stop(f"league reply: playerInfo has {bad} row(s) that are not an object with a text status; "
                   "nothing written")
    if blank:
        raise Stop(f"league reply: {blank} Conference(s) in which no listed player has a status "
                   "(an empty division included); nothing written")
    return out, without


def rostered_copies(body: dict, teams: pd.DataFrame, contract_ids, season_id: str, day) -> pd.DataFrame:
    """The current roster as rows of (conference, team_key, scorer_id, roster_slot,
    salary, contract_id). Refuses, with a count, a reply that lacks a team of
    dim_fantasy_teams or holds a team it lacks, one 04r's own checks refuse, and a
    player held twice in a Conference."""
    team_ids = set(teams["fantrax_team_id"])
    try:
        got = set(body["rosters"])
        roster.check_reply(body, None, team_ids)
    except ValueError:
        raise Stop(f"roster reply: {len(team_ids - got)} team(s) of dim_fantasy_teams lacking, "
                   f"{len(got - team_ids)} not in it; nothing written") from None
    except (KeyError, TypeError, AttributeError):
        odd, total = odd_team_entries(body)
        raise Stop(f"roster reply has another shape ({odd} of {total} team entry(ies) not an object with its "
                   "roster items, or no period or no rosters); nothing written") from None
    repeats = repeated_copies(body, teams)
    if repeats:
        raise Stop(f"roster reply: {repeats} player copy(ies) held twice in a Conference; nothing written")
    try:
        state = roster.rosters_to_state(body, teams, set(contract_ids), season_id, int(body["period"]), day)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Stop(f"roster reply is refused by 04r's checks ({type(exc).__name__}); nothing written") from None
    copies = state.merge(teams[["team_key", "conference"]], on="team_key", how="left")
    return copies[["conference", "team_key", "scorer_id", "roster_slot", "salary", "contract_id"]]


def repeated_copies(body: dict, teams: pd.DataFrame) -> int:
    """How many roster rows of the reply itself repeat a (Conference, player):
    on one team or on two. Counted before 04r's `rosters_to_state`, which keeps
    the first of a player a team lists twice and so hides the repeat."""
    conference_of = dict(zip(teams["fantrax_team_id"], teams["conference"]))
    seen: set = set()
    repeats = 0
    try:
        for team_id, entry in body["rosters"].items():
            for item in entry.get("rosterItems") or []:
                key = (conference_of.get(team_id), item.get("id"))
                repeats += key in seen
                seen.add(key)
    except (KeyError, TypeError, AttributeError):
        odd, total = odd_team_entries(body)
        raise Stop(f"roster reply has another shape ({odd} of {total} team entry(ies) not an object with its "
                   "roster items); nothing written") from None
    return repeats


def is_free_agent(status) -> bool:
    return isinstance(status, str) and status.strip().upper() == diff.POOL_FREE_AGENT


def carried_forward(previous: pd.DataFrame, captured_at: pd.Timestamp, on_roster: set) -> pd.DataFrame:
    """The (conference, scorer_id) rows the newest capture before `captured_at`
    holds on a team, or with no team and a status other than FA, and that are on
    no roster now."""
    earlier = previous[previous["captured_at"] < captured_at]
    if earlier.empty:
        return earlier.iloc[0:0]
    newest = earlier[earlier["captured_at"] == earlier["captured_at"].max()]
    free = newest["pool_status"].map(is_free_agent) & newest["team_key"].isna()
    kept = newest[~free]
    gone = [(c, s) not in on_roster for c, s in zip(kept["conference"], kept["scorer_id"])]
    return kept[gone]


def build_capture(copies: pd.DataFrame, held: pd.DataFrame, pool: dict, captured_at: pd.Timestamp,
                  season_id: str, day, pool_captured_at: pd.Timestamp) -> pd.DataFrame:
    """The rows of one capture, as the registry types them."""
    records = []
    for r in copies.itertuples():
        records.append((r.conference, r.scorer_id, r.team_key, r.roster_slot, float(r.salary), r.contract_id,
                        pool.get((r.conference, r.scorer_id))))
    for conference, scorer_id in zip(held["conference"], held["scorer_id"]):
        records.append((conference, scorer_id, None, None, float("nan"), None, pool.get((conference, scorer_id))))
    rows = pd.DataFrame(records, columns=["conference", "scorer_id", "team_key", "roster_slot", "salary",
                                          "contract_id", "pool_status"])
    out = pd.DataFrame({
        "captured_at": pd.Series(captured_at, index=rows.index, dtype="datetime64[us, UTC]"),
        "capture_date": pd.Series(pd.Timestamp(day), index=rows.index, dtype="datetime64[us]"),
        "season_id": pd.Series(season_id, index=rows.index, dtype="str"),
        "conference": rows["conference"].astype("str"),
        "scorer_id": rows["scorer_id"].astype("str"),
        "team_key": pd.Series(rows["team_key"].tolist(), dtype="str"),
        "roster_slot": pd.Series(rows["roster_slot"].tolist(), dtype="str"),
        "salary": rows["salary"].astype("float64"),
        "contract_id": pd.Series(rows["contract_id"].tolist(), dtype="str"),
        "pool_status": pd.Series(rows["pool_status"].tolist(), dtype="str"),
        "pool_captured_at": pd.Series(pool_captured_at, index=rows.index, dtype="datetime64[us, UTC]"),
    })
    return out[COLUMNS].sort_values(["conference", "scorer_id"], ignore_index=True)


def read_previous() -> pd.DataFrame:
    try:
        return etl.read_table(TABLE, PREVIOUS_COLUMNS)
    except etl.TableNotFound:
        return pd.DataFrame({c: pd.Series(dtype="datetime64[us, UTC]" if c == "captured_at" else "str")
                             for c in PREVIOUS_COLUMNS})


def status_word(status, listed: bool) -> str:
    """The word a row's pool status goes under in a line. A status of one to four
    capital letters is printed as served; any other text is counted under one word,
    so an unexpected text never reaches the public log."""
    if isinstance(status, str):
        return status if STATUS_CODE.fullmatch(status) else OTHER_TEXT
    return NO_STATUS if listed else NOT_LISTED


def report(capture: pd.DataFrame, added: int, pool: dict, without_status: int) -> list[str]:
    on = capture["team_key"].notna()
    off = capture[~on]
    words = Counter(status_word(s, (c, i) in pool)
                    for s, c, i in zip(off["pool_status"], off["conference"], off["scorer_id"]))
    detail = ", ".join(f"{word} {n}" for word, n in sorted(words.items())) or "none"
    lines = [f"roster_capture: wrote {len(capture)} row(s), {added} new: {int(on.sum())} on a roster, "
             f"{len(off)} on no roster by pool_status ({detail})"]
    if without_status:
        silent = sum(pd.isna(s) and (c, i) in pool
                     for s, c, i in zip(capture["pool_status"], capture["conference"], capture["scorer_id"]))
        lines.append(f"listed without a status: {without_status} in the reply, {silent} of them in this capture")
    return lines


def run(since: pd.Timestamp, raw_dir=None, out=say) -> int:
    """0 when it wrote a capture or had no reply of this run to read, 1 on a fault."""
    raw_dir = Path(raw_dir if raw_dir is not None else CFG.raw_dir)
    try:
        body, info = read_roster_reply(raw_dir), read_league_reply(raw_dir)
        captured_at, why_roster = of_this_run(body, since)
        pool_captured_at, why_league = of_this_run(info, since)
        if why_roster or why_league:
            missing = [f"{name} reply: {why}" for name, why in (("roster", why_roster), ("league", why_league)) if why]
            out(f"nothing written, not of this run: {'; '.join(missing)}")
            return 0
        teams = etl.read_table("dim_fantasy_teams")
        day = etl.league_date(captured_at)
        season_id = etl.season_id_for(day, etl.season_spans(etl.read_table("dim_season")))
        if pd.isna(season_id):
            raise Stop("no dim_season span holds the capture day; nothing written")
        copies = rostered_copies(body, teams, etl.read_table("dim_contract")["contract_id"], season_id, day)
        pool, without_status = pool_statuses(info, conference_of_division(info, teams))
        previous = read_previous()
        held = carried_forward(previous, captured_at, set(zip(copies["conference"], copies["scorer_id"])))
        capture = build_capture(copies, held, pool, captured_at, season_id, day, pool_captured_at)
        have = set(map(tuple, previous.loc[previous["captured_at"] == captured_at, ["conference", "scorer_id"]]
                       .to_numpy()))
        added = sum((c, s) not in have for c, s in zip(capture["conference"], capture["scorer_id"]))
        etl.write_table(TABLE, capture, mode="upsert", keys=KEY)
    except Stop as exc:
        out(f"stopped: {exc}")
        return 1
    except Exception as exc:
        out(f"stopped: {type(exc).__name__}; nothing written")
        return 1
    try:
        league_season = etl.season_id_of(info)
    except (KeyError, TypeError, ValueError):
        league_season = None
    if league_season != season_id:
        out("note: the league reply's season is not the capture's season_id; the season hold of "
            "ADR-0024 does not stop a capture")
    for line in report(capture, added, pool, without_status):
        out(line)
    return 0


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Save today's rosters in ops.fact_roster_capture")
    ap.add_argument("--since", required=True, help="the instant the run began (ISO 8601)")
    args = ap.parse_args(argv)
    try:
        since = pd.Timestamp(args.since)
    except (TypeError, ValueError):
        since = pd.NaT
    if pd.isna(since):
        say("stopped: --since is not a time; nothing written")
        return 1
    since = since.tz_localize("UTC") if since.tzinfo is None else since.tz_convert("UTC")
    return run(since)


if __name__ == "__main__":
    sys.exit(main())
