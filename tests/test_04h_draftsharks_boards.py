"""#413: the 04h DraftSharks boards step, offline.

The cases load the shipped cells of the notebook by id and run them on the trimmed
fixtures in tests/fixtures/draftsharks_boards (one per board), with a fake session
for the paging. No network.
"""
import json
import re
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
        <td data-attribute="dsValue" data-value="{key}"></td>
        <td data-attribute="fantasy_points" data-value="{key}"></td>
        <td data-attribute="threeYrPts" data-value="{key}"></td>
        <td data-attribute="fiveYrPts" data-value="{key}"></td>
        <td data-attribute="tenYrPts" data-value="{key}"></td>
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

    def test_an_html_escaped_name_is_unescaped_and_slugs_like_the_retired_steps(self, nb):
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


def page(offset, n, mutate=None, nameless=()):
    out = ""
    for i in range(n):
        key = offset + i + 1
        row = ROW.format(key=key)
        if key in nameless:
            row = row.replace(f'data-player-name="Fake Player {key}"', 'data-player-name=""')
        out += mutate(row, key) if mutate else row
    return out


class HtmlSession:
    def __init__(self, page_html):
        self.page_html = page_html
        self.calls = []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append(params["offset"])
        return FakeResponse(self.page_html(params["offset"]))


class TestPagingEnd:
    def test_a_nameless_row_in_a_full_page_does_not_end_the_board(self, nb):
        b = {**board(nb, "dynasty TEPP"), "min_rows": 10}
        s = HtmlSession(lambda off: page(off, 250 if off < 500 else 40, nameless={300}))
        rows = nb["fetch_board"](b, s)
        assert s.calls == [0, 250, 500]
        assert len(rows) == 539

    def test_a_page_with_nothing_new_ends_the_board(self, nb):
        b = {**board(nb, "dynasty TEPP"), "min_rows": 10}
        s = HtmlSession(lambda off: page(0, 250))
        rows = nb["fetch_board"](b, s)
        assert s.calls == [0, 250]
        assert len(rows) == 250


def _blank(pattern, repl):
    return lambda row, key: re.sub(pattern, repl, row)


class TestEmptyColumn:
    def run(self, nb, name, mutate, n=30):
        b = {**board(nb, name), "min_rows": 10}
        return nb["fetch_board"](b, HtmlSession(lambda off: page(off, n if off == 0 else 0, mutate)))

    def test_a_rank_column_empty_throughout_fails_the_board(self, nb):
        mutate = _blank(r'(rank-index"><span>)\d+(</span>)', r'\1\2')
        for name in ("dynasty TEPP", "redraft TEPP", "ros TEPP"):
            with pytest.raises(RuntimeError, match="overall_rank"):
                self.run(nb, name, mutate)

    def test_a_positional_rank_column_empty_throughout_fails_the_board(self, nb):
        mutate = _blank(r'<div>WR\d+</div>', '<div></div>')
        with pytest.raises(RuntimeError, match="positional_rank"):
            self.run(nb, "ros TEPP", mutate)

    @pytest.mark.parametrize("attr,key", [("dsValue", "ds_value"), ("fantasy_points", "proj_1yr"),
                                          ("threeYrPts", "proj_3yr"), ("fiveYrPts", "proj_5yr"),
                                          ("tenYrPts", "proj_10yr")])
    def test_a_value_or_projection_column_empty_fails_a_dynasty_board(self, nb, attr, key):
        mutate = _blank(rf'(data-attribute="{attr}" data-value=")\d+(")', r'\1\2')
        with pytest.raises(RuntimeError, match=key):
            self.run(nb, "dynasty SF", mutate)
        assert len(self.run(nb, "redraft TEPP", mutate)) == 30

    def test_one_blank_cell_writes_no_row_and_fails_nothing(self, nb):
        def mutate(row, key):
            return re.sub(r'(rank-index"><span>)\d+(</span>)', r'\1\2', row) if key == 5 else row
        rows = self.run(nb, "dynasty TEPP", mutate)
        assert len(rows) == 30
        kept, _ = nb["board_frame"](rows, DIM_POSITION)
        out = nb["board_long"](kept, board(nb, "dynasty TEPP"))
        ranked = out[out["metric_key"] == "ds_overall_rank"]
        assert "fake-player-5" not in set(ranked["source_player_id"]) and len(ranked) == 29

    def test_an_empty_adp_column_is_no_error(self, nb):
        assert len(self.run(nb, "dynasty TEPP", None)) == 30


def same_name(nb, *items):
    html_ = "".join(ROW.format(key=key).replace('data-fantasy-position="WR"', f'data-fantasy-position="{pos}"')
                    .replace(f"Fake Player {key}", name) for key, name, pos in items)
    kept, _ = nb["board_frame"](nb["parse_rows"](html_), DIM_POSITION)
    return kept


def resolver(ids):
    def resolve(asked):
        return pd.DataFrame({"source_player_id": asked["source_player_id"],
                             "gsis_id": [ids.get(s.split("|")[1]) for s in asked["source_player_id"]]})
    return resolve


def never_resolve(asked):
    raise AssertionError("a slug with one key must not be resolved")


def stored_row(gsis, position="WR", slug="same-name"):
    return pd.DataFrame({"source_player_id": [slug], "source_position": [position], "gsis_id": [gsis]})


NO_STORED = pd.DataFrame(columns=["source_player_id", "source_position", "gsis_id"])
SAME = lambda s: s


class TestSlugOwner:
    def claim(self, nb, frames, stored, ids=None, overrides=None, current=SAME, resolve=None):
        return nb["claim_slugs"](frames, stored, overrides or {}, DIM_POSITION,
                                 resolve or resolver(ids or {}), current)

    def test_a_two_players_in_one_group_the_stored_id_owner_keeps_his_rows(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "WR"))}
        aligned, rep = self.claim(nb, frames, stored_row("g2"), {"1": "g1", "2": "g2"})
        assert rep["owners"] == {"same-name": "2"}
        assert len(aligned["dynasty SF"]) == 0 and len(aligned["redraft TEPP"]) == 1
        assert rep["dropped"] == [("dynasty SF", "same-name", "WR", True)]
        assert list(nb["build_identities"](aligned)["position_raw"]) == ["WR"]

    def test_the_owner_does_not_switch_with_the_first_board(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "WR"))}
        for stored_id, owner in (("g1", "1"), ("g2", "2")):
            _, rep = self.claim(nb, frames, stored_row(stored_id), {"1": "g1", "2": "g2"})
            assert rep["owners"] == {"same-name": owner}

    def test_b_one_player_in_two_positions_keeps_all_his_rows(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "DL")),
                  "redraft TEPP": same_name(nb, (1, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, stored_row("g1", "DL"), resolve=never_resolve)
        assert rep["multi"] == [] and rep["dropped"] == []
        assert len(aligned["dynasty SF"]) == 1 and len(aligned["redraft TEPP"]) == 1

    def test_c_both_players_on_one_board_the_owner_survives_the_dedupe(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "WR"))}
        aligned, rep = self.claim(nb, frames, stored_row("g2"), {"1": "g1", "2": "g2"})
        assert list(aligned["dynasty SF"]["vendor_key"]) == ["2"]
        assert rep["dropped"] == [("dynasty SF", "same-name", "WR", True)]

    def test_a_traded_owner_is_found_by_his_id_not_his_team(self, nb):
        row = same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "LB"))
        row["nfl_team"] = ["NEW", "OLD"]
        stored = stored_row("g1")
        stored["source_team"] = "OLD"
        _, rep = self.claim(nb, {"dynasty SF": row}, stored, {"1": "g1", "2": "g2"})
        assert rep["owners"] == {"same-name": "1"}

    def test_a_slug_with_no_stored_row_goes_to_the_first_boards_player(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, NO_STORED, {"1": "g1", "2": "g2"})
        assert rep["owners"] == {"same-name": "1"}
        assert len(aligned["redraft TEPP"]) == 0

    def test_a_stored_row_with_no_id_goes_by_its_position_group(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "DB"))}
        _, rep = self.claim(nb, frames, stored_row(None, "DB"), {"1": "g1", "2": "g2"})
        assert rep["owners"] == {"same-name": "2"}

    def test_a_stored_position_that_fits_two_candidates_leaves_the_slug_with_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "WR"))}
        aligned, rep = self.claim(nb, frames, stored_row(None, "WR"), {})
        assert rep["owners"] == {} and list(rep["no_owner"]) == ["same-name"]
        assert len(aligned["dynasty SF"]) == 0
        assert [d[3] for d in rep["dropped"]] == [False, False]

    def test_an_override_beats_the_stored_id(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "WR"))}
        _, rep = self.claim(nb, frames, stored_row("g1"), {"1": "g1", "2": "g2"},
                            overrides={"same-name": "g2"})
        assert rep["owners"] == {"same-name": "2"}

    def test_a_known_id_no_candidate_holds_leaves_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, stored_row("g9"), {"1": "g1", "2": "g2"})
        assert list(rep["no_owner"]) == ["same-name"] and len(aligned["dynasty SF"]) == 0

    def test_a_decided_id_no_candidate_resolves_to_goes_by_the_stored_position_group(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        for position, owner, gone in (("WR", "1", "redraft TEPP"), ("LB", "2", "dynasty SF")):
            aligned, rep = self.claim(nb, frames, stored_row("g9", position), overrides={"same-name": "g9"})
            assert rep["owners"] == {"same-name": owner} and rep["no_owner"] == {}
            lost = "WR" if gone == "dynasty SF" else "LB"
            assert len(aligned[gone]) == 0 and rep["dropped"] == [(gone, "same-name", lost, True)]
            assert list(nb["build_identities"](aligned)["position_raw"]) == [position]

    def test_a_stored_id_that_came_by_name_with_no_candidate_that_resolves_leaves_no_owner_and_the_row_its_id(
            self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, stored_row("g9", "LB"))
        assert rep["owners"] == {} and rep["no_owner"] == {"same-name": "0 candidates hold the known id"}
        assert len(aligned["dynasty SF"]) == 0
        existing = pd.DataFrame({"source": [nb["SOURCE"]], "source_player_id": ["same-name"], "gsis_id": ["g9"]})
        merged = nb["merge_crosswalk"](existing, existing.iloc[0:0])
        assert merged["gsis_id"].tolist() == ["g9"]

    def test_an_override_with_no_stored_row_and_no_candidate_that_resolves_leaves_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, NO_STORED, overrides={"same-name": "g9"})
        assert rep["owners"] == {} and rep["no_owner"] == {"same-name": "0 candidates hold the known id"}
        assert len(aligned["dynasty SF"]) == 0 and len(aligned["redraft TEPP"]) == 0

    def test_a_decided_id_no_candidate_resolves_to_leaves_no_owner_when_both_are_in_the_stored_group(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "WR"))}
        aligned, rep = self.claim(nb, frames, stored_row("g9", "WR"), overrides={"same-name": "g9"})
        assert rep["owners"] == {} and rep["no_owner"] == {"same-name": "2 candidates in the stored position group WR"}
        assert len(aligned["dynasty SF"]) == 0

    def test_a_decided_id_a_candidate_resolves_to_still_picks_that_candidate(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        _, rep = self.claim(nb, frames, stored_row("g9", "WR"), {"2": "g9"}, overrides={"same-name": "g9"})
        assert rep["owners"] == {"same-name": "2"}

    def test_a_decided_id_with_one_candidate_resolving_to_another_id_leaves_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        _, rep = self.claim(nb, frames, stored_row("g9", "WR"), {"1": "g1"}, overrides={"same-name": "g9"})
        assert rep["owners"] == {} and list(rep["no_owner"]) == ["same-name"]

    def test_two_candidates_with_one_id_leave_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR"), (2, "Same Name", "WR"))}
        aligned, rep = self.claim(nb, frames, stored_row("g1"), {"1": "g1", "2": "g1"})
        assert list(rep["no_owner"]) == ["same-name"] and len(aligned["dynasty SF"]) == 0

    def test_no_stored_row_and_two_candidates_on_one_id_leave_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, NO_STORED, {"1": "g1", "2": "g1"})
        assert rep["owners"] == {} and rep["no_owner"] == {"same-name": "two candidates resolve to one id"}
        assert len(aligned["dynasty SF"]) == 0 and len(aligned["redraft TEPP"]) == 0
        assert [d[3] for d in rep["dropped"]] == [False, False]

    def test_a_stored_row_with_no_id_and_two_candidates_on_one_id_leave_no_owner(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        aligned, rep = self.claim(nb, frames, stored_row(None, "WR"), {"1": "g1", "2": "g1"})
        assert rep["owners"] == {} and rep["no_owner"] == {"same-name": "two candidates resolve to one id"}
        assert len(aligned["dynasty SF"]) == 0 and len(aligned["redraft TEPP"]) == 0

    def test_candidates_with_no_id_are_not_a_shared_id(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "LB"))}
        _, rep = self.claim(nb, frames, NO_STORED, {})
        assert rep["owners"] == {"same-name": "1"}

    def test_ids_are_compared_after_current_gsis(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Same Name", "WR")),
                  "redraft TEPP": same_name(nb, (2, "Same Name", "WR"))}
        _, rep = self.claim(nb, frames, stored_row("old"), {"1": "g1", "2": "g2"},
                            current=lambda s: s.replace({"old": "g2"}))
        assert rep["owners"] == {"same-name": "2"}

    def test_a_slug_with_one_key_is_never_resolved_or_dropped(self, nb):
        frames = {"dynasty SF": same_name(nb, (1, "Solo Player", "WR"), (3, "Other Player", "TE"))}
        aligned, rep = self.claim(nb, frames, NO_STORED, resolve=never_resolve)
        assert len(aligned["dynasty SF"]) == 2 and rep["dropped"] == []


class TestChangedHands:
    def xwalk(self, *pairs):
        return pd.DataFrame(pairs, columns=["source_player_id", "gsis_id"])

    def test_a_slug_whose_id_differs_from_the_stored_one_is_listed(self, nb):
        stored = self.xwalk(("a", "g1"), ("b", "g2"), ("c", None), ("d", "g4"))
        fresh = self.xwalk(("a", "g1"), ("b", "g9"), ("c", "g3"), ("e", "g5"))
        assert nb["changed_hands"](fresh, stored, SAME) == [("b", "g2", "g9")]

    def test_ids_are_compared_after_current_gsis(self, nb):
        stored, fresh = self.xwalk(("a", "old")), self.xwalk(("a", "new"))
        assert nb["changed_hands"](fresh, stored, lambda s: s.replace({"old": "new"})) == []

    def test_no_stored_rows_lists_nothing(self, nb):
        assert nb["changed_hands"](self.xwalk(("a", "g1")), NO_STORED, SAME) == []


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


class TestReviewHandoff:
    def run_load(self, nb, monkeypatch, existing):
        rows = nb["parse_rows"](ROW.format(key=1) + ROW.format(key=2))
        kept, _ = nb["board_frame"](rows, DIM_POSITION)
        seen = {}

        def resolve(identities, overrides=None):
            out = identities.copy()
            hit = out["source_player_id"] == "fake-player-1"
            out["gsis_id"] = hit.map({True: "g-1", False: None})
            out["match_method"] = hit.map({True: "exact", False: "unmatched"})
            out["source_position"] = out["position_raw"]
            return out

        def read_table(name, columns=None):
            if name == "dim_dynasty_crosswalk":
                return existing
            return pd.DataFrame(columns=["source_name", "metric_key"])

        def review(crosswalk):
            seen["crosswalk"] = crosswalk
            return int(crosswalk["match_method"].isin(["review", "unmatched"]).sum())

        monkeypatch.setattr(etl, "resolve_dynasty_crosswalk", resolve)
        monkeypatch.setattr(etl, "read_table", read_table)
        monkeypatch.setattr(etl, "table_exists", lambda name: True)
        stored = {}

        def write_table(name, df, **k):
            if name == "dim_dynasty_crosswalk":
                keep = existing[~existing["source"].isin(df["source"].unique())]
                stored["xwalk"] = pd.concat([keep, df], ignore_index=True)
            return 0

        def read_table(name, columns=None):
            if name == "dim_dynasty_crosswalk":
                return stored.get("xwalk", existing)
            return pd.DataFrame(columns=["source_name", "metric_key"])

        monkeypatch.setattr(etl, "read_table", read_table)
        monkeypatch.setattr(etl, "write_table", write_table)
        monkeypatch.setattr(etl, "write_dynasty_review", review)
        monkeypatch.setattr(etl, "week_anchor", lambda *a, **k: pd.Timestamp("2026-10-01"))
        ns = dict(nb)
        ns["frames"] = {b["name"]: kept for b in ns["BOARDS"]}
        ns["dim_position"] = DIM_POSITION
        exec(compile(cell_source("load-04h"), "load-04h", "exec"), ns)
        return seen, ns

    def existing(self):
        return pd.DataFrame([
            ("DynastySharks", "gone-player", "Gone Player", "WR", None, "unmatched"),
            ("OtherSource", "z", "Z", "WR", None, "unmatched"),
        ], columns=["source", "source_player_id", "player_name", "source_position", "gsis_id", "match_method"])

    def test_an_unmatched_player_of_the_day_reaches_the_review_call(self, nb, monkeypatch):
        seen, ns = self.run_load(nb, monkeypatch, self.existing())
        got = seen["crosswalk"].set_index("source_player_id")
        assert got.loc["fake-player-2", "match_method"] == "unmatched"

    def test_an_open_row_of_a_player_not_listed_today_is_still_in_what_the_call_gets(self, nb, monkeypatch):
        seen, ns = self.run_load(nb, monkeypatch, self.existing())
        ids = set(seen["crosswalk"]["source_player_id"])
        assert "gone-player" in ids
        kept = seen["crosswalk"].set_index("source_player_id").loc["gone-player"]
        assert kept["match_method"] == "unmatched"

    def test_an_open_row_of_another_source_is_in_what_the_call_gets(self, nb, monkeypatch):
        seen, ns = self.run_load(nb, monkeypatch, self.existing())
        other = seen["crosswalk"][seen["crosswalk"]["source"] == "OtherSource"]
        assert other["source_player_id"].tolist() == ["z"]
        assert other["match_method"].tolist() == ["unmatched"]


def test_the_step_holds_no_network_call_outside_fetch_board():
    code = "\n".join(cell_source(c) for c in ("boot-04h", "parse-04h", "frame-04h"))
    assert "session.get" not in code and "requests" not in code
    assert etl.ETL_USER_AGENT
