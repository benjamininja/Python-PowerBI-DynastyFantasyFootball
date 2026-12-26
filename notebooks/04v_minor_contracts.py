# %% [markdown]
# # 04v_minor_contracts  (Minors eligibility: parser and loader; no sign-in)
#
# **Purpose:** Turn Fantrax's own minors-eligibility lists into the weekly
# `fact_minor_eligibility` snapshot. The Minors system is made of two things
# (ADR-0011), eligibility and placement, and this script covers the first only.
#
# **Retired 2026-12-26 (#857) — the pull.** The browser pull and its sign-in
# are removed: nothing signs in to Fantrax since 2026-11-28 (#760). What stays
# turns the filter pulls (`getPlayerStats` with
# `statusOrTeamFilter=MINOR_FANTASY_AVAILABLE|MINOR_FANTASY_TAKEN`, saved as
# `data/raw/fantrax_minor_eligibility_{season}_wk{NN}.json`) into rows
# (`eligibility_to_frame`) and lands them (`load_eligibility`). Nothing calls
# them on a schedule; #522, #523 and #524 replace the source.
#
# - *Eligibility* — career+current regular-season GP <= 19, computed by Fantrax
#   itself (league setting: "Career+Current regular season total GP <= 19", both
#   Offense and Individual Defense). This script READS the site's verdict; it
#   does not re-derive it.
# - *Placement* — the Roster Slot each roster copy sits in (Starter / Bench /
#   IR / Minors). Placement is the team's own lever and is what the cap
#   exemption follows. Not captured here: `04r` reads it from the public API
#   into `fact_roster_state`, along with each copy's contract and salary.
#
# **`Minor` is a contract stage, and it is read, never derived (ADR-0019).** A
# minors-eligible player holds `Minor`, the stage before `1st`; Fantrax moves
# them to `1st` once they pass the games-played limit. This script never works
# a contract out.
#
# **Outputs:**
# - `data/fact_minor_eligibility.parquet` — weekly eligibility snapshot,
#   replace-by-(season, week), for week-over-week history of the eligible
#   population. Every row of a run carries the same `capture_date`.
#
# **Read by:** `02d`, for the `Minor` default on a Roster Move that no Roster
# State row covers (ADR-0019 decision 6).

# %%
import importlib
import json
import re
import sys
from pathlib import Path

import pandas as pd

# ---- 04a holds the league config and the cell parser -------------------------
for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "04a_fantrax_weekly_scrape.py").exists():
        sys.path.insert(0, str(_p))
        break
fx = importlib.import_module("04a_fantrax_weekly_scrape")
CFG = fx.CFG
etl = fx.etl

# %%
# ---- Constants ----------------------------------------------------------------
# statusOrTeamFilter values, from the players-page URL:
#   .../players;statusOrTeamFilter=MINOR_FANTASY_AVAILABLE;pageNumber=1
ELIGIBILITY_FILTERS = {
    "MINOR_FANTASY_AVAILABLE": "available",   # minors-eligible, in free agency
    "MINOR_FANTASY_TAKEN": "taken",           # minors-eligible, on a fantasy roster
}

# Header shortNames that may carry the contract type on the players grid.
# "Con" verified against the first real payloads.
CONTRACT_HEADER_CANDIDATES = ("Con", "Contract", "Ctr", "Ct")

ELIGIBILITY_FACT = "fact_minor_eligibility"


# %%
# ---- A pull's totals (the sidecar beside a saved raw file) ---------------------
def short_filters(meta: dict) -> list[str]:
    """One line per filter whose pull is not whole: pages fetched must equal the
    server's totalNumPages and rows parsed its totalNumResults. A filter whose
    totals the server did not send is not whole. A whole pull returns []."""
    lines = []
    for filt, e in meta.items():
        pages, rows = e.get("pages_fetched"), e.get("rows_parsed")
        total_pages, total_rows = e.get("totalNumPages"), e.get("totalNumResults")
        if total_pages is None or total_rows is None or pages != total_pages or rows != total_rows:
            lines.append(f"{filt}: totalNumResults={total_rows} totalNumPages={total_pages} "
                         f"pages_fetched={pages} rows_parsed={rows}")
    return lines


def write_pull_sidecar(meta: dict, path) -> None:
    """Write the per-pull sidecar beside the raw capture and print one line per
    filter. Never raises: a failure prints a [warn] and the pull carries on."""
    try:
        for filt, e in meta.items():
            print(f"[info] {filt}: totalNumResults={e.get('totalNumResults')} "
                  f"totalNumPages={e.get('totalNumPages')} "
                  f"pages_fetched={e['pages_fetched']} rows_parsed={e['rows_parsed']}")
        Path(path).write_text(json.dumps(meta, indent=2), encoding="utf-8")
        print(f"[ok] pull sidecar -> {Path(path).name}")
    except Exception as exc:
        print(f"[warn] pull sidecar not written: {exc}")


# %%
# ---- Parse: minors-eligibility filter pulls (players grid) --------------------
def _header_index(data: dict) -> dict:
    """shortName -> cell index, off the grid response's `tableHeader`."""
    hdr = data.get("tableHeader") or {}
    return {c.get("shortName"): i for i, c in enumerate(hdr.get("cells", []))}


def _find_contract_col(hdr: dict) -> str | None:
    return next((h for h in CONTRACT_HEADER_CANDIDATES if h in hdr), None)


def eligibility_to_frame(pulls: dict) -> pd.DataFrame:
    """Flatten the filter pulls: one row per minors-eligible scorer_id with
    fa_status (available|taken) and, when the grid exposes it, contract type."""
    recs, seen = [], set()
    for filt, pages in pulls.items():
        status = ELIGIBILITY_FILTERS[filt]
        for resp in pages:
            d = resp["responses"][0]["data"]
            hdr = _header_index(d)
            con_col = _find_contract_col(hdr)
            for r in d.get("statsTable", []):
                s = r["scorer"]
                sid = s["scorerId"]
                if sid in seen:      # dual-eligible players repeat within a pull
                    continue
                seen.add(sid)
                cells = r.get("cells", [])

                def col(name):
                    i = hdr.get(name)
                    return cells[i].get("content") if (i is not None and i < len(cells)) else None

                recs.append({
                    "scorer_id":    sid,
                    "player_name":  s.get("name"),
                    "position_raw": re.sub(r"<[^>]+>", "", s.get("posShortNames", "")).strip(),
                    "nfl_team":     s.get("teamShortName"),
                    "fa_status":    status,
                    "salary":       fx._cell_num(col("Sal")),
                    "contract":     (col(con_col) or "").strip() if con_col else None,
                    "games_played": fx._cell_num(col("GP")),
                })
    return pd.DataFrame.from_records(recs)


# %%
# ---- Durable eligibility snapshot (fact_minor_eligibility) ---------------------
def load_eligibility(df: pd.DataFrame, cfg, season: int, week: str,
                     capture_date: str) -> str:
    """Land the eligibility pull as a fact (replace-by-(season, week)),
    so the eligible population has queryable week-over-week history — the raw
    JSON alone can't answer 'when did this player cross 20 GP'. `capture_date`
    is the run's ISO day, stamped on every row."""
    df = df.assign(season=season, week=week, capture_date=capture_date)
    df = df.drop_duplicates(subset=["scorer_id", "season", "week"], keep="last")
    etl.write_table(ELIGIBILITY_FACT, df, mode="replace_partition", keys=("season", "week"))
    return f"{cfg.data_dir}/{ELIGIBILITY_FACT}.parquet"
