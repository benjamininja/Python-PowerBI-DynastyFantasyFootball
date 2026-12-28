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
        sources = curve[curve["draft_year"] == pv.priced_year(year)]["source_name"].unique()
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


def _two_year_curve():
    rows = []
    for year, values in ((2027, (28.0, 22.0)), (2028, (26.0, 14.0))):
        for rnd, value in enumerate(values, start=1):
            rows.append({"snapshot_date": "2026-01-01", "draft_year": year, "source_name": "DraftSharks",
                         "round": rnd, "tier": "All", "value": value})
    return pd.DataFrame(rows)


def _made_up(monkeypatch):
    pool = (np.array([10.0, 20.0, 30.0]), np.array([20.0, 50.0, 80.0]), 80.0)
    monkeypatch.setattr(pv, "_latest_curve", _two_year_curve)
    monkeypatch.setattr(pv, "_source_pool", lambda source, stance: pool)


@pytest.mark.parametrize("stance", da.STANCES)
@pytest.mark.parametrize("round_num", [1, 2, 3, 5])
def test_a_year_past_the_curve_costs_what_the_last_covered_year_costs(monkeypatch, stance, round_num):
    _made_up(monkeypatch)
    last = pv.resolve_pick_value(2028, round_num, 3, 14, stance)
    for year in (2029, 2035):
        assert pv.resolve_pick_value(year, round_num, 3, 14, stance) == pytest.approx(last)
        assert pv.priced_year(year) == 2028
    assert last != pytest.approx(50.0 * pv._STANCE_SCALAR[stance])


@pytest.mark.parametrize("stance", da.STANCES)
@pytest.mark.parametrize("round_num", [1, 2, 3])
def test_a_year_before_the_curve_costs_what_the_first_covered_year_costs(monkeypatch, stance, round_num):
    _made_up(monkeypatch)
    first = pv.resolve_pick_value(2027, round_num, 3, 14, stance)
    assert pv.resolve_pick_value(2025, round_num, 3, 14, stance) == pytest.approx(first)
    assert pv.priced_year(2025) == 2027


@pytest.mark.parametrize("stance", da.STANCES)
def test_the_covered_years_keep_their_own_prices(monkeypatch, stance):
    _made_up(monkeypatch)
    scalar = pv._STANCE_SCALAR[stance]
    # pool: raw 10/20/30 -> our 20/50/80, so curve values 28, 22, 26 and 14 map to 74, 56, 68 and 32
    expected = {(2027, 1): 74.0, (2027, 2): 56.0, (2028, 1): 68.0, (2028, 2): 32.0}
    for (year, rnd), mapped in expected.items():
        assert pv.resolve_pick_value(year, rnd, 1, 14, stance) == pytest.approx(min(mapped * scalar, 80.0))
        assert pv.priced_year(year) == year


def test_a_pick_with_no_curve_or_no_pool_stays_at_the_neutral_price(monkeypatch):
    monkeypatch.setattr(pv, "_latest_curve", lambda: _two_year_curve().iloc[0:0])
    assert pv.resolve_pick_value(2029, 1, 1, 14, "balanced") == 50.0
    assert pv.priced_year(2029) == 2029
    monkeypatch.setattr(pv, "_latest_curve", _two_year_curve)
    monkeypatch.setattr(pv, "_source_pool", lambda source, stance: (np.array([]), np.array([]), 0.0))
    assert pv.resolve_pick_value(2029, 1, 1, 14, "balanced") == 50.0


@pytest.mark.parametrize("stance", da.STANCES)
def test_every_pick_of_a_covered_year_in_the_published_table_is_priced_from_its_own_year(stance):
    """The export's price for a pick of a year the curve holds is what the exact-year lookup of
    `main` gave: the pick is priced from its own year, so the path is the same one."""
    inventory = da.draft_pick_inventory()
    covered = {int(y) for y in pv._latest_curve()["draft_year"].unique()}
    checked = 0
    for _, row in inventory.iterrows():
        year = int(str(row["draft_season"]).split("-")[0])
        if year not in covered:
            continue
        assert pv.priced_year(year) == year
        assert pv.value_for_pick_row(row, inventory, stance) != 50.0 * pv._STANCE_SCALAR[stance]
        checked += 1
    assert checked > 0


@pytest.mark.parametrize("stance", da.STANCES)
def test_each_published_pick_costs_the_same_with_the_whole_curve_as_with_its_own_year_alone(monkeypatch, stance):
    """`main` cut the curve to a pick's own draft year before pricing it. For a pick of a year the
    curve holds, the price with the whole curve (the head) equals the price with the curve cut to
    that year, so the export gives the same price on both."""
    inventory = da.draft_pick_inventory()
    whole = pv._latest_curve()
    covered = {int(y) for y in whole["draft_year"].unique()}
    checked = uncovered = 0
    for _, row in inventory.iterrows():
        year = int(str(row["draft_season"]).split("-")[0])
        if year not in covered:
            uncovered += 1
            continue
        with_whole = pv.value_for_pick_row(row, inventory, stance)
        monkeypatch.setattr(pv, "_latest_curve", lambda y=year: whole[whole["draft_year"] == y])
        with_own_year = pv.value_for_pick_row(row, inventory, stance)
        monkeypatch.setattr(pv, "_latest_curve", lambda: whole)
        assert with_whole == pytest.approx(with_own_year), row["pick_ref"]
        checked += 1
    assert checked + uncovered == len(inventory) and checked > 0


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
