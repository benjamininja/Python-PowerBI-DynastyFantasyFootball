"""Defensive players (DL, LB, DB) are ranked from DraftSharks' dynasty board.

Fixture snapshot: DraftSharks rows in TEPP for QB, DL, LB and DB players. The
dynasty (`ds_`), redraft (`dsr_`) and rest-of-season (`dsros_`) boards share the
format TEPP, so the redraft and rest-of-season orders here run the opposite way
to the dynasty one: a board built from the wrong keys shows the wrong order.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import player  # noqa: E402
import rankings  # noqa: E402
from config import Config  # noqa: E402
from delivery import CommandError  # noqa: E402

CFG = Config(
    discord_bot_token="x", discord_guild_id=1, github_pat="x",
    github_owner="o", github_repo="r", github_ref="main", command_prefix="!",
)

_NO_SOURCE = "No IDP ranking source yet."
_SNAPSHOT = pd.Timestamp("2026-12-24")

_PLAYERS = pd.DataFrame({
    "gsis_id": ["q1", "d1", "d2", "d3", "l1", "l2", "b1", "b2"],
    "display_name": [
        "Quinn Quarter", "Dee One", "Dee Two", "Dee Three-Redraft",
        "Ell One", "Ell Two", "Bee One", "Bee Two",
    ],
    "position_group": ["QB", "DL", "DL", "DL", "LB", "LB", "DB", "DB"],
    "team_abbr": ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG", "HHH"],
})


def _eav(rows: list[tuple[str, str, str, float]]) -> pd.DataFrame:
    return pd.DataFrame({
        "snapshot_date": [_SNAPSHOT] * len(rows),
        "source_name": ["DynastySharks"] * len(rows),
        "format": [r[0] for r in rows],
        "metric_key": [r[1] for r in rows],
        "gsis_id": [r[2] for r in rows],
        "source_player_id": [f"ds-{r[2]}" for r in rows],
        "metric_num": [r[3] for r in rows],
    })


def _boards() -> pd.DataFrame:
    rows: list[tuple[str, str, str, float]] = [("TEPP", "ds_positional_rank", "q1", 1.0)]
    for first, second in (("d1", "d2"), ("l1", "l2"), ("b1", "b2")):
        rows += [
            ("TEPP", "ds_positional_rank", first, 1.0), ("TEPP", "ds_positional_rank", second, 2.0),
            ("TEPP", "dsr_positional_rank", second, 1.0), ("TEPP", "dsr_positional_rank", first, 2.0),
            ("TEPP", "dsros_positional_rank", second, 1.0), ("TEPP", "dsros_positional_rank", first, 2.0),
        ]
    rows += [
        ("TEPP", "dsr_positional_rank", "d3", 3.0),
        ("TEPP", "dsros_positional_rank", "d3", 3.0),
    ]
    for overall, gsis in enumerate(("q1", "d1", "l1", "b1", "d2", "l2", "b2"), start=1):
        rows.append(("TEPP", "ds_overall_rank", gsis, float(overall)))
    return _eav(rows)


_EDGE = pd.DataFrame({
    "gsis_id": ["e1"], "display_name": ["Edge Rusher"], "position_group": ["LB"],
    "team_abbr": ["EDG"],
})


def _edge_boards() -> pd.DataFrame:
    return pd.concat([_boards(), _eav([
        ("TEPP", "ds_positional_rank", "e1", 1.0),
        ("TEPP", "ds_overall_rank", "e1", 3.5),
        ("TEPP", "ds_value", "e1", 60.0),
    ])], ignore_index=True)


def _crosswalk(*rows: tuple[str, ...]) -> pd.DataFrame:
    return pd.DataFrame({
        "source": ["DynastySharks"] * len(rows),
        "gsis_id": [r[0] for r in rows],
        "source_player_id": [r[2] if len(r) > 2 else f"ds-{r[0]}" for r in rows],
        "source_position": [r[1] for r in rows],
    })


def _use(monkeypatch, eav: pd.DataFrame, extra_players=None, crosswalk=None) -> None:
    people = _PLAYERS if extra_players is None else pd.concat([_PLAYERS, extra_players])

    def fetch(path: str, _cfg: Config) -> pd.DataFrame:
        if "metrics" in path:
            return eav
        if "nfl_players" in path:
            return people
        if "crosswalk" in path and crosswalk is not None:
            return crosswalk
        raise FileNotFoundError(path)

    monkeypatch.setattr(rankings, "fetch_parquet", fetch)
    monkeypatch.setattr(player, "fetch_parquet", fetch)


def _fields(embeds) -> dict[str, str]:
    return {f.name: f.value for e in embeds for f in e.fields}


@pytest.mark.parametrize(
    ("pos", "first", "second"),
    [("DL", "Dee One", "Dee Two"), ("LB", "Ell One", "Ell Two"), ("DB", "Bee One", "Bee Two")],
)
def test_rankings_defensive_position_shows_the_dynasty_order_in_tepp(monkeypatch, pos, first, second):
    _use(monkeypatch, _boards())
    embeds = rankings.build_rankings_embeds(CFG, position=pos)
    assert "TEPP" in embeds[0].title and "DynastySharks" in embeds[0].title
    body = _fields(embeds)[pos]
    assert body.index(first) < body.index(second)
    assert body.lstrip("`\n ").startswith("1  ")


def test_rankings_does_not_pick_redraft_or_rest_of_season_rows(monkeypatch):
    _use(monkeypatch, _boards())
    body = _fields(rankings.build_rankings_embeds(CFG, fmt="TEPP", position="DL"))["DL"]
    assert "Dee Three-Redraft" not in body
    assert "Dee Two" in body and body.index("Dee One") < body.index("Dee Two")


def test_rankings_tepp_board_lists_defense_beside_offense_within_the_limits(monkeypatch):
    _use(monkeypatch, _boards())
    embeds = rankings.build_rankings_embeds(CFG, fmt="TEPP")
    assert list(_fields(embeds)) == ["QB", "DL", "LB", "DB"]
    for e in embeds:
        assert len(e) <= 6000 and len(e.fields) <= 25
        assert all(len(f.value) <= 1024 for f in e.fields)


def test_rankings_idp_is_no_longer_a_format(monkeypatch):
    _use(monkeypatch, _boards())
    with pytest.raises(CommandError) as err:
        rankings.build_rankings_embeds(CFG, fmt="IDP")
    assert str(err.value).startswith("Unknown format **IDP**.")
    assert _NO_SOURCE not in str(err.value)


def test_rankings_fixed_text_shows_when_the_snapshot_holds_no_defensive_row(monkeypatch):
    _use(monkeypatch, _eav([("TEPP", "ds_positional_rank", "q1", 1.0)]))
    for pos in ("DL", "LB", "DB"):
        with pytest.raises(CommandError) as err:
            rankings.build_rankings_embeds(CFG, position=pos)
        assert str(err.value) == _NO_SOURCE


def test_rankings_fixed_text_shows_when_only_redraft_rows_rank_defense(monkeypatch):
    eav = _eav([
        ("TEPP", "ds_positional_rank", "q1", 1.0),
        ("TEPP", "dsr_positional_rank", "d1", 1.0),
        ("TEPP", "dsros_positional_rank", "d1", 1.0),
    ])
    _use(monkeypatch, eav)
    with pytest.raises(CommandError) as err:
        rankings.build_rankings_embeds(CFG, position="DL")
    assert str(err.value) == _NO_SOURCE


def test_rankings_fixed_text_stays_off_when_a_defensive_row_exists(monkeypatch):
    _use(monkeypatch, _boards())
    for pos in ("DL", "LB", "DB"):
        assert rankings.build_rankings_embeds(CFG, position=pos)


def test_rankings_offense_still_defaults_to_the_sf_board(monkeypatch):
    eav = _eav([("SF", "ds_positional_rank", "q1", 1.0), ("TEPP", "ds_positional_rank", "q1", 1.0)])
    _use(monkeypatch, eav)
    assert "SF" in rankings.build_rankings_embeds(CFG)[0].title


def _card_eav() -> pd.DataFrame:
    rows: list[tuple[str, str, str, float]] = []
    for gsis in ("d1", "l1", "b1"):
        rows += [
            ("TEPP", "ds_positional_rank", gsis, 1.0),
            ("TEPP", "ds_overall_rank", gsis, 40.0),
            ("TEPP", "ds_value", gsis, 70.0),
            ("TEPP", "dsr_positional_rank", gsis, 9.0),
            ("TEPP", "dsr_overall_rank", gsis, 99.0),
            ("TEPP", "dsros_positional_rank", gsis, 8.0),
            ("TEPP", "dsros_overall_rank", gsis, 98.0),
            ("SF", "ds_positional_rank", gsis, 5.0),
        ]
    rows += [("SF", "ds_positional_rank", "q1", 3.0), ("TEPP", "ds_positional_rank", "q1", 4.0)]
    return _eav(rows)


@pytest.mark.parametrize("name", ["Dee One", "Ell One", "Bee One"])
def test_player_card_of_a_defender_shows_the_dynasty_ranks_in_tepp(monkeypatch, name):
    _use(monkeypatch, _card_eav())
    fields = _fields(player.build_player_embeds(CFG, name))
    block = fields["Dynasty (TEPP)"]
    assert "pos 1" in block and "ovr 40" in block and "val 70" in block
    for other in ("99", "98", "pos 9", "pos 8", "pos 5"):
        assert other not in block
    assert "No dynasty ranks" not in block


def test_player_card_of_an_offensive_player_reads_sf(monkeypatch):
    _use(monkeypatch, _card_eav())
    fields = _fields(player.build_player_embeds(CFG, "Quinn Quarter"))
    assert "pos 3" in fields["Dynasty (SF)"]
    assert "pos 4" not in fields["Dynasty (SF)"]


def _lb_order(embeds) -> list[str]:
    body = _fields(embeds)["LB"]
    names = ("Ell One", "Edge Rusher", "Ell Two")
    assert all(n in body for n in names)
    return sorted(names, key=body.index)


def test_rankings_a_dl_by_draftsharks_stands_on_the_lb_board_by_overall_rank(monkeypatch):
    _use(monkeypatch, _edge_boards(), _EDGE)
    embeds = rankings.build_rankings_embeds(CFG, position="LB")
    assert _lb_order(embeds) == ["Ell One", "Edge Rusher", "Ell Two"]
    assert "Edge Rusher" not in _fields(rankings.build_rankings_embeds(CFG, position="DL"))["DL"]


def test_rankings_numbers_each_group_from_one_in_overall_order(monkeypatch):
    _use(monkeypatch, _edge_boards(), _EDGE)
    lines = _fields(rankings.build_rankings_embeds(CFG, position="LB"))["LB"].splitlines()
    ranked = [ln.split()[0] for ln in lines if ln and not ln.startswith("`")]
    assert ranked == ["1", "2", "3"]


def test_player_card_names_the_position_draftsharks_gives_beside_the_rank(monkeypatch):
    _use(monkeypatch, _edge_boards(), _EDGE, _crosswalk(("e1", "DL"), ("l1", "LB")))
    block = _fields(player.build_player_embeds(CFG, "Edge Rusher"))["Dynasty (TEPP)"]
    assert "pos DL 1" in block and "ovr 3" in block


def test_player_card_shows_the_rank_alone_when_the_crosswalk_has_no_row(monkeypatch):
    _use(monkeypatch, _edge_boards(), _EDGE, _crosswalk(("l1", "LB")))
    block = _fields(player.build_player_embeds(CFG, "Edge Rusher"))["Dynasty (TEPP)"]
    assert "pos 1" in block and "pos DL" not in block and "pos LB" not in block


def test_player_card_takes_the_position_from_the_crosswalk_row_that_holds_the_rank(monkeypatch):
    xwalk = _crosswalk(("e1", "DL", "ds-e1"), ("e1", "LB", "ds-e1-old"))
    _use(monkeypatch, _edge_boards(), _EDGE, xwalk)
    block = _fields(player.build_player_embeds(CFG, "Edge Rusher"))["Dynasty (TEPP)"]
    assert "pos DL 1" in block and "pos LB" not in block
