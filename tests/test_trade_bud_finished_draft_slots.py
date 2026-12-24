"""The unused slots of a finished draft are not picks (#915).

fact_draft_pick holds every slot of a draft, made or not. A draft is over for
a division once its last slot is made; an unmade slot of such a draft was
skipped for good. It must not be listed, valued, owned in the trade check or
exported. An open draft's unmade slots and every future pick stay as before.
"""
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "backend"))

try:
    import fastapi

    _REAL_FASTAPI = hasattr(fastapi, "__version__")
except ImportError:
    _REAL_FASTAPI = False

if not _REAL_FASTAPI:
    class _Router:
        def __init__(self, *a, **k):
            pass

        def _decorate(self, *a, **k):
            return lambda fn: fn

        get = post = _decorate

    class _HTTPException(Exception):
        def __init__(self, status_code=500, detail=None):
            self.status_code, self.detail = status_code, detail

    _stub = types.ModuleType("fastapi")
    _stub.APIRouter = _Router
    _stub.HTTPException = _HTTPException
    sys.modules["fastapi"] = _stub

import data_access as da  # noqa: E402
import pareto  # noqa: E402
from routers import assets, trade  # noqa: E402

_COLS = [
    "pick_ref", "draft_season", "round", "pick_in_round", "overall_slot",
    "original_owner", "division_id", "current_owner", "is_made", "draft_type",
]


def _raw(fn):
    return getattr(fn, "__wrapped__", fn)


@pytest.fixture(autouse=True)
def _uncached(monkeypatch):
    """Other test files memoize these two on the module for the whole run;
    this file needs the live function against its own tables."""
    monkeypatch.setattr(da, "read_parquet", _raw(da.read_parquet))
    monkeypatch.setattr(da, "draft_pick_inventory", _raw(da.draft_pick_inventory))


def _grid(season: str, division: str, made: list[bool], owner: str = "T1") -> pd.DataFrame:
    rows = [
        {
            "pick_ref": f"{season}|{division}|S{i + 1:03d}",
            "draft_season": season,
            "round": i // 2 + 1,
            "pick_in_round": i % 2 + 1,
            "overall_slot": i + 1,
            "original_owner": owner,
            "division_id": division,
            "current_owner": owner,
            "is_made": flag,
            "draft_type": "Startup",
        }
        for i, flag in enumerate(made)
    ]
    return pd.DataFrame(rows, columns=_COLS)


def _future(season: str, division: str, owner: str = "T1", n: int = 2) -> pd.DataFrame:
    rows = [
        {
            "pick_ref": f"{season[:4]}|{owner}|{r}",
            "draft_season": season,
            "round": r,
            "pick_in_round": pd.NA,
            "overall_slot": pd.NA,
            "original_owner": owner,
            "division_id": division,
            "current_owner": owner,
            "is_made": False,
            "draft_type": "Rookie",
            "is_slotted": False,
        }
        for r in range(1, n + 1)
    ]
    return pd.DataFrame(rows)


def _use(monkeypatch, real: pd.DataFrame, future: pd.DataFrame, **extra) -> None:
    tables = {"fact_draft_pick": real, "fact_draft_pick_future": future, **extra}
    monkeypatch.setattr(da, "read_parquet", lambda name: tables[name])


def _listed(team: str = "T1") -> list[str]:
    inv = da.draft_pick_inventory()
    return sorted(assets._tradeable_picks(inv, team)["pick_ref"])


def test_finished_draft_drops_its_unused_slot(monkeypatch):
    _use(monkeypatch, _grid("2026-2027", "D1", [True, False, True, True]), _future("2027-2028", "D1"))

    assert "2026-2027|D1|S002" not in set(da.draft_pick_inventory()["pick_ref"])
    assert _listed() == ["2027|T1|1", "2027|T1|2"]


def test_open_draft_keeps_its_unmade_slots(monkeypatch):
    open_grid = _grid("2027-2028", "D1", [True, False, True, False])
    _use(monkeypatch, open_grid, _future("2028-2029", "D1"))

    assert _listed() == [
        "2027-2028|D1|S002", "2027-2028|D1|S004", "2028|T1|1", "2028|T1|2",
    ]


def test_draft_is_over_per_division(monkeypatch):
    done = _grid("2027-2028", "D1", [True, False, True], owner="T1")
    open_ = _grid("2027-2028", "D2", [True, False, False], owner="T2")
    _use(monkeypatch, pd.concat([done, open_], ignore_index=True), _future("2028-2029", "D1", n=1))

    inv = da.draft_pick_inventory()
    refs = set(inv["pick_ref"])
    assert "2027-2028|D1|S002" not in refs
    assert {"2027-2028|D2|S002", "2027-2028|D2|S003"} <= refs


def test_a_draft_whose_last_slot_is_skipped_stays_open(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False, True, False])
    _use(monkeypatch, grid, _future("2028-2029", "D1", n=1))

    assert {"2027-2028|D1|S002", "2027-2028|D1|S004"} <= set(da.draft_pick_inventory()["pick_ref"])


def test_future_picks_and_made_slots_are_untouched(monkeypatch):
    grid = _grid("2026-2027", "D1", [True, False, True])
    future = _future("2027-2028", "D1")
    _use(monkeypatch, grid, future)

    inv = da.draft_pick_inventory()
    assert set(future["pick_ref"]) <= set(inv["pick_ref"])
    assert {"2026-2027|D1|S001", "2026-2027|D1|S003"} <= set(inv["pick_ref"])
    assert len(inv) == 2 + len(future)
    assert inv["is_slotted"].tolist() == [True, True, False, False]


def test_trade_check_does_not_own_a_dead_slot(monkeypatch):
    grid = _grid("2026-2027", "D1", [True, False, True])
    teams = pd.DataFrame({"gsis_id": ["g1"], "team_key": ["T1"]})
    _use(monkeypatch, grid, _future("2027-2028", "D1"), fact_fantasy_teams=teams)

    _, pick_owner = trade._asset_owners()

    dead = trade.TradeAsset(asset_type="pick", asset_id="2026-2027|D1|S002")
    live = trade.TradeAsset(asset_type="pick", asset_id="2027|T1|1")
    assert not trade._owned_by(dead, "T1", set(), pick_owner)
    assert trade._owned_by(live, "T1", set(), pick_owner)


def test_a_dead_slot_has_no_value_and_a_live_pick_keeps_its_value(monkeypatch):
    grid = _grid("2026-2027", "D1", [True, False, True])
    _use(monkeypatch, grid, _future("2027-2028", "D1"))
    monkeypatch.setattr(pareto.pv, "value_for_pick_row", lambda row, inv, stance: 7.0)

    assert pareto.asset_value("pick", "2026-2027|D1|S002") == 0.0
    assert pareto.asset_value("pick", "2027|T1|1") == 7.0
    assert pareto.asset_value("pick", "2026-2027|D1|S001") == 7.0


def _periods(season: str, start: str) -> pd.DataFrame:
    return pd.DataFrame({
        "season_id": [season, season],
        "period": [1, 2],
        "start_at": pd.to_datetime([start, "2099-01-01"], utc=True),
    })


def test_a_draft_whose_last_slot_is_skipped_is_over_once_period_1_started(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False, True, False])
    periods = _periods("2027-2028", "2020-01-01")
    _use(monkeypatch, grid, _future("2028-2029", "D1", n=1), dim_scoring_period=periods)

    refs = set(da.draft_pick_inventory()["pick_ref"])
    assert not {"2027-2028|D1|S002", "2027-2028|D1|S004"} & refs
    assert {"2027-2028|D1|S001", "2027-2028|D1|S003"} <= refs


def test_period_1_not_started_leaves_the_draft_open(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False, True, False])
    periods = _periods("2027-2028", "2099-01-01")
    _use(monkeypatch, grid, _future("2028-2029", "D1", n=1), dim_scoring_period=periods)

    assert {"2027-2028|D1|S002", "2027-2028|D1|S004"} <= set(da.draft_pick_inventory()["pick_ref"])


def test_another_seasons_period_1_does_not_close_the_draft(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False, True, False])
    periods = _periods("2026-2027", "2020-01-01")
    _use(monkeypatch, grid, _future("2028-2029", "D1", n=1), dim_scoring_period=periods)

    assert {"2027-2028|D1|S002", "2027-2028|D1|S004"} <= set(da.draft_pick_inventory()["pick_ref"])


def test_a_grid_replaces_the_future_picks_of_its_season_and_division(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False])
    future = pd.concat(
        [_future("2027-2028", "D1", owner="T1"), _future("2028-2029", "D1", owner="T1")],
        ignore_index=True,
    )
    _use(monkeypatch, grid, future)

    inv = da.draft_pick_inventory()
    assert not inv[(~inv["is_slotted"]) & (inv["draft_season"] == "2027-2028")].shape[0]
    assert len(inv[~inv["is_slotted"]]) == 2


def test_one_divisions_grid_leaves_the_other_divisions_future_picks(monkeypatch):
    grid = _grid("2027-2028", "D1", [True, False], owner="T1")
    future = pd.concat(
        [_future("2027-2028", "D1", owner="T1"), _future("2027-2028", "D2", owner="T2")],
        ignore_index=True,
    )
    _use(monkeypatch, grid, future)

    inv = da.draft_pick_inventory()
    unslotted = inv[~inv["is_slotted"]]
    assert set(unslotted["division_id"]) == {"D2"}
    assert len(unslotted) == 2


def test_published_tables_list_each_season_and_division_once(monkeypatch, capsys):
    """On the published tables, for every season: no listed pick is an unmade
    slot of a draft that is over, and no season and division is listed from
    both tables."""
    real = da.read_parquet("fact_draft_pick")
    future = da.read_parquet("fact_draft_pick_future")
    periods = da._read_periods()
    teams = sorted(set(real["current_owner"]) | set(future["current_owner"]))
    inv = da.draft_pick_inventory()
    listed = pd.concat([assets._tradeable_picks(inv, t) for t in teams])

    skipped = set(real.loc[da._skipped_slots(real, periods), "pick_ref"])
    with capsys.disabled():
        print("\nlisted picks per season:", listed.groupby("draft_season").size().to_dict())
        print("skipped slots per season:", real[real["pick_ref"].isin(skipped)].groupby("draft_season").size().to_dict())

    assert not skipped & set(listed["pick_ref"])
    slotted = set(map(tuple, inv[inv["is_slotted"]][["draft_season", "division_id"]].values))
    unslotted = set(map(tuple, inv[~inv["is_slotted"]][["draft_season", "division_id"]].values))
    assert not slotted & unslotted
