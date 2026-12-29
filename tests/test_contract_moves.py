"""The commissioners' contract lists (#545): the rules, the status windows, an
empty list and the change key."""
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import etl_contract_moves as cm

DAY = date(2026, 11, 14)
RESIGN = date(2026, 11, 19)
FINAL = date(2027, 1, 4)
NEXT = "2027-2028"

TEAMS = pd.DataFrame({"team_key": ["t1", "t2", "t3"], "conference": ["A", "B", "A"],
                      "division": ["Da", "Db", "Da"]})
PLAYERS = pd.DataFrame({"gsis_id": [f"g{i}" for i in range(1, 9)],
                        "display_name": [f"Player {i}" for i in range(1, 9)],
                        "position": "WR", "team_abbr": "KC"})
CROSSWALK = pd.DataFrame({"scorer_id": [f"s{i}" for i in range(1, 9)],
                          "gsis_id": [f"g{i}" for i in range(1, 9)]})


def copy(scorer, contract, team="t1", method="startup_draft", slot="Bench", when="2026-09-01",
         salary=2_000_000.0, season="2026-2027"):
    return {"team_key": team, "scorer_id": scorer, "gsis_id": "g" + scorer[1:],
            "contract_id": contract, "contract_value": salary, "roster_slot": slot,
            "acquired_method": method, "acquired_date": pd.Timestamp(when), "season": season}


def fantrax(*scorers, day="2026-11-12"):
    return pd.DataFrame({"scorer_id": list(scorers), "capture_date": day, "player_name": "x",
                         "position_raw": "WR", "nfl_team": "KC"})


def nflverse(*rows, day="2026-11-12"):
    return pd.DataFrame([{"gsis_id": g, "capture_date": day, "career_games": n, "eligible": n <= 20}
                         for g, n in rows])


LEDGER_COLUMNS = ["event_type", "team_key", "scorer_id", "event_seq", "season_id", "contract_id",
                  "event_date"]


def move(kind, scorer, team="t1", seq=100, contract="x", season="2026-2027"):
    return {"event_type": kind, "team_key": team, "scorer_id": scorer, "event_seq": seq,
            "season_id": season, "contract_id": contract, "event_date": pd.Timestamp("2026-10-01")}


def drops(*moves):
    """A ledger of the given moves (see `move`); no argument is an empty ledger."""
    return pd.DataFrame(list(moves), columns=LEDGER_COLUMNS)


def opened_by(rows, extra=()):
    """The ledger of a roster: each copy's opening move (its `acquired_method`, at
    seq 100 on its team, holding the contract the roster shows, so the ledger
    agrees with the roster) and the extra moves a test adds."""
    own = [move(r["acquired_method"], r["scorer_id"], r["team_key"], contract=r["contract_id"])
           for r in rows
           if r["acquired_method"]]
    return drops(*own, *extra)


def build(rows, fx=(), nv=(), ledger=(), day=DAY, resign=RESIGN, final=FINAL, fa_keep=RESIGN):
    return cm.build_lists(pd.DataFrame(rows), TEAMS, PLAYERS, fantrax(*fx), nflverse(*nv),
                          opened_by(rows, ledger), day, resign, fa_keep, final)


def only(out, name):
    return out[out["list_name"] == name]


class TestMinorToFirst:
    def test_a_minor_off_fantrax_s_list_is_due_now_for_first(self):
        out = only(build([copy("s1", "Minor")], fx=["s2"], nv=[("g1", 25)]), cm.LIST_MINOR)
        assert out[["contract_now", "move_to", "status", "nfl_games"]].iloc[0].tolist() == [
            "Minor", "1st", cm.DUE_NOW, 25]

    def test_a_minor_still_listed_at_19_or_20_games_is_due_within_7_days(self):
        out = only(build([copy("s1", "Minor"), copy("s2", "Minor")], fx=["s1", "s2"],
                         nv=[("g1", 19), ("g2", 20)]), cm.LIST_MINOR)
        assert set(out["status"]) == {cm.DUE_SOON} and len(out) == 2

    def test_a_minor_listed_at_18_games_is_not_on_the_list(self):
        assert only(build([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 18)]), cm.LIST_MINOR).empty

    def test_a_minor_with_no_gsis_id_is_still_filed_when_fantrax_drops_it(self):
        row = copy("s1", "Minor")
        row["gsis_id"] = None
        out = only(build([row], fx=["s2"]), cm.LIST_MINOR)
        assert len(out) == 1 and pd.isna(out["nfl_games"].iloc[0])

    def test_the_two_conferences_each_get_their_own_rows(self):
        out = only(build([copy("s1", "Minor", team="t1"), copy("s1", "Minor", team="t2")],
                         fx=["s2"], nv=[("g1", 30)]), cm.LIST_MINOR)
        assert sorted(out["conference"]) == ["A", "B"]


class TestGameBoundaries:
    @pytest.mark.parametrize("games,expected", [(18, []), (19, [cm.DUE_SOON]), (20, [cm.DUE_SOON]),
                                                (21, [])])
    def test_the_heads_up_window_is_19_and_20_games_on_the_list(self, games, expected):
        out = only(build([copy("s1", "Minor")], fx=["s1"], nv=[("g1", games)]), cm.LIST_MINOR)
        assert out["status"].tolist() == expected

    def test_a_listed_minor_with_no_game_count_gets_no_heads_up(self):
        assert only(build([copy("s1", "Minor")], fx=["s1"]), cm.LIST_MINOR).empty

    def test_two_teams_holding_one_player_on_different_contracts_are_judged_alone(self):
        out = only(build([copy("s1", "Minor", team="t1"), copy("s1", "1st", team="t2")], fx=["s2"],
                         nv=[("g1", 30)]), cm.LIST_MINOR)
        assert out[["team_key", "move_to"]].values.tolist() == [["t1", "1st"]]

    def test_an_old_gsis_id_is_counted_under_its_newest_id(self):
        links = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})
        out = cm.build_lists(pd.DataFrame([copy("s1", "Minor")]), TEAMS, PLAYERS, fantrax("s1"),
                             nflverse(("g9", 19)), opened_by([copy("s1", "Minor")]), DAY, RESIGN,
                             RESIGN, FINAL, links)
        assert only(out, cm.LIST_MINOR)["status"].tolist() == [cm.DUE_SOON]
        assert only(out, cm.LIST_MINOR)["gsis_id"].tolist() == ["g1"]

    def test_the_newest_fantrax_capture_names_a_player_with_no_dimension_row(self):
        row = copy("s5", "FA")
        row["gsis_id"] = None
        old = fantrax("s5", day="2026-11-05").assign(player_name="Old Name")
        new = fantrax("s5", day="2026-11-12").assign(player_name="New Name")
        out = cm.build_lists(pd.DataFrame([row]), TEAMS, PLAYERS, pd.concat([new, old]), nflverse(),
                             drops(), DAY, RESIGN, RESIGN, FINAL)
        assert out["player_name"].tolist() == ["New Name"]


class TestAfterFantraxsLastList:
    """#524: Fantrax's list stands for the days it covers; after its newest
    capture nflverse's count is the verdict, and a player nflverse cannot place
    keeps Fantrax's last verdict."""
    LAST = "2026-11-12"
    LATER = "2026-11-19"

    def lists(self, rows, fx, nv, nv_day=LATER, crosswalk=CROSSWALK, links=None):
        return only(cm.build_lists(pd.DataFrame(rows), TEAMS, PLAYERS, fantrax(*fx, day=self.LAST),
                                   nflverse(*nv, day=nv_day), opened_by(rows), DAY, RESIGN, RESIGN, FINAL,
                                   links, crosswalk), cm.LIST_MINOR)

    def test_a_copy_past_game_20_by_nflverse_s_count_is_due_now_with_its_source(self):
        out = self.lists([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 21)])
        assert out[["move_to", "status", "nfl_games"]].iloc[0].tolist() == ["1st", cm.DUE_NOW, 21]
        assert "nflverse counts the player at 21 games" in out["reason"].iloc[0]
        assert "Fantrax's last list (2026-11-12) still held the player" in out["reason"].iloc[0]

    def test_a_copy_fantrax_s_own_list_dropped_keeps_fantrax_s_reason(self):
        out = self.lists([copy("s1", "Minor")], fx=["s2"], nv=[("g1", 25)])
        assert out["reason"].iloc[0].endswith("Fantrax no longer lists the player as Minors-eligible")

    @pytest.mark.parametrize("games", [19, 20])
    def test_a_copy_at_19_or_20_games_is_near(self, games):
        out = self.lists([copy("s1", "Minor")], fx=["s1"], nv=[("g1", games)])
        assert out["status"].tolist() == [cm.DUE_SOON]

    def test_a_copy_at_20_games_is_not_due_now(self):
        assert cm.DUE_NOW not in self.lists([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 20)])["status"].tolist()

    def test_a_copy_nflverse_cannot_place_keeps_fantrax_s_last_verdict(self):
        no_gsis = CROSSWALK.assign(gsis_id=[None, "g2", "g3", "g4", "g5", "g6", "g7", "g8"])
        outside = copy("s2", "Minor")
        out = self.lists([copy("s1", "Minor"), outside], fx=["s1", "s2"], nv=[("g4", 5)],
                         crosswalk=no_gsis)
        assert out.empty

    def test_a_nflverse_capture_on_fantrax_s_newest_day_changes_nothing(self):
        out = self.lists([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 30)], nv_day=self.LAST)
        assert out.empty

    def test_without_the_crosswalk_fantrax_s_list_alone_decides(self):
        assert self.lists([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 30)], crosswalk=None).empty

    def test_a_listed_copy_on_first_that_nflverse_counts_past_20_is_not_sent_back_to_minor(self):
        out = self.lists([copy("s1", "1st")], fx=["s1"], nv=[("g1", 25)])
        assert out.empty

    def test_a_copy_on_first_that_nflverse_counts_eligible_belongs_on_minor(self):
        out = self.lists([copy("s1", "1st")], fx=["s2"], nv=[("g1", 5)])
        assert out[["move_to", "status"]].iloc[0].tolist() == ["Minor", cm.DUE_NOW]

    LINKS = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})

    @pytest.mark.parametrize("old_first", [True, False])
    def test_an_old_and_a_new_id_in_the_capture_show_the_larger_count_in_the_reason(self, old_first):
        pair = [("g1", 30), ("g9", 0)]
        out = self.lists([copy("s1", "Minor")], fx=["s1"], nv=pair if old_first else pair[::-1],
                         links=self.LINKS)
        assert out[["move_to", "status", "nfl_games"]].iloc[0].tolist() == ["1st", cm.DUE_NOW, 30]
        assert "nflverse counts the player at 30 games" in out["reason"].iloc[0]

    @pytest.mark.parametrize("old_first", [True, False])
    def test_an_old_and_a_new_id_in_the_capture_give_the_heads_up_at_20_games(self, old_first):
        pair = [("g1", 20), ("g9", 0)]
        out = self.lists([copy("s1", "Minor")], fx=["s1"], nv=pair if old_first else pair[::-1],
                         links=self.LINKS)
        assert out[["status", "nfl_games"]].iloc[0].tolist() == [cm.DUE_SOON, 20]

    def test_the_review_check_shows_the_larger_count_for_an_old_and_a_new_id(self):
        import etl_checks
        rows = [copy("s1", "Minor")]
        found = etl_checks.minor_contract_findings(
            pd.DataFrame(rows), TEAMS, PLAYERS, fantrax("s1", day=self.LAST),
            nflverse(("g9", 0), ("g1", 30), day=self.LATER), opened_by(rows), self.LINKS, CROSSWALK)
        assert "nflverse counts 30 games" in found[0][1]

    def seasons(self, fx, nv_2026, nv_2027):
        """Fantrax's list of 2026, nflverse's captures of 2026 and the first one of 2027."""
        return (fantrax(*fx, day=self.LAST).assign(season=2026),
                pd.concat([nflverse(*nv_2026, day=self.LATER).assign(season=2026),
                           nflverse(*nv_2027, day="2027-04-05").assign(season=2027)]))

    def two_season_lists(self, rows, fx, nv_2026, nv_2027):
        fx_frame, nv_frame = self.seasons(fx, nv_2026, nv_2027)
        return cm.build_lists(pd.DataFrame(rows), TEAMS, PLAYERS, fx_frame, nv_frame,
                              opened_by(rows), DAY, RESIGN, RESIGN, FINAL, None, CROSSWALK)

    def test_past_20_in_2026_and_2027_names_nflverse_and_fantrax_s_last_list(self):
        out = self.two_season_lists([copy("s1", "Minor")], fx=["s1"], nv_2026=[("g1", 25)],
                                    nv_2027=[("g1", 30), ("g3", 5)])
        row = only(out, cm.LIST_MINOR).iloc[0]
        assert (row["move_to"], row["status"], row["nfl_games"]) == ("1st", cm.DUE_NOW, 30)
        assert "nflverse counts the player at 30 games" in row["reason"]
        assert "Fantrax's last list (2026-11-12) still held the player" in row["reason"]
        assert cm.minor_counts(out) == {"past 20 games by nflverse": 1,
                                        "past 20 games by Fantrax's list": 0,
                                        "to Minor": 0, "due within 7 days": 0}

    def test_a_player_off_fantrax_s_list_is_not_said_to_be_held_by_it(self):
        # Eligible by nflverse's count in 2026, past game 20 in 2027: Fantrax's
        # list never held him, so its reason is the one of a copy off that list.
        out = self.two_season_lists([copy("s1", "Minor")], fx=["s2"], nv_2026=[("g1", 5)],
                                    nv_2027=[("g1", 30)])
        row = only(out, cm.LIST_MINOR).iloc[0]
        assert row["reason"].endswith("Fantrax no longer lists the player as Minors-eligible")
        assert cm.minor_counts(out) == {"past 20 games by nflverse": 0,
                                        "past 20 games by Fantrax's list": 1,
                                        "to Minor": 0, "due within 7 days": 0}

    def test_the_minor_counts_split_by_what_says_a_copy_is_due(self):
        rows = [copy("s1", "Minor"), copy("s2", "Minor"), copy("s3", "Minor"), copy("s4", "1st")]
        nf = nflverse(("g1", 21), ("g2", 20), ("g3", 25), ("g4", 5), day=self.LATER)
        out = cm.build_lists(pd.DataFrame(rows), TEAMS, PLAYERS, fantrax("s1", "s2", "s4", day=self.LAST),
                             nf, opened_by(rows), DAY, RESIGN, RESIGN, FINAL, None, CROSSWALK)
        assert cm.minor_counts(out) == {"past 20 games by nflverse": 1,
                                        "past 20 games by Fantrax's list": 1,
                                        "to Minor": 1, "due within 7 days": 1}

    def test_the_minor_counts_of_an_empty_list_are_zero(self):
        assert set(cm.minor_counts(cm.empty()).values()) == {0}

    def test_the_review_check_reads_the_same_eligibility(self):
        import etl_checks
        rows = [copy("s1", "Minor")]
        found = etl_checks.minor_contract_findings(
            pd.DataFrame(rows), TEAMS, PLAYERS, fantrax("s1", day=self.LAST),
            nflverse(("g1", 21), day=self.LATER), opened_by(rows), None, CROSSWALK)
        assert [k for k, _ in found] == ["t1|s1|1st"]
        assert "nflverse counts 21 games" in found[0][1]


class TestToMinor:
    def test_an_eligible_draft_pick_on_first_belongs_on_minor(self):
        out = only(build([copy("s1", "1st")], fx=["s1"], nv=[("g1", 5)]), cm.LIST_MINOR)
        assert out[["contract_now", "move_to", "status"]].iloc[0].tolist() == ["1st", "Minor", cm.DUE_NOW]

    def test_an_eligible_draft_pick_on_fa_belongs_on_minor(self):
        out = only(build([copy("s1", "FA")], fx=["s1"]), cm.LIST_MINOR)
        assert out["move_to"].tolist() == ["Minor"]

    def test_a_pure_free_agent_claim_on_fa_is_never_filed(self):
        assert only(build([copy("s1", "FA", method="claim")], fx=["s1"]), cm.LIST_MINOR).empty

    def test_a_dropped_minor_claimed_while_eligible_belongs_on_minor(self):
        led = [move("drop", "s1", seq=50, contract="Minor")]
        out = only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led), cm.LIST_MINOR)
        assert out["move_to"].tolist() == ["Minor"]

    def test_a_claim_of_a_player_dropped_on_first_is_not_filed(self):
        led = [move("drop", "s1", seq=50, contract="1st")]
        assert only(build([copy("s1", "1st", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_a_drop_after_the_claim_does_not_count(self):
        led = [move("drop", "s1", seq=150, contract="Minor")]
        assert only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_a_drop_in_another_season_does_not_count(self):
        led = [move("drop", "s1", seq=50, contract="Minor", season="2025-2026")]
        assert only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_the_latest_of_two_drops_decides(self):
        led = [move("drop", "s1", seq=40, contract="Minor"), move("drop", "s1", seq=60, contract="1st")]
        assert only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_the_drop_a_copy_s_own_conference_made_is_the_one_that_counts(self):
        """C2 / F1: a Minor dropped in the other Conference says nothing about
        this Conference's pure free-agent claim."""
        led = [move("drop", "s1", team="t2", seq=50, contract="Minor")]
        assert only(build([copy("s1", "FA", team="t1", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_a_later_drop_in_the_other_conference_does_not_hide_a_true_match(self):
        """F1, the reverse: the other Conference's later drop must not decide."""
        led = [move("drop", "s1", team="t1", seq=40, contract="Minor"),
               move("drop", "s1", team="t2", seq=60, contract="1st")]
        out = only(build([copy("s1", "FA", team="t1", method="claim")], fx=["s1"], ledger=led),
                   cm.LIST_MINOR)
        assert out["team_key"].tolist() == ["t1"]

    def test_two_drops_at_one_stamp_are_ordered_by_event_seq(self):
        stamp = pd.Timestamp("2026-10-01")
        led = [move("drop", "s1", seq=41, contract="1st") | {"event_date": stamp},
               move("drop", "s1", seq=40, contract="Minor") | {"event_date": stamp}]
        assert only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty
        led = [move("drop", "s1", seq=41, contract="Minor") | {"event_date": stamp},
               move("drop", "s1", seq=40, contract="1st") | {"event_date": stamp}]
        assert len(only(build([copy("s1", "FA", method="claim")], fx=["s1"], ledger=led),
                        cm.LIST_MINOR)) == 1

    def test_a_traded_startup_draftee_on_first_is_still_filed_under_its_new_team(self):
        """F2 / C3: a trade passes the copy on with its contract."""
        led = [move("startup_draft", "s1", team="t1", seq=10)]
        out = only(build([copy("s1", "1st", team="t1", method="trade")], fx=["s1"], ledger=led),
                   cm.LIST_MINOR)
        assert out[["team_key", "move_to"]].iloc[0].tolist() == ["t1", "Minor"]

    def test_a_trade_between_two_teams_of_one_conference_is_followed_back(self):
        """A copy is one player in one Conference, not one team: t1 and t3 are both
        in Conference A, so the draft on t1 is what t3's traded copy came from."""
        led = [move("startup_draft", "s1", team="t1", seq=10)]
        out = only(build([copy("s1", "1st", team="t3", method="trade")], fx=["s1"], ledger=led),
                   cm.LIST_MINOR)
        assert out[["team_key", "move_to"]].iloc[0].tolist() == ["t3", "Minor"]

    def test_a_traded_dropped_minor_claim_is_followed_back_to_its_drop(self):
        led = [move("drop", "s1", seq=5, contract="Minor"), move("claim", "s1", seq=10)]
        out = only(build([copy("s1", "FA", method="trade")], fx=["s1"], ledger=led), cm.LIST_MINOR)
        assert out["move_to"].tolist() == ["Minor"]

    def test_a_traded_pure_free_agent_claim_stays_unfiled(self):
        led = [move("claim", "s1", seq=10)]
        assert only(build([copy("s1", "FA", method="trade")], fx=["s1"], ledger=led),
                    cm.LIST_MINOR).empty

    def test_a_trade_with_no_earlier_move_is_not_filed(self):
        assert only(build([copy("s1", "1st", method="trade")], fx=["s1"]), cm.LIST_MINOR).empty

    def test_a_copy_drafted_in_one_season_and_traded_in_the_next_is_still_listed(self):
        """#553: the March 1 reset does not touch a copy that stays on rosters. The
        trade that opens its stint is in 2027-28, the draft that brought it on is
        in 2026-27, and the copy is followed back across the boundary."""
        led = [move("startup_draft", "s1", team="t1", seq=10, contract="1st"),
               move("trade", "s1", team="t3", seq=200, contract="1st", season=NEXT)]
        out = only(build([copy("s1", "1st", team="t3", method=None, season=NEXT)],
                         fx=["s1"], ledger=led), cm.LIST_MINOR)
        assert out[["team_key", "move_to"]].iloc[0].tolist() == ["t3", "Minor"]

    def test_a_minor_dropped_in_one_season_and_claimed_in_the_next_is_not_listed(self):
        """A drop before March 1 resets the contract: the claim is a plain free agent."""
        led = [move("drop", "s1", seq=50, contract="Minor"),
               move("claim", "s1", seq=200, contract="FA", season=NEXT)]
        assert only(build([copy("s1", "FA", method=None, season=NEXT)],
                          fx=["s1"], ledger=led), cm.LIST_MINOR).empty

    def test_a_dropped_minor_claimed_in_one_season_and_traded_in_the_next_is_listed(self):
        led = [move("drop", "s1", seq=5, contract="Minor"),
               move("claim", "s1", seq=10, contract="FA"),
               move("trade", "s1", team="t3", seq=200, contract="FA", season=NEXT)]
        out = only(build([copy("s1", "FA", team="t3", method=None, season=NEXT)],
                         fx=["s1"], ledger=led), cm.LIST_MINOR)
        assert out["move_to"].tolist() == ["Minor"]

    def test_a_copy_claimed_as_a_free_agent_after_the_boundary_and_traded_follows_the_new_claim(self):
        """Drafted in 2026-27, dropped on Minor, claimed in 2027-28 as a plain free
        agent and then traded: the latest claim brought it on, and no drop of its
        own season was a Minor."""
        led = [move("startup_draft", "s1", team="t1", seq=10),
               move("drop", "s1", team="t1", seq=50, contract="Minor"),
               move("claim", "s1", team="t1", seq=200, contract="FA", season=NEXT),
               move("trade", "s1", team="t3", seq=300, contract="FA", season=NEXT)]
        assert only(build([copy("s1", "FA", team="t3", method=None, season=NEXT)],
                          fx=["s1"], ledger=led), cm.LIST_MINOR).empty

    def test_a_copy_with_no_open_stint_is_not_filed(self):
        assert only(build([copy("s1", "1st", method=None)], fx=["s1"]), cm.LIST_MINOR).empty

    @pytest.mark.parametrize("label", ["Minor", "1st"])
    def test_a_drafted_copy_claimed_again_on_fa_after_the_ledger_stopped_is_left_out(self, label):
        """#961 F1: drafted, dropped on 1st and claimed back on FA after the
        ledger's last move; its open stint still reads as the draft."""
        led = [move("startup_draft", "s1", seq=10, contract=label)]
        out = build([copy("s1", "FA", method=None)], fx=["s1"], ledger=led)
        assert only(out, cm.LIST_MINOR).empty
        assert out.attrs["ledger_behind"] == 1

    def test_the_same_copy_is_listed_when_the_ledger_agrees_it_is_on_fa(self):
        led = [move("startup_draft", "s1", seq=10, contract="FA")]
        out = build([copy("s1", "FA", method=None)], fx=["s1"], ledger=led)
        assert only(out, cm.LIST_MINOR)["move_to"].tolist() == ["Minor"]
        assert out.attrs["ledger_behind"] == 0

    def test_a_copy_on_first_is_still_listed_when_its_draft_stint_says_minor(self):
        led = [move("startup_draft", "s1", seq=10, contract="Minor")]
        out = build([copy("s1", "1st", method=None)], fx=["s1"], ledger=led)
        assert only(out, cm.LIST_MINOR)["move_to"].tolist() == ["Minor"]
        assert out.attrs["ledger_behind"] == 0

    def test_a_stint_with_no_label_is_not_called_behind(self):
        led = [move("startup_draft", "s1", seq=10, contract=pd.NA)]
        out = build([copy("s1", "FA", method=None)], fx=["s1"], ledger=led)
        assert only(out, cm.LIST_MINOR)["move_to"].tolist() == ["Minor"]
        assert out.attrs["ledger_behind"] == 0

    def test_the_count_is_zero_for_an_empty_ledger_and_an_empty_roster(self):
        assert build([copy("s1", "FA", method=None)], fx=["s1"]).attrs["ledger_behind"] == 0
        empty = cm.build_lists(pd.DataFrame(columns=list(copy("s1", "FA"))), TEAMS, PLAYERS,
                               fantrax(), nflverse(), drops(), DAY, RESIGN, RESIGN, FINAL)
        assert empty.attrs["ledger_behind"] == 0

    def test_an_ineligible_draft_pick_on_first_is_correct(self):
        assert only(build([copy("s1", "1st")], fx=["s2"], nv=[("g1", 40)]), cm.LIST_MINOR).empty

    def test_an_eligible_player_already_on_minor_is_correct(self):
        assert only(build([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 3)]), cm.LIST_MINOR).empty


class TestExpiringAndDecision:
    ROWS = [copy("s1", "X"), copy("s2", "6th"), copy("s3", "Tag"), copy("s4", "2nd"),
            copy("s5", "FA"), copy("s6", "1st")]

    def test_expiring_holds_x_6th_and_tag_only(self):
        out = only(build(self.ROWS, day=date(2026, 12, 30)), cm.LIST_EXPIRING)
        assert sorted(out["contract_now"]) == ["6th", "Tag", "X"]
        assert dict(zip(out["contract_now"], out["move_to"])) == {
            "X": "Tag or expire", "6th": "Tag or expire", "Tag": "Expire"}

    def test_decision_holds_2nd_and_fa_only(self):
        out = only(build(self.ROWS), cm.LIST_DECISION)
        assert sorted(out["contract_now"]) == ["2nd", "FA"]

    def test_a_kept_fa_becomes_x_and_an_unkept_one_returns_at_season_s_end(self):
        out = only(build([copy("s5", "FA")]), cm.LIST_DECISION)
        assert out["move_to"].tolist() == ["Keep (X next season), or let go at season's end"]
        assert out["reason"].tolist() == [
            "FA pickup: keep it by the re-sign deadline, or it returns to the pool at season's end"]

    def test_a_second_year_row_reads_re_sign_or_keep(self):
        out = only(build([copy("s4", "2nd")]), cm.LIST_DECISION)
        assert out["move_to"].tolist() == ["Re-sign, or keep to year 3"]

    def test_a_first_year_player_is_on_no_list(self):
        out = build([copy("s6", "1st")], fx=["s9"], nv=[("g6", 90)], day=date(2026, 12, 30))
        assert out.empty

    def test_every_rostered_copy_gets_a_row_one_per_conference(self):
        out = only(build([copy("s5", "FA", team="t1"), copy("s5", "FA", team="t2")]), cm.LIST_DECISION)
        assert sorted(out["conference"]) == ["A", "B"]


class TestStatusWindows:
    @pytest.mark.parametrize("day,expected", [
        (date(2026, 11, 12), cm.DUE_SOON),     # 7 days before
        (date(2026, 11, 18), cm.DUE_SOON),
        (date(2026, 11, 19), cm.DUE_SOON),     # the deadline day
        (date(2026, 11, 20), cm.DUE_NOW),      # after it
        (date(2026, 11, 11), None),            # 8 days before: not yet
    ])
    def test_status_against_the_resign_deadline(self, day, expected):
        assert cm.status_for(day, RESIGN) == expected

    def test_a_decision_row_is_absent_before_the_window(self):
        assert build([copy("s5", "FA")], day=date(2026, 11, 1)).empty

    def test_the_deadline_day_has_decision_rows(self):
        out = build([copy("s5", "FA"), copy("s4", "2nd")], day=RESIGN)
        assert sorted(out["contract_now"]) == ["2nd", "FA"]
        assert set(out["status"]) == {cm.DUE_SOON}

    @pytest.mark.parametrize("day", [date(2026, 11, 20), date(2026, 12, 25), date(2027, 3, 1)])
    def test_the_day_after_the_deadline_has_no_decision_row(self, day):
        assert only(build([copy("s5", "FA"), copy("s4", "2nd")], day=day), cm.LIST_DECISION).empty

    def test_the_other_two_lists_are_the_same_on_the_deadline_day_and_the_day_after(self):
        rows = [copy("s1", "Minor"), copy("s2", "X"), copy("s5", "FA")]
        for day, status in ((RESIGN, cm.DUE_SOON), (date(2026, 11, 20), cm.DUE_NOW)):
            out = build(rows, fx=["s9"], day=day, final=RESIGN)
            assert only(out, cm.LIST_MINOR)["status"].tolist() == [cm.DUE_NOW]
            assert only(out, cm.LIST_EXPIRING)["status"].tolist() == [status]
            assert len(only(out, cm.LIST_DECISION)) == (1 if day == RESIGN else 0)

    def test_status_for_still_answers_due_now_after_a_deadline_for_the_expiring_list(self):
        assert cm.status_for(date(2026, 11, 20), RESIGN) == cm.DUE_NOW

    def test_expiring_is_absent_until_a_week_before_the_final_period(self):
        assert only(build([copy("s1", "X")], day=date(2026, 11, 14)), cm.LIST_EXPIRING).empty
        out = only(build([copy("s1", "X")], day=date(2026, 12, 29)), cm.LIST_EXPIRING)
        assert out["status"].tolist() == [cm.DUE_SOON]

    def test_expiring_is_due_now_after_the_final_period(self):
        out = only(build([copy("s1", "Tag")], day=date(2027, 1, 5)), cm.LIST_EXPIRING)
        assert out["status"].tolist() == [cm.DUE_NOW]


class TestEmptyAndShape:
    def test_an_empty_roster_gives_an_empty_frame_with_every_column(self):
        out = cm.build_lists(pd.DataFrame(columns=list(copy("s1", "FA"))), TEAMS, PLAYERS,
                             fantrax(), nflverse(), drops(), DAY, RESIGN, RESIGN, FINAL)
        assert out.empty and list(out.columns) == cm.COLUMNS

    def test_the_columns_are_in_the_published_order_and_typed(self):
        out = build([copy("s5", "FA")])
        assert list(out.columns) == cm.COLUMNS
        assert str(out["nfl_games"].dtype) == "Int64" and str(out["salary"].dtype) == "float64"

    def test_the_grain_is_unique(self):
        out = build([copy("s1", "Minor"), copy("s5", "FA"), copy("s4", "2nd")], fx=["s2"],
                    nv=[("g1", 30)])
        assert not out.duplicated(cm.KEY).any()

    def test_a_player_with_no_dimension_row_falls_back_to_the_scorer_id(self):
        row = copy("s5", "FA")
        row["gsis_id"] = None
        out = cm.build_lists(pd.DataFrame([row]), TEAMS, PLAYERS, pd.DataFrame(), nflverse(),
                             drops(), DAY, RESIGN, RESIGN, FINAL)
        assert out["player_name"].tolist() == ["s5"]


class TestReviewCheck:
    def run(self, rows, fx, nv=(), ledger=()):
        import etl_checks
        found = etl_checks.minor_contract_findings(
            pd.DataFrame(rows), TEAMS, PLAYERS, fantrax(*fx), nflverse(*nv), opened_by(rows, ledger))
        assert len(found) == len({k for k, _ in found}), "a finding key repeats"
        return dict(found)

    def test_it_files_both_directions_due_now(self):
        got = self.run([copy("s1", "Minor"), copy("s2", "1st")], fx=["s2"], nv=[("g1", 30)])
        assert set(got) == {"t1|s1|1st", "t1|s2|Minor"}
        assert "nflverse counts 30 games" in got["t1|s1|1st"]

    def test_the_19_and_20_game_heads_up_is_not_a_finding(self):
        assert self.run([copy("s1", "Minor")], fx=["s1"], nv=[("g1", 20)]) == {}

    def test_a_pure_free_agent_claim_on_fa_is_not_a_finding(self):
        assert self.run([copy("s1", "FA", method="claim")], fx=["s1"]) == {}

    def test_a_finding_names_the_scorer_and_team_never_a_player(self):
        got = self.run([copy("s1", "Minor")], fx=["s2"])
        assert "Player" not in "".join(got.values())

    def test_no_fantrax_capture_is_not_compared(self):
        import etl_checks
        with pytest.raises(etl_checks.NotComparable):
            self.run([copy("s1", "Minor")], fx=[])

    def test_it_is_a_review_check_on_the_current_roster(self):
        import etl_checks
        dc = next(d for d in etl_checks.DOMAIN_CHECKS if d.name == "minor_contract")
        assert (dc.tier, dc.table) == ("review", "fact_fantasy_teams")

    def test_a_store_without_nflverse_s_table_still_runs(self):
        import etl_checks
        dc = next(d for d in etl_checks.DOMAIN_CHECKS if d.name == "minor_contract")
        frames = {"fact_fantasy_teams": pd.DataFrame([copy("s1", "Minor")]), "dim_fantasy_teams": TEAMS,
                  "dim_nfl_players": PLAYERS, "fact_minor_eligibility": fantrax("s2"),
                  "fact_roster_transactions": drops(),
                  "dim_fantrax_crosswalk": CROSSWALK}

        def load(name):
            if name not in frames:
                raise etl_checks.TableNotFound(name)
            return frames[name]
        assert [k for k, _ in dc.fn(load)] == ["t1|s1|1st"]


class TestTheStep:
    """02k writes only from a healthy Roster State (ADR-0008 decision 6, amended)."""

    @pytest.fixture
    def step(self, monkeypatch):
        import importlib
        import etl_helpers
        mod = importlib.import_module("02k_fact_contract_move")
        writes = []
        monkeypatch.setattr(etl_helpers, "write_table", lambda *a, **k: writes.append(a) or 0)
        mod.writes = writes
        return mod, monkeypatch, etl_helpers

    def test_an_empty_roster_raises_and_writes_nothing(self, step):
        mod, mp, etl = step
        mp.setattr(etl, "read_table", lambda name: pd.DataFrame())
        with pytest.raises(RuntimeError, match="no rows"):
            mod.main()
        assert mod.writes == []

    def test_an_empty_eligibility_capture_raises_and_writes_nothing(self, step):
        """S1 / C1: an empty Fantrax capture would file every Minor as past 20 games."""
        mod, mp, etl = step
        frames = {"fact_fantasy_teams": pd.DataFrame([copy("s1", "Minor")]), "dim_fantasy_teams": TEAMS,
                  "dim_nfl_players": PLAYERS, "fact_minor_eligibility": fantrax(),
                  "fact_roster_transactions": drops()}
        mp.setattr(etl, "read_table", lambda name: frames[name])
        mp.setattr(etl, "table_exists", lambda name: False)
        mp.setattr(etl, "league_date", lambda: DAY)
        with pytest.raises(RuntimeError, match="fact_minor_eligibility holds no rows"):
            mod.main()
        assert mod.writes == []

    def test_a_missing_eligibility_table_raises_and_writes_nothing(self, step):
        mod, mp, etl = step

        def read(name):
            if name == "fact_minor_eligibility":
                raise etl.TableNotFound(name)
            return pd.DataFrame([copy("s1", "Minor")])
        mp.setattr(etl, "read_table", read)
        with pytest.raises(RuntimeError, match="fact_minor_eligibility is missing"):
            mod.main()
        assert mod.writes == []

    def test_a_missing_roster_raises_and_writes_nothing(self, step):
        mod, mp, etl = step

        def read(name):
            raise etl.TableNotFound(name)
        mp.setattr(etl, "read_table", read)
        with pytest.raises(RuntimeError, match="missing"):
            mod.main()
        assert mod.writes == []

    def test_a_healthy_roster_with_nothing_due_writes_an_empty_list(self, step):
        mod, mp, etl = step
        frames = {"fact_fantasy_teams": pd.DataFrame([copy("s6", "1st")]), "dim_fantasy_teams": TEAMS,
                  "dim_nfl_players": PLAYERS, "fact_minor_eligibility": fantrax("s9"),
                  "fact_roster_transactions": drops(), "dim_fantrax_crosswalk": CROSSWALK,
                  "dim_choice_window": window(), "dim_scoring_period": calendar()}
        mp.setattr(etl, "read_table", lambda name: frames[name])
        mp.setattr(etl, "table_exists", lambda name: False)
        mp.setattr(etl, "league_date", lambda: DAY)
        assert mod.main() == 0
        assert len(mod.writes) == 1 and mod.writes[0][0] == "fact_contract_move"
        assert mod.writes[0][1].empty

    @pytest.mark.parametrize("missing", ["dim_choice_window", "dim_scoring_period"])
    def test_a_missing_date_table_raises_and_writes_nothing(self, step, missing):
        mod, mp, etl = step
        frames = {"fact_fantasy_teams": pd.DataFrame([copy("s5", "FA")]), "dim_fantasy_teams": TEAMS,
                  "dim_nfl_players": PLAYERS, "fact_minor_eligibility": fantrax("s9"),
                  "fact_roster_transactions": drops(), "dim_fantrax_crosswalk": CROSSWALK,
                  "dim_choice_window": window(("2026-2027", "resign", "2026-11-20 03:00")),
                  "dim_scoring_period": calendar(("2026-2027", 17, "2027-01-07"))}

        def read(name):
            if name == missing:
                raise etl.TableNotFound(name)
            return frames[name]
        mp.setattr(etl, "read_table", read)
        mp.setattr(etl, "table_exists", lambda name: False)
        mp.setattr(etl, "league_date", lambda: DAY)
        with pytest.raises(RuntimeError, match=f"{missing} is missing"):
            mod.main()
        assert mod.writes == []

    def test_the_step_takes_the_dates_from_the_published_tables(self, step):
        mod, mp, etl = step
        frames = {"fact_fantasy_teams": pd.DataFrame([copy("s5", "FA"), copy("s4", "2nd")]),
                  "dim_fantasy_teams": TEAMS, "dim_nfl_players": PLAYERS,
                  "fact_minor_eligibility": fantrax("s9"), "fact_roster_transactions": drops(),
                  "dim_fantrax_crosswalk": CROSSWALK,
                  "dim_choice_window": window(("2026-2027", "resign", "2026-11-20 03:00"),
                                              ("2026-2027", "fa_keep", "2026-11-27 12:00")),
                  "dim_scoring_period": calendar(("2026-2027", 17, "2027-01-07"))}
        mp.setattr(etl, "read_table", lambda name: frames[name])
        mp.setattr(etl, "table_exists", lambda name: False)
        mp.setattr(etl, "league_date", lambda: date(2026, 11, 24))
        assert mod.main() == 0
        out = mod.writes[0][1]
        assert out["contract_now"].tolist() == ["FA"] and out["status"].tolist() == [cm.DUE_SOON]


class TestTheShrinkFlag:
    def test_exactly_two_tables_are_exempt_from_the_shrink_gate(self):
        import etl_checks
        flagged = [n for n, e in etl_checks.load_registry().items() if e.get("shrinks_by_design")]
        assert sorted(flagged) == ["dim_choice_window", "fact_contract_move"]


def window(*rows):
    """dim_choice_window rows: (season_id, choice_kind, deadline_at as UTC text)."""
    return pd.DataFrame([{"season_id": s, "choice_kind": k, "deadline_at": pd.Timestamp(d, tz="UTC"),
                          "final_at": pd.Timestamp(d, tz="UTC") + pd.Timedelta(days=1)}
                         for s, k, d in rows], columns=["season_id", "choice_kind", "deadline_at", "final_at"])


def calendar(*rows):
    """dim_scoring_period rows: (season_id, period, end_date)."""
    return pd.DataFrame([{"season_id": s, "period": p, "end_date": pd.Timestamp(e)} for s, p, e in rows],
                        columns=["season_id", "period", "end_date"])


class TestPublishedDates:
    SEASON = "2026-2027"

    def test_the_deadline_day_is_the_eastern_day(self):
        got = cm.choice_days(window((self.SEASON, "resign", "2026-11-20 03:00")), self.SEASON)
        assert got == {"resign": date(2026, 11, 19)}

    def test_a_kind_with_no_row_is_not_set_and_another_season_does_not_count(self):
        got = cm.choice_days(window((self.SEASON, "resign", "2026-11-19 12:00"),
                                    (NEXT, "fa_keep", "2027-11-18 12:00")), self.SEASON)
        assert set(got) == {"resign"}

    def test_an_empty_window_table_sets_nothing(self):
        empty_window = pd.DataFrame(columns=["season_id", "choice_kind", "deadline_at", "final_at"])
        assert cm.choice_days(empty_window, self.SEASON) == {}

    def test_the_two_kinds_open_and_close_on_their_own_days(self):
        rows = [copy("s4", "2nd"), copy("s5", "FA")]
        resign, keep = date(2026, 11, 19), date(2026, 11, 26)
        on = lambda day: only(build(rows, day=day, resign=resign, fa_keep=keep), cm.LIST_DECISION)
        assert on(date(2026, 11, 14))["contract_now"].tolist() == ["2nd"]
        assert sorted(on(date(2026, 11, 19))["contract_now"]) == ["2nd", "FA"]
        assert on(date(2026, 11, 20))["contract_now"].tolist() == ["FA"]
        assert on(date(2026, 11, 27)).empty

    def test_a_kind_with_no_deadline_lists_nothing_for_that_kind(self):
        rows = [copy("s4", "2nd"), copy("s5", "FA")]
        out = only(build(rows, resign=None), cm.LIST_DECISION)
        assert out["contract_now"].tolist() == ["FA"]
        assert only(build(rows, fa_keep=None), cm.LIST_DECISION)["contract_now"].tolist() == ["2nd"]

    def test_the_last_day_is_the_end_date_of_the_seasons_last_period(self):
        periods = calendar((self.SEASON, 1, "2026-09-16"), (self.SEASON, 17, "2027-01-07"),
                           (self.SEASON, 16, "2026-12-31"), (NEXT, 1, "2027-09-15"))
        assert cm.season_last_day(periods, self.SEASON) == date(2027, 1, 7)

    def test_a_season_with_no_calendar_row_lists_nothing_as_expiring(self):
        empty_calendar = pd.DataFrame(columns=["season_id", "period", "end_date"])
        assert cm.season_last_day(empty_calendar, self.SEASON) is None
        assert only(build([copy("s1", "X")], day=date(2027, 3, 1), final=None), cm.LIST_EXPIRING).empty

    def test_an_x_copy_of_the_next_season_in_march_is_not_listed(self):
        last = cm.season_last_day(calendar((NEXT, 1, "2027-09-15"), (NEXT, 17, "2028-01-06")), NEXT)
        out = build([copy("s1", "X", season=NEXT)], day=date(2027, 3, 1), final=last)
        assert only(out, cm.LIST_EXPIRING).empty
