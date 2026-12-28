"""#519: Fantrax player identity from the public getPlayerIds call.

The fixture is shaped like the documented response, with invented values only.
No network: the session is swapped for one that returns a canned reply.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "fantrax" / "public_playerids.json"
SMALL = 1


class _FakeResponse:
    def __init__(self, status_code=200, body=None):
        self.status_code, self._body = status_code, body

    def json(self):
        return self._body


@pytest.fixture
def body():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class TestParsePlayerIds:
    def test_keeps_the_player_rows_as_the_four_identity_columns(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL)
        assert list(df.columns) == ["scorer_id", "player_name", "nfl_position", "nfl_team"]
        assert list(df["scorer_id"]) == [f"aaa0{n}" for n in range(1, 10)]
        row = df.set_index("scorer_id").loc["aaa01"]
        assert (row["player_name"], row["nfl_position"], row["nfl_team"]) == ("Alpha Tester", "QB", "DAL")

    def test_the_feeds_surname_first_name_comes_out_given_name_first(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL).set_index("scorer_id")
        assert df.loc["aaa03", "player_name"] == "Charlie Tester"

    def test_no_comma_form_reaches_player_name(self, body):
        names = etl.parse_player_ids(body, minimum=SMALL)["player_name"].dropna()
        assert len(names) == 5
        assert not names.str.contains(",").any()

    @pytest.mark.parametrize("scorer_id", ["aaa06", "aaa07", "aaa08", "aaa09"])
    def test_a_suffix_two_commas_or_no_comma_gets_no_name_rather_than_a_guess(self, body, scorer_id):
        df = etl.parse_player_ids(body, minimum=SMALL).set_index("scorer_id")
        assert pd.isna(df.loc[scorer_id, "player_name"])

    @pytest.mark.parametrize("name, expected", [
        ("Tester, Alpha", "Alpha Tester"),
        ("De La Test, Juan Carlos", "Juan Carlos De La Test"),
        ("Tester, A.J.", "A.J. Tester"),
        ("Tester Jr., Alpha", None),
        ("Tester, Alpha Jr.", None),
        ("Tester, Alpha, III", None),
        ("Tester,", None),
        (", Alpha", None),
        ("Mononym", None),
        ("", None),
    ])
    def test_given_first_name(self, name, expected):
        assert etl.given_first_name(name) == expected

    def test_team_defense_rows_are_dropped(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL)
        assert not df["scorer_id"].str.contains("#").any()
        assert not df["nfl_position"].isin(["DST", "TmD", "ST", "Tm", "TO"]).any()

    def test_the_team_level_rows_with_a_team_and_no_team_name_are_dropped_by_position(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL)
        assert "bbb01" in body and "bbb02" in body
        assert not df["scorer_id"].isin(["bbb01", "bbb02"]).any()

    def test_a_row_with_the_no_team_form_keeps_it(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL).set_index("scorer_id")
        assert df.loc["aaa02", "nfl_team"] == etl.NO_TEAM == "(N/A)"

    def test_a_player_with_no_team_key_gets_the_no_team_form(self, body):
        del body["aaa01"]["team"]
        df = etl.parse_player_ids(body, minimum=SMALL).set_index("scorer_id")
        assert df.loc["aaa01", "nfl_team"] == "(N/A)"

    def test_an_unexplained_position_code_is_kept(self, body):
        df = etl.parse_player_ids(body, minimum=SMALL).set_index("scorer_id")
        assert df.loc["aaa04", "nfl_position"] == "Default"

    def test_the_optional_outside_ids_are_not_columns(self, body):
        assert {"rotowireId", "sportRadarId", "statsIncId"}.isdisjoint(etl.parse_player_ids(body, minimum=SMALL).columns)

    @pytest.mark.parametrize("field", ["fantraxId", "name", "position"])
    def test_a_record_missing_a_required_field_raises(self, body, field):
        del body["aaa03"][field]
        with pytest.raises(RuntimeError, match=field):
            etl.parse_player_ids(body, minimum=SMALL)

    def test_a_record_that_is_not_an_object_raises(self, body):
        body["aaa03"] = "text"
        with pytest.raises(RuntimeError, match="not an object"):
            etl.parse_player_ids(body, minimum=SMALL)

    def test_an_id_that_differs_from_its_key_raises(self, body):
        body["aaa03"]["fantraxId"] = "zzz99"
        with pytest.raises(RuntimeError, match="differs from its key"):
            etl.parse_player_ids(body, minimum=SMALL)

    def test_a_body_with_too_few_players_raises(self, body):
        with pytest.raises(RuntimeError, match="fewer than the 1000"):
            etl.parse_player_ids(body)


class TestFantraxPlayerIds:
    FAKE_KEY = "fake-football-key-0123456789"

    @pytest.fixture(autouse=True)
    def key(self, monkeypatch):
        monkeypatch.setenv("FANTRAX_API_KEY_FOOTBALL", self.FAKE_KEY)

    @pytest.fixture
    def reply(self, monkeypatch):
        calls = []
        self.sent_json = []

        def install(response):
            class Session:
                def post(self, url, params=None, json=None, timeout=None, headers=None):
                    calls.append((url, params))
                    outer.sent_json.append(json)
                    if isinstance(response, Exception):
                        raise response
                    return response
            outer = self
            monkeypatch.setattr(etl, "_make_session", lambda **kw: Session())
            return calls
        return install

    def test_asks_getplayerids_for_nfl_with_no_league(self, reply, body):
        calls = reply(_FakeResponse(body=body))
        df = etl.fantrax_player_ids(minimum=SMALL)
        url, params = calls[0]
        assert url.endswith("/fxea/general/getPlayerIds")
        assert params == {"sport": "NFL"}
        assert len(df) == 9

    def test_takes_the_football_key_in_the_post_body_not_the_url(self, reply, body):
        calls = reply(_FakeResponse(body=body))
        etl.fantrax_player_ids(minimum=SMALL)
        assert self.sent_json == [{"sport": "NFL", "apiKey": self.FAKE_KEY}]
        assert self.FAKE_KEY not in repr(calls)

    def test_a_missing_key_stops_before_any_request(self, reply, monkeypatch):
        calls = reply(RuntimeError("no request expected"))
        monkeypatch.delenv("FANTRAX_API_KEY_FOOTBALL")
        with pytest.raises(RuntimeError, match="FANTRAX_API_KEY_FOOTBALL"):
            etl.fantrax_player_ids()
        assert calls == []

    def test_a_saved_copy_needs_no_key(self, reply, monkeypatch):
        monkeypatch.delenv("FANTRAX_API_KEY_FOOTBALL")
        assert len(etl.fantrax_player_ids(raw_path=FIXTURE, minimum=SMALL)) == 9

    def test_an_error_body_on_a_200_raises(self, reply):
        reply(_FakeResponse(body={"error": {"code": "WARNING"}}))
        with pytest.raises(RuntimeError, match="error body"):
            etl.fantrax_player_ids()

    def test_a_non_200_raises(self, reply):
        reply(_FakeResponse(status_code=503, body={}))
        with pytest.raises(RuntimeError, match="HTTP 503"):
            etl.fantrax_player_ids()

    def test_reads_a_saved_copy_with_no_request(self, reply):
        calls = reply(RuntimeError("no request expected"))
        df = etl.fantrax_player_ids(raw_path=FIXTURE, minimum=SMALL)
        assert calls == [] and len(df) == 9

    def test_a_saved_error_body_raises(self, tmp_path):
        path = tmp_path / "saved.json"
        path.write_text(json.dumps({"error": {"code": "WARNING"}}), encoding="utf-8")
        with pytest.raises(RuntimeError, match="not a player-id body"):
            etl.fantrax_player_ids(raw_path=path)


class TestApplyPlayerIds:
    IDS = pd.DataFrame({"scorer_id": ["a", "b", "d"], "player_name": ["New A", "New B", None],
                        "nfl_position": ["OLB", "WR", "CB"], "nfl_team": ["DAL", "(N/A)", "BUF"]})

    def universe(self):
        return pd.DataFrame({"scorer_id": ["a", "b", "c", "d"],
                             "player_name": ["Old A", "Old B", "Old C", "Old D"],
                             "position_raw": ["DL,LB", "TE", "QB", "DB"],
                             "nfl_team": ["XXX", "YYY", "ZZZ", "WWW"],
                             "is_rookie": [True, False, True, False]})

    def test_name_and_team_come_from_the_call_and_the_rest_stay(self):
        out, counts = etl.apply_player_ids(self.universe(), self.IDS)
        by = out.set_index("scorer_id")
        assert (by.loc["a", "player_name"], by.loc["a", "nfl_team"]) == ("New A", "DAL")
        assert by.loc["b", "nfl_team"] == "(N/A)"
        assert list(out.columns) == list(self.universe().columns)
        assert list(out["is_rookie"]) == [True, False, True, False]

    def test_a_multi_code_position_keeps_the_leagues_codes_whatever_code_the_id_frame_carries(self):
        out, _ = etl.apply_player_ids(self.universe(), self.IDS)
        assert list(out["position_raw"]) == ["DL,LB", "TE", "QB", "DB"]

    def test_an_id_the_call_lacks_keeps_its_own_row(self):
        out, counts = etl.apply_player_ids(self.universe(), self.IDS)
        row = out.set_index("scorer_id").loc["c"]
        assert (row["player_name"], row["position_raw"], row["nfl_team"]) == ("Old C", "QB", "ZZZ")

    def test_an_id_with_no_name_in_the_call_keeps_its_name_and_takes_the_team(self):
        out, _ = etl.apply_player_ids(self.universe(), self.IDS)
        row = out.set_index("scorer_id").loc["d"]
        assert (row["player_name"], row["nfl_team"]) == ("Old D", "BUF")

    def test_no_comma_form_reaches_player_name_from_a_real_parse(self):
        ids = etl.parse_player_ids(json.loads(FIXTURE.read_text(encoding="utf-8")), minimum=SMALL)
        universe = pd.DataFrame({"scorer_id": list(ids["scorer_id"]),
                                 "player_name": [f"Old {n}" for n in range(len(ids))],
                                 "position_raw": "WR", "nfl_team": "XXX", "is_rookie": False})
        out, counts = etl.apply_player_ids(universe, ids)
        assert not out["player_name"].str.contains(",").any()
        assert counts["name_kept"] == 4

    def test_counts(self):
        _, counts = etl.apply_player_ids(self.universe(), self.IDS)
        assert counts == {"from_player_ids": 3, "not_in_player_ids": 1, "name_kept": 1}

    def test_the_input_frame_is_not_changed(self):
        universe = self.universe()
        etl.apply_player_ids(universe, self.IDS)
        assert universe.loc[0, "player_name"] == "Old A"
