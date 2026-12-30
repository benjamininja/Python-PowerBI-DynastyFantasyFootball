"""Per-Chain publish gating in scripts/run_pipeline.py (#115, ADR-0008
amendment decision 3).

plan_publish is pure (fake step results + gate results in). commit_data runs
against a throwaway git repo on `main` with push=False, so the restore/stage
path is exercised without touching the real repo or any remote. The
registry-consistency tests pin the step table to docs/data_model.yml.
"""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

import etl_checks as ec
import etl_helpers
import run_pipeline as rp
from conftest import git

STEPS = [
    {"name": "s_core", "chain": "fantrax_core"},
    {"name": "s_core2", "chain": "fantrax_core"},
    {"name": "s_rookie", "chain": "rookie"},
    {"name": "s_dyn", "chain": "dynasty_profile"},
]
CHAINS = {"fantrax_core": ["fa", "fb"], "rookie": ["ra"], "dynasty_profile": ["da"]}


def _r(name, status="ok"):
    return {"name": name, "status": status, "detail": ""}


def _gate(table, chain, ok=True, tier="gate"):
    return ec.Result("grain", table, chain, tier, ok, "" if ok else "boom")


class TestPlanPublish:
    def test_all_pass(self):
        plan = rp.plan_publish(STEPS, [_r("s_core"), _r("s_rookie")], [], CHAINS)
        assert plan["passed"] == ["fantrax_core", "rookie"]
        assert plan["publish"] == ["fa", "fb", "ra"] and plan["restore"] == []

    def test_chain_not_run_is_not_judged(self):
        plan = rp.plan_publish(STEPS, [_r("s_rookie")], [_gate("da", "dynasty_profile", ok=False)], CHAINS)
        assert plan["passed"] == ["rookie"] and plan["failed"] == {}
        assert "da" not in plan["restore"]

    def test_failed_step_holds_only_its_chain(self):
        plan = rp.plan_publish(STEPS, [_r("s_core", "failed"), _r("s_core2", "skipped"),
                                       _r("s_rookie")], [], CHAINS)
        assert plan["passed"] == ["rookie"]
        assert plan["failed"] == {"fantrax_core": ["step s_core failed", "step s_core2 skipped"]}
        assert plan["publish"] == ["ra"] and plan["restore"] == ["fa", "fb"]

    def test_gate_failure_holds_chain(self):
        plan = rp.plan_publish(STEPS, [_r("s_core"), _r("s_rookie")],
                               [_gate("fb", "fantrax_core", ok=False), _gate("ra", "rookie")], CHAINS)
        assert plan["failed"] == {"fantrax_core": ["grain fb: boom"]}
        assert plan["publish"] == ["ra"]

    def test_review_finding_does_not_block(self):
        plan = rp.plan_publish(STEPS, [_r("s_rookie")], [_gate("ra", "rookie", ok=False, tier="review")], CHAINS)
        assert plan["passed"] == ["rookie"]

    def test_dry_run_counts_as_ran(self):
        plan = rp.plan_publish(STEPS, [_r("s_dyn", "dry-run")], [], CHAINS)
        assert plan["passed"] == ["dynasty_profile"]


LINE = "Fantrax reports season 2027-2028, the league day is in 2026-2027, so fantrax_core publishes nothing"


class TestHoldSeason:
    """The season hold (ADR-0024, decision 10): fantrax_core publishes nothing,
    the other Chains publish, and nothing of it is a failure."""

    def plan(self, results, gates=()):
        return rp.plan_publish(STEPS, results, list(gates), CHAINS)

    def test_a_passing_chain_is_put_back_and_the_others_publish(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")])
        assert rp.hold_season(plan, CHAINS, LINE) is True
        assert plan["failed"] == {}
        assert plan["held"] == {"fantrax_core": [LINE]}
        assert plan["passed"] == ["rookie"]
        assert plan["publish"] == ["ra"] and plan["restore"] == ["fa", "fb"]

    def test_it_puts_the_chain_back_with_hold_chain_and_moves_nothing_else(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")])
        plan["riders"] = ["fa"]
        plan["publish"] = sorted({*plan["publish"], "fa"})
        rp.hold_season(plan, CHAINS, LINE)
        assert "riders" not in plan and "fa" not in plan["publish"] and "fa" in plan["restore"]

    def test_a_gate_that_fails_is_part_of_the_hold_and_is_named(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")], [_gate("fb", "fantrax_core", ok=False)])
        assert plan["failed"] == {"fantrax_core": ["grain fb: boom"]}
        assert rp.hold_season(plan, CHAINS, LINE) is True
        assert plan["failed"] == {}
        assert plan["held"] == {"fantrax_core": [LINE, "grain fb: boom"]}
        assert plan["publish"] == ["ra"] and plan["restore"] == ["fa", "fb"]

    def test_a_step_that_fails_stays_a_failure(self):
        plan = self.plan([_r("s_core", "failed"), _r("s_core2", "skipped"), _r("s_rookie")])
        assert rp.hold_season(plan, CHAINS, LINE) is False
        assert plan["failed"] == {"fantrax_core": ["step s_core failed", "step s_core2 skipped",
                                                   f"season mismatch: {LINE}"]}
        assert "held" not in plan

    def test_a_failed_step_and_a_failed_gate_together_stay_a_failure(self):
        plan = self.plan([_r("s_core", "failed")], [_gate("fb", "fantrax_core", ok=False)])
        assert rp.hold_season(plan, CHAINS, LINE) is False
        assert "fantrax_core" in plan["failed"]

    def test_a_chain_that_did_not_run_is_not_held(self):
        plan = self.plan([_r("s_rookie")])
        assert rp.hold_season(plan, CHAINS, LINE) is False
        assert "held" not in plan and plan["publish"] == ["ra"]

    def test_another_chain_that_fails_stays_a_failure(self):
        plan = self.plan([_r("s_core"), _r("s_rookie", "failed")])
        rp.hold_season(plan, CHAINS, LINE)
        assert plan["failed"] == {"rookie": ["step s_rookie failed"]}
        assert plan["held"] == {"fantrax_core": [LINE]}
        assert plan["restore"] == ["fa", "fb", "ra"]

    def test_no_other_chain_is_held(self):
        plan = self.plan([_r("s_core"), _r("s_rookie"), _r("s_dyn")])
        rp.hold_season(plan, CHAINS, LINE)
        assert plan["passed"] == ["dynasty_profile", "rookie"]

    def test_the_summary_says_held_season_and_names_the_gate(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")], [_gate("fb", "fantrax_core", ok=False)])
        rp.hold_season(plan, CHAINS, LINE)
        text = "\n".join(rp.held_lines(plan))
        assert "🛑 fantrax_core: HELD: season — " in text and "grain fb" in text
        assert "held at HEAD" not in text

    def test_a_failed_chain_keeps_its_old_line(self):
        plan = self.plan([_r("s_rookie", "failed")])
        assert rp.held_lines(plan) == ["🛑 rookie: held at HEAD — step s_rookie failed"]

    def test_the_failure_cause_never_names_a_hold(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")], [_gate("fb", "fantrax_core", ok=False)])
        rp.hold_season(plan, CHAINS, LINE)
        assert rp.etl_run_log.failure_summary([_r("s_core")], plan, "committed") == "run exited non-zero"

    def test_the_close_day_steps_of_a_held_chain_are_not_done(self):
        plan = self.plan([_r("s_core"), _r("s_rookie")])
        rp.hold_season(plan, CHAINS, LINE)
        report = {"ran": ["s_core", "s_rookie"]}
        done = rp.close_steps_done(report, [_r("s_core"), _r("s_rookie")], STEPS, plan, "committed 1 file(s)")
        assert done == ["s_rookie"]


class TestSeasonNote:
    def test_a_hold_with_no_gate_is_a_plain_note(self):
        assert rp.season_note("fantrax_core", [LINE]) == "Chain fantrax_core held for the season"

    def test_a_gate_that_would_fail_comes_first_by_check_and_table_with_no_detail(self):
        text = rp.season_note("fantrax_core", [LINE, "coverage fact_fantasy_teams: 3 teams short",
                                               "grain fb: boom"])
        assert text == ("Gate coverage fact_fantasy_teams, grain fb would fail, "
                        "Chain fantrax_core held for the season")
        assert "; " not in text and "3 teams" not in text

    def test_the_note_is_a_note_of_the_run_not_a_cause_of_failure(self):
        error = "step s9 failed; Chain nflverse held; " + rp.season_note("fantrax_core", [LINE])
        causes, notes = rp.cause_parts(error)
        assert causes == ["step s9 failed", "Chain nflverse held"]
        assert notes == ["Chain fantrax_core held for the season"]
        assert rp.etl_run_log.held_chains(error) == ["nflverse"]
        assert rp.etl_run_log.season_held(error) == [("fantrax_core", [])]


def _write(repo, table, n):
    pd.DataFrame({"a": range(n)}).to_parquet(repo / "data" / f"{table}.parquet")


def _rows_at_head(repo, table):
    return ec.head_row_count(table, repo=repo)


class TestCommitData:
    def _seed(self, git_repo):
        for t in ("fa", "ra", "manual"):
            _write(git_repo, t, 5)
        (git_repo / "notes.txt").write_text("x")
        git(git_repo, "add", "-A")
        git(git_repo, "commit", "-q", "-m", "seed")

    def test_publishes_passing_restores_failed(self, git_repo):
        self._seed(git_repo)
        for t in ("fa", "ra", "manual"):     # every table refreshed on disk
            _write(git_repo, t, 9)
        _write(git_repo, "new_table", 3)     # a new, untracked passing-Chain table
        (git_repo / "notes.txt").write_text("y")
        line = rp.commit_data("OFFSEASON", "03", push=False, publish=["ra", "new_table"],
                              restore=["fa"], cwd=git_repo)
        assert line == "committed 1 file(s), push skipped (--no-push)"
        assert _rows_at_head(git_repo, "ra") == 9                  # published
        assert _rows_at_head(git_repo, "fa") == 5                  # held at HEAD...
        assert len(pd.read_parquet(git_repo / "data" / "fa.parquet")) == 5   # ...and restored
        assert _rows_at_head(git_repo, "manual") == 5              # manual: never staged
        assert _rows_at_head(git_repo, "new_table") is None        # untracked: left for a PR
        changed = git(git_repo, "show", "--name-only", "--format=", "HEAD").stdout.split()
        assert changed == ["data/ra.parquet"]

    def test_nothing_to_publish(self, git_repo):
        self._seed(git_repo)
        _write(git_repo, "fa", 9)
        line = rp.commit_data("OFFSEASON", "03", push=False, publish=[], restore=["fa"], cwd=git_repo)
        assert line == "no data changes — commit skipped"
        assert len(pd.read_parquet(git_repo / "data" / "fa.parquet")) == 5

    def test_not_on_main(self, git_repo):
        self._seed(git_repo)
        git(git_repo, "switch", "-q", "-c", "feature")
        _write(git_repo, "fa", 9)
        line = rp.commit_data("OFFSEASON", "03", push=False, publish=["fa"], restore=[], cwd=git_repo)
        assert line.startswith("commit skipped: on branch 'feature'")

    def test_non_allowlisted_staged_path_aborts(self, git_repo):
        self._seed(git_repo)
        _write(git_repo, "ra", 9)
        (git_repo / "notes.txt").write_text("y")
        git(git_repo, "add", "notes.txt")
        line = rp.commit_data("OFFSEASON", "03", push=False, publish=["ra"], restore=[], cwd=git_repo)
        assert line.startswith("ABORTED: non-allowlisted")
        assert _rows_at_head(git_repo, "ra") == 5


class TestRegistryConsistency:
    REG = ec.load_registry()
    CHAINS = ec.chain_tables(REG)

    def test_every_step_has_a_registry_chain(self):
        for profile in (None, "dynasty"):
            for s in rp.build_steps(profile):
                assert s.get("chain") in self.CHAINS, s["name"]

    def test_every_chain_has_a_step(self):
        steps = {s["chain"] for s in rp.build_steps("dynasty")}
        assert set(self.CHAINS) <= steps

    def test_every_parquet_is_registered(self):
        on_disk = {p.stem for p in (REPO / "data").glob("*.parquet")}
        assert on_disk <= set(self.REG), sorted(on_disk - set(self.REG))

    def test_no_table_registered_twice(self):
        # One entry per table = one `chain:` per table (load_registry would
        # silently keep the last duplicate, so read the raw list).
        import yaml
        names = [t["name"] for t in
                 yaml.safe_load(ec.MODEL_YML.read_text(encoding="utf-8"))["tables"]]
        assert len(names) == len(set(names))


class TestScoringStep:
    """04s is an in-season step of the Fantrax core Chain (#118)."""

    STEPS = rp.build_steps(None)

    def test_it_runs_in_season_only_after_roster_state(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("04s_scoring")]
        assert step["phases"] == {"INSEASON"}
        assert (step["chain"], step["needs"]) == ("fantrax_core", ["04r_roster_state"])
        # Sequential execution: the period dim, then Roster State, then scoring.
        assert names.index("04p_league_info") < names.index("04r_roster_state") \
            < names.index("04s_scoring")

    def test_its_tables_are_in_the_same_chain(self):
        reg = ec.load_registry()
        assert {reg[t]["chain"] for t in ("fact_period_scoring", "fact_matchup")} == {"fantrax_core"}


class TestDeadMoneyStep:
    """02f derives Dead Money from the ledger, in the Fantrax core Chain (#96)."""

    STEPS = rp.build_steps(None)

    def test_it_sits_between_the_ledger_and_the_roster(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("02f_dead_money")]
        ledger = self.STEPS[names.index("02d_ledger")]
        assert (step["chain"], step["needs"]) == ("fantrax_core", ["02d_ledger"])
        assert (step["phases"], step["group"]) == (ledger["phases"], ledger["group"])
        assert names.index("02d_ledger") < names.index("02f_dead_money") \
            < names.index("02e_derive")
        assert step["cmd"][-1].endswith("02f_fact_dead_money.py")

    def test_its_table_is_in_the_same_chain(self):
        assert ec.load_registry()["fact_dead_money"]["chain"] == "fantrax_core"


class TestMinorEligibilityStep:
    """02j is a daily step of the nflverse Chain, after what it reads (#538)."""

    STEPS = rp.build_steps(None)

    def test_it_follows_the_player_dim_and_the_periods(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("02j_minor_eligibility")]
        assert (step["chain"], step["group"]) == ("nflverse", "pre_season")
        assert step["needs"] == ["01e_dim_nfl_players", "04p_league_info"]
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert step["cadence"] == "daily"
        assert names.index("01e_dim_nfl_players") < names.index("02j_minor_eligibility")
        assert names.index("04p_league_info") < names.index("02j_minor_eligibility")
        assert step["cmd"][-1].endswith("02j_nflverse_minor_eligibility.py")

    def test_its_table_is_in_the_same_chain(self):
        assert ec.load_registry()["fact_nfl_minor_eligibility"]["chain"] == "nflverse"


class TestBaselineSteps:
    """01h and 02i run daily in a Chain of their own (#1125, ADR-0023)."""

    STEPS = rp.build_steps(None)
    TABLES = ["dim_scoring_category", "fact_scored_player_season", "fact_scored_season_stat"]

    def _step(self, name):
        return next(s for s in self.STEPS if s["name"] == name)

    def test_01h_follows_the_rules_and_runs_in_all_phases(self):
        step = self._step("01h_dim_scoring_category")
        assert (step["chain"], step["needs"]) == ("baseline", ["04p_league_info"])
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert step["cadence"] == "daily"
        assert step["cmd"][-1].endswith("01h_dim_scoring_category.ipynb")

    def test_02i_needs_the_players_the_rules_and_the_map_not_the_retired_crosswalk(self):
        step = self._step("02i_nflverse_scored_history")
        assert step["chain"] == "baseline"
        assert step["needs"] == ["01e_dim_nfl_players", "04p_league_info", "01h_dim_scoring_category"]
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert step["cmd"][-1].endswith("02i_nflverse_scored_history.py")
        assert "04z_crosswalk" not in step["needs"]
        assert "02i_nflverse_scored_history" not in rp.retired_steps(self.STEPS)
        assert "01h_dim_scoring_category" not in rp.retired_steps(self.STEPS)

    def test_the_list_orders_them_after_what_they_read(self):
        names = [s["name"] for s in self.STEPS]
        for after, before in (("04p_league_info", "01h_dim_scoring_category"),
                              ("01e_dim_nfl_players", "02i_nflverse_scored_history"),
                              ("01h_dim_scoring_category", "02i_nflverse_scored_history")):
            assert names.index(after) < names.index(before)

    def test_the_chain_is_these_three_steps_and_these_three_tables(self):
        assert {s["name"] for s in self.STEPS if s["chain"] == "baseline"} == {
            "01h_dim_scoring_category", "02i_nflverse_scored_history", "04q_period_points"}
        assert ec.chain_tables(ec.load_registry())["baseline"] == sorted(self.TABLES)

    def test_04q_is_a_shadow_in_the_baseline_chain_with_no_need_after_what_it_reads(self):
        step = self._step("04q_period_points")
        assert (step["chain"], step["needs"]) == ("baseline", [])
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert step["cadence"] == "daily"
        assert step["cmd"][-1].endswith("04q_period_points.py")
        names = [s["name"] for s in self.STEPS]
        for before in ("04r_roster_state", "04m_matchup_scores", "01h_dim_scoring_category",
                       "02i_nflverse_scored_history"):
            assert names.index(before) < names.index("04q_period_points")

    def test_a_failure_of_04q_holds_the_scored_history_alone(self):
        reg = ec.load_registry()
        chains = ec.chain_tables(reg)
        results = [_r(s["name"], "failed" if s["name"] == "04q_period_points" else "ok") for s in self.STEPS]
        plan = rp.plan_publish(self.STEPS, results, [], chains)
        assert list(plan["failed"]) == ["baseline"]
        assert sorted(plan["restore"]) == sorted(self.TABLES)
        assert set(plan["publish"]) == {t for c, ts in chains.items() if c != "baseline" for t in ts}

    def test_a_skipped_04q_never_holds_another_chain(self):
        assert not any("04q_period_points" in s["needs"] for s in self.STEPS)

    def test_a_failure_of_02i_holds_the_three_tables_and_no_other_chain(self):
        reg = ec.load_registry()
        chains = ec.chain_tables(reg)
        results = [_r(s["name"], "failed" if s["name"] == "02i_nflverse_scored_history" else "ok")
                   for s in self.STEPS]
        plan = rp.plan_publish(self.STEPS, results, [], chains)
        assert list(plan["failed"]) == ["baseline"]
        assert sorted(plan["restore"]) == sorted(self.TABLES)
        assert not set(plan["publish"]) & set(self.TABLES)
        assert "baseline" not in plan["passed"]
        other = {t for c, ts in chains.items() if c != "baseline" for t in ts}
        assert set(plan["publish"]) == other
        assert not other & set(plan["restore"])


class TestTeamCapStep:
    """02h publishes the cap table after what it reads, in the core Chain (#97)."""

    STEPS = rp.build_steps(None)

    def test_it_needs_the_roster_alone_and_follows_dead_money_in_the_list(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("02h_team_cap")]
        assert step["chain"] == "fantrax_core"
        assert step["needs"] == ["02e_derive"]
        assert names.index("02f_dead_money") < names.index("02h_team_cap")
        assert names.index("02e_derive") < names.index("02h_team_cap")
        assert step["cmd"][-1].endswith("02h_fact_team_cap.py")

    def test_the_roster_needs_the_saved_reply_of_04r_not_the_ledger(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("02e_derive")]
        assert (step["chain"], step["needs"]) == ("fantrax_core", ["04r_roster_state"])
        assert names.index("04r_roster_state") < names.index("02e_derive")

    def test_the_list_keeps_the_ledger_steps_before_the_roster_and_cap(self):
        """`needs` does not order a run, the list does: wherever the ledger steps
        run, 02e and 02h come after them (#926)."""
        names = [s["name"] for s in self.STEPS]
        order = ["02d_ledger", "02f_dead_money", "02e_derive", "02h_team_cap",
                 "02k_contract_moves"]
        assert [names.index(n) for n in order] == sorted(names.index(n) for n in order)

    def test_its_table_is_in_the_same_chain(self):
        assert ec.load_registry()["fact_team_cap"]["chain"] == "fantrax_core"


class TestTeamManifestStep:
    """01c writes dim_fantasy_teams in a Chain of its own (#614)."""

    STEPS = rp.build_steps(None)

    def _step(self):
        return next(s for s in self.STEPS if s["name"] == "01c_dim_fantasy_teams")

    def test_it_runs_in_all_three_phases_with_no_needs_in_its_own_chain(self):
        step = self._step()
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert (step["needs"], step["chain"], step["cadence"]) == ([], "team_manifest", "daily")
        assert step["cmd"][-1].endswith("01c_dim_fantasy_teams_seed.ipynb")
        assert {s["name"] for s in self.STEPS if s["chain"] == "team_manifest"} == {"01c_dim_fantasy_teams"}

    def test_it_is_in_every_profile(self):
        assert any(s["name"] == "01c_dim_fantasy_teams" for s in rp.build_steps("dynasty"))

    def test_the_table_carries_the_chain_line(self):
        assert ec.load_registry()["dim_fantasy_teams"]["chain"] == "team_manifest"
        assert ec.chain_tables(ec.load_registry())["team_manifest"] == ["dim_fantasy_teams"]

    def test_nothing_needs_it_and_it_runs_before_the_steps_that_read_its_table(self):
        names = [s["name"] for s in self.STEPS]
        assert all("01c_dim_fantasy_teams" not in s["needs"] for s in self.STEPS)
        for reader in ("02d_ledger", "02e_derive", "02h_team_cap", "02k_contract_moves",
                       "04p_league_info", "04r_roster_state", "04s_scoring"):
            assert names.index("01c_dim_fantasy_teams") < names.index(reader)

    def test_it_leaves_the_tracked_notebook_without_outputs(self):
        cmd = self._step()["cmd"]
        assert "--inplace" not in cmd
        assert cmd[cmd.index("--output-dir") + 1] == str(rp.OUT_DIR)
        assert rp.OUT_DIR.relative_to(REPO).as_posix() == "data/outputs"
        ignored = subprocess.run(["git", "check-ignore", "-q", "data/outputs/x.ipynb"], cwd=REPO)
        assert ignored.returncode == 0


class TestTeamManifestKeyFileFailure:
    """An unset or unreadable GOOGLE_SHEETS_KEY_FILE fails 01c's step, and only its Chain."""

    LINE = f"Sheets sign-in: {etl_helpers.SHEETS_KEY_ENV} is not set in .env."

    def _stub_notebook(self, folder):
        # The step runs 01c's own read-cell handler shape: SheetsAuthError -> SystemExit(line).
        import nbformat
        nb = nbformat.v4.new_notebook()
        nb.cells = [nbformat.v4.new_code_cell(f"raise SystemExit({self.LINE!r})")]
        path = folder / "stub_01c.ipynb"
        nbformat.write(nb, str(path))
        return path

    def test_the_step_fails_with_the_one_line_and_holds_only_its_chain(self, tmp_path, monkeypatch):
        stub = self._stub_notebook(tmp_path)
        step = {**next(s for s in rp.build_steps(None) if s["name"] == "01c_dim_fantasy_teams"),
                "cmd": [rp.sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute",
                        "--output-dir", str(tmp_path / "out"), "--output", stub.name, str(stub)]}
        other = {"name": "03b_walterfootball", "cmd": [rp.sys.executable, "-c", "pass"],
                 "phases": step["phases"], "needs": [], "chain": "rookie", "group": "rookie"}
        steps = [step, other]
        monkeypatch.delenv(etl_helpers.SHEETS_KEY_ENV, raising=False)
        results = rp.run_steps(steps, "OFFSEASON", None, dry_run=False)
        by_name = {r["name"]: r for r in results}
        assert by_name["01c_dim_fantasy_teams"]["status"] == "failed"
        assert self.LINE in by_name["01c_dim_fantasy_teams"]["detail"]
        assert by_name["03b_walterfootball"]["status"] == "ok"
        chains = {"team_manifest": ["dim_fantasy_teams"], "rookie": ["ra"]}
        plan = rp.plan_publish(steps, results, [], chains)
        assert plan["failed"] == {"team_manifest": ["step 01c_dim_fantasy_teams failed"]}
        assert plan["passed"] == ["rookie"]
        assert plan["restore"] == ["dim_fantasy_teams"] and plan["publish"] == ["ra"]

    def test_no_fantrax_core_step_is_skipped_by_it(self):
        failed = {"01c_dim_fantasy_teams": "failed"}
        for s in rp.build_steps(None):
            if s["chain"] == "fantrax_core":
                assert not any(failed.get(n) for n in s["needs"]), s["name"]


class TestFuturePicksStep:
    """04u reads the owner of every future pick, daily, in a Chain of its own (#394)."""

    STEPS = rp.build_steps(None)

    def _step(self):
        return next(s for s in self.STEPS if s["name"] == "04u_future_picks")

    def test_its_place_chain_and_cadence(self):
        step = self._step()
        assert step["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert (step["needs"], step["chain"], step["cadence"]) == ([], "future_picks", "daily")
        assert step["cmd"][-1].endswith("04u_fantrax_public_api.py")
        assert {s["name"] for s in self.STEPS if s["chain"] == "future_picks"} == {"04u_future_picks"}

    def test_it_is_in_every_profile_and_not_retired(self):
        assert any(s["name"] == "04u_future_picks" for s in rp.build_steps("dynasty"))
        assert "04u_future_picks" not in rp.retired_steps(self.STEPS)
        assert not rp.signs_in(self._step())

    def test_it_follows_the_calendar_and_the_team_list_it_reads_and_nothing_needs_it(self):
        names = [s["name"] for s in self.STEPS]
        assert all("04u_future_picks" not in s["needs"] for s in self.STEPS)
        for read in ("01c_dim_fantasy_teams", "01f_dim_season"):
            assert names.index(read) < names.index("04u_future_picks")

    def test_the_table_carries_the_chain_line_and_is_alone_in_it(self):
        assert ec.load_registry()["fact_draft_pick_future"]["chain"] == "future_picks"
        assert ec.chain_tables(ec.load_registry())["future_picks"] == ["fact_draft_pick_future"]

    def test_a_failing_step_holds_only_its_own_chain_and_every_other_verdict_stands(self):
        chains = ec.chain_tables(ec.load_registry())
        ok = [{"name": s["name"], "status": "ok"} for s in self.STEPS]
        base = rp.plan_publish(self.STEPS, ok, [], chains)
        assert "future_picks" in base["passed"] and base["failed"] == {}
        failing = [{**r, "status": "failed"} if r["name"] == "04u_future_picks" else r for r in ok]
        plan = rp.plan_publish(self.STEPS, failing, [], chains)
        assert plan["failed"] == {"future_picks": ["step 04u_future_picks failed"]}
        assert plan["passed"] == [c for c in base["passed"] if c != "future_picks"]
        assert plan["restore"] == ["fact_draft_pick_future"]
        assert plan["publish"] == [t for t in base["publish"] if t != "fact_draft_pick_future"]

    def test_a_held_core_chain_does_not_hold_it(self):
        chains = ec.chain_tables(ec.load_registry())
        results = [{"name": s["name"], "status": "failed" if s["name"] == "01f_dim_season" else "ok"}
                   for s in self.STEPS]
        plan = rp.plan_publish(self.STEPS, results, [], chains)
        assert "fantrax_core" in plan["failed"] and "future_picks" in plan["passed"]
        assert "fact_draft_pick_future" in plan["publish"]

    def test_a_step_that_exits_one_with_its_error_line_fails_and_holds_only_its_chain(self, tmp_path, monkeypatch):
        stub = tmp_path / "stub_04u.py"
        stub.write_text("import sys\nprint('[error] kind=season_missing count=1')\nsys.exit(1)\n", encoding="utf-8")
        step = {**self._step(), "cmd": [rp.sys.executable, str(stub)]}
        other = {"name": "03b_walterfootball", "cmd": [rp.sys.executable, "-c", "pass"],
                 "phases": step["phases"], "needs": [], "chain": "rookie", "group": "rookie"}
        steps = [step, other]
        results = rp.run_steps(steps, "OFFSEASON", None, dry_run=False)
        by_name = {r["name"]: r for r in results}
        assert by_name["04u_future_picks"]["status"] == "failed"
        assert by_name["03b_walterfootball"]["status"] == "ok"
        plan = rp.plan_publish(steps, results, [], {"future_picks": ["fact_draft_pick_future"], "rookie": ["ra"]})
        assert plan["failed"] == {"future_picks": ["step 04u_future_picks failed"]}
        assert plan["restore"] == ["fact_draft_pick_future"] and plan["publish"] == ["ra"]


class TestContractMoveStep:
    """02k publishes the commissioners' lists after the roster, in the core Chain (#545)."""

    STEPS = rp.build_steps(None)

    def test_it_needs_the_roster_alone_and_runs_after_the_ledger_steps(self):
        names = [s["name"] for s in self.STEPS]
        step = self.STEPS[names.index("02k_contract_moves")]
        assert (step["chain"], step["group"]) == ("fantrax_core", "regular_season")
        assert step["needs"] == ["02e_derive"]
        assert all(names.index(n) < names.index("02k_contract_moves") for n in step["needs"])
        assert step["cmd"][-1].endswith("02k_fact_contract_move.py")

    def test_it_is_not_retired_and_an_nflverse_failure_does_not_hold_it(self):
        steps = self.STEPS
        assert "02k_contract_moves" not in rp.retired_steps(steps)
        step = next(s for s in steps if s["name"] == "02k_contract_moves")
        chains = {s["name"]: s["chain"] for s in steps}
        assert all(chains[n] == "fantrax_core" for n in step["needs"])
        assert not any(chains[n] == "nflverse" for n in step["needs"])

    def test_its_table_is_in_the_same_chain_and_may_shrink_to_nothing(self):
        entry = ec.load_registry()["fact_contract_move"]
        assert entry["chain"] == "fantrax_core" and entry["shrinks_by_design"] is True

    def test_the_shrink_gate_lets_a_by_design_table_fall_to_zero(self):
        assert ec.check_shrink(0, 90) is not None
        assert ec.check_shrink(0, 90, by_design=True) is None
        assert ec.check_shrink(10, 90, by_design=True) is None


class TestSelectionNames:
    """--steps and --group are checked before anything runs (#978)."""

    def test_access_loads_alone_is_accepted(self):
        only, groups, errors, notes = rp.check_selection(rp.ACCESS_STEP, None, None)
        assert (only, groups, errors, notes) == ({rp.ACCESS_STEP}, None, [], [])

    def test_roster_shadow_alone_is_accepted_and_listed_among_the_known_names(self):
        only, groups, errors, notes = rp.check_selection(rp.SHADOW_STEP, None, "dynasty")
        assert (only, groups, errors, notes) == ({rp.SHADOW_STEP}, None, [], [])
        _, _, errors, _ = rp.check_selection("no_such_step", None, None)
        assert rp.SHADOW_STEP in errors[0]

    def test_spaces_around_a_name_are_dropped(self):
        first, second = [s["name"] for s in rp.build_steps(None)[:2]]
        only, groups, errors, _ = rp.check_selection(f" {first} , {second} ", " rookie ", None)
        assert only == {first, second} and groups == {"rookie"} and errors == []

    def test_an_unknown_step_lists_the_known_names(self):
        _, _, errors, _ = rp.check_selection("no_such_step", None, None)
        assert len(errors) == 1 and errors[0].startswith("--steps: unknown no_such_step; known: ")
        assert rp.ACCESS_STEP in errors[0]

    def test_an_unknown_group_lists_the_known_groups(self):
        _, _, errors, _ = rp.check_selection(None, "rookie,nope", None)
        assert errors == ["--group: unknown nope; known: injury, pre_season, regular_season, rookie"]

    @pytest.mark.parametrize("raw", ["", "a,", ",", "01e_dim_nfl_players,,x"])
    def test_an_empty_name_is_an_error(self, raw):
        _, _, errors, _ = rp.check_selection(raw, None, None)
        assert any(e.startswith("--steps: an empty name") for e in errors)

    def test_a_step_the_profile_leaves_out_is_a_note_not_an_error(self):
        name = next(s["name"] for s in rp.build_steps("dynasty")
                    if s["name"] not in {t["name"] for t in rp.build_steps(None)})
        only, _, errors, notes = rp.check_selection(name, None, None)
        assert only == {name} and errors == []
        assert notes == [f"{name} not built under --profile none, so not run"]

    def test_a_known_step_outside_the_phase_is_named_and_not_run(self, capsys):
        step = next(s for s in rp.build_steps(None) if s["phases"] == {"INSEASON"})
        results = rp.run_steps([step], "OFFSEASON", {step["name"]}, True)
        assert results == []
        assert f"[skip] {step['name']} (not in OFFSEASON)" in capsys.readouterr().out

    @pytest.fixture
    def nothing_runs(self, monkeypatch):
        def boom(*a, **k):
            pytest.fail("the run started")
        monkeypatch.setattr(rp, "resolve_storage_env", lambda *a, **k: "parquet")
        monkeypatch.setattr(rp, "open_fantrax_session", boom)
        monkeypatch.setattr(rp, "run_steps", boom)
        monkeypatch.setattr(rp, "run_access_loads", boom)
        monkeypatch.setattr(rp, "run_roster_shadow", boom)
        monkeypatch.setattr(rp.etl_run_log, "RunLog", boom)

    @pytest.mark.parametrize("argv", [["--steps", "no_such_step"], ["--group", "nope"],
                                      ["--steps", "01e_dim_nfl_players,,"], ["--steps", ""]])
    def test_a_bad_name_stops_the_run_with_exit_2_and_nothing_ran(self, nothing_runs, monkeypatch,
                                                                  argv, capsys):
        monkeypatch.setattr(sys, "argv", ["run_pipeline.py", *argv])
        assert rp.main() == 2
        assert "refused: " in capsys.readouterr().out


class TestTheRosterCaptureHook:
    """run_pipeline.run_roster_shadow (#551 brief 3): beside the access loads, in no
    Chain, so a failure holds no Chain."""

    SINCE = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)

    @pytest.fixture(autouse=True)
    def real(self, real_roster_shadow):
        pass

    def fake(self, stdout="", stderr="", code=0, raises=None):
        calls = []

        def runner(cmd, **kwargs):
            calls.append((cmd, kwargs))
            if raises:
                raise raises
            return subprocess.CompletedProcess(cmd, code, stdout, stderr)
        return runner, calls

    def test_it_passes_the_instant_the_run_began_and_keeps_only_the_marked_lines(self, capsys):
        runner, calls = self.fake(
            stdout="[shadow] roster_capture: wrote 6 row(s), 6 new: 6 on a roster, 0 on no roster by pool_status (none)"
                   ", 0 of them held from the capture before\nTraceback ZSECRET\n",
            stderr="boom ZSECRET")
        result = rp.run_roster_shadow(False, False, None, None, self.SINCE, run=runner)
        assert result == {"name": "roster_shadow", "status": "ok",
                          "detail": "[shadow] roster_capture: wrote 6 row(s), 6 new: 6 on a roster, 0 on no roster "
                                    "by pool_status (none), 0 of them held from the capture before"}
        assert "ZSECRET" not in capsys.readouterr().out
        cmd, kwargs = calls[0]
        assert cmd[-3].endswith("roster_shadow.py") and cmd[-2:] == ["--since", self.SINCE.isoformat()]
        assert kwargs["timeout"] == rp.SHADOW_TIMEOUT_S

    def test_a_failed_script_is_failed_with_its_marked_lines(self):
        runner, _ = self.fake(stdout="[shadow] stopped: roster reply: 1 team(s) of dim_fantasy_teams lacking, "
                                     "0 not in it; nothing written\n", code=1)
        result = rp.run_roster_shadow(False, False, None, None, self.SINCE, run=runner)
        assert result["status"] == "failed" and result["detail"].startswith("[shadow] stopped: roster reply")

    def test_a_script_that_dies_before_it_reports_names_the_failure_and_no_value(self):
        runner, _ = self.fake(stdout="Traceback ZSECRET", stderr="KeyError ZSECRET", code=2)
        result = rp.run_roster_shadow(False, False, None, None, self.SINCE, run=runner)
        assert result["status"] == "failed"
        assert "exit 2" in result["detail"] and "ZSECRET" not in result["detail"]

    def test_a_timeout_is_a_failure_that_names_it(self):
        runner, _ = self.fake(raises=subprocess.TimeoutExpired("x", 1))
        result = rp.run_roster_shadow(False, False, None, None, self.SINCE, run=runner)
        assert result["status"] == "failed" and "timed out" in result["detail"]

    def test_a_dry_run_prints_the_plan_and_starts_nothing(self, capsys):
        runner, calls = self.fake()
        assert rp.run_roster_shadow(True, False, None, None, self.SINCE, run=runner)["status"] == "dry-run"
        assert calls == [] and "[step] roster_shadow (no Chain)" in capsys.readouterr().out

    def test_no_commit_skips_it_and_starts_nothing(self):
        runner, calls = self.fake()
        assert rp.run_roster_shadow(False, True, None, None, self.SINCE, run=runner) is None and calls == []

    @pytest.mark.parametrize("only,groups,runs", [
        (None, None, True), ({"01c_dim_fantasy_teams"}, None, False), (None, {"rookie"}, False),
        ({"roster_shadow"}, None, True), ({"roster_shadow"}, {"rookie"}, True)])
    def test_it_runs_with_no_subset_or_when_steps_names_it(self, only, groups, runs):
        runner, calls = self.fake(stdout="[shadow] ok\n")
        result = rp.run_roster_shadow(False, False, only, groups, self.SINCE, run=runner)
        assert (result is not None) is runs and bool(calls) is runs

    def test_it_is_in_no_chain_and_not_in_the_step_table(self):
        assert "roster_shadow" not in {s["name"] for s in rp.build_steps("dynasty")}
        assert "roster_shadow" not in {s["name"] for s in rp.build_steps(None)}
