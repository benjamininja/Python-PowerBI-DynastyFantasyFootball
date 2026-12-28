# %% [markdown]
# # 02m_fact_rollover_label  (each rostered copy's expected 2027-28 label and salary)
#
# **Purpose:** `fact_rollover_label` (#559, ADR-0024 decisions 1, 2, 3, 6, 7 and 9):
# what each rostered copy of 2026-27 should read next season, for the page the
# commissioners work from in GM Desk (#964) and for the check after the rollover
# (#963). Fantrax stays the record; the commissioners relabel there. The rules are
# `etl_rollover`'s.
#
# **Grain:** `(season_id, team_key, scorer_id)`, one row per rostered copy,
# rewritten whole each run.
#
# **What it reads, as stored:** `fact_fantasy_teams` (the roster), `fact_roster_transactions`
# (the ledger as it stood at the keep deadline, on the New York clock: who was on the
# team then), `dim_fantasy_teams` (each team's Conference), `fact_contract_choices` and
# `dim_choice_window` (02l's published tables, never schema `app`),
# `fact_salary_price_list` (the 2027 price of a kept player), the minors eligibility
# through `etl_minor_eligibility` and this table's own rows (a copy relabelled before
# the rollover keeps its row, and what is expected of it still follows the record). No network, no sign-in, no database login.
#
# **Builds only while the roster holds season 2026-2027.** On another roster season it
# says so, writes nothing and succeeds, so the rows stay for the check after the
# rollover. A roster with no read time (`roster_captured_at` empty in every row) is
# only a replay of the ledger: the step says so, writes nothing and succeeds too
# (#1087). The 2028 ladder is #560's.
#
# **A copy the rule cannot place** (a label with no rule, a kept player with no price,
# no eligibility list, a ledger that does not reach the keep deadline, a passed keep
# deadline with no keep choice of the season to read, or a player kept by another team
# of the same Conference) makes a row whose `action` says so and a count in the log.
# It never stops the step, and it never says a copy goes back to the pool because it
# read no choices.
#
# **Output:** counts only. No player, team or salary value is printed.
#
# **Run:**  python notebooks/02m_fact_rollover_label.py
#   (after 02e, which it needs alone; its own `rollover_label` Chain, so a failure holds
#   only this table)

# %%
import sys
from pathlib import Path

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_helpers as etl
import etl_rollover as ro

TABLE = "fact_rollover_label"


# %%
def read_required(name: str) -> pd.DataFrame:
    """A table the rows cannot be built without, or a raise: no input, no write."""
    try:
        table = etl.read_table(name)
    except (FileNotFoundError, etl.TableNotFound) as exc:
        raise RuntimeError(f"{name} is missing: no rollover label written") from exc
    if table.empty:
        raise RuntimeError(f"{name} holds no rows: no rollover label written")
    return table


def read_optional(name: str, columns: list[str]) -> pd.DataFrame:
    """A table that may hold no row yet (the choices, the window, the price list)."""
    try:
        return etl.read_table(name)
    except (FileNotFoundError, etl.TableNotFound):
        return pd.DataFrame({c: pd.Series(dtype="object") for c in columns})


def roster_season(roster: pd.DataFrame) -> str | None:
    seasons = roster["season"].dropna().unique()
    return str(seasons[0]) if len(seasons) == 1 else None


def prices_for(season_id: str) -> pd.Series:
    try:
        return etl.price_list(ro.price_season(season_id))
    except etl.TableNotFound:
        return pd.Series(dtype="float64")


def build(roster: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    ledger = read_optional("fact_roster_transactions", ["team_key", "scorer_id", "event_type", "event_seq",
                                                        "event_date"])
    stored = read_optional(TABLE, ro.COLUMNS)
    fantrax = read_optional("fact_minor_eligibility", ["scorer_id", "capture_date", "season"])
    computed = (etl.read_table("fact_nfl_minor_eligibility")
                if etl.table_exists("fact_nfl_minor_eligibility")
                else pd.DataFrame(columns=["gsis_id", "capture_date", "career_games"]))
    links = etl.read_table(etl.GSIS_LINK_TABLE) if etl.table_exists(etl.GSIS_LINK_TABLE) else None
    elig = ro.eligibility(fantrax, computed, read_required("dim_fantrax_crosswalk"), links)
    window = read_optional("dim_choice_window", ["season_id", "choice_kind", "deadline_at", "final_at"])
    choices = read_optional("fact_contract_choices", ["season_id", "team_key", "scorer_id", "choice_kind",
                                                      "choice", "origin", "changed_at"])
    return ro.build(roster, ledger, read_required("dim_fantasy_teams"), window, choices,
                    prices_for(ro.ROLLOVER_SEASON), elig, now, stored)


def main() -> int:
    roster = read_required("fact_fantasy_teams")
    season = roster_season(roster)
    if season != ro.ROLLOVER_SEASON:
        print(f"[skip] {TABLE}: the roster holds {'no single season' if season is None else 'another season'}, "
              f"not {ro.ROLLOVER_SEASON}; nothing written, the published rows stay")
        return 0
    if "roster_captured_at" not in roster.columns or roster["roster_captured_at"].isna().all():
        print(f"[skip] {TABLE}: the roster has no read time, so it is only a replay of the ledger; "
              f"nothing written, the stored rows stay")
        return 0
    rows = build(roster, pd.Timestamp.now(tz="UTC"))
    total = etl.write_table(TABLE, rows)
    by_decision = rows["decision"].value_counts(dropna=False).to_dict() if len(rows) else {}
    print(f"[ok] {TABLE}: {total} rows for {season} -> {TABLE}.parquet")
    print(f"[info] by decision (None is a copy with none): "
          f"{ {str(k): int(v) for k, v in by_decision.items()} }")
    print(f"[info] copies the rule could not place, by cause: {rows.attrs['counts']}")
    print(f"[info] copies relabelled before the rollover, against what is expected of them: "
          f"{rows.attrs['relabelled']}")
    print(f"[info] copies with a stored choice of their own team and a label other than FA: "
          f"{rows.attrs['choice_not_fa']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
