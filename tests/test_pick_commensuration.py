"""Regression tests for ADR-0013 decisions 4-5 (#49): picks and players
must share one 0-100 currency, no exceptions.

Runs against real repo parquet, same as the dev server -- these are
read-only local files, nothing to mock.
"""
import functools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "backend"))

import numpy as np
import pandas as pd
import pytest

import data_access as da
import pick_value as pv

# Same one-shot-process memoization export_static.py applies (its
# _memoize_readers docstring explains why it's not baked into data_access.py
# itself): resolve_pick_value re-derives the whole player universe per pick,
# and this test iterates the full pick inventory across all 3 stances.
da.read_parquet = functools.lru_cache(maxsize=None)(da.read_parquet)
da.player_values = functools.lru_cache(maxsize=None)(da.player_values)
da.draft_pick_inventory = functools.lru_cache(maxsize=None)(da.draft_pick_inventory)

_EPS = 1e-6


@pytest.mark.parametrize("stance", da.STANCES)
def test_no_pick_prices_above_its_anchoring_pool(stance):
    """A pick's value can never exceed the highest-valued player in the
    source pool(s) it was quantile-mapped against (ADR-0013 decision 4) --
    the fix for 2027 R1 Early pricing at 108.4, above Josh Allen."""
    inventory = da.draft_pick_inventory()
    curve = pv._latest_curve()
    pool_max = {
        source: pv._source_pool(source, stance)[2]
        for source in curve["source_name"].unique()
        if source in pv._SOURCE_METRIC
    }
    checked = 0
    for _, row in inventory.iterrows():
        year = int(str(row["draft_season"]).split("-")[0])
        sources = curve[curve["draft_year"] == year]["source_name"].unique()
        best = [pool_max[s] for s in sources if pool_max.get(s, 0.0) > 0.0]
        if not best:
            continue
        value = pv.value_for_pick_row(row, inventory, stance)
        checked += 1
        assert value <= max(best) + _EPS, (
            f"pick {row['pick_ref']} priced {value} under {stance} stance, "
            f"above its pool's best player {max(best)}"
        )
    assert checked > 0, "no pick had a pool to be compared with"


def test_clamp_lowers_a_price_the_stance_scalar_lifts_over_its_pool(monkeypatch):
    """Made-up curve and pool: the pick maps to 74, below the pool's best
    player (80), the future scalar (1.25) lifts it to 92.5, and the price
    comes out at 80."""
    curve = pd.DataFrame(
        {
            "snapshot_date": ["2026-01-01"],
            "draft_year": [2099],
            "source_name": ["DraftSharks"],
            "round": [1],
            "tier": ["All"],
            "value": [28.0],
        }
    )
    pool = (np.array([10.0, 20.0, 30.0]), np.array([20.0, 50.0, 80.0]), 80.0)
    monkeypatch.setattr(pv, "_latest_curve", lambda: curve)
    monkeypatch.setattr(pv, "_source_pool", lambda source, stance: pool)

    price = pv.resolve_pick_value(2099, 1, 1, 14, "future")

    assert 74.0 * pv._STANCE_SCALAR["future"] == pytest.approx(92.5)
    assert price == pytest.approx(80.0)


@pytest.mark.parametrize("stance", da.STANCES)
def test_no_player_value_exceeds_its_position_ceiling(stance):
    """No player value can exceed its position's ceiling, under any stance
    -- the fix for the future-stance age tilt pushing Jeremiyah Love to
    111.5 against a 99.6 RB ceiling (ADR-0013 decision 5)."""
    values = da.player_values(stance)
    over = values[values["value"] > values["ceiling"] + _EPS]
    assert over.empty, (
        f"{len(over)} players under {stance} stance exceed their position "
        f"ceiling:\n{over[['gsis_id', 'position_group', 'value', 'ceiling']]}"
    )
