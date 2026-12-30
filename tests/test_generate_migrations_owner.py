"""The generator's forms for the owner write path (ADR-0025, #548 brief 3): column
grants, grants and policies added to a table that exists, the owner crosswalk and
the two SECURITY DEFINER functions of `shared`. Every case runs on a fixture
registry and reads the SQL as text; none connects to a database."""
import copy
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import generate_migrations as gm
from test_generate_migrations import col
from test_generate_migrations_app import app_registry, broken, entry, refused, sql_of

AUTH = {"role": "authenticated", "privileges": ["SELECT", "INSERT", "UPDATE"],
        "columns": {"INSERT": ["season_id", "team_key", "choice"], "UPDATE": ["choice"]}}
OWN = {"name": "signed_in_select", "role": "authenticated", "command": "SELECT",
       "using": "team_key IN (SELECT shared.caller_team_keys())"}


def crosswalk_registry():
    reg = app_registry()
    reg["other_tables"].append(
        {"name": "owner_crosswalk", "schema": "shared", "pk": ["team_key", "discord_user_id"],
         "columns": [col("team_key"), col("discord_user_id")],
         "fk": [{"columns": ["team_key"], "to": "dim_team", "ref": ["team_key"]}]})
    return reg


def with_authenticated(reg):
    entry(reg, "choices")["grants"].append(copy.deepcopy(AUTH))
    entry(reg, "choices")["policies"].append(copy.deepcopy(OWN))
    return reg


class TestAColumnGrant:
    def test_a_privilege_with_columns_is_granted_on_those_columns_and_the_rest_on_the_table(self):
        sql = sql_of(with_authenticated(app_registry()))
        assert "GRANT SELECT ON app.choices TO authenticated;" in sql
        assert "GRANT INSERT (season_id, team_key, choice) ON app.choices TO authenticated;" in sql
        assert "GRANT UPDATE (choice) ON app.choices TO authenticated;" in sql
        assert "ON app.choices TO authenticated;" in sql and "GRANT INSERT, " not in sql

    def test_a_grant_with_no_columns_key_renders_as_before(self):
        assert "GRANT SELECT ON app.choices TO etl_writer;" in sql_of()

    def test_the_state_holds_the_columns_only_where_declared(self):
        grants = gm.desired_model(with_authenticated(app_registry()))["tables"]["app.choices"]["grants"]
        assert grants[0] == {"role": "etl_writer", "privileges": ["SELECT"]}
        assert grants[1]["columns"] == {"INSERT": ["season_id", "team_key", "choice"], "UPDATE": ["choice"]}

    @pytest.mark.parametrize("columns,fragment", [
        ({"INSERT": ["nope"]}, "unknown column"),
        ({"SELECT": ["choice"]}, "is not one of INSERT, UPDATE"),
        ({"DELETE": ["choice"]}, "is not one of INSERT, UPDATE"),
        ({}, "expected a mapping"),
        ({"INSERT": []}, "expected a column name"),
        ({"INSERT": ["choice", "choice"]}, "named twice")])
    def test_a_columns_key_that_breaks_a_rule_is_refused(self, columns, fragment):
        reg = with_authenticated(app_registry())
        entry(reg, "choices")["grants"][1]["columns"] = columns
        refused(reg, fragment)

    def test_a_column_privilege_the_grant_does_not_hold_is_refused(self):
        reg = with_authenticated(app_registry())
        entry(reg, "choices")["grants"][1]["privileges"] = ["SELECT", "INSERT"]
        refused(reg, "which the grant does not hold")


class TestTheFirstGrantToAuthenticated:
    def test_the_schema_usage_comes_with_a_revoke_of_what_anon_could_inherit(self):
        sql = sql_of(with_authenticated(app_registry()))
        assert sql.count("GRANT USAGE ON SCHEMA app TO authenticated;") == 1
        for line in ("REVOKE ALL ON SCHEMA app FROM anon;", "REVOKE ALL ON ALL TABLES IN SCHEMA app FROM anon;",
                     "ALTER DEFAULT PRIVILEGES IN SCHEMA app REVOKE ALL ON TABLES FROM anon;"):
            assert sql.count(line) == 1

    def test_no_revoke_is_written_while_no_authenticated_grant_exists(self):
        assert "FROM anon" not in sql_of()

    def test_nothing_is_ever_granted_to_anon_or_to_public(self):
        sql = sql_of(with_authenticated(app_registry()))
        assert not [s for s in sql.split("\n\n") if s.startswith("GRANT") and (" anon" in s or "PUBLIC" in s)]


class TestGrantsAndPoliciesAddedToATableThatExists:
    def old(self):
        return gm.desired_model(app_registry())

    def new(self):
        return gm.desired_model(with_authenticated(app_registry()))

    def test_a_new_role_grant_and_a_new_policy_name_are_additions(self):
        changes = gm.diff(self.old(), self.new())
        assert changes["refusals"] == []
        assert [(k, g["role"]) for k, g in changes["grants"]] == [("app.choices", "authenticated")]
        assert [(k, p["name"]) for k, p in changes["policies"]] == [("app.choices", "signed_in_select")]

    def test_they_render_after_the_functions_the_policies_call(self):
        reg = with_authenticated(crosswalk_registry())
        old = gm.desired_model(crosswalk_registry())
        old["functions"] = {}
        sql = gm.render(gm.diff(old, gm.desired_model(reg)))
        assert sql.index("CREATE FUNCTION shared.caller_team_keys") < sql.index("CREATE POLICY signed_in_select")
        assert "GRANT SELECT ON app.choices TO authenticated;" in sql

    def test_the_same_registry_is_no_change(self):
        assert not gm.has_changes(gm.diff(self.new(), self.new()))

    def test_a_changed_existing_policy_is_refused(self):
        old, new = self.new(), self.new()
        new["tables"]["app.choices"]["policies"][-1]["using"] = "true"
        assert "app.choices: change of policies" in gm.diff(old, new)["refusals"]

    def test_a_removed_policy_or_grant_is_refused(self):
        old = self.new()
        for field in ("policies", "grants"):
            new = copy.deepcopy(old)
            new["tables"]["app.choices"][field].pop()
            assert f"app.choices: change of {field}" in gm.diff(old, new)["refusals"]

    def test_widening_an_existing_grant_is_refused(self):
        old = self.new()
        new = copy.deepcopy(old)
        new["tables"]["app.choices"]["grants"][0]["privileges"] = ["SELECT", "UPDATE"]
        assert "app.choices: change of grants" in gm.diff(old, new)["refusals"]

    def test_a_changed_trigger_is_still_refused(self):
        old = self.new()
        new = copy.deepcopy(old)
        new["tables"]["app.choices"]["triggers"] = []
        assert "app.choices: change of triggers" in gm.diff(old, new)["refusals"]


class TestTheOwnerCrosswalkAndItsFunctions:
    def sql(self):
        return sql_of(crosswalk_registry())

    def test_the_crosswalk_has_rls_on_and_no_grant_and_no_policy(self):
        sql = self.sql()
        assert "ALTER TABLE shared.owner_crosswalk ENABLE ROW LEVEL SECURITY;" in sql
        assert not [s for s in sql.split("\n\n") if "shared.owner_crosswalk" in s and
                    (s.startswith("GRANT") or s.startswith("CREATE POLICY"))]

    def test_two_definer_functions_are_written_with_the_search_path_empty(self):
        model = gm.desired_model(crosswalk_registry())
        assert set(model["functions"]) == {"shared.pii_token_hashes", "shared.caller_team_keys",
                                           "shared.choice_window", "shared.choice_windows",
                                           "shared.load_owner_crosswalk"}
        for name in ("shared.caller_team_keys", "shared.choice_window", "shared.choice_windows"):
            sql = model["functions"][name]
            assert "SECURITY DEFINER SET search_path = ''" in sql

    def test_execute_is_revoked_from_public_and_granted_to_authenticated_only(self):
        sql = self.sql()
        for call in ("shared.caller_team_keys()", "shared.choice_window(text, text)"):
            assert f"REVOKE EXECUTE ON FUNCTION {call} FROM PUBLIC;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {call} TO authenticated;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {call} TO etl_writer;" not in sql
        assert "GRANT EXECUTE ON FUNCTION shared.pii_token_hashes() TO etl_writer;" in sql
        assert "GRANT EXECUTE ON FUNCTION shared.pii_token_hashes() TO authenticated;" not in sql

    def test_authenticated_gets_usage_on_shared_once_and_nothing_else_there(self):
        sql = self.sql()
        assert sql.count("GRANT USAGE ON SCHEMA shared TO authenticated;") == 1
        assert "ON shared.owner" not in "".join(s for s in sql.split("\n\n") if s.startswith("GRANT"))

    def test_the_id_comes_from_auth_identities_and_never_from_metadata(self):
        sql = gm.desired_model(crosswalk_registry())["functions"]["shared.caller_team_keys"]
        assert "auth.identities" in sql and "i.provider = 'discord'" in sql
        assert "i.provider_id = c.discord_user_id" in sql and "i.user_id = auth.uid()" in sql
        assert "metadata" not in sql.lower()

    def test_the_window_function_has_four_answers_and_no_row_is_none(self):
        sql = gm.desired_model(crosswalk_registry())["functions"]["shared.choice_window"]
        for word in ("'open'", "'passed'", "'final'", "'none'"):
            assert word in sql
        assert "d.final_at <= clock_timestamp()" in sql and "d.deadline_at > clock_timestamp()" in sql
        assert sql.index("'final'") < sql.index("'open'") < sql.index("'passed'")

    def test_a_crosswalk_with_a_deadline_table_that_has_no_final_at_is_refused(self):
        reg = crosswalk_registry()
        entry(reg, "choice_deadline")["columns"] = [c for c in entry(reg, "choice_deadline")["columns"]
                                                    if c["name"] != "final_at"]
        refused(reg, "unknown column 'final_at'")

    def test_no_function_is_added_when_the_crosswalk_is_not_declared(self):
        assert set(gm.desired_model(app_registry())["functions"]) == {"shared.pii_token_hashes"}

    def test_a_crosswalk_without_the_deadline_table_is_refused(self):
        reg = crosswalk_registry()
        reg["other_tables"] = [t for t in reg["other_tables"] if t["name"] != "choice_deadline"]
        refused(reg, "ops.choice_deadline, which is not declared")

    def test_a_crosswalk_without_its_two_columns_is_refused(self):
        reg = crosswalk_registry()
        entry(reg, "owner_crosswalk")["columns"][1]["name"] = "other"
        entry(reg, "owner_crosswalk")["pk"] = ["team_key", "other"]
        refused(reg, "unknown column 'discord_user_id'")

    def test_a_grant_on_the_crosswalk_is_refused(self):
        reg = crosswalk_registry()
        entry(reg, "owner_crosswalk")["grants"] = [{"role": "authenticated", "privileges": ["SELECT"]}]
        refused(reg, "grants are for a table in app")


class TestThePiiHashFunctionGainsTheCrosswalk:
    def test_with_the_crosswalk_the_list_also_holds_each_id_and_still_splits_names(self):
        sql = gm.desired_model(crosswalk_registry())["functions"]["shared.pii_token_hashes"]
        assert "SELECT c.discord_user_id FROM shared.owner_crosswalk c" in sql
        assert "regexp_split_to_table(lower(o.human_name), '[[:space:]]+')" in sql
        assert "lower(o.fantrax_username)" in sql

    def test_the_function_body_has_no_backslash_the_gate_would_hold(self):
        assert "\\" not in gm.desired_model(crosswalk_registry())["functions"]["shared.pii_token_hashes"]

    def test_without_the_crosswalk_the_body_is_the_old_one(self):
        assert gm.desired_model(app_registry())["functions"]["shared.pii_token_hashes"] == gm.PII_FUNCTION_SQL

    def test_a_state_with_the_old_body_gets_create_or_replace_and_nothing_else(self):
        old = gm.desired_model(crosswalk_registry())
        old["functions"]["shared.pii_token_hashes"] = gm.PII_FUNCTION_SQL
        changes = gm.diff(old, gm.desired_model(crosswalk_registry()))
        assert changes["refusals"] == []
        sql = gm.render(changes)
        assert sql.startswith("CREATE OR REPLACE FUNCTION shared.pii_token_hashes() RETURNS SETOF text")
        assert sql.count("CREATE ") == 1 and "GRANT" not in sql and "REVOKE" not in sql

    def test_a_changed_definer_function_body_is_still_refused(self):
        old = gm.desired_model(crosswalk_registry())
        new = copy.deepcopy(old)
        new["functions"]["shared.caller_team_keys"] += " "
        assert "shared.caller_team_keys: change of function body" in gm.diff(old, new)["refusals"]


def lists_registry():
    """The crosswalk registry with the league table and the team list (#675)."""
    reg = crosswalk_registry()
    reg["other_tables"] += [
        {"name": "league", "schema": "shared", "pk": ["league_key"], "required_keys": ["fantrax_league_id"],
         "columns": [col("league_key"), col("sport"), col("league_name"), col("fantrax_league_id")]},
        {"name": "fantasy_team", "schema": "shared", "pk": ["team_key"], "required_keys": ["league_key"],
         "fk": [{"columns": ["league_key"], "to": "league", "ref": ["league_key"]}],
         "columns": [col("team_key"), col("league_key"), col("fantrax_team_id"), col("team_name"),
                     col("division")]}]
    return reg


def roles_registry():
    reg = lists_registry()
    reg["other_tables"].append(
        {"name": "app_role", "schema": "shared", "pk": ["discord_user_id", "role", "league_key"],
         "columns": [col("discord_user_id"), col("role"), col("league_key")]})
    return reg


class TestTheRoleTableAndItsTwoChecks:
    """shared.app_role (#662, ADR-0026 decisions 1 to 3): no grant, no policy, two
    definer functions after shared.caller_team_keys, and its ids in the hash list."""
    def sql(self):
        return sql_of(roles_registry())

    def test_the_table_has_rls_on_and_no_grant_and_no_policy(self):
        sql = self.sql()
        assert "ALTER TABLE shared.app_role ENABLE ROW LEVEL SECURITY;" in sql
        assert not [s for s in sql.split("\n\n") if "shared.app_role" in s and
                    (s.startswith("GRANT") or s.startswith("CREATE POLICY"))]

    def test_a_grant_or_a_policy_on_the_role_table_is_refused(self):
        reg = roles_registry()
        entry(reg, "app_role")["grants"] = [{"role": "authenticated", "privileges": ["SELECT"]}]
        refused(reg, "grants are for a table in app")
        reg = roles_registry()
        entry(reg, "app_role")["policies"] = [{"name": "any_select", "role": "authenticated",
                                               "command": "SELECT", "using": "true"}]
        refused(reg, "policies are for a table in app")

    def test_the_three_functions_are_added_beside_the_three_and_no_others(self):
        model = gm.desired_model(roles_registry())
        assert set(model["functions"]) == {"shared.pii_token_hashes", "shared.caller_team_keys",
                                           "shared.choice_window", "shared.choice_windows",
                                           "shared.caller_is_commissioner_for",
                                           "shared.caller_is_app_admin", "shared.caller_roles",
                                           "shared.load_owner_crosswalk",
                                           "shared.load_app_roles", "shared.load_leagues", "shared.load_teams"}
        assert gm.desired_model(crosswalk_registry())["functions"].keys() == {
            "shared.pii_token_hashes", "shared.caller_team_keys", "shared.choice_window",
            "shared.choice_windows", "shared.load_owner_crosswalk"}

    def test_each_is_a_definer_with_the_search_path_empty_and_execute_for_authenticated_alone(self):
        sql = self.sql()
        model = gm.desired_model(roles_registry())
        for name, call in (("shared.caller_is_commissioner_for", "shared.caller_is_commissioner_for(text)"),
                           ("shared.caller_is_app_admin", "shared.caller_is_app_admin()"),
                           ("shared.caller_roles", "shared.caller_roles()")):
            assert "SECURITY DEFINER SET search_path = ''" in model["functions"][name]
            assert f"REVOKE EXECUTE ON FUNCTION {call} FROM PUBLIC;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {call} TO authenticated;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {call} TO etl_writer;" not in sql
        assert sql.count("GRANT USAGE ON SCHEMA shared TO authenticated;") == 1

    def test_the_commissioner_check_takes_the_team_and_never_asks_about_the_person_alone(self):
        sql = gm.desired_model(roles_registry())["functions"][gm.COMMISSIONER_FUNCTION]
        assert "(p_team_key text) RETURNS boolean" in sql
        assert "JOIN shared.fantasy_team t ON t.team_key = p_team_key AND t.league_key = r.league_key" in sql
        assert "r.role = 'commissioner'" in sql and "football" not in sql and "'main'" not in sql

    def test_the_app_admin_check_asks_for_the_role_and_every_league(self):
        sql = gm.desired_model(roles_registry())["functions"][gm.ADMIN_FUNCTION]
        assert "shared.caller_is_app_admin() RETURNS boolean" in sql
        assert "r.role = 'app_admin'" in sql and f"r.league_key = '{gm.ALL_LEAGUES}'" in sql
        assert "site_admin" not in sql

    def test_no_function_reads_an_owner_row_so_it_grants_nothing(self):
        model = gm.desired_model(roles_registry())
        readers = [n for n, sql in model["functions"].items()
                   if "shared.app_role" in sql and n not in (gm.PII_FUNCTION, gm.LOAD_ROLES_FUNCTION)]
        assert sorted(readers) == sorted([gm.COMMISSIONER_FUNCTION, gm.ADMIN_FUNCTION, gm.ROLES_FUNCTION])
        assert all("'owner'" not in model["functions"][n] for n in readers)

    def test_the_roles_function_returns_the_callers_commissioner_and_app_admin_rows_and_no_id(self):
        sql = gm.desired_model(roles_registry())["functions"][gm.ROLES_FUNCTION]
        assert sql.startswith("CREATE FUNCTION shared.caller_roles() RETURNS TABLE (role text, league_key text)\n")
        assert "SELECT r.role, r.league_key\n    FROM shared.app_role r\n" in sql
        assert "WHERE r.role IN ('commissioner', 'app_admin') AND i.user_id = auth.uid()" in sql
        assert sql.count("SELECT") == 1 and "discord_user_id" not in sql.split("FROM")[0]
        assert "shared.fantasy_team" not in sql and "owner_crosswalk" not in sql
        assert gm.FUNCTION_ACCESS[gm.ROLES_FUNCTION] == ("()", ("authenticated",))
        assert gm.VIEW_FUNCTION_COLUMNS[gm.ROLES_FUNCTION] == ("role", "league_key")
        assert gm.ROLES_FUNCTION not in gm.REPLACEABLE_FUNCTIONS

    def test_the_roles_function_finds_the_caller_exactly_as_the_app_admin_check_does(self):
        model = gm.desired_model(roles_registry())

        def caller_join(name):
            return next(line.strip() for line in model["functions"][name].splitlines() if "auth.identities" in line)
        assert caller_join(gm.ROLES_FUNCTION) == caller_join(gm.ADMIN_FUNCTION)

    def test_the_roles_function_comes_only_with_the_role_table(self):
        assert gm.ROLES_FUNCTION not in gm.desired_model(lists_registry())["functions"]

    def test_the_load_function_takes_the_three_words_and_a_league_each_and_refuses_the_old_word(self):
        sql = gm.desired_model(roles_registry())["functions"][gm.LOAD_ROLES_FUNCTION]
        assert "shared.load_app_roles(p_discord_ids text[], p_roles text[], p_league_keys text[])" in sql
        assert "u.r NOT IN ('owner', 'commissioner', 'app_admin')" in sql
        assert f"(u.r = 'app_admin') <> (u.k = '{gm.ALL_LEAGUES}')" in sql
        assert "NOT EXISTS (SELECT 1 FROM shared.league l WHERE l.league_key = u.k)" in sql
        assert "SELECT u.i, u.r, u.k" in sql and "site_admin" not in sql and "'main'" not in sql

    def test_both_read_the_id_from_auth_identities_for_the_caller_and_never_from_metadata(self):
        model = gm.desired_model(roles_registry())
        for name in (gm.COMMISSIONER_FUNCTION, gm.ADMIN_FUNCTION, gm.ROLES_FUNCTION):
            sql = model["functions"][name]
            assert "auth.identities" in sql and "i.provider = 'discord'" in sql
            assert "i.provider_id = r.discord_user_id" in sql and "i.user_id = auth.uid()" in sql
            assert "metadata" not in sql.lower()

    def test_the_hash_list_also_holds_each_role_id_and_the_body_has_no_backslash(self):
        sql = gm.desired_model(roles_registry())["functions"][gm.PII_FUNCTION]
        assert "SELECT r.discord_user_id FROM shared.app_role r" in sql
        assert "SELECT c.discord_user_id FROM shared.owner_crosswalk c" in sql
        assert "encode(sha256(convert_to(s.token, 'UTF8')), 'hex')" in sql and "\\" not in sql

    def test_a_state_with_the_crosswalk_only_gets_the_three_functions_the_loader_and_a_replacement_of_the_hash_list(
            self):
        old = gm.desired_model(lists_registry())
        changes = gm.diff(old, gm.desired_model(roles_registry()))
        assert changes["refusals"] == []
        sql = gm.render(changes)
        assert sql.count("CREATE FUNCTION") == 4 and sql.count("CREATE OR REPLACE FUNCTION shared.pii_token_hashes") == 1
        assert sql.count("CREATE FUNCTION shared.load_app_roles") == 1
        assert "GRANT EXECUTE ON FUNCTION shared.pii_token_hashes" not in sql

    def test_the_role_table_without_the_crosswalk_is_refused(self):
        reg = roles_registry()
        reg["other_tables"] = [t for t in reg["other_tables"] if t["name"] != "owner_crosswalk"]
        refused(reg, "the owner crosswalk is not declared")

    @pytest.mark.parametrize("gone,named", [(("league", "fantasy_team"), "shared.league"),
                                            (("fantasy_team",), "shared.fantasy_team")])
    def test_the_role_table_without_the_league_table_or_the_team_list_is_refused(self, gone, named):
        reg = roles_registry()
        reg["other_tables"] = [t for t in reg["other_tables"] if t["name"] not in gone]
        refused(reg, f"the role functions read {named}, which is not declared")

    def test_the_team_list_without_the_league_table_is_refused(self):
        reg = lists_registry()
        reg["other_tables"] = [t for t in reg["other_tables"] if t["name"] != "league"]
        refused(reg, "unknown table 'league'|shared.league, which is not declared")

    def test_the_role_table_without_its_three_columns_is_refused(self):
        reg = roles_registry()
        entry(reg, "app_role")["columns"][2]["name"] = "other"
        entry(reg, "app_role")["pk"] = ["discord_user_id", "role", "other"]
        refused(reg, "unknown column 'league_key'")

    def test_a_changed_body_of_the_admin_check_is_refused_and_the_commissioner_check_is_replaced(self):
        old = gm.desired_model(roles_registry())
        new = copy.deepcopy(old)
        new["functions"][gm.ADMIN_FUNCTION] += " "
        assert f"{gm.ADMIN_FUNCTION}: change of function body" in gm.diff(old, new)["refusals"]
        new = copy.deepcopy(old)
        new["functions"][gm.COMMISSIONER_FUNCTION] += " "
        changes = gm.diff(old, new)
        assert changes["refusals"] == [] and [n for n, _ in changes["function_replacements"]] == [gm.COMMISSIONER_FUNCTION]


class TestTheWindowFunctionGainsFinal:
    """shared.choice_window() is replaced in place (#661): CREATE OR REPLACE keeps its
    REVOKE and its one GRANT, so the migration writes neither again."""
    OLD_BODY = ("CREATE FUNCTION shared.choice_window(p_season_id text, p_choice_kind text) RETURNS text\n"
                "LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''\nAS $fn$\n"
                "    SELECT coalesce((SELECT CASE WHEN d.deadline_at > clock_timestamp() THEN 'open' ELSE 'passed' END\n"
                "         FROM ops.choice_deadline d\n"
                "         WHERE d.season_id = p_season_id AND d.choice_kind = p_choice_kind), 'none')\n$fn$;")

    def test_the_function_is_on_the_replaceable_list_beside_the_pii_hash_the_two_loaders_and_the_commissioner(self):
        assert gm.REPLACEABLE_FUNCTIONS == (gm.PII_FUNCTION, gm.OPEN_FUNCTION, gm.LOAD_ROLES_FUNCTION,
                                            gm.LOAD_CROSSWALK_FUNCTION, gm.COMMISSIONER_FUNCTION)

    def test_a_state_with_the_old_body_gets_create_or_replace_and_nothing_else(self):
        old = gm.desired_model(crosswalk_registry())
        old["functions"][gm.OPEN_FUNCTION] = self.OLD_BODY
        changes = gm.diff(old, gm.desired_model(crosswalk_registry()))
        assert changes["refusals"] == []
        sql = gm.render(changes)
        assert sql.startswith("CREATE OR REPLACE FUNCTION shared.choice_window(p_season_id text, p_choice_kind text)")
        assert "WHEN d.final_at <= clock_timestamp() THEN 'final'" in sql
        assert sql.count("CREATE ") == 1 and "GRANT" not in sql and "REVOKE" not in sql

    def test_a_replacement_keeps_the_function_a_definer_with_the_search_path_empty(self):
        sql = gm.desired_model(crosswalk_registry())["functions"][gm.OPEN_FUNCTION]
        assert "SECURITY DEFINER SET search_path = ''" in sql

    def test_the_other_definer_function_stays_non_replaceable(self):
        old = gm.desired_model(crosswalk_registry())
        new = copy.deepcopy(old)
        new["functions"][gm.TEAMS_FUNCTION] += " "
        assert f"{gm.TEAMS_FUNCTION}: change of function body" in gm.diff(old, new)["refusals"]


class TestTheRealRegistry:
    @pytest.fixture()
    def model(self):
        real = yaml.safe_load((REPO / "docs" / "data_model.yml").read_text(encoding="utf-8"))
        return gm.desired_model(real)

    def test_the_crosswalk_holds_no_grant_and_no_policy_to_any_role(self, model):
        spec = model["tables"]["shared.owner_crosswalk"]
        assert not {"grants", "policies", "triggers"} & set(spec)
        assert spec["pk"] == ["team_key", "discord_user_id"]
        assert [f["to"] for f in spec["fks"]] == ["shared.fantasy_team"]

    def test_the_league_table_and_the_team_list_hold_no_grant_no_policy_and_no_discord_id(self, model):
        for key, pk in (("shared.league", ["league_key"]), ("shared.fantasy_team", ["team_key"])):
            spec = model["tables"][key]
            assert not {"grants", "policies", "triggers"} & set(spec) and spec["pk"] == pk
            assert "discord_user_id" not in {c["name"] for c in spec["columns"]}
        assert [f["to"] for f in model["tables"]["shared.fantasy_team"]["fks"]] == ["shared.league"]
        assert [i["columns"] for i in model["tables"]["shared.league"]["indexes"] if i["unique"]] == \
            [["fantrax_league_id"]]
        names = [n for n in model["tables"] if n.startswith("shared.")]
        assert not [n for n in names if any(w in n for w in ("football", "baseball", "basketball"))]

    def test_both_app_tables_grant_authenticated_by_column_and_never_locked_value_or_changed_at(self, model):
        for key in ("app.contract_choices", "app.team_choice_sharing"):
            (grant,) = [g for g in model["tables"][key]["grants"] if g["role"] == "authenticated"]
            assert grant["privileges"] == ["SELECT", "INSERT", "UPDATE"] and "DELETE" not in grant["privileges"]
            for privilege in ("INSERT", "UPDATE"):
                assert not {"locked_value", "changed_at"} & set(grant["columns"][privilege])
            assert grant["columns"]["UPDATE"][0] in ("choice", "shared")

    def test_no_table_grants_anon_or_etl_reader_anything_on_app(self, model):
        for key, spec in model["tables"].items():
            if spec["schema"] != "app":
                continue
            for item in spec.get("grants", []) + spec.get("policies", []):
                assert item["role"] in ("etl_writer", "authenticated"), key

    def test_the_writer_has_nothing_on_the_sharing_table(self, model):
        assert all(g["role"] != "etl_writer" for g in model["tables"]["app.team_choice_sharing"]["grants"])
        assert all(p["role"] != "etl_writer" for p in model["tables"]["app.team_choice_sharing"]["policies"])

    def test_every_write_policy_holds_changed_by_to_the_caller_and_the_window_open(self, model):
        for key in ("app.contract_choices", "app.team_choice_sharing"):
            for policy in model["tables"][key]["policies"]:
                if policy["command"] in ("INSERT", "UPDATE") and policy["role"] == "authenticated":
                    assert "changed_by = auth.uid()" in policy["check"]
                    assert "shared.caller_team_keys()" in policy["check"] and "'open'" in policy["check"]
        for policy in model["tables"]["app.contract_choices"]["policies"]:
            if policy["command"] in ("INSERT", "UPDATE") and policy["role"] == "authenticated":
                assert "origin = 'app'" in policy["check"]

    def test_the_read_after_the_deadline_asks_for_passed_or_final_so_none_reads_nothing(self, model):
        (policy,) = [p for p in model["tables"]["app.contract_choices"]["policies"]
                     if p["name"] == "signed_in_select_after_deadline"]
        assert policy["using"] == "shared.choice_window(season_id, choice_kind) IN ('passed', 'final')"
        assert "NOT" not in policy["using"]

    def test_the_owner_write_policies_still_ask_for_open_only(self, model):
        for key in ("app.contract_choices", "app.team_choice_sharing"):
            for policy in model["tables"][key]["policies"]:
                if policy["command"] in ("INSERT", "UPDATE") and policy["role"] == "authenticated":
                    assert "'passed'" not in policy["check"] and "'final'" not in policy["check"]
                    assert "origin = 'app'" in policy["check"] or key == "app.team_choice_sharing"

    def test_the_history_table_mirrors_the_three_authenticated_select_policies_and_grants_select_only(self, model):
        choices = {p["name"]: p for p in model["tables"]["app.contract_choices"]["policies"]
                   if p["role"] == "authenticated" and p["command"] == "SELECT"}
        history = {p["name"]: p for p in model["tables"]["app.contract_choice_history"]["policies"]}
        assert sorted(history) == sorted(choices) and len(history) == 3
        for name, policy in history.items():
            assert policy["role"] == "authenticated" and policy["command"] == "SELECT"
            assert policy["using"].replace("contract_choice_history", "contract_choices") == choices[name]["using"]
        assert model["tables"]["app.contract_choice_history"]["grants"] == [
            {"role": "authenticated", "privileges": ["SELECT"]}]

    def test_the_history_table_has_no_etl_grant_and_no_write_grant_to_anyone(self, model):
        spec = model["tables"]["app.contract_choice_history"]
        assert all(g["role"] == "authenticated" and g["privileges"] == ["SELECT"] for g in spec["grants"])
        assert all(p["role"] == "authenticated" for p in spec["policies"])

    def test_the_history_key_columns_are_required_and_the_action_id_is_not(self, model):
        cols = {c["name"]: c for c in model["tables"]["app.contract_choice_history"]["columns"]}
        for name in ("history_id", "season_id", "team_key", "scorer_id", "choice_kind", "choice", "origin",
                     "changed_at", "recorded_at"):
            assert cols[name]["not_null"], name
        assert not cols["action_id"]["not_null"] and not cols["changed_by"]["not_null"]

    def test_the_history_writer_is_the_one_definer_trigger_function_and_its_body_names_every_schema(self, model):
        sql = model["trigger_functions"]["ops.record_choice_history"]
        assert "LANGUAGE plpgsql SECURITY DEFINER SET search_path = ''" in sql
        assert "RETURNS trigger" in sql
        assert [n for n, s in model["trigger_functions"].items() if "SECURITY DEFINER" in s] == \
            [gm.GUARD_FUNCTION, "ops.record_choice_history"]
        assert " FROM contract_choice_history" not in sql and "INTO contract_choice_history" not in sql
        assert "INTO app.contract_choice_history" in sql

    def test_the_deadline_row_that_exists_takes_the_owners_final_instant_by_fill_and_the_check_holds(self, model):
        spec = model["tables"]["ops.choice_deadline"]
        (final,) = [c for c in spec["columns"] if c["name"] == "final_at"]
        assert final["not_null"] and "default" not in final
        assert final["fill"] == "timestamptz '2027-03-01 04:59:59+00'"
        assert "final_at > deadline_at" in spec["checks"]

    def test_origin_accepts_commissioner_and_the_owner_policies_still_hold_it_to_app(self, model):
        spec = model["tables"]["app.contract_choices"]
        assert "origin IN ('loader', 'app', 'commissioner')" in spec["checks"]
        assert "commissioner" not in "".join(str(p.get("check", "")) + str(p.get("using", ""))
                                             for p in spec["policies"])

    def test_the_rule_for_shared_names_exactly_seventeen_functions(self, model):
        assert sorted(gm.FUNCTION_ACCESS) == sorted(model["functions"]) and len(model["functions"]) == 17
        assert {n.split(".")[0] for n in model["functions"]} == {"shared"}
        grantees = {n: set(roles) for n, (_, roles) in gm.FUNCTION_ACCESS.items()}
        assert grantees == {"shared.pii_token_hashes": {"etl_writer"},
                            "shared.caller_team_keys": {"authenticated"},
                            "shared.choice_window": {"authenticated"},
                            "shared.choice_windows": {"authenticated"},
                            "shared.caller_is_commissioner_for": {"authenticated"},
                            "shared.caller_is_app_admin": {"authenticated"},
                            "shared.caller_roles": {"authenticated"},
                            "shared.caller_is_league_commissioner": {"authenticated"},
                            "shared.review_open_fuzzy_matches": {"authenticated"},
                            "shared.review_open_fantrax_crosswalk": {"authenticated"},
                            "shared.review_open_dynasty_crosswalk": {"authenticated"},
                            "shared.review_open_checks": {"authenticated"},
                            "shared.review_refused": {"authenticated"},
                            "shared.load_owner_crosswalk": {"etl_writer"},
                            "shared.load_app_roles": {"etl_writer"},
                            "shared.load_leagues": {"etl_writer"},
                            "shared.load_teams": {"etl_writer"}}

    def test_the_role_table_holds_no_grant_and_no_policy_and_the_league_is_in_its_key(self, model):
        spec = model["tables"]["shared.app_role"]
        assert not {"grants", "policies", "triggers"} & set(spec) and spec["fks"] == []
        assert spec["pk"] == ["discord_user_id", "role", "league_key"]
        assert all(c["not_null"] for c in spec["columns"])
        assert "role IN ('owner', 'commissioner', 'app_admin')" in spec["checks"]
        assert ("(role = 'app_admin' AND league_key = '*') OR "
                "(role IN ('owner', 'commissioner') AND league_key <> '*')") in spec["checks"]
        assert spec["moves"] == [{"column": "role", "from": "site_admin", "to": "app_admin", "ticket": 675},
                                 {"column": "league_key", "from": "main", "to": "football", "ticket": 675}]
        assert not [e for e in spec["checks"] if "site_admin" in e]

    def test_the_football_key_the_move_writes_is_the_one_league_config_holds(self, model):
        import etl_helpers as etl
        (move,) = [m for m in model["tables"]["shared.app_role"]["moves"] if m["column"] == "league_key"]
        assert move["to"] == etl.CFG.football_league_key

    def test_only_the_review_decision_policies_call_a_role_check_and_none_calls_the_team_check(self, model):
        callers = set()
        for key, spec in model["tables"].items():
            for policy in spec.get("policies", []):
                text = f"{policy.get('using', '')} {policy.get('check', '')}"
                assert "caller_is_commissioner_for" not in text, key
                if "caller_is_" in text:
                    callers.add(key)
        assert callers == {gm.DECISION_TABLE}
        for sql in model["trigger_functions"].values():
            assert "caller_is_" not in sql


class TestTheFourLoadFunctions:
    """ADR-0026 decision 2 as amended, #700 and #675: one locked definer function per table."""

    NAMES = ("shared.load_owner_crosswalk", "shared.load_app_roles", "shared.load_leagues", "shared.load_teams")
    ARGS = {"shared.load_owner_crosswalk": "(text[], text[])", "shared.load_app_roles": "(text[], text[], text[])",
            "shared.load_leagues": "(text[], text[], text[], text[])",
            "shared.load_teams": "(text[], text[], text[], text[], text[])"}

    @pytest.fixture()
    def model(self):
        real = yaml.safe_load((REPO / "docs" / "data_model.yml").read_text(encoding="utf-8"))
        return gm.desired_model(real)

    def test_each_is_a_definer_with_the_search_path_empty_and_returns_two_counts(self, model):
        for name in self.NAMES:
            sql = model["functions"][name]
            assert "SECURITY DEFINER SET search_path = ''" in sql
            assert "RETURNS TABLE (rows_before integer, rows_after integer)" in sql

    def test_execute_is_revoked_from_public_and_granted_to_the_writer_alone(self, model):
        for name in self.NAMES:
            assert gm.FUNCTION_ACCESS[name] == (self.ARGS[name], ("etl_writer",))
            assert gm._arg_types(model["functions"][name]) == self.ARGS[name]
        sql = gm.render(gm.diff(gm.EMPTY_MODEL, model))
        for name in self.NAMES:
            args = self.ARGS[name]
            assert f"REVOKE EXECUTE ON FUNCTION {name}{args} FROM PUBLIC;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {name}{args} TO etl_writer;" in sql
            assert f"GRANT EXECUTE ON FUNCTION {name}{args} TO authenticated" not in sql

    def test_no_table_grant_and_no_policy_comes_with_them(self, model):
        tables = ("shared.owner_crosswalk", "shared.app_role", "shared.league", "shared.fantasy_team")
        for key in tables:
            assert not {"grants", "policies", "triggers"} & set(model["tables"][key])
        sql = gm.render(gm.diff(gm.EMPTY_MODEL, model))
        assert not [t for t in tables if f"ON {t} TO" in sql]

    def test_every_refusal_names_a_count_and_never_a_value(self, model):
        import re
        for name in self.NAMES:
            sql = model["functions"][name]
            raises = re.findall(r"RAISE EXCEPTION '([^']*)'(?:, ([^;]*))?;", sql)
            assert len(raises) >= 5
            for message, args in raises:
                for arg in [a.strip() for a in args.split(",") if a.strip()]:
                    assert arg in {"v_keys", "v_ids", "v_roles", "v_leagues", "v_bad", "SQLSTATE"}, (name, message, arg)

    def test_the_write_sits_in_an_inner_block_that_re_raises_with_the_sqlstate_alone(self, model):
        for name in self.NAMES:
            sql = model["functions"][name]
            assert "EXCEPTION WHEN OTHERS THEN" in sql
            assert sql.index("DELETE FROM") < sql.index("EXCEPTION WHEN OTHERS") < sql.index("RETURN NEXT")

    def test_the_gate_lets_these_four_bodies_through_and_nothing_else_in_the_migration(self, model):
        import migration_gate as mg
        sql = gm.render(gm.diff(gm.EMPTY_MODEL, {**gm.EMPTY_MODEL, "functions": {
            n: model["functions"][n] for n in self.NAMES}, "schemas": [], "roles": []}))
        assert not mg.is_destructive(sql), mg.destructive(sql)
        assert mg.is_destructive(sql + "DROP TABLE shared.app_role;")

    def test_the_real_registry_declares_the_tables_the_functions_read(self, model):
        assert {"shared.fantasy_team", "shared.league"} <= set(model["tables"])
        assert "FROM shared.fantasy_team d" in model["functions"]["shared.load_owner_crosswalk"]
        assert "football.dim_fantasy_teams" not in model["functions"]["shared.load_owner_crosswalk"]
        assert "FROM shared.league l" in model["functions"]["shared.load_teams"]
        assert "FROM shared.league l" in model["functions"]["shared.load_app_roles"]

    def test_the_league_function_refuses_a_key_that_is_not_a_plain_word_so_never_the_all_leagues_mark(self, model):
        sql = model["functions"]["shared.load_leagues"]
        assert "u.k !~ '^[a-z][a-z0-9_]*$'" in sql
        assert "count(DISTINCT u.k)" in sql and "count(DISTINCT u.f)" in sql


SEVEN_VIEWS = ["app.choice_windows", "app.my_roles", "app.my_teams", "app.review_open_checks",
               "app.review_open_dynasty_crosswalk", "app.review_open_fantrax_crosswalk", "app.review_open_fuzzy_matches",
               "app.review_refused"]


class TestThePagesReadPath:
    """ADR-0026 decision 10 point 1, #670: shared.choice_windows() and the two views in app."""

    @pytest.fixture()
    def model(self):
        real = yaml.safe_load((REPO / "docs" / "data_model.yml").read_text(encoding="utf-8"))
        return gm.desired_model(real)

    def test_the_windows_function_is_a_definer_for_authenticated_alone_after_the_pattern_of_choice_window(self, model):
        sql = model["functions"][gm.WINDOWS_FUNCTION]
        assert sql.startswith("CREATE FUNCTION shared.choice_windows() RETURNS TABLE (season_id text, choice_kind "
                              "text, state text, deadline_at timestamptz, final_at timestamptz)")
        assert "LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''" in sql
        assert gm.FUNCTION_ACCESS[gm.WINDOWS_FUNCTION] == ("()", ("authenticated",))
        rendered = gm.render(gm.diff(gm.EMPTY_MODEL, model))
        assert "REVOKE EXECUTE ON FUNCTION shared.choice_windows() FROM PUBLIC;" in rendered
        assert [s for s in rendered.split("\n\n") if s.startswith("GRANT EXECUTE ON FUNCTION shared.choice_windows")] \
            == ["GRANT EXECUTE ON FUNCTION shared.choice_windows() TO authenticated;"]

    def test_the_state_of_each_row_is_choice_windows_answer_so_the_rule_lives_once(self, model):
        sql = model["functions"][gm.WINDOWS_FUNCTION]
        assert "shared.choice_window(d.season_id, d.choice_kind)" in sql and "FROM ops.choice_deadline d" in sql
        assert "clock_timestamp" not in sql and "CASE" not in sql
        assert gm.WINDOWS_FUNCTION not in gm.REPLACEABLE_FUNCTIONS

    def test_app_holds_the_seven_views_and_no_function(self, model):
        assert list(model["views"]) == SEVEN_VIEWS
        assert not [n for n in list(model["functions"]) + list(model["trigger_functions"]) if n.startswith("app.")]

    def test_each_view_reads_its_function_runs_as_the_caller_and_grants_select_to_authenticated_alone(self, model):
        windows, teams = model["views"]["app.choice_windows"], model["views"]["app.my_teams"]
        roles = model["views"]["app.my_roles"]
        assert windows["reads"] == "shared.choice_windows"
        assert windows["columns"] == ["season_id", "choice_kind", "state", "deadline_at", "final_at"]
        assert teams["reads"] == "shared.caller_team_keys" and teams["columns"] == ["team_key"]
        assert roles["reads"] == "shared.caller_roles" and roles["columns"] == ["role", "league_key"]
        assert roles["sql"] == ("CREATE VIEW app.my_roles WITH (security_invoker = true) AS\n"
                                "    SELECT r.role, r.league_key\n"
                                "    FROM shared.caller_roles() AS r(role, league_key);")
        for spec in (windows, teams, roles):
            assert "WITH (security_invoker = true)" in spec["sql"]
            assert spec["grants"] == [{"role": "authenticated", "privileges": ["SELECT"]}]

    def test_no_view_reads_a_role_check_and_the_generator_lists_neither_for_a_view(self, model):
        for spec in model["views"].values():
            assert "caller_is_" not in spec["reads"] and "caller_is_" not in spec["sql"]
        assert set(gm.VIEW_FUNCTION_COLUMNS) == {gm.TEAMS_FUNCTION, gm.WINDOWS_FUNCTION, gm.ROLES_FUNCTION}

    def test_every_function_a_view_may_read_takes_no_argument_and_is_for_authenticated_alone(self):
        for name in gm.VIEW_FUNCTION_COLUMNS:
            assert gm.FUNCTION_ACCESS[name] == ("()", ("authenticated",)), name

    def test_no_view_returns_a_column_a_discord_id_fills(self, model):
        for spec in model["views"].values():
            assert not [c for c in spec["columns"] if "discord" in c], spec["name"]
        assert "discord_user_id" not in model["functions"][gm.WINDOWS_FUNCTION]
        assert "discord_user_id" not in model["functions"][gm.ROLES_FUNCTION].split("FROM")[0]

    def test_the_committed_state_holds_the_seven_views(self):
        state = gm.load_state(REPO / "supabase" / gm.STATE_FILE)
        assert list(state["views"]) == SEVEN_VIEWS


OLD_ROLE = "role IN ('commissioner', 'site_admin')"
NEW_ROLE = "role IN ('owner', 'commissioner', 'app_admin')"
MOVE = {"column": "role", "from": "site_admin", "to": "app_admin", "ticket": 675}
OLD_ADMIN_SQL = gm.ADMIN_FUNCTION_SQL.replace("caller_is_app_admin", "caller_is_site_admin").replace(
    "'app_admin'", "'site_admin'")
OLD_LOAD_SQL = gm.LOAD_ROLES_FUNCTION_SQL.replace("app_admin", "site_admin")


def moved_registry(checks=(NEW_ROLE,), moves=(MOVE,)):
    reg = roles_registry()
    entry(reg, "app_role")["checks"] = list(checks)
    if moves:
        entry(reg, "app_role")["moves"] = [dict(m) for m in moves]
    return reg


def old_roles_state():
    """The role table as #662 built it: the old word in its check, its admin function
    and its load function."""
    old = gm.desired_model(moved_registry(checks=(OLD_ROLE,), moves=()))
    del old["functions"][gm.ADMIN_FUNCTION]
    old["functions"]["shared.caller_is_site_admin"] = OLD_ADMIN_SQL
    old["functions"][gm.LOAD_ROLES_FUNCTION] = OLD_LOAD_SQL
    return old


class TestAValueMoveAndARetiredFunction:
    """ADR-0018 decision 3 as amended 2026-11-26 (#675): a flagged move and a flagged
    retired function, in a held file with only what cannot apply apart from them."""

    def test_the_move_drops_the_old_check_moves_the_rows_then_adds_the_new_check(self):
        changes = gm.diff(old_roles_state(), gm.desired_model(moved_registry()))
        assert changes["refusals"] == []
        sql = gm.render(changes)
        update = "UPDATE shared.app_role SET role = 'app_admin' WHERE role = 'site_admin';"
        order = [f"ALTER TABLE shared.app_role DROP CONSTRAINT {gm._check_name('app_role', OLD_ROLE)};", update,
                 f"ALTER TABLE shared.app_role ADD CONSTRAINT {gm._check_name('app_role', NEW_ROLE)} CHECK ({NEW_ROLE});",
                 "CREATE FUNCTION shared.caller_is_app_admin()", "CREATE OR REPLACE FUNCTION shared.load_app_roles(",
                 "DROP FUNCTION shared.caller_is_site_admin();"]
        assert [sql.index(s) for s in order] == sorted(sql.index(s) for s in order)
        assert sql.count("UPDATE ") == 1 and sql.count("DROP FUNCTION") == 1

    def test_without_the_move_the_narrowing_is_still_refused(self):
        changes = gm.diff(old_roles_state(), gm.desired_model(moved_registry(moves=())))
        assert f"shared.app_role: drop of check {OLD_ROLE}" in changes["refusals"]

    def test_a_move_the_state_already_holds_writes_nothing(self):
        new = gm.desired_model(moved_registry())
        assert not gm.has_changes(gm.diff(new, gm.desired_model(moved_registry())))

    def test_a_move_on_a_new_table_writes_no_update(self):
        sql = gm.render(gm.diff(gm.EMPTY_MODEL, gm.desired_model(moved_registry())))
        assert "UPDATE shared.app_role" not in sql and "CREATE TABLE shared.app_role" in sql

    @pytest.mark.parametrize("move,fragment", [
        ({"column": "nope", "from": "a", "to": "b", "ticket": 1}, "unknown column"),
        ({"column": "role", "from": "a'b", "to": "b", "ticket": 1}, "not a plain lowercase word"),
        ({"column": "role", "from": "a", "to": "B", "ticket": 1}, "not a plain lowercase word"),
        ({"column": "role", "from": "a", "to": "", "ticket": 1}, "not a plain lowercase word"),
        ({"column": "role", "from": "a", "to": "a", "ticket": 1}, "the same word"),
        ({"column": "role", "from": "a", "to": "b"}, "needs a ticket number")])
    def test_a_move_that_breaks_a_rule_is_refused(self, move, fragment):
        refused(moved_registry(moves=(move,)), fragment)

    def test_a_move_on_a_column_that_is_not_text_is_refused(self):
        reg = moved_registry(moves=({"column": "role", "from": "a", "to": "b", "ticket": 1},))
        entry(reg, "app_role")["columns"][1]["sql_type"] = "integer"
        refused(reg, "a move is for a text column")

    def test_a_function_that_leaves_without_a_constant_or_a_successor_is_refused(self):
        old, new = old_roles_state(), gm.desired_model(moved_registry())
        old["functions"]["shared.something_else"] = "CREATE FUNCTION shared.something_else() RETURNS int"
        assert "shared.something_else: drop of function" in gm.diff(old, new)["refusals"]
        old, orphan = old_roles_state(), copy.deepcopy(new)
        del orphan["functions"][gm.ADMIN_FUNCTION]
        assert "shared.caller_is_site_admin: drop of function" in gm.diff(old, orphan)["refusals"]

    def test_the_whole_change_is_one_held_file_and_an_unrelated_addition_goes_first_unheld(self):
        import migration_gate as mg
        old = old_roles_state()
        reg = moved_registry()
        entry(reg, "choices")["columns"].append(col("note"))
        new = gm.desired_model(reg)
        parts = gm.split_drops(old, new, gm.diff(old, new))
        assert len(parts) == 2
        (first, first_state), (held, held_state) = parts
        assert "ADD COLUMN note" in gm.render(first) and not mg.is_destructive(gm.render(first))
        assert held_state == new and mg.is_destructive(gm.render(held))
        assert "ADD COLUMN" not in gm.render(held) and "UPDATE shared.app_role" in gm.render(held)
        assert not gm.diff(old, first_state)["moves"] and gm.diff(old, first_state)["columns"]
        rest = gm.diff(first_state, new)
        assert rest["refusals"] == [] and not rest["columns"] and rest["moves"]

    def test_main_writes_the_unheld_file_then_the_held_one(self, tmp_path):
        from datetime import datetime, timezone
        import json
        old = old_roles_state()
        reg = moved_registry()
        entry(reg, "choices")["columns"].append(col("note"))
        (tmp_path / gm.STATE_FILE).write_text(json.dumps(old), encoding="utf-8")
        registry = tmp_path / "registry.yml"
        registry.write_text(yaml.safe_dump(reg), encoding="utf-8")
        now = datetime(2030, 1, 1, tzinfo=timezone.utc)
        assert gm.main(["--registry", str(registry), "--out", str(tmp_path), "--name", "words"], now=now) == 0
        names = sorted(p.name for p in (tmp_path / "migrations").glob("*.sql"))
        assert names == ["20300101000000_words.sql", "20300101000001_words_held.sql"]
        assert json.loads((tmp_path / gm.STATE_FILE).read_text(encoding="utf-8")) == gm.desired_model(reg)

    def test_the_real_registry_retires_only_the_old_admin_check_and_its_successor_exists(self):
        real = gm.desired_model(yaml.safe_load((REPO / "docs" / "data_model.yml").read_text(encoding="utf-8")))
        assert gm.RETIRED_FUNCTIONS == {"shared.caller_is_site_admin": ("()", gm.ADMIN_FUNCTION, 675)}
        assert gm.ADMIN_FUNCTION in real["functions"] and "shared.caller_is_site_admin" not in real["functions"]


def pointed_registry():
    """The lists registry with the crosswalk's team key pointed at the team list (#675)."""
    reg = lists_registry()
    entry(reg, "owner_crosswalk")["fk"] = [{"columns": ["team_key"], "to": "fantasy_team", "ref": ["team_key"]}]
    return reg


OLD_ROLES_LOAD_SQL = gm.LOAD_ROLES_FUNCTION_SQL.replace(", p_league_keys text[]", "")


class TestARetargetedKeyAndARecreatedFunction:
    """ADR-0018 decision 3 as amended 2026-11-26 (#675): a foreign key RETARGETED_FKS
    names, and a function RECREATED_FUNCTIONS names, in the held file."""

    def test_the_named_key_is_dropped_its_table_emptied_and_the_key_added_with_its_new_target(self):
        old, new = gm.desired_model(lists_registry()), gm.desired_model(pointed_registry())
        changes = gm.diff(old, new)
        assert changes["refusals"] == [] and [k for k, _ in changes["fk_retargets"]] == ["shared.owner_crosswalk"]
        sql = gm.render(changes)
        order = ["ALTER TABLE shared.owner_crosswalk DROP CONSTRAINT owner_crosswalk_team_key_fkey;",
                 "DELETE FROM shared.owner_crosswalk WHERE true;",
                 "ALTER TABLE shared.owner_crosswalk ADD CONSTRAINT owner_crosswalk_team_key_fkey FOREIGN KEY "
                 "(team_key) REFERENCES shared.fantasy_team (team_key) DEFERRABLE INITIALLY DEFERRED;"]
        assert [sql.index(s) for s in order] == sorted(sql.index(s) for s in order)

    def test_a_key_the_constant_does_not_name_still_may_not_change(self):
        reg = pointed_registry()
        entry(reg, "fantasy_team")["fk"] = [{"columns": ["league_key"], "to": "dim_team", "ref": ["team_key"]}]
        changes = gm.diff(gm.desired_model(pointed_registry()), gm.desired_model(reg))
        assert "shared.fantasy_team: change of foreign key fantasy_team_league_key_fkey" in changes["refusals"]

    def test_the_named_function_is_dropped_by_its_old_arguments_and_created_again_with_its_grant(self):
        new = gm.desired_model(roles_registry())
        old = copy.deepcopy(new)
        old["functions"][gm.LOAD_ROLES_FUNCTION] = OLD_ROLES_LOAD_SQL
        changes = gm.diff(old, new)
        assert changes["refusals"] == [] and [n for n, _ in changes["function_recreations"]] == [gm.LOAD_ROLES_FUNCTION]
        sql = gm.render(changes)
        order = ["DROP FUNCTION shared.load_app_roles(text[], text[]);",
                 "CREATE FUNCTION shared.load_app_roles(p_discord_ids text[], p_roles text[], p_league_keys text[])",
                 "REVOKE EXECUTE ON FUNCTION shared.load_app_roles(text[], text[], text[]) FROM PUBLIC;",
                 "GRANT EXECUTE ON FUNCTION shared.load_app_roles(text[], text[], text[]) TO etl_writer;"]
        assert [sql.index(s) for s in order] == sorted(sql.index(s) for s in order)
        assert "CREATE OR REPLACE FUNCTION shared.load_app_roles" not in sql

    def test_an_argument_list_no_constant_names_is_refused_even_for_a_replaceable_function(self):
        new = gm.desired_model(roles_registry())
        old = copy.deepcopy(new)
        old["functions"][gm.OPEN_FUNCTION] = gm.OPEN_FUNCTION_SQL.replace(", p_choice_kind text", "")
        assert any(r.startswith(f"{gm.OPEN_FUNCTION}: change of argument list") for r in gm.diff(old, new)["refusals"])
        old = copy.deepcopy(new)
        old["functions"][gm.LOAD_ROLES_FUNCTION] = OLD_ROLES_LOAD_SQL.replace("p_roles text[]", "p_roles text")
        assert any(r.startswith(f"{gm.LOAD_ROLES_FUNCTION}: change of argument list")
                   for r in gm.diff(old, new)["refusals"])

    def test_the_held_file_holds_the_flagged_changes_and_what_names_their_tables_and_the_rest_goes_first(self):
        import migration_gate as mg
        old = gm.desired_model(lists_registry())
        old_roles = gm.desired_model(roles_registry())
        old["tables"]["shared.app_role"] = old_roles["tables"]["shared.app_role"]
        old["functions"] = {**old_roles["functions"], gm.LOAD_ROLES_FUNCTION: OLD_ROLES_LOAD_SQL,
                            gm.LOAD_CROSSWALK_FUNCTION: gm.LOAD_CROSSWALK_FUNCTION_SQL.replace(
                                "shared.fantasy_team d", "football.dim_team d")}
        reg = pointed_registry()
        reg["other_tables"].append(copy.deepcopy(entry(roles_registry(), "app_role")))
        entry(reg, "choices")["columns"].append(col("note"))
        new = gm.desired_model(reg)
        parts = gm.split_drops(old, new, gm.diff(old, new))
        assert len(parts) == 2
        (first, first_state), (held, held_state) = parts
        unheld_sql, held_sql = gm.render(first), gm.render(held)
        assert "ADD COLUMN note" in unheld_sql and not mg.is_destructive(unheld_sql)
        assert held_state == new and mg.is_destructive(held_sql)
        for statement in ("DROP CONSTRAINT owner_crosswalk_team_key_fkey", "DELETE FROM shared.owner_crosswalk",
                          "DROP FUNCTION shared.load_app_roles(text[], text[])",
                          "CREATE OR REPLACE FUNCTION shared.load_owner_crosswalk"):
            assert statement in held_sql and statement not in unheld_sql
        rest = gm.diff(first_state, new)
        assert rest["refusals"] == [] and not rest["columns"] and rest["fk_retargets"] and rest["function_recreations"]

    def test_the_real_constants_name_the_crosswalk_key_and_the_role_loader_only(self):
        assert gm.RETARGETED_FKS == {("shared.owner_crosswalk", "owner_crosswalk_team_key_fkey"): (True, 675)}
        assert gm.RECREATED_FUNCTIONS == {gm.LOAD_ROLES_FUNCTION: ("(text[], text[])", 675)}
