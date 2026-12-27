# %% [markdown]
# # 04u_fantrax_public_api  (public fxea/general REST API -- API key, no sign-in)
#
# **Purpose:** Fantrax exposes a public REST API, one API key per league, no
# sign-in (`https://www.fantrax.com/fxea/general/...`) alongside the internal
# `fxpa/req` RPC that 04a/04v/04w reverse-engineer. Discovered 2026-07-18
# while chasing 04a's post-startup-draft breakage (`getDraftRanks` is
# permanently retired for this league once the draft completes). This script
# reads one endpoint:
#
# - `getDraftPicks?leagueId=...` -> `futureDraftPicks`: real per-pick
#   ownership for **every** future draft (this league: 2027-2028, rounds
#   1-5, 28 teams -- 280 rows), including already-executed pick-for-pick
#   trades (`currentOwnerTeamId != originalOwnerTeamId`). This replaces the
#   synthesized future-pick baseline in
#   `mouserat_trade-bud/backend/data_access.py`'s `draft_pick_inventory()`
#   -- no HAR/RPC reverse-engineering needed for this part.
#
# The same API's `getTeamRosters` (per-team roster: salary, contract, status)
# is read by `04r`, which lands it as `fact_roster_state`.
#
# `currentDraftPicks` (the other key in getDraftPicks' response) is a small
# (~5 row) leftover of rounds 28+ from the completed startup draft -- not
# future-pick inventory, out of scope here.
#
# **No trade event-log endpoint exists** in this API (confirmed: 6
# method-name guesses all failed) -- the real transaction-history ETL
# (plan Phase A #5) still needs the HAR/internal-RPC approach.
#
# **Outputs:**
# - `data/raw/fantrax_public_draftpicks.json` -- verbatim getDraftPicks response
# - `fact_draft_pick_future.parquet` -- real future-pick ownership, grain
#   `pick_ref = year|original_owner_team_key|round` (unslotted -- no
#   `pick_in_round`/`overall_slot` exists pre-draft). `is_slotted=False`
#   throughout (retires `is_synthetic` from the backend's synthesized rows).
#   `draft_type` is always "Rookie" here (future picks are annual rookie-draft
#   slots, never startup).
#
# **Run:**  python notebooks/04u_fantrax_public_api.py. On the runner of the
# Owner steps workflow (option publish-pick-owners, #394) the key is the secret
# FANTRAX_API_KEY_FOOTBALL and the store is Postgres. The run log is public: the
# script prints three counts, or one error line (kind and count), nothing else.
# A reply that is not whole is refused before anything is written.

# %%
import json
import sys
from pathlib import Path

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
from etl_helpers import (CFG as FX_CFG, TableNotFound, read_table, write_table,
                         classify_draft_type, fantrax_public_get)

# fantrax_league_id/raw_dir live on etl_helpers' LeagueConfig.

ROUNDS_PER_DRAFT = 5


class PickReplyRefused(Exception):
    def __init__(self, kind: str, count: int):
        super().__init__(kind)
        self.kind = kind
        self.count = count

# This league's two divisions (Riddell/Wilson) -- same divisionId strings
# already hardcoded in 04w's draft-results capture; dim_fantasy_teams only
# stores the human-readable `division` name, not Fantrax's internal id.
DIVISION_ID_BY_NAME = {
    "Riddell": "rhf63kfummvk3jnh",
    "Wilson": "svxeyvvgmmvk3jnh",
}


# %%
def check_reply(draft_picks: dict, teams: pd.DataFrame, n_teams: int = FX_CFG.num_teams) -> None:
    """Refuse a reply that is not whole, before anything is written. Raises
    PickReplyRefused(kind, count); kind and count name no team, id or key."""
    known = set(teams["fantrax_team_id"])
    picks = draft_picks["futureDraftPicks"]
    unknown = {p[f] for p in picks for f in ("originalOwnerTeamId", "currentOwnerTeamId")
               if p[f] not in known}
    if unknown or len(known) != n_teams:
        raise PickReplyRefused("unknown_team", len(unknown) or abs(len(known) - n_teams))
    seen = [(p["year"], p["originalOwnerTeamId"], p["round"]) for p in picks]
    twice = len(seen) - len(set(seen))
    if twice:
        raise PickReplyRefused("duplicate_pick", twice)
    whole = {(t, r) for t in known for r in range(1, ROUNDS_PER_DRAFT + 1)}
    off = 0
    for year in {p["year"] for p in picks}:
        got = {(p["originalOwnerTeamId"], p["round"]) for p in picks if p["year"] == year}
        off += len(got ^ whole)
    if off:
        raise PickReplyRefused("season_not_whole", off)


def count_owner_changes(future: pd.DataFrame, stored: pd.DataFrame | None) -> int:
    if stored is None or stored.empty:
        return 0
    before = stored.set_index("pick_ref")["current_owner"]
    after = future.set_index("pick_ref")["current_owner"]
    both = after.index.intersection(before.index)
    return int((after.loc[both] != before.loc[both]).sum())


# %%
def build_future_picks(draft_picks: dict, teams: pd.DataFrame) -> pd.DataFrame:
    """futureDraftPicks -> real dim_draft_pick_future rows. teamId -> team_key
    via dim_fantasy_teams.fantrax_team_id (same FK 04w/02d already use)."""
    team_key_by_fantrax_id = dict(zip(teams["fantrax_team_id"], teams["team_key"]))
    division_by_team_key = dict(zip(teams["team_key"], teams["division"]))

    rows = []
    for p in draft_picks["futureDraftPicks"]:
        original_owner = team_key_by_fantrax_id[p["originalOwnerTeamId"]]
        current_owner = team_key_by_fantrax_id[p["currentOwnerTeamId"]]
        year = p["year"]
        round_ = p["round"]
        rows.append({
            "pick_ref": f"{year}|{original_owner}|{round_}",
            "draft_season": f"{year}-{year + 1}",
            "round": round_,
            "pick_in_round": pd.NA,
            "overall_slot": pd.NA,
            "original_owner": original_owner,
            "division_id": DIVISION_ID_BY_NAME[division_by_team_key[original_owner]],
            "current_owner": current_owner,
            "is_made": False,
            "is_slotted": False,
        })
    df = pd.DataFrame(rows)
    df["draft_type"] = classify_draft_type(df["round"])
    return df


# %%
def main(n_teams: int = FX_CFG.num_teams) -> int:
    """The run log is public: counts only, and an error is one line with its
    kind and a count, never a message, key, team or id."""
    try:
        teams = read_table("dim_fantasy_teams")
        try:
            stored = read_table("fact_draft_pick_future")
        except TableNotFound:
            stored = None

        draft_picks = fantrax_public_get("getDraftPicks", FX_CFG.fantrax_league_id,
                                         expect=("futureDraftPicks",))
        raw_dir = Path(FX_CFG.raw_dir)
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / "fantrax_public_draftpicks.json").write_text(
            json.dumps(draft_picks, indent=2), encoding="utf-8"
        )

        check_reply(draft_picks, teams, n_teams)
        future = build_future_picks(draft_picks, teams)
        changed = count_owner_changes(future, stored)
        write_table("fact_draft_pick_future", future, mode="replace_partition", keys=("draft_season",))
        traded = int((future["original_owner"] != future["current_owner"]).sum())
    except PickReplyRefused as e:
        print(f"[error] kind={e.kind} count={e.count}")
        return 1
    except Exception as e:
        print(f"[error] kind={type(e).__name__} count=1")
        return 1
    print(f"[ok] fact_draft_pick_future: {len(future)} picks written, "
          f"{traded} held by another team than their first owner, "
          f"{changed} changed owner against the stored table")
    return 0


if __name__ == "__main__":
    sys.exit(main())
