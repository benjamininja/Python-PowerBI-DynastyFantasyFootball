"""The generator's forms for the review queue's read and its decision rows (#787; ADR-0025
decisions 1, 3 and 6 and ADR-0026 decisions 2 and 10 point 1, as amended for #412). Every case
runs on the real registry, or a copy of it changed in one place, and reads the SQL as text; none
connects to a database. The policy tests are in test_migrations_apply.py."""
import copy
import re
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import generate_migrations as gm
from test_generate_migrations import table
from test_generate_migrations_app import refused

REAL = yaml.safe_load((REPO / "docs" / "data_model.yml").read_text(encoding="utf-8"))
RESOLVER = ("(SELECT shared.caller_is_app_admin()) OR "
            "(SELECT shared.caller_is_league_commissioner('football'))")
READS = {"review_fuzzy_matches": "shared.review_open_fuzzy_matches",
         "review_fantrax_crosswalk": "shared.review_open_fantrax_crosswalk",
         "review_dynasty_crosswalk": "shared.review_open_dynasty_crosswalk",
         "review_check": "shared.review_open_checks"}


@pytest.fixture(scope="module")
def model():
    return gm.desired_model(copy.deepcopy(REAL))


def real():
    return copy.deepcopy(REAL)


def without(reg, *names):
    for section in ("tables", "other_tables"):
        reg[section] = [t for t in reg[section] if t["name"] not in names]
    return reg


def without_views(reg, *names):
    reg["views"] = [v for v in reg["views"] if v["name"] not in names]
    return reg


REVIEW_VIEWS = (*(f.split(".")[1] for f in READS.values()), "review_refused")


class TestTheReads:
    def test_each_review_table_brings_its_read_of_every_registry_column_but_the_two_stamps(self, model):
        for name, function in READS.items():
            spec = model["tables"][f"ops.{name}"]
            shown = [c for c in spec["columns"] if c["name"] not in ("resolved_at", "resolution")]
            returns = ", ".join(f"{c['name']} {c['sql_type']}" for c in shown)
            sql = model["functions"][function]
            assert sql.startswith(f"CREATE FUNCTION {function}() RETURNS TABLE ({returns})\n"
                                  "LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''\n"), name
            assert f"    FROM ops.{name} r\n" in sql
            assert f"    WHERE r.resolved_at IS NULL AND ({RESOLVER})\n" in sql
            assert "resolution" not in sql.split("FROM")[0] and "resolved_at" not in sql.split("FROM")[0]

    def test_each_read_is_for_authenticated_alone_and_takes_no_argument(self):
        for function in READS.values():
            assert gm.FUNCTION_ACCESS[function] == ("()", ("authenticated",))
            assert function not in gm.REPLACEABLE_FUNCTIONS

    def test_each_view_reads_its_function_of_the_same_name_and_every_column_it_returns(self, model):
        for name, function in READS.items():
            view = model["views"][f"app.{function.split('.')[1]}"]
            assert view["reads"] == function
            returned = re.search(r"RETURNS TABLE \((.*)\)\n", model["functions"][function]).group(1)
            assert view["columns"] == [c.split()[0] for c in returned.split(", ")], name
            assert "WITH (security_invoker = true)" in view["sql"]
            assert view["grants"] == [{"role": "authenticated", "privileges": ["SELECT"]}]

    def test_a_column_added_to_a_review_table_changes_its_read_so_the_generator_refuses_the_change(self, model):
        reg = real()
        table(reg, "review_check")["columns"].append({"name": "note", "dtype": "str", "sql_type": "text"})
        changes = gm.diff(model, gm.desired_model(reg))
        assert "shared.review_open_checks: change of function body" in changes["refusals"]

    def test_no_read_returns_a_discord_id(self, model):
        for function in READS.values():
            assert "discord" not in model["functions"][function]

    def test_the_reads_and_the_league_check_come_only_with_the_role_table(self):
        reg = without_views(without(real(), "app_role", "review_decision"), "my_roles", *REVIEW_VIEWS)
        functions = gm.desired_model(reg)["functions"]
        assert gm.LEAGUE_COMMISSIONER_FUNCTION not in functions
        assert not [n for n in functions if n.startswith("shared.review_open_")]

    def test_a_review_table_left_out_takes_its_read_with_it(self):
        reg = without_views(without(real(), "review_check"), "review_open_checks")
        functions = gm.desired_model(reg)["functions"]
        assert "shared.review_open_checks" not in functions and "shared.review_open_fuzzy_matches" in functions


class TestTheLeagueCheck:
    def test_it_answers_whether_the_caller_holds_a_commissioner_row_of_the_league(self, model):
        sql = model["functions"][gm.LEAGUE_COMMISSIONER_FUNCTION]
        assert sql.startswith("CREATE FUNCTION shared.caller_is_league_commissioner(p_league_key text) "
                              "RETURNS boolean\nLANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''\n")
        assert "WHERE r.role = 'commissioner' AND r.league_key = p_league_key AND i.user_id = auth.uid()" in sql
        assert gm.FUNCTION_ACCESS[gm.LEAGUE_COMMISSIONER_FUNCTION] == ("(text)", ("authenticated",))

    def test_it_finds_the_caller_exactly_as_the_app_admin_check_does(self, model):
        def caller_join(name):
            return next(line.strip() for line in model["functions"][name].splitlines() if "auth.identities" in line)
        assert caller_join(gm.LEAGUE_COMMISSIONER_FUNCTION) == caller_join(gm.ADMIN_FUNCTION)

    def test_it_renders_before_the_reads_that_call_it(self, model):
        names = list(model["functions"])
        first_read = min(names.index(f) for f in READS.values())
        assert names.index(gm.LEAGUE_COMMISSIONER_FUNCTION) < first_read


class TestTheDecisionTable:
    def test_the_caller_names_the_row_and_the_decision_and_the_database_names_who_and_when(self, model):
        spec = model["tables"][gm.DECISION_TABLE]
        (auth,) = [g for g in spec["grants"] if g["role"] == "authenticated"]
        assert auth["privileges"] == ["SELECT", "INSERT", "UPDATE"]
        assert auth["columns"] == {"INSERT": ["review_table", "row_key", "row_created_at", "decision",
                                              "chosen_gsis_id", "chosen_player_key"],
                                   "UPDATE": ["withdrawn"]}
        cols = {c["name"]: c for c in spec["columns"]}
        assert cols["decided_by"]["default"] == "auth.uid()" and cols["decided_by"]["not_null"]
        assert cols["decided_at"]["default"] == "clock_timestamp()" and cols["decided_at"]["not_null"]
        assert cols["withdrawn"]["default"] == "false" and cols["withdrawn"]["not_null"]

    def test_etl_writer_reads_and_no_one_deletes_and_neither_etl_reader_nor_anon_is_named(self, model):
        spec = model["tables"][gm.DECISION_TABLE]
        assert {g["role"]: g["privileges"] for g in spec["grants"]} == {
            "etl_writer": ["SELECT"], "authenticated": ["SELECT", "INSERT", "UPDATE"]}
        assert {(p["role"], p["command"]) for p in spec["policies"]} == {
            ("etl_writer", "SELECT"), ("authenticated", "SELECT"), ("authenticated", "INSERT"),
            ("authenticated", "UPDATE")}

    def test_a_finding_takes_no_decision_and_the_four_decisions_are_the_only_words(self, model):
        checks = model["tables"][gm.DECISION_TABLE]["checks"]
        assert ("review_table IN ('review_fuzzy_matches', 'review_fantrax_crosswalk', "
                "'review_dynasty_crosswalk')") in checks
        assert not [e for e in checks if "review_check" in e]
        assert "decision IN ('same_player', 'another_candidate', 'new_player', 'not_sure')" in checks

    def test_the_registry_check_names_exactly_the_tables_the_guard_takes(self, model):
        check = next(e for e in model["tables"][gm.DECISION_TABLE]["checks"] if e.startswith("review_table IN"))
        named = re.findall(r"'([a-z_]+)'", check)
        assert sorted(f"ops.{n}" for n in named) == sorted(gm.DECIDED_TABLES)

    def test_every_policy_reads_the_caller_through_a_select_and_never_calls_the_team_check(self, model):
        for policy in model["tables"][gm.DECISION_TABLE]["policies"]:
            text = f"{policy.get('using', '')} {policy.get('check', '')}"
            assert text.count("auth.uid()") == text.count("(SELECT auth.uid())"), policy["name"]
            assert "caller_is_commissioner_for" not in text
            if policy["role"] == "authenticated":
                assert RESOLVER in text, policy["name"]

    def test_one_live_decision_per_row(self, model):
        (idx,) = model["tables"][gm.DECISION_TABLE]["indexes"]
        assert idx == {"name": "review_decision_one_live_idx", "columns": ["review_table", "row_key", "row_created_at"],
                       "unique": True, "where": "NOT withdrawn"}

    def test_the_decision_table_needs_the_role_table(self):
        refused(without_views(without(real(), "app_role"), "my_roles", *REVIEW_VIEWS), "need shared.app_role")


class TestTheGuard:
    def test_it_is_a_definer_in_ops_and_the_decision_tables_one_trigger(self, model):
        sql = model["trigger_functions"][gm.GUARD_FUNCTION]
        assert sql.startswith("CREATE FUNCTION ops.guard_review_decision() RETURNS trigger\n"
                              "LANGUAGE plpgsql SECURITY DEFINER SET search_path = ''\n")
        assert model["tables"][gm.DECISION_TABLE]["triggers"] == [
            {"name": "review_decision_guard", "timing": "BEFORE", "events": ["INSERT", "UPDATE"], "level": "ROW",
             "function": gm.GUARD_FUNCTION}]

    def test_each_tables_key_is_its_registry_key_without_created_at(self, model):
        sql = model["trigger_functions"][gm.GUARD_FUNCTION]
        for name in gm.DECIDED_TABLES:
            spec = model["tables"][name]
            key = sorted(c for c in spec["pk"] if c != "created_at")
            quoted = ", ".join(f"'{c}'" for c in key)
            assert f"WHEN '{spec['name']}' THEN ARRAY[{quoted}]" in sql
            for c in key:
                assert f"r.{c} = NEW.row_key ->> '{c}'" in sql
        assert sql.count("AND r.created_at = NEW.row_created_at FOR SHARE)") == len(gm.DECIDED_TABLES)

    def test_a_changed_key_in_the_registry_changes_the_guard_with_no_hand_list(self):
        reg = real()
        table(reg, "review_fantrax_crosswalk")["pk"] = ["scorer_id", "player_name", "created_at"]
        table(reg, "review_fantrax_crosswalk")["grain"] = "(scorer_id, player_name, created_at)"
        sql = gm.desired_model(reg)["trigger_functions"][gm.GUARD_FUNCTION]
        assert "WHEN 'review_fantrax_crosswalk' THEN ARRAY['player_name', 'scorer_id']" in sql
        assert "r.player_name = NEW.row_key ->> 'player_name' AND r.scorer_id = NEW.row_key ->> 'scorer_id'" in sql

    def test_a_key_column_that_is_not_text_is_refused(self):
        reg = real()
        table(reg, "review_fuzzy_matches")["pk"] = ["new_name", "fuzzy_score", "created_at"]
        refused(reg, "key columns are text")

    def test_a_decided_table_left_out_is_refused(self):
        reg = without_views(without(real(), "review_dynasty_crosswalk"), "review_open_dynasty_crosswalk")
        refused(reg, "ops.review_dynasty_crosswalk, which is not declared")

    def test_the_registry_cannot_declare_the_guard_itself(self):
        reg = real()
        reg["trigger_functions"].append({"name": gm.GUARD_FUNCTION, "body": "BEGIN\n    RETURN NEW;\nEND;"})
        refused(reg, "is the generator's")

    def test_every_key_value_is_a_json_string_in_exactly_the_tables_keys(self, model):
        sql = model["trigger_functions"][gm.GUARD_FUNCTION]
        assert "jsonb_typeof(NEW.row_key) IS DISTINCT FROM 'object'" in sql
        assert 'ARRAY(SELECT k FROM jsonb_object_keys(NEW.row_key) AS k ORDER BY k COLLATE "C") IS DISTINCT FROM v_keys' in sql
        assert "jsonb_typeof(e.value) <> 'string'" in sql

    def test_an_update_only_withdraws_while_the_row_is_open_and_the_database_stamps_it(self, model):
        sql = model["trigger_functions"][gm.GUARD_FUNCTION]
        kept = [c["name"] for c in model["tables"][gm.DECISION_TABLE]["columns"]
                if c["name"] not in gm.DECISION_WITHDRAWAL]
        assert f"({', '.join('NEW.' + c for c in kept)}) IS DISTINCT FROM ({', '.join('OLD.' + c for c in kept)})" in sql
        assert "IF OLD.withdrawn THEN" in sql
        assert "RAISE EXCEPTION 'the review row is resolved: a run has applied or cleared it'" in sql
        assert "NEW.withdrawn_by := auth.uid();" in sql and "NEW.withdrawn_at := clock_timestamp();" in sql

    def test_its_messages_hold_no_value(self, model):
        for message in re.findall(r"RAISE EXCEPTION '([^']*)'", model["trigger_functions"][gm.GUARD_FUNCTION]):
            assert "%" not in message


REFUSED_FUNCTION = "shared.review_refused"
REFUSED_VIEW = "app.review_refused"


class TestTheRefusedRead:
    """#1106: the page reads the reason of a refused decision, `refused:<decision_id>:<code>` in the
    `resolution` of an open row, through one new view over one new function."""

    def test_the_function_returns_the_id_and_the_code_of_the_open_marked_rows_of_the_three_decided_tables(self, model):
        sql = model["functions"][REFUSED_FUNCTION]
        assert sql.startswith("CREATE FUNCTION shared.review_refused() RETURNS TABLE (decision_id text, code text)\n"
                              "LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''\n")
        assert "SELECT split_part(r.resolution, ':', 2), split_part(r.resolution, ':', 3)" in sql
        assert sql.count("UNION ALL") == len(gm.DECIDED_TABLES) - 1
        assert re.findall(r"FROM (ops\.\w+) r\n", sql) == list(gm.DECIDED_TABLES)
        assert "review_check" not in sql
        assert sql.count(f"WHERE r.resolved_at IS NULL AND starts_with(r.resolution, 'refused:') "
                         f"AND ({RESOLVER})\n") == 3

    def test_it_reads_no_column_of_a_row_but_the_two_stamps_and_never_the_decision_table(self, model):
        sql = model["functions"][REFUSED_FUNCTION]
        assert set(re.findall(r"\br\.(\w+)", sql)) == {"resolved_at", "resolution"}
        assert "review_decision" not in sql and "discord" not in sql

    def test_it_is_for_authenticated_alone_and_takes_no_argument(self):
        assert gm.FUNCTION_ACCESS[REFUSED_FUNCTION] == ("()", ("authenticated",))
        assert REFUSED_FUNCTION not in gm.REPLACEABLE_FUNCTIONS

    def test_the_view_reads_it_runs_as_the_caller_and_grants_select_to_authenticated_alone(self, model):
        view = model["views"][REFUSED_VIEW]
        assert view["reads"] == REFUSED_FUNCTION and view["columns"] == ["decision_id", "code"]
        assert "WITH (security_invoker = true)" in view["sql"]
        assert "FROM shared.review_refused() AS r(decision_id, code)" in view["sql"]
        assert view["grants"] == [{"role": "authenticated", "privileges": ["SELECT"]}]

    def test_the_three_functions_of_the_open_rows_are_unchanged(self, model):
        committed = gm.load_state(REPO / "supabase" / gm.STATE_FILE)
        for function in (f for t, f in READS.items()):
            assert model["functions"][function] == committed["functions"][function]

    def test_it_comes_only_with_the_review_reads(self):
        reg = without_views(without(real(), "app_role", "review_decision"), "my_roles", *REVIEW_VIEWS)
        assert REFUSED_FUNCTION not in gm.desired_model(reg)["functions"]

    def test_the_change_adds_a_function_and_a_view_and_drops_nothing(self, model):
        old = copy.deepcopy(gm.load_state(REPO / "supabase" / gm.STATE_FILE))
        old["functions"].pop(REFUSED_FUNCTION, None)
        old["views"].pop(REFUSED_VIEW, None)
        changes = gm.diff(old, model)
        assert changes["refusals"] == []
        assert not [k for k in gm.DROP_KINDS if changes[k]] and not [k for k in gm.TIED_KINDS if changes[k]]
        parts = gm.split_drops(old, model, changes)
        assert len(parts) == 1
        sql = gm.render(parts[0][0])
        assert "DROP" not in sql
        assert f"CREATE FUNCTION {REFUSED_FUNCTION}()" in sql and "CREATE VIEW app.review_refused" in sql
        assert f"REVOKE EXECUTE ON FUNCTION {REFUSED_FUNCTION}() FROM PUBLIC;" in sql
        assert f"GRANT EXECUTE ON FUNCTION {REFUSED_FUNCTION}() TO authenticated;" in sql

    def test_the_committed_migration_holds_no_drop_and_the_state_holds_the_view(self):
        (path,) = sorted((REPO / "supabase" / "migrations").glob("*_review_refused.sql"))
        assert "DROP" not in path.read_text(encoding="utf-8").upper()
        state = gm.load_state(REPO / "supabase" / gm.STATE_FILE)
        assert REFUSED_FUNCTION in state["functions"] and REFUSED_VIEW in state["views"]


class TestTheCommittedState:
    def test_the_committed_state_holds_the_review_queue(self):
        state = gm.load_state(REPO / "supabase" / gm.STATE_FILE)
        assert gm.DECISION_TABLE in state["tables"] and gm.GUARD_FUNCTION in state["trigger_functions"]
        assert gm.LEAGUE_COMMISSIONER_FUNCTION in state["functions"]
        assert {f"app.{f.split('.')[1]}" for f in READS.values()} <= set(state["views"])

    def test_the_registry_and_the_committed_state_agree(self, model):
        changes = gm.diff(gm.load_state(REPO / "supabase" / gm.STATE_FILE), model)
        assert not gm.has_changes(changes) and changes["refusals"] == []
