# %% [markdown]
# # 02k_fact_contract_move  (the commissioners' contract lists)
#
# **Purpose:** `fact_contract_move` (#545), the three lists the commissioners
# work from by hand in Fantrax: Minor to 1st (both directions), Expiring, and the
# re-sign Decision table. The rules and the status windows are
# `etl_contract_moves`'s; the Review check `minor_contract`, GM Desk
# (the Contracts page and the front page) and the bot's `/contract-moves` read
# the same rows.
#
# **Grain:** `(list_name, team_key, scorer_id)`, rewritten whole each run. An
# empty list is a valid answer (every move made, or none due yet): the table
# may hold zero rows. It holds `team_key` only; team names are joined when a
# list is shown.
#
# **Dates:** the two choice deadlines come from `dim_choice_window` (the season's
# `resign` row for `2nd` copies, its `fa_keep` row for `FA` copies), the season's
# last day from `dim_scoring_period` (the `end_date` of its last period); the
# day is the league's Eastern day. Decision rows run from 7 days before a
# kind's deadline up to the deadline day and none after it (#961); Expiring rows
# run from 7 days before the final period's end and stay due after it. A kind
# with no window row lists nothing, and so does a season with no calendar row.
# `02l` publishes the window later in the same run, so a deadline that was set
# or moved reaches the lists with the next run.
#
# **Eligibility (#524):** Fantrax's `fact_minor_eligibility` (04v) stands for the
# days it covers; after its newest capture 02j's `fact_nfl_minor_eligibility` is
# the verdict (eligible through 20 games), a player nflverse cannot place
# keeping Fantrax's last verdict. `etl_minor_eligibility` builds it, and `02d`
# reads the same one.
#
# **Run:**  python notebooks/02k_fact_contract_move.py
#   (after 02e, which it needs alone; no network. It reads the ledger and
#   04v's eligibility as stored; a copy on FA now whose open stint on the
#   ledger holds another label is left out of the move back to Minor, and the
#   run logs how many (#961). It also reads 01e's player names and 02j's games as
#   the run leaves them: with no nflverse table Fantrax's last list decides
#   alone, so an nflverse failure does not hold this Chain.)

# %%
import sys
from datetime import date
from pathlib import Path

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_contract_moves as cm
import etl_helpers as etl

TABLE = "fact_contract_move"


# %%
def read_required(name: str) -> pd.DataFrame:
    """A table the lists cannot be built without, or a raise. An empty list may
    only come from healthy inputs (ADR-0008 decision 6, amended): the Roster
    State says who is rostered, and Fantrax's eligibility capture says who is
    still on Minor legitimately, so an empty one would file every Minor as past
    20 games. No input, no write."""
    try:
        table = etl.read_table(name)
    except FileNotFoundError as exc:
        raise RuntimeError(f"{name} is missing: no contract list written") from exc
    if table.empty:
        raise RuntimeError(f"{name} holds no rows: no contract list written")
    return table


def read_table_or_stop(name: str) -> pd.DataFrame:
    """A table whose rows may be none (no deadline set, no calendar for the
    season: that list is empty), but which must be readable: a table that
    cannot be read stops the step, as `read_required` does."""
    try:
        return etl.read_table(name)
    except FileNotFoundError as exc:
        raise RuntimeError(f"{name} is missing: no contract list written") from exc


def build(day: date):
    roster = read_required("fact_fantasy_teams")
    fantrax = read_required("fact_minor_eligibility")
    teams = read_required("dim_fantasy_teams")
    seasons = roster["season"].dropna()
    season_id = seasons.max() if len(seasons) else None
    windows = read_table_or_stop("dim_choice_window")
    periods = read_table_or_stop("dim_scoring_period")
    days = cm.choice_days(windows, season_id)
    final_day = cm.season_last_day(periods, season_id)
    computed = (etl.read_table("fact_nfl_minor_eligibility")
                if etl.table_exists("fact_nfl_minor_eligibility") else None)
    links = etl.read_table(etl.GSIS_LINK_TABLE) if etl.table_exists(etl.GSIS_LINK_TABLE) else None
    return cm.build_lists(
        roster, teams, etl.read_table("dim_nfl_players"), fantrax,
        computed if computed is not None else pd.DataFrame(columns=["gsis_id", "capture_date", "career_games"]),
        etl.read_table("fact_roster_transactions"), day,
        days.get("resign"), days.get("fa_keep"), final_day,
        links, read_required("dim_fantrax_crosswalk"))


def main() -> int:
    day = etl.league_date()
    lists = build(day)
    total = etl.write_table(TABLE, lists)
    counts = lists.groupby(["list_name", "status"]).size().to_dict() if len(lists) else {}
    print(f"[ok] {TABLE}: {total} rows for {day.isoformat()} -> {TABLE}.parquet")
    print(f"[info] by list and status: {counts if counts else 'none due'}")
    print(f"[info] Minor to 1st by what says it: {cm.minor_counts(lists)}")
    print(f"[info] left out of the move back to Minor, the ledger being behind the roster "
          f"(on FA now, open stint holds another label): {lists.attrs.get('ledger_behind', 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
