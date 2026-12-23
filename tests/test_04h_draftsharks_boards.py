"""#413: the 04h DraftSharks boards step, offline.

The cases load the shipped cells of the notebook by id and run them on the trimmed
fixtures in tests/fixtures/draftsharks_boards (one per board), with a fake session
for the paging. No network.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl

NOTEBOOK = REPO / "notebooks" / "04h_draftsharks_boards.ipynb"
FIXTURES = REPO / "tests" / "fixtures" / "draftsharks_boards"
CELLS = ("boot-04h", "parse-04h", "frame-04h", "fetch-04h")

DIM_POSITION = pd.DataFrame({
    "position_raw": ["QB", "RB", "WR", "TE", "DL", "LB", "DB", "K"],
    "fantasy_relevant": [True, True, True, True, True, True, True, False],
    "position_group": ["QB", "RB", "WR", "TE", "DL", "LB", "DB", "K"],
})

ROW = """
<tbody
    data-player-row
    data-key="{key}"
    data-fantasy-position="WR"
    data-player-name="Fake Player {key}">
    <tr class="player-row">
        <td class="rank"><div class="column-title rank-index"><span>{key}</span></div></td>
        <td class="player-cell"><span class="player-details-group__team-name">AAA</span>
            <div class="pos-roster-spot"><div>WR{key}</div></div></td>
    </tr>
</tbody>
"""


def cell_source(cell_id):
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    return "".join(next(c for c in nb["cells"] if c.get("id") == cell_id)["source"])


@pytest.fixture(scope="module")
def nb():
    mp = pytest.MonkeyPatch()
    mp.chdir(REPO)
    ns = {"__name__": "nb04h"}
    for cell_id in CELLS:
        exec(compile(cell_source(cell_id), cell_id, "exec"), ns)
    ns["GAP_S"] = 0
    yield ns
    mp.undo()


def fixture_html(name):
    return (FIXTURES / f"{name}.html").read_text(encoding="utf-8")


def board(nb, name):
    return next(b for b in nb["BOARDS"] if b["name"] == name)


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


class FakeSession:
    def __init__(self, per_page):
        self.per_page = per_page
        self.calls = []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append(params["offset"])
        n = self.per_page(params["offset"])
        return FakeResponse("".join(ROW.format(key=params["offset"] + i + 1) for i in range(n)))


class TestParse:
    def test_dynasty_fixture_reads_every_row(self, nb):
        assert len(nb["parse_rows"](fixture_html("dynasty_tepp"))) == 7

    def test_an_html_escaped_name_is_unescaped_and_slugs_like_04x(self, nb):
        rows = nb["parse_rows"](fixture_html("dynasty_tepp"))
        wr = next(r for r in rows if r["position_raw"] == "WR")
        assert wr["player_name"] == "O'Test Receiver"
        assert nb["_slug"](wr["player_name"]) == "o-test-receiver"

    def test_the_analysis_text_is_unescaped(self, nb):
        rows = nb["parse_rows"](fixture_html("dynasty_tepp"))
        wr = next(r for r in rows if r["position_raw"] == "WR")
        assert wr["analysis"] == "He's a test receiver & a keeper."

    def test_the_roster_spot_token_is_the_vendors_not_row_order(self, nb):
        rows = {r["player_name"]: r for r in nb["parse_rows"](fixture_html("dynasty_tepp"))}
        assert rows["Test Tight End Two"]["positional_rank"] == 2
        assert rows["Test Tight End One"]["positional_rank"] == 1
        assert rows["Test Tight End Two"]["overall_rank"] == 6

    def test_an_na_adp_is_none_and_a_number_is_kept(self, nb):
        rows = {r["player_name"]: r for r in nb["parse_rows"](fixture_html("dynasty_tepp"))}
        assert rows["Test Quarterback"]["ds_adp"] is None
        assert rows["Test Tight End Two"]["ds_adp"] == 12.5

    def test_a_zero_adp_is_none(self, nb):
        rows = nb["parse_rows"](fixture_html("redraft_tepp"))
        assert rows and all(r["ds_adp"] is None for r in rows)

    def test_the_projection_cells_are_read(self, nb):
        rows = {r["player_name"]: r for r in nb["parse_rows"](fixture_html("dynasty_tepp"))}
        qb = rows["Test Quarterback"]
        assert (qb["ds_value"], qb["proj_1yr"], qb["proj_3yr"], qb["proj_5yr"], qb["proj_10yr"]) == (
            100.0, 366.0, 1023.0, 1680.0, 3029.0)


class TestFrame:
    def frame(self, nb, name, fixture):
        return nb["board_frame"](nb["parse_rows"](fixture_html(fixture)), DIM_POSITION)

    def test_a_k_row_is_dropped(self, nb):
        kept, rep = self.frame(nb, "dynasty TEPP", "dynasty_tepp")
        assert "K" not in set(kept["position_raw"])
        assert rep["not_relevant"] == 1

    def test_an_idp_row_is_kept(self, nb):
        kept, _ = self.frame(nb, "dynasty TEPP", "dynasty_tepp")
        assert "DL" in set(kept["position_raw"])

    def test_a_position_with_no_dim_row_drops_with_a_count(self, nb):
        kept, rep = self.frame(nb, "dynasty TEPP", "dynasty_tepp")
        assert "DEF" not in set(kept["position_raw"])
        assert rep["unknown"] == {"DEF": 1}

    def test_ros_team_units_drop_and_the_k_row_too(self, nb):
        kept, rep = self.frame(nb, "ros TEPP", "ros_tepp")
        assert "TQB" not in set(kept["position_raw"])
        assert rep["unknown"].get("TQB") == 1
        assert "K" not in set(kept["position_raw"])

    def test_a_dim_position_row_for_def_tqb_and_tk_keeps_them_out(self, nb):
        dim = pd.concat([DIM_POSITION, pd.DataFrame({
            "position_raw": ["DEF", "TQB", "TK"], "fantasy_relevant": [False] * 3,
            "position_group": ["DEF", "TQB", "TK"]})], ignore_index=True)
        kept, rep = nb["board_frame"](nb["parse_rows"](fixture_html("ros_tepp")), dim)
        assert rep["unknown"] == {}
        assert not set(kept["position_raw"]) & {"DEF", "TQB", "TK", "K"}


class TestLong:
    def long(self, nb, name, fixture):
        b = board(nb, name)
        kept, _ = nb["board_frame"](nb["parse_rows"](fixture_html(fixture)), DIM_POSITION)
        return nb["board_long"](kept, b)

    def test_dynasty_writes_its_keys_and_the_numeric_adp_only(self, nb):
        out = self.long(nb, "dynasty TEPP", "dynasty_tepp")
        keys = set(out["metric_key"])
        assert {"ds_overall_rank", "ds_positional_rank", "ds_value", "proj_1yr", "proj_3yr",
                "proj_5yr", "proj_10yr", "analysis", "ds_adp"} <= keys
        adp = out[out["metric_key"] == "ds_adp"]
        assert len(adp) == 1 and adp["metric_num"].iloc[0] == 12.5

    def test_an_na_adp_writes_no_row(self, nb):
        out = self.long(nb, "dynasty TEPP", "dynasty_tepp")
        adp = out[out["metric_key"] == "ds_adp"]
        assert "test-quarterback" not in set(adp["source_player_id"])

    def test_redraft_writes_only_its_two_ranks_and_no_adp(self, nb):
        out = self.long(nb, "redraft TEPP", "redraft_tepp")
        assert set(out["metric_key"]) == {"dsr_overall_rank", "dsr_positional_rank"}

    def test_ros_writes_the_dsros_keys(self, nb):
        out = self.long(nb, "ros TEPP", "ros_tepp")
        assert set(out["metric_key"]) == {"dsros_overall_rank", "dsros_positional_rank"}

    def test_the_vendors_ranks_land_in_the_rows(self, nb):
        out = self.long(nb, "dynasty TEPP", "dynasty_tepp")
        te = out[(out["source_player_id"] == "test-tight-end-two")
                 & (out["metric_key"] == "ds_positional_rank")]
        assert te["metric_num"].iloc[0] == 2


class TestFetch:
    def test_a_short_page_ends_the_paging(self, nb):
        b = {**board(nb, "dynasty TEPP"), "min_rows": 10}
        s = FakeSession(lambda off: 250 if off == 0 else 40)
        rows = nb["fetch_board"](b, s)
        assert len(rows) == 290 and s.calls == [0, 250]

    def test_a_floor_miss_raises(self, nb):
        s = FakeSession(lambda off: 3)
        with pytest.raises(RuntimeError, match="floor"):
            nb["fetch_board"](board(nb, "dynasty TEPP"), s)

    def test_a_board_still_full_at_the_page_cap_raises(self, nb):
        nb["MAX_PAGES"] = 3
        try:
            s = FakeSession(lambda off: 250)
            with pytest.raises(RuntimeError, match="still full after 3 pages"):
                nb["fetch_board"](board(nb, "ros TEPP"), s)
            assert s.calls == [0, 250, 500]
        finally:
            nb["MAX_PAGES"] = 12

    def test_a_board_that_ends_exactly_on_the_cap_with_a_short_page_passes(self, nb):
        nb["MAX_PAGES"] = 3
        try:
            b = {**board(nb, "ros TEPP"), "min_rows": 10}
            s = FakeSession(lambda off: 250 if off < 500 else 5)
            assert len(nb["fetch_board"](b, s)) == 505
        finally:
            nb["MAX_PAGES"] = 12


class RoutedSession:
    def __init__(self, fails):
        self.fails = fails

    def get(self, url, params=None, headers=None, timeout=None):
        if any(f in url for f in self.fails):
            raise ConnectionError("down")
        return FakeResponse("".join(ROW.format(key=i + 1) for i in range(3)))


class TestPullAll:
    BOARDS = [{"name": n, "base": b, "slug": "s", "min_rows": 1}
              for n, b in (("dynasty SF", "dynasty-rankings"), ("dynasty TEPP", "dynasty-rankings"),
                           ("redraft TEPP", "rankings"), ("ros TEPP", "ros-rankings"))]

    def test_every_board_is_tried_and_each_failed_one_is_named(self, nb):
        s = RoutedSession(["dynasty-rankings", "ros-rankings"])
        with pytest.raises(RuntimeError) as err:
            nb["pull_all"](self.BOARDS, s)
        msg = str(err.value)
        assert "dynasty SF" in msg and "dynasty TEPP" in msg and "ros TEPP" in msg
        assert "redraft TEPP" not in msg and "nothing written" in msg

    def test_all_boards_up_returns_every_board(self, nb):
        out = nb["pull_all"](self.BOARDS, RoutedSession([]))
        assert set(out) == {b["name"] for b in self.BOARDS}


class TestBlankRank:
    def test_a_blank_rank_cell_writes_no_rank_row_and_is_not_filled_from_row_order(self, nb):
        ranked = ROW.format(key=7)
        blank = (ROW.format(key=8).replace('<span>8</span>', '<span></span>')
                 .replace('<div>WR8</div>', '<div></div>'))
        rows = nb["parse_rows"](ranked + blank)
        kept, _ = nb["board_frame"](rows, DIM_POSITION)
        out = nb["board_long"](kept, board(nb, "redraft TEPP"))
        assert set(out["source_player_id"]) == {"fake-player-7"}
        assert len(out) == 2


class TestCrosswalkMerge:
    COLS = ["source", "source_player_id", "player_name", "gsis_id", "match_method"]

    def rows(self, *items):
        return pd.DataFrame(items, columns=self.COLS)

    def test_a_listed_player_is_updated_and_an_unlisted_one_stays(self, nb):
        existing = self.rows(("DynastySharks", "a", "A", "g-old", "fuzzy"),
                             ("DynastySharks", "b", "B", "g-b", "exact"),
                             ("OtherSource", "z", "Z", "g-z", "exact"))
        fresh = self.rows(("DynastySharks", "a", "A", "g-new", "exact"),
                          ("DynastySharks", "d", "D", None, "none"))
        out = nb["merge_crosswalk"](existing, fresh).set_index("source_player_id")
        assert set(out.index) == {"a", "b", "d"}
        assert out.loc["a", "gsis_id"] == "g-new"
        assert out.loc["b", "gsis_id"] == "g-b"

    def test_no_existing_table_gives_the_fresh_rows(self, nb):
        fresh = self.rows(("DynastySharks", "a", "A", "g", "exact"))
        assert nb["merge_crosswalk"](None, fresh).equals(fresh)
        assert nb["merge_crosswalk"](fresh.iloc[0:0], fresh).equals(fresh)


def test_the_step_holds_no_network_call_outside_fetch_board():
    code = "\n".join(cell_source(c) for c in ("boot-04h", "parse-04h", "frame-04h"))
    assert "session.get" not in code and "requests" not in code
    assert etl.ETL_USER_AGENT
