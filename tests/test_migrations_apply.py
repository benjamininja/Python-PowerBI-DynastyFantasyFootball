import csv
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import generate_migrations as gm

URL = os.environ.get("TEST_DATABASE_URL")
if not URL:
    if os.environ.get("REQUIRE_TEST_DATABASE"):
        pytest.fail("REQUIRE_TEST_DATABASE is set but TEST_DATABASE_URL is not", pytrace=False)
    pytest.skip("TEST_DATABASE_URL is not set", allow_module_level=True)

from test_etl_storage import refuse_unless_throwaway

refuse_unless_throwaway(URL)

psycopg = pytest.importorskip("psycopg")

STATE = json.loads((REPO / "supabase" / gm.STATE_FILE).read_text(encoding="utf-8"))
TABLES = STATE["tables"]
PG_TYPE = {"text": "text", "integer": "integer", "double precision": "double precision",
           "boolean": "boolean", "date": "date", "timestamp": "timestamp without time zone",
           "timestamptz": "timestamp with time zone", "jsonb": "jsonb", "uuid": "uuid"}


AUTH_STUB = REPO / "tests" / "sql" / "auth_stub.sql"


@pytest.fixture(scope="module", autouse=True)
def auth_stub():
    """The stand-in for Supabase's auth setup, made only where absent. CI runs the
    same file before the migrations apply (they name auth.uid() and auth.identities);
    this makes a local database that missed it usable, and never touches a real one."""
    with psycopg.connect(URL, autocommit=True) as c:
        c.execute(AUTH_STUB.read_text(encoding="utf-8"))


@pytest.fixture()
def conn():
    with psycopg.connect(URL, autocommit=False) as c:
        yield c
        c.rollback()


def _refused(conn, role, sql):
    with conn.cursor() as cur:
        cur.execute(f"SET LOCAL ROLE {role}")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            cur.execute(sql)
    conn.rollback()


def test_columns_and_types_match_the_registry(conn):
    rows = conn.execute(
        "SELECT table_schema, table_name, column_name, data_type, is_nullable "
        "FROM information_schema.columns WHERE table_schema IN ('football','shared','ops','app') "
        "AND (table_schema, table_name) IN (SELECT table_schema, table_name FROM information_schema.tables "
        "WHERE table_type = 'BASE TABLE')").fetchall()
    found = {(s, t, c): (d, n) for s, t, c, d, n in rows}
    for spec in TABLES.values():
        for col in spec["columns"]:
            data_type, nullable = found[(spec["schema"], spec["name"], col["name"])]
            assert data_type == PG_TYPE[col["sql_type"]], (spec["name"], col["name"])
            if col["not_null"]:
                assert nullable == "NO", (spec["name"], col["name"])
    assert len(found) == sum(len(s["columns"]) for s in TABLES.values())


def test_every_table_has_rls_its_pk_and_deferrable_fks(conn):
    for spec in TABLES.values():
        qualified = f"{spec['schema']}.{spec['name']}"
        (rls,) = conn.execute("SELECT relrowsecurity FROM pg_class WHERE oid = %s::regclass", (qualified,)).fetchone()
        assert rls, qualified
        pk = conn.execute(
            "SELECT a.attname FROM pg_index i JOIN pg_attribute a ON a.attrelid = i.indrelid "
            "AND a.attnum = ANY(i.indkey) WHERE i.indrelid = %s::regclass AND i.indisprimary", (qualified,)).fetchall()
        assert {r[0] for r in pk} == set(spec["pk"]), qualified
        fks = conn.execute(
            "SELECT conname, condeferrable, condeferred FROM pg_constraint "
            "WHERE conrelid = %s::regclass AND contype = 'f'", (qualified,)).fetchall()
        assert {r[0] for r in fks} == {f["name"] for f in spec["fks"]}, qualified
        assert all(r[1] and r[2] for r in fks), qualified


def test_a_dim_row_can_be_deleted_and_reinserted_in_one_transaction(conn):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("INSERT INTO football.dim_season (season_id) VALUES ('S1')")
        cur.execute("INSERT INTO football.dim_division (season_id, conference, division_name) VALUES ('S1','A','D')")
        conn.commit()
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("DELETE FROM football.dim_season WHERE season_id = 'S1'")
        cur.execute("INSERT INTO football.dim_season (season_id) VALUES ('S1')")
        conn.commit()
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("SELECT count(*) FROM football.dim_division WHERE season_id = 'S1'")
        assert cur.fetchone()[0] == 1
        cur.execute("DELETE FROM football.dim_division WHERE season_id = 'S1'")
        cur.execute("DELETE FROM football.dim_season WHERE season_id = 'S1'")
        conn.commit()


def test_a_child_without_a_parent_is_refused_at_commit(conn):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("INSERT INTO football.dim_division (season_id, conference, division_name) VALUES ('NOPE','A','D')")
        with pytest.raises(psycopg.errors.ForeignKeyViolation):
            conn.commit()
    conn.rollback()


def test_etl_writer_writes_football_and_ops_but_not_shared_owner(conn):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("INSERT INTO ops.review_check (check_name, table_name, row_key, created_at) "
                    "VALUES ('c', 't', '{}', now())")
        cur.execute("SELECT count(*) FROM football.dim_season")
    conn.rollback()
    _refused(conn, "etl_writer", "SELECT * FROM shared.owner")


def test_etl_writer_can_call_the_pii_function(conn):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("SELECT * FROM shared.pii_token_hashes()")
        cur.fetchall()
    conn.rollback()


def test_etl_reader_reads_but_never_writes_or_sees_shared(conn):
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_reader")
        cur.execute("SELECT count(*) FROM football.dim_season")
        cur.execute("SELECT count(*) FROM ops.review_check")
    conn.rollback()
    _refused(conn, "etl_reader", "INSERT INTO football.dim_season (season_id) VALUES ('X')")
    _refused(conn, "etl_reader", "SELECT * FROM shared.owner")
    _refused(conn, "etl_reader", "SELECT * FROM shared.pii_token_hashes()")


def test_a_second_open_review_row_is_refused_until_the_first_is_resolved(conn):
    insert = ("INSERT INTO ops.review_check (check_name, table_name, row_key, created_at) "
              "VALUES ('c', 't', '{\"k\": 1}', %s)")
    conn.execute(insert, ("2026-01-01",))
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute(insert, ("2026-01-02",))
    conn.rollback()
    conn.execute(insert, ("2026-01-01",))
    conn.execute("UPDATE ops.review_check SET resolved_at = now() WHERE check_name = 'c'")
    conn.execute(insert, ("2026-01-02",))
    conn.rollback()


CHOICE_INSERT = ("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin) "
                 "VALUES ('S', 'T', 'x', %s, %s, %s)")
PAST, FUTURE = "now() - interval '1 hour'", "now() + interval '1 day'"


def _fails(conn, role, sql, error):
    conn.execute("SAVEPOINT guard")
    conn.execute(f"SET LOCAL ROLE {role}")
    with pytest.raises(error):
        conn.execute(sql)
    conn.execute("ROLLBACK TO SAVEPOINT guard")


def _count_as(conn, role, sql="SELECT count(*) FROM app.contract_choices"):
    conn.execute(f"SET LOCAL ROLE {role}")
    (n,) = conn.execute(sql).fetchone()
    conn.execute("RESET ROLE")
    return n


LATER_FINAL = "now() + interval '30 days'"
FINAL_ROW = ("now() - interval '2 hours'", "now() - interval '1 hour'")


def _deadline(conn, kind, when, final=LATER_FINAL):
    conn.execute("INSERT INTO ops.choice_deadline (season_id, choice_kind, deadline_at, final_at) "
                 f"VALUES ('S', %s, {when}, {final})", (kind,))


def _final(conn, kind="fa_keep"):
    _deadline(conn, kind, *FINAL_ROW)


def test_the_choices_table_has_its_key_its_checks_and_its_foreign_keys(conn):
    (pk,) = conn.execute(
        "SELECT array_agg(a.attname::text ORDER BY a.attnum) FROM pg_index i JOIN pg_attribute a "
        "ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) "
        "WHERE i.indrelid = 'app.contract_choices'::regclass AND i.indisprimary").fetchone()
    assert pk == ["season_id", "team_key", "scorer_id", "choice_kind"]
    fks = dict(conn.execute(
        "SELECT conname, confrelid::regclass::text FROM pg_constraint "
        "WHERE conrelid = 'app.contract_choices'::regclass AND contype = 'f'").fetchall())
    assert fks == {"contract_choices_season_id_fkey": "football.dim_season",
                   "contract_choices_team_key_fkey": "football.dim_fantasy_teams"}
    (checks,) = conn.execute("SELECT count(*) FROM pg_constraint WHERE conrelid = 'app.contract_choices'::regclass "
                             "AND contype = 'c'").fetchone()
    assert checks == 3


@pytest.mark.parametrize("kind,choice", [("resign", "resign"), ("resign", "decline"),
                                         ("fa_keep", "keep"), ("fa_keep", "let_go")])
def test_a_choice_that_belongs_to_its_kind_is_accepted(conn, kind, choice):
    conn.execute(CHOICE_INSERT, (kind, choice, "loader"))


@pytest.mark.parametrize("kind,choice,origin", [
    ("resign", "keep", "loader"), ("resign", "let_go", "loader"), ("fa_keep", "resign", "loader"),
    ("fa_keep", "decline", "loader"), ("other", "keep", "loader"), ("fa_keep", "keep", "elsewhere")])
def test_a_choice_outside_its_kind_or_an_origin_outside_the_two_is_refused(conn, kind, choice, origin):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(CHOICE_INSERT, (kind, choice, origin))
    conn.rollback()


def test_the_only_etl_grant_on_the_choices_table_is_the_writers_select(conn):
    grants = conn.execute(
        "SELECT a.privilege_type, coalesce(r.rolname, 'PUBLIC') FROM pg_class c "
        "CROSS JOIN LATERAL aclexplode(c.relacl) a LEFT JOIN pg_roles r ON r.oid = a.grantee "
        "WHERE c.oid = 'app.contract_choices'::regclass AND a.grantee <> c.relowner "
        "AND coalesce(r.rolname, 'PUBLIC') <> 'authenticated'").fetchall()
    assert grants == [("SELECT", "etl_writer")]


def test_the_writer_has_usage_on_app_and_the_reader_has_none(conn):
    assert conn.execute("SELECT has_schema_privilege('etl_writer', 'app', 'USAGE')").fetchone()[0]
    assert not conn.execute("SELECT has_schema_privilege('etl_reader', 'app', 'USAGE')").fetchone()[0]
    assert not conn.execute("SELECT has_schema_privilege('public', 'app', 'USAGE')").fetchone()[0]


def test_the_choices_table_has_one_etl_policy_and_it_is_the_writers_select(conn):
    rows = conn.execute("SELECT policyname, cmd, roles::text[] FROM pg_policies "
                        "WHERE schemaname = 'app' AND tablename = 'contract_choices' "
                        "AND NOT roles::text[] <@ ARRAY['authenticated']").fetchall()
    assert rows == [("etl_writer_select_after_deadline", "SELECT", ["etl_writer"])]


def test_the_reader_is_refused_on_app(conn):
    _fails(conn, "etl_reader", "SELECT * FROM app.contract_choices", psycopg.errors.InsufficientPrivilege)


def test_the_writer_reads_no_row_while_the_deadline_is_missing_or_ahead(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    assert _count_as(conn, "etl_writer") == 0
    _deadline(conn, "fa_keep", FUTURE)
    assert _count_as(conn, "etl_writer") == 0


def test_the_writer_reads_the_row_once_its_deadline_has_passed(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    _deadline(conn, "fa_keep", PAST)
    assert _count_as(conn, "etl_writer") == 1


def test_a_passed_deadline_of_another_kind_releases_nothing(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    _deadline(conn, "resign", PAST)
    assert _count_as(conn, "etl_writer") == 0


def test_the_writer_is_refused_an_insert_an_update_and_a_delete_on_the_choices_table(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    _deadline(conn, "fa_keep", PAST)
    for sql in ("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin) "
                "VALUES ('S', 'T', 'y', 'fa_keep', 'keep', 'loader')",
                "UPDATE app.contract_choices SET choice = 'let_go'",
                "DELETE FROM app.contract_choices"):
        _fails(conn, "etl_writer", sql, psycopg.errors.InsufficientPrivilege)


def test_changed_at_is_set_on_insert_and_moves_on_an_update_that_tries_to_set_it(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    first, ok = conn.execute("SELECT changed_at, changed_at BETWEEN now() AND clock_timestamp() "
                             "FROM app.contract_choices").fetchone()
    assert ok
    conn.execute("SELECT pg_sleep(0.05)")
    conn.execute("UPDATE app.contract_choices SET choice = 'let_go', changed_at = '2000-01-01'")
    (second,) = conn.execute("SELECT changed_at FROM app.contract_choices").fetchone()
    assert second > first


DEADLINE_WRITES = ("INSERT INTO ops.choice_deadline (season_id, choice_kind, deadline_at, final_at) "
                   "VALUES ('S', 'resign', now() - interval '1 hour', now() + interval '30 days')",
                   "UPDATE ops.choice_deadline SET deadline_at = now() - interval '1 hour'",
                   "DELETE FROM ops.choice_deadline")


def test_the_deadline_table_grants_both_etl_roles_select_and_nothing_else(conn):
    grants = conn.execute(
        "SELECT a.privilege_type, coalesce(r.rolname, 'PUBLIC') FROM pg_class c "
        "CROSS JOIN LATERAL aclexplode(c.relacl) a LEFT JOIN pg_roles r ON r.oid = a.grantee "
        "WHERE c.oid = 'ops.choice_deadline'::regclass AND a.grantee <> c.relowner "
        "ORDER BY 2").fetchall()
    assert grants == [("SELECT", "etl_reader"), ("SELECT", "etl_writer")]
    policies = conn.execute("SELECT policyname, cmd, roles::text[] FROM pg_policies "
                            "WHERE schemaname = 'ops' AND tablename = 'choice_deadline' "
                            "ORDER BY policyname").fetchall()
    assert policies == [("etl_reader_select", "SELECT", ["etl_reader"]),
                        ("etl_writer_select", "SELECT", ["etl_writer"])]


def test_both_etl_roles_read_the_deadline_table(conn):
    _deadline(conn, "fa_keep", FUTURE)
    for role in ("etl_writer", "etl_reader"):
        assert _count_as(conn, role, "SELECT count(*) FROM ops.choice_deadline") == 1


def test_the_writer_is_refused_every_write_on_a_deadline_row_ahead_and_passed(conn):
    _deadline(conn, "fa_keep", FUTURE)
    _deadline(conn, "resign", PAST)
    for sql in DEADLINE_WRITES:
        _fails(conn, "etl_writer", sql, psycopg.errors.InsufficientPrivilege)


def test_the_reader_is_refused_every_write_on_the_deadline_table(conn):
    _deadline(conn, "fa_keep", FUTURE)
    for sql in DEADLINE_WRITES:
        _fails(conn, "etl_reader", sql, psycopg.errors.InsufficientPrivilege)


def test_the_writer_cannot_open_a_choice_by_writing_a_deadline(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    _deadline(conn, "fa_keep", FUTURE)
    _fails(conn, "etl_writer", DEADLINE_WRITES[1], psycopg.errors.InsufficientPrivilege)
    assert _count_as(conn, "etl_writer") == 0


def test_the_owner_can_move_and_delete_a_deadline_still_ahead(conn):
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute("UPDATE ops.choice_deadline SET deadline_at = now() + interval '2 days'")
    conn.execute("UPDATE ops.choice_deadline SET deadline_at = now() - interval '1 hour'")
    _fails(conn, "NONE", "DELETE FROM ops.choice_deadline", psycopg.errors.RaiseException)
    _deadline(conn, "resign", FUTURE)
    conn.execute("DELETE FROM ops.choice_deadline WHERE choice_kind = 'resign'")


def test_a_passed_deadline_cannot_be_changed_or_deleted_even_by_the_owner(conn):
    _deadline(conn, "fa_keep", PAST)
    for sql in ("UPDATE ops.choice_deadline SET deadline_at = now() + interval '1 year'",
                "DELETE FROM ops.choice_deadline"):
        _fails(conn, "NONE", sql, psycopg.errors.RaiseException)


def test_a_deadline_row_can_be_inserted_after_its_instant_has_passed(conn):
    _deadline(conn, "fa_keep", PAST)
    assert _count_as(conn, "etl_reader", "SELECT count(*) FROM ops.choice_deadline") == 1


def test_the_loaders_file_leaves_an_owners_row_alone_and_updates_a_loader_row(conn):
    import load_contract_choices as loader
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "app"))
    conn.execute("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin) "
                 "VALUES ('S', 'T', 'y', 'fa_keep', 'keep', 'loader')")
    rows = [{"team_key": "T", "scorer_id": s, "choice": "let_go", "locked_value": 5.0} for s in ("x", "y", "z")]
    body = loader.sql_file("S", rows).replace("BEGIN;\n", "").replace("COMMIT;\n", "")
    written, left_alone = conn.execute(body).fetchone()
    assert (written, left_alone) == (2, 1)
    got = dict(conn.execute("SELECT scorer_id, choice || '/' || origin || '/' || coalesce(locked_value::text, '-') "
                            "FROM app.contract_choices").fetchall())
    assert got == {"x": "keep/app/-", "y": "let_go/loader/5", "z": "let_go/loader/5"}


def test_the_trigger_functions_are_in_ops_closed_to_everyone_and_only_the_two_writers_guards_are_definers(conn):
    rows = conn.execute(
        "SELECT p.proname, p.prosecdef, p.proconfig, "
        "(SELECT count(*) FROM aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a "
        " WHERE a.grantee = 0), "
        "(SELECT count(*) FROM aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a "
        " WHERE a.grantee <> p.proowner) "
        "FROM pg_proc p WHERE p.pronamespace = 'ops'::regnamespace ORDER BY p.proname").fetchall()
    assert [r[0] for r in rows] == ["guard_review_decision", "record_choice_history", "refuse_passed_deadline_change",
                                    "set_changed_at"]
    for name, definer, config, to_public, to_others in rows:
        assert definer is (name in ("record_choice_history", "guard_review_decision")), name
        assert "search_path=" in "".join(config or []) and to_public == 0 and to_others == 0, name
    for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
        for function in ("ops.record_choice_history()", "ops.guard_review_decision()"):
            assert not conn.execute("SELECT has_function_privilege(%s, %s, 'EXECUTE')",
                                    (role, function)).fetchone()[0], (role, function)
    assert conn.execute("SELECT count(*) FROM pg_proc WHERE pronamespace = 'app'::regnamespace").fetchone()[0] == 0


# --- the owner policies (ADR-0025 decisions 2, 3 and 6; #548 brief 3) -------------
# Made-up users, ids and teams. U1 and U2 co-own team T, U3 owns T2, U4 signed in
# with a Discord identity the crosswalk does not list, U5 has no Discord identity
# (a GitHub one whose id equals U1's Discord id), U6 owns both T and T2.
U1, U2, U3, U4, U5, U6 = (f"00000000-0000-0000-0000-00000000000{n}" for n in range(1, 7))
DISCORD = {U1: "11111111111111111", U2: "22222222222222222", U3: "33333333333333333",
           U4: "44444444444444444", U6: "66666666666666666"}
CROSSWALK = [("T", U1), ("T", U2), ("T2", U3), ("T", U6), ("T2", U6)]
OWN_INSERT = ("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin, "
              "changed_by) VALUES ('S', %s, %s, %s, 'keep', %s, %s)")
SHARE_INSERT = "INSERT INTO app.team_choice_sharing (season_id, team_key, shared, changed_by) VALUES ('S', %s, %s, %s)"


def _world(conn):
    for uid, discord_id in DISCORD.items():
        conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'discord', %s)",
                     (uid, discord_id))
    conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'github', %s)",
                 (U5, DISCORD[U1]))
    for team, uid in CROSSWALK:
        conn.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES (%s, %s)",
                     (team, DISCORD[uid]))


def _as(conn, uid, role="authenticated"):
    conn.execute("SELECT set_config('request.jwt.claim.sub', %s, true)", (uid,))
    conn.execute(f"SET LOCAL ROLE {role}")


def _do(conn, uid, sql, params=()):
    """Run `sql` as the signed-in user `uid` and give back the row count."""
    _as(conn, uid)
    try:
        return conn.execute(sql, params).rowcount
    finally:
        conn.execute("RESET ROLE")


def _read(conn, uid, sql="SELECT count(*) FROM app.contract_choices", params=()):
    _as(conn, uid)
    try:
        return conn.execute(sql, params).fetchone()[0]
    finally:
        conn.execute("RESET ROLE")


def _denied(conn, uid, sql, params=(), role="authenticated", error=psycopg.errors.InsufficientPrivilege):
    """`sql` raises `error`, run as the signed-in user `uid`, or as the table owner when `uid` is None."""
    conn.execute("SAVEPOINT guard")
    if uid is not None:
        _as(conn, uid, role)
    with pytest.raises(error):
        conn.execute(sql, params)
    conn.execute("ROLLBACK TO SAVEPOINT guard")


def _choice(conn):
    return conn.execute("SELECT choice, origin, changed_by::text FROM app.contract_choices "
                        "WHERE scorer_id = 'x'").fetchone()


def test_an_owner_writes_their_own_team_before_the_deadline(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    assert _do(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "app", U1)) == 1
    assert _choice(conn) == ("keep", "app", U1)
    update = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
    assert _do(conn, U1, update, (U1,)) == 1
    assert _choice(conn) == ("let_go", "app", U1)


def test_a_co_owner_writes_the_same_team_and_changed_by_is_the_one_who_wrote(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    assert _do(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "app", U1)) == 1
    update = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
    assert _do(conn, U2, update, (U2,)) == 1
    assert _choice(conn) == ("let_go", "app", U2)


def test_an_owner_of_two_teams_writes_both(conn):
    _world(conn)
    _deadline(conn, "resign", FUTURE)
    for team in ("T", "T2"):
        assert _do(conn, U6, OWN_INSERT.replace("'keep'", "'resign'"), (team, "x", "resign", "app", U6)) == 1


def test_a_discord_identity_with_its_id_in_the_crosswalk_is_the_only_way_to_a_team(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    assert _read(conn, U1, "SELECT count(*) FROM shared.caller_team_keys()") == 1
    assert _read(conn, U6, "SELECT count(*) FROM shared.caller_team_keys()") == 2
    assert _read(conn, U4, "SELECT count(*) FROM shared.caller_team_keys()") == 0
    assert _read(conn, U5, "SELECT count(*) FROM shared.caller_team_keys()") == 0


def test_another_teams_owner_a_user_with_no_crosswalk_row_and_a_signed_out_caller_are_refused(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    for uid in (U3, U4, U5, "00000000-0000-0000-0000-0000000000ff"):
        _denied(conn, uid, OWN_INSERT, ("T", "x", "fa_keep", "app", uid))
    conn.execute("SELECT set_config('request.jwt.claim.sub', '', true)")
    _denied(conn, "", OWN_INSERT, ("T", "x", "fa_keep", "app", None))


def test_another_teams_owner_cannot_change_a_row_that_stays_hidden_from_them(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    update = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
    assert _do(conn, U3, update, (U3,)) == 0
    assert _do(conn, U4, update, (U4,)) == 0
    assert _choice(conn) == ("keep", "app", U1)


@pytest.mark.parametrize("origin,changed_by", [("loader", U1), ("app", U2), ("app", None), ("loader", None)])
def test_a_forged_origin_or_changed_by_is_refused_on_insert(conn, origin, changed_by):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", origin, changed_by))


@pytest.mark.parametrize("set_clause", ["origin = 'loader', changed_by = '" + U1 + "'",
                                        "origin = 'app', changed_by = '" + U2 + "'",
                                        "origin = 'app', changed_by = NULL"])
def test_a_forged_origin_or_changed_by_is_refused_on_update(conn, set_clause):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    _denied(conn, U1, f"UPDATE app.contract_choices SET choice = 'let_go', {set_clause} WHERE scorer_id = 'x'")


def test_an_update_that_moves_a_row_to_another_team_is_refused(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    _denied(conn, U1, "UPDATE app.contract_choices SET team_key = 'T2' WHERE scorer_id = 'x'")


def test_locked_value_and_changed_at_cannot_be_written_by_an_owner(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U1, "INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, "
                      "origin, changed_by, locked_value) VALUES ('S', 'T', 'x', 'fa_keep', 'keep', 'app', %s, 9)",
            (U1,))
    _denied(conn, U1, "INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, "
                      "origin, changed_by, changed_at) VALUES ('S', 'T', 'x', 'fa_keep', 'keep', 'app', %s, "
                      "'2000-01-01')", (U1,))
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    _denied(conn, U1, "UPDATE app.contract_choices SET locked_value = 1 WHERE scorer_id = 'x'")
    _denied(conn, U1, "UPDATE app.contract_choices SET changed_at = '2000-01-01' WHERE scorer_id = 'x'")


def test_changed_at_moves_when_an_owner_updates_a_row(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    (first,) = conn.execute("SELECT changed_at FROM app.contract_choices").fetchone()
    conn.execute("SELECT pg_sleep(0.05)")
    update = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
    assert _do(conn, U1, update, (U1,)) == 1
    (second,) = conn.execute("SELECT changed_at FROM app.contract_choices").fetchone()
    assert second > first


def test_no_owner_deletes_a_row(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    _denied(conn, U1, "DELETE FROM app.contract_choices")
    _denied(conn, U1, "DELETE FROM app.team_choice_sharing")


@pytest.mark.parametrize("state", ["passed", "final", "none"])
def test_every_owner_write_is_refused_once_the_deadline_has_passed_and_with_no_deadline_row(conn, state):
    _world(conn)
    if state == "passed":
        _deadline(conn, "fa_keep", PAST)
    elif state == "final":
        _final(conn)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "app", U1))
    _denied(conn, U1, OWN_INSERT, ("T", "y", "fa_keep", "app", U1))
    update = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
    assert _do(conn, U1, update, (U1,)) == 0
    assert _choice(conn) == ("keep", "app", U1)


def test_an_open_deadline_of_the_other_kind_does_not_open_a_write(conn):
    _world(conn)
    _deadline(conn, "resign", FUTURE)
    _denied(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "app", U1))


def _choices_seen_by(conn, uid):
    return _read(conn, uid, "SELECT count(*) FROM app.contract_choices WHERE scorer_id = 'x'")


@pytest.mark.parametrize("state,others,owner", [("open", 0, 1), ("passed", 1, 1), ("final", 1, 1), ("none", 0, 1)])
def test_a_row_is_private_while_open_public_once_passed_or_final_and_private_with_no_deadline_row(
        conn, state, others, owner):
    _world(conn)
    if state == "final":
        _final(conn)
    elif state != "none":
        _deadline(conn, "fa_keep", FUTURE if state == "open" else PAST)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    for uid in (U3, U4, U5):
        assert _choices_seen_by(conn, uid) == others, (state, uid)
    for uid in (U1, U2, U6):
        assert _choices_seen_by(conn, uid) == owner, (state, uid)


def test_a_passed_deadline_of_another_kind_releases_no_row(conn):
    _world(conn)
    _deadline(conn, "resign", PAST)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    assert _choices_seen_by(conn, U3) == 0


def test_another_team_reads_a_row_while_the_teams_toggle_is_on_and_not_before_or_after(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    assert _choices_seen_by(conn, U3) == 0
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T', false)")
    assert _choices_seen_by(conn, U3) == 0
    conn.execute("UPDATE app.team_choice_sharing SET shared = true")
    assert _choices_seen_by(conn, U3) == 1 and _choices_seen_by(conn, U4) == 1
    conn.execute("UPDATE app.team_choice_sharing SET shared = false")
    assert _choices_seen_by(conn, U3) == 0


def test_a_toggle_for_another_season_or_team_shows_nothing(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T2', true)")
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('OTHER', 'T', true)")
    assert _choices_seen_by(conn, U3) == 0 and _choices_seen_by(conn, U4) == 0


def test_every_signed_in_user_reads_every_toggle(conn):
    _world(conn)
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T', false)")
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T2', true)")
    for uid in (U1, U3, U4, U5):
        assert _read(conn, uid, "SELECT count(*) FROM app.team_choice_sharing") == 2


def test_an_owner_writes_their_toggle_while_one_of_the_two_windows_is_open(conn):
    _world(conn)
    _deadline(conn, "resign", PAST)
    _deadline(conn, "fa_keep", FUTURE)
    assert _do(conn, U1, SHARE_INSERT, ("T", True, U1)) == 1
    update = "UPDATE app.team_choice_sharing SET shared = false, changed_by = %s WHERE team_key = 'T'"
    assert _do(conn, U2, update, (U2,)) == 1
    assert conn.execute("SELECT shared, changed_by::text FROM app.team_choice_sharing").fetchone() == (False, U2)


@pytest.mark.parametrize("deadlines", [(), (("resign", PAST),), (("resign", PAST), ("fa_keep", PAST))])
def test_a_toggle_write_is_refused_with_no_window_open(conn, deadlines):
    _world(conn)
    for kind, when in deadlines:
        _deadline(conn, kind, when)
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T2', false)")
    _denied(conn, U6, SHARE_INSERT, ("T", True, U6))
    update = "UPDATE app.team_choice_sharing SET shared = true, changed_by = %s WHERE team_key = 'T2'"
    assert _do(conn, U6, update, (U6,)) == 0
    assert conn.execute("SELECT shared FROM app.team_choice_sharing").fetchone() == (False,)


def test_a_toggle_write_for_another_team_or_with_a_forged_changed_by_is_refused(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U3, SHARE_INSERT, ("T", True, U3))
    _denied(conn, U4, SHARE_INSERT, ("T", True, U4))
    _denied(conn, U1, SHARE_INSERT, ("T", True, U2))
    _denied(conn, U1, SHARE_INSERT, ("T", True, None))
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T', false)")
    update = "UPDATE app.team_choice_sharing SET shared = true, changed_by = %s WHERE team_key = 'T'"
    assert _do(conn, U3, update, (U3,)) == 0
    _denied(conn, U1, update, (U2,))


def test_changed_at_cannot_be_written_on_a_toggle_and_moves_on_update(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U1, "INSERT INTO app.team_choice_sharing (season_id, team_key, shared, changed_by, changed_at) "
                      "VALUES ('S', 'T', true, %s, '2000-01-01')", (U1,))
    assert _do(conn, U1, SHARE_INSERT, ("T", True, U1)) == 1
    (first,) = conn.execute("SELECT changed_at FROM app.team_choice_sharing").fetchone()
    conn.execute("SELECT pg_sleep(0.05)")
    assert _do(conn, U1, "UPDATE app.team_choice_sharing SET shared = false, changed_by = %s", (U1,)) == 1
    (second,) = conn.execute("SELECT changed_at FROM app.team_choice_sharing").fetchone()
    assert second > first
    _denied(conn, U1, "UPDATE app.team_choice_sharing SET changed_at = '2000-01-01'")


def test_the_crosswalk_is_unreadable_and_unwritable_to_every_role_but_its_owner(conn):
    _world(conn)
    for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
        _denied(conn, U1, "SELECT * FROM shared.owner_crosswalk", role=role)
        _denied(conn, U1, "INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) "
                          "VALUES ('T9', '99999999999999999')", role=role)
    (rls,) = conn.execute("SELECT relrowsecurity FROM pg_class WHERE oid = 'shared.owner_crosswalk'::regclass").fetchone()
    assert rls
    assert not conn.execute("SELECT count(*) FROM pg_policies WHERE tablename = 'owner_crosswalk'").fetchone()[0]


@pytest.mark.parametrize("role", ["anon", "etl_writer", "etl_reader"])
@pytest.mark.parametrize("call", ["SELECT * FROM shared.caller_team_keys()",
                                  "SELECT shared.choice_window('S', 'fa_keep')",
                                  "SELECT shared.caller_is_commissioner_for('T')",
                                  "SELECT shared.caller_is_app_admin()",
                                  "SELECT * FROM shared.choice_windows()",
                                  "SELECT * FROM shared.caller_roles()",
                                  "SELECT shared.caller_is_league_commissioner('football')",
                                  "SELECT * FROM shared.review_open_fuzzy_matches()",
                                  "SELECT * FROM shared.review_open_fantrax_crosswalk()",
                                  "SELECT * FROM shared.review_open_dynasty_crosswalk()",
                                  "SELECT * FROM shared.review_open_checks()",
                                  "SELECT * FROM shared.review_refused()"])
def test_the_twelve_definer_functions_cannot_be_called_by_anon_or_an_etl_role(conn, role, call):
    _world(conn)
    _denied(conn, U1, call, role=role)


def test_signed_in_callers_get_only_their_own_teams_and_a_state_from_the_window_function(conn):
    _world(conn)
    window = "SELECT shared.choice_window('S', 'fa_keep')"
    assert _read(conn, U1, window) == "none"
    _deadline(conn, "fa_keep", FUTURE)
    assert _read(conn, U1, window) == "open"
    conn.execute("UPDATE ops.choice_deadline SET deadline_at = now() - interval '1 hour'")
    assert _read(conn, U4, window) == "passed"


def test_the_window_function_gives_each_of_its_four_states_from_one_row(conn):
    _world(conn)
    window = "SELECT shared.choice_window('S', 'fa_keep')"
    assert [_read(conn, U1, window)] == ["none"]
    for deadline, final, expected in (("now() + interval '1 day'", "now() + interval '2 days'", "open"),
                                      ("now() - interval '1 hour'", "now() + interval '2 days'", "passed"),
                                      ("now() - interval '2 hours'", "now() - interval '1 hour'", "final")):
        conn.execute("SAVEPOINT state_row")
        _deadline(conn, "fa_keep", deadline, final)
        assert _read(conn, U1, window) == expected
        conn.execute("ROLLBACK TO SAVEPOINT state_row")
    _deadline(conn, "resign", FUTURE)
    assert _read(conn, U1, window) == "none"


def test_a_final_instant_not_later_than_the_deadline_is_refused_and_the_column_is_required(conn):
    for deadline, final in (("now() + interval '1 day'", "now() + interval '1 day'"),
                            ("now() + interval '1 day'", "now() + interval '1 hour'")):
        conn.execute("SAVEPOINT bad_row")
        with pytest.raises(psycopg.errors.CheckViolation):
            _deadline(conn, "fa_keep", deadline, final)
        conn.execute("ROLLBACK TO SAVEPOINT bad_row")
    conn.execute("SAVEPOINT bad_row")
    with pytest.raises(psycopg.errors.NotNullViolation):
        conn.execute("INSERT INTO ops.choice_deadline (season_id, choice_kind, deadline_at) "
                     "VALUES ('S', 'fa_keep', now() + interval '1 day')")
    conn.execute("ROLLBACK TO SAVEPOINT bad_row")
    assert conn.execute("SELECT column_default FROM information_schema.columns WHERE table_schema = 'ops' "
                        "AND table_name = 'choice_deadline' AND column_name = 'final_at'").fetchone() == (None,)


def test_a_final_row_cannot_be_changed_or_deleted_even_by_the_owner(conn):
    _final(conn)
    for sql in ("UPDATE ops.choice_deadline SET final_at = now() + interval '1 year'",
                "DELETE FROM ops.choice_deadline"):
        _fails(conn, "NONE", sql, psycopg.errors.RaiseException)


def test_a_choice_row_stays_readable_to_every_signed_in_user_in_final(conn):
    _world(conn)
    _final(conn)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    for uid in (U1, U2, U3, U4, U5, U6):
        assert _choices_seen_by(conn, uid) == 1, uid
    assert _count_as(conn, "etl_writer") == 1


def test_anon_reads_and_writes_nothing_anywhere(conn):
    _world(conn)
    _deadline(conn, "fa_keep", PAST)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    for sql in ("SELECT * FROM app.contract_choices", "SELECT * FROM app.team_choice_sharing",
                "SELECT * FROM app.contract_choice_history", "SELECT * FROM football.dim_season", "SELECT * FROM ops.choice_deadline",
                "SELECT * FROM shared.owner_crosswalk", "SELECT * FROM shared.owner",
                OWN_INSERT % ("'T'", "'z'", "'fa_keep'", "'app'", "NULL"),
                "UPDATE app.contract_choices SET choice = 'let_go'", "DELETE FROM app.contract_choices"):
        _denied(conn, U1, sql, role="anon")
    held = conn.execute(
        "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname IN ('football', 'shared', 'ops', 'app') AND c.relkind IN ('r', 'p') "
        "AND has_table_privilege('anon', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')").fetchone()[0]
    assert held == 0
    for schema in ("football", "shared", "ops", "app"):
        assert not conn.execute("SELECT has_schema_privilege('anon', %s, 'USAGE')", (schema,)).fetchone()[0]


def test_authenticated_holds_usage_on_app_and_shared_and_no_table_outside_app(conn):
    for schema, usage in (("app", True), ("shared", True), ("football", False), ("ops", False)):
        got = conn.execute("SELECT has_schema_privilege('authenticated', %s, 'USAGE')", (schema,)).fetchone()[0]
        assert got is usage, schema
    held = conn.execute(
        "SELECT n.nspname, c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname IN ('football', 'shared', 'ops') AND c.relkind IN ('r', 'p') "
        "AND has_table_privilege('authenticated', c.oid, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')"
    ).fetchall()
    assert held == []
    for table in ("app.contract_choices", "app.team_choice_sharing"):
        for privilege in ("DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
            assert not conn.execute("SELECT has_table_privilege('authenticated', %s, %s)",
                                    (table, privilege)).fetchone()[0], (table, privilege)
    for privilege in ("INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
        assert not conn.execute("SELECT has_table_privilege('authenticated', 'app.contract_choice_history', %s)",
                                (privilege,)).fetchone()[0], privilege
    assert conn.execute("SELECT has_table_privilege('authenticated', 'app.contract_choice_history', 'SELECT')"
                        ).fetchone()[0]
    for column in ("history_id", "choice", "origin", "changed_at", "action_id", "recorded_at"):
        for privilege in ("INSERT", "UPDATE"):
            assert not conn.execute("SELECT has_column_privilege('authenticated', 'app.contract_choice_history', "
                                    "%s, %s)", (column, privilege)).fetchone()[0], (column, privilege)


def test_authenticated_holds_the_columns_the_adr_names_and_never_locked_value_or_changed_at(conn):
    def can(table, column, privilege):
        return conn.execute("SELECT has_column_privilege('authenticated', %s, %s, %s)",
                            (table, column, privilege)).fetchone()[0]
    for column in ("season_id", "team_key", "scorer_id", "choice_kind", "choice", "origin", "changed_by"):
        assert can("app.contract_choices", column, "INSERT"), column
    for column in ("choice", "origin", "changed_by"):
        assert can("app.contract_choices", column, "UPDATE"), column
    for column in ("season_id", "team_key", "scorer_id", "choice_kind", "locked_value", "changed_at"):
        assert not can("app.contract_choices", column, "UPDATE"), column
    for column in ("locked_value", "changed_at"):
        assert not can("app.contract_choices", column, "INSERT"), column
    for column in ("season_id", "team_key", "shared", "changed_by"):
        assert can("app.team_choice_sharing", column, "INSERT"), column
    for column in ("shared", "changed_by"):
        assert can("app.team_choice_sharing", column, "UPDATE"), column
    for column in ("changed_at", "season_id", "team_key"):
        assert not can("app.team_choice_sharing", column, "UPDATE"), column
    assert not can("app.team_choice_sharing", "changed_at", "INSERT")


def test_the_etl_roles_keep_their_posture_on_app(conn):
    for table in ("app.contract_choices", "app.team_choice_sharing", "app.contract_choice_history"):
        for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE"):
            assert not conn.execute("SELECT has_table_privilege('etl_reader', %s, %s)",
                                    (table, privilege)).fetchone()[0], (table, privilege)
    for role in ("etl_writer", "etl_reader"):
        assert not conn.execute("SELECT has_table_privilege(%s, 'app.contract_choice_history', "
                                "'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')", (role,)).fetchone()[0], role
    assert not conn.execute("SELECT has_table_privilege('etl_writer', 'app.team_choice_sharing', "
                            "'SELECT,INSERT,UPDATE,DELETE')").fetchone()[0]
    assert conn.execute("SELECT has_table_privilege('etl_writer', 'app.contract_choices', 'SELECT')").fetchone()[0]
    assert not conn.execute("SELECT has_table_privilege('etl_writer', 'app.contract_choices', "
                            "'INSERT,UPDATE,DELETE')").fetchone()[0]
    for role in ("etl_writer", "etl_reader"):
        assert not conn.execute("SELECT has_table_privilege(%s, 'shared.owner_crosswalk', "
                                "'SELECT,INSERT,UPDATE,DELETE')", (role,)).fetchone()[0]


DEFINERS = ("caller_is_app_admin", "caller_is_commissioner_for", "caller_is_league_commissioner", "caller_roles",
            "caller_team_keys", "choice_window", "choice_windows", "review_open_checks",
            "review_open_dynasty_crosswalk", "review_open_fantrax_crosswalk", "review_open_fuzzy_matches",
            "review_refused")
LOAD_FUNCTIONS = ("load_app_roles", "load_leagues", "load_owner_crosswalk", "load_teams")
SHARED_FUNCTIONS_TODAY = 1 + len(LOAD_FUNCTIONS)


def test_the_functions_in_shared_are_the_pii_hash_the_four_loaders_and_the_twelve_definers_and_no_others(conn):
    names = [r[0] for r in conn.execute("SELECT proname FROM pg_proc WHERE pronamespace = 'shared'::regnamespace "
                                        "ORDER BY proname").fetchall()]
    assert names == ["caller_is_app_admin", "caller_is_commissioner_for", "caller_is_league_commissioner",
                     "caller_roles", "caller_team_keys", "choice_window", "choice_windows", "load_app_roles",
                     "load_leagues", "load_owner_crosswalk", "load_teams", "pii_token_hashes", "review_open_checks",
                     "review_open_dynasty_crosswalk", "review_open_fantrax_crosswalk", "review_open_fuzzy_matches",
                     "review_refused"]
    assert len(names) == SHARED_FUNCTIONS_TODAY + len(DEFINERS) == 17


def test_no_function_in_shared_but_the_twelve_definers_is_executable_by_authenticated_anon_or_public(conn):
    rows = conn.execute("SELECT p.proname, p.oid FROM pg_proc p WHERE p.pronamespace = 'shared'::regnamespace").fetchall()
    others = [(name, oid) for name, oid in rows if name not in DEFINERS]
    assert others
    for name, oid in others:
        for role in ("authenticated", "anon", "public"):
            assert not conn.execute("SELECT has_function_privilege(%s, %s, 'EXECUTE')", (role, oid)).fetchone()[0], \
                (name, role)


def test_the_twelve_definers_are_executable_by_authenticated_alone_and_pin_the_search_path(conn):
    rows = conn.execute("SELECT p.proname, p.prosecdef, p.proconfig, p.oid FROM pg_proc p "
                        "WHERE p.pronamespace = 'shared'::regnamespace AND p.proname = ANY(%s)",
                        (list(DEFINERS),)).fetchall()
    assert sorted(r[0] for r in rows) == sorted(DEFINERS)
    for name, definer, config, oid in rows:
        assert definer and any(c.replace(" ", "") in ('search_path=""', "search_path=") for c in (config or [])), name
        assert conn.execute("SELECT has_function_privilege('authenticated', %s, 'EXECUTE')", (oid,)).fetchone()[0]
        for role in ("anon", "public", "etl_writer", "etl_reader"):
            assert not conn.execute("SELECT has_function_privilege(%s, %s, 'EXECUTE')", (role, oid)).fetchone()[0], \
                (name, role)


def test_the_pii_hash_function_stays_with_the_writer_alone(conn):
    (oid,) = conn.execute("SELECT 'shared.pii_token_hashes()'::regprocedure::oid").fetchone()
    for role, expected in (("etl_writer", True), ("etl_reader", False), ("authenticated", False),
                           ("anon", False), ("public", False)):
        got = conn.execute("SELECT has_function_privilege(%s, %s, 'EXECUTE')", (role, oid)).fetchone()[0]
        assert got is expected, role


def test_the_pii_hash_list_holds_the_sha256_of_each_crosswalk_id_and_never_the_id(conn):
    import hashlib
    _world(conn)
    conn.execute("INSERT INTO shared.owner (owner_id, team_key, human_name, fantrax_username) "
                 "VALUES ('o1', 'T', 'Test Person', 'testuser')")
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("SELECT * FROM shared.pii_token_hashes()")
        got = {r[0] for r in cur.fetchall()}
    conn.rollback()

    def digest(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
    listed = {DISCORD[uid] for _, uid in CROSSWALK}
    assert listed and {digest(i) for i in listed} <= got
    assert digest(DISCORD[U4]) not in got
    assert {digest("test"), digest("person"), digest("testuser")} <= got
    assert not set(DISCORD.values()) & got


def test_the_signed_in_policies_are_the_fourteen_named_and_all_for_authenticated(conn):
    rows = conn.execute("SELECT tablename, policyname, cmd, roles::text[] FROM pg_policies WHERE schemaname = 'app' "
                        "AND roles::text[] <@ ARRAY['authenticated'] ORDER BY 1, 2").fetchall()
    assert [(t, p, c) for t, p, c, _ in rows] == [
        ("contract_choice_history", "owner_select_own_team", "SELECT"),
        ("contract_choice_history", "signed_in_select_after_deadline", "SELECT"),
        ("contract_choice_history", "signed_in_select_shared_team", "SELECT"),
        ("contract_choices", "owner_insert_own_team_while_open", "INSERT"),
        ("contract_choices", "owner_select_own_team", "SELECT"),
        ("contract_choices", "owner_update_own_team_while_open", "UPDATE"),
        ("contract_choices", "signed_in_select_after_deadline", "SELECT"),
        ("contract_choices", "signed_in_select_shared_team", "SELECT"),
        ("review_decision", "resolver_insert", "INSERT"),
        ("review_decision", "resolver_select", "SELECT"),
        ("review_decision", "resolver_withdraw", "UPDATE"),
        ("team_choice_sharing", "owner_insert_own_team_while_open", "INSERT"),
        ("team_choice_sharing", "owner_update_own_team_while_open", "UPDATE"),
        ("team_choice_sharing", "signed_in_select_all", "SELECT")]
    assert all(r[3] == ["authenticated"] for r in rows)


# --- the page's read path: views in app over shared functions (ADR-0026 decision 10 point 1; #670, #801) ---
VIEWS = STATE["views"]
VIEW_WRITES = ("INSERT INTO app.choice_windows (season_id, choice_kind, state) VALUES ('S', 'resign', 'open')",
               "UPDATE app.choice_windows SET state = 'final'", "DELETE FROM app.choice_windows",
               "INSERT INTO app.my_teams (team_key) VALUES ('T9')", "UPDATE app.my_teams SET team_key = 'T9'",
               "DELETE FROM app.my_teams",
               "INSERT INTO app.my_roles (role, league_key) VALUES ('app_admin', '*')",
               "UPDATE app.my_roles SET role = 'app_admin'", "DELETE FROM app.my_roles")


def _rows_as(conn, uid, sql):
    _as(conn, uid)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.execute("RESET ROLE")


def test_app_holds_the_eight_views_every_one_with_security_invoker_on_and_no_function(conn):
    rows = conn.execute("SELECT c.relname, c.reloptions FROM pg_class c WHERE c.relnamespace = 'app'::regnamespace "
                        "AND c.relkind IN ('v', 'm') ORDER BY 1").fetchall()
    assert [r[0] for r in rows] == ["choice_windows", "my_roles", "my_teams", "review_open_checks",
                                    "review_open_dynasty_crosswalk", "review_open_fantrax_crosswalk",
                                    "review_open_fuzzy_matches", "review_refused"]
    assert sorted(f"app.{r[0]}" for r in rows) == sorted(VIEWS)
    for name, options in rows:
        assert "security_invoker=true" in (options or []), name
    assert conn.execute("SELECT count(*) FROM pg_proc WHERE pronamespace = 'app'::regnamespace").fetchone()[0] == 0


def test_each_view_returns_the_columns_the_registry_names_and_none_a_discord_id_fills(conn):
    for spec in VIEWS.values():
        cols = conn.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = %s "
                            "AND table_name = %s ORDER BY ordinal_position", (spec["schema"], spec["name"])).fetchall()
        assert [c[0] for c in cols] == spec["columns"], spec["name"]
        assert not [c for c in spec["columns"] if "discord" in c], spec["name"]


def test_authenticated_reads_both_views_and_anon_and_the_etl_roles_are_refused(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    assert _read(conn, U1, "SELECT count(*) FROM app.choice_windows") == 1
    assert _read(conn, U1, "SELECT count(*) FROM app.my_teams") == 1
    for role in ("anon", "etl_writer", "etl_reader"):
        for name in VIEWS:
            _denied(conn, U1, f"SELECT * FROM {name}", role=role)
    for name in VIEWS:
        for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
            for role in ("anon", "etl_writer", "etl_reader", "public", "authenticated"):
                held = conn.execute("SELECT has_table_privilege(%s, %s, %s)", (role, name, privilege)).fetchone()[0]
                assert held is (role == "authenticated" and privilege == "SELECT"), (name, role, privilege)


def test_the_windows_view_gives_each_state_from_its_row_and_no_row_for_none(conn):
    _world(conn)
    sql = "SELECT season_id, choice_kind, state, deadline_at, final_at FROM app.choice_windows ORDER BY choice_kind"
    assert _rows_as(conn, U4, sql) == []
    for deadline, final, expected in (("now() + interval '1 day'", "now() + interval '2 days'", "open"),
                                      ("now() - interval '1 hour'", "now() + interval '2 days'", "passed"),
                                      (*FINAL_ROW, "final")):
        conn.execute("SAVEPOINT state_row")
        _deadline(conn, "fa_keep", deadline, final)
        (row,) = conn.execute("SELECT season_id, choice_kind, deadline_at, final_at FROM ops.choice_deadline").fetchall()
        assert _rows_as(conn, U4, sql) == [(row[0], row[1], expected, row[2], row[3])]
        conn.execute("ROLLBACK TO SAVEPOINT state_row")


def test_the_windows_view_gives_one_row_per_window_each_with_choice_windows_answer(conn):
    _world(conn)
    _deadline(conn, "resign", FUTURE)
    _final(conn, "fa_keep")
    assert _rows_as(conn, U1, "SELECT choice_kind, state FROM app.choice_windows ORDER BY 1") == [
        ("fa_keep", "final"), ("resign", "open")]
    for kind in ("resign", "fa_keep"):
        (state,) = _rows_as(conn, U1, f"SELECT state FROM app.choice_windows WHERE choice_kind = '{kind}'")[0]
        assert state == _read(conn, U1, f"SELECT shared.choice_window('S', '{kind}')")


def test_the_my_teams_view_gives_an_owner_their_teams_a_co_owner_the_shared_team_and_a_stranger_no_row(conn):
    _world(conn)
    sql = "SELECT team_key FROM app.my_teams ORDER BY 1"
    seen = {uid: [r[0] for r in _rows_as(conn, uid, sql)] for uid in (U1, U2, U3, U4, U5, U6)}
    assert seen == {U1: ["T"], U2: ["T"], U3: ["T2"], U4: [], U5: [], U6: ["T", "T2"]}


# A role with USAGE on app reaches the view, and Postgres refuses the write as not updatable (55000)
# before it checks the role's grants; a role with no USAGE on app is refused at the schema (42501).
VIEW_WRITE_REFUSAL = {"authenticated": psycopg.errors.ObjectNotInPrerequisiteState,
                      "etl_writer": psycopg.errors.ObjectNotInPrerequisiteState,
                      "anon": psycopg.errors.InsufficientPrivilege,
                      "etl_reader": psycopg.errors.InsufficientPrivilege}


def test_neither_view_can_be_written_by_anyone(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    for role, error in VIEW_WRITE_REFUSAL.items():
        usage = conn.execute("SELECT has_schema_privilege(%s, 'app', 'USAGE')", (role,)).fetchone()[0]
        assert usage is (error is psycopg.errors.ObjectNotInPrerequisiteState), role
    for sql in VIEW_WRITES:
        for role, error in VIEW_WRITE_REFUSAL.items():
            conn.execute("SAVEPOINT view_write")
            _as(conn, U1, role)
            with pytest.raises(error):
                conn.execute(sql)
            conn.execute("ROLLBACK TO SAVEPOINT view_write")
    for name in VIEWS:
        assert conn.execute("SELECT pg_relation_is_updatable(%s::regclass, true)", (name,)).fetchone()[0] == 0, name


def test_the_new_tables_have_their_key_checks_and_foreign_keys(conn):
    fks = dict(conn.execute(
        "SELECT conname, confrelid::regclass::text FROM pg_constraint "
        "WHERE conrelid = 'app.team_choice_sharing'::regclass AND contype = 'f'").fetchall())
    assert fks == {"team_choice_sharing_season_id_fkey": "football.dim_season",
                   "team_choice_sharing_team_key_fkey": "football.dim_fantasy_teams"}
    fk = conn.execute("SELECT condeferrable, condeferred, confrelid::regclass::text FROM pg_constraint "
                      "WHERE conrelid = 'shared.owner_crosswalk'::regclass AND contype = 'f'").fetchall()
    assert fk == [(True, True, "shared.fantasy_team")]


def test_the_crosswalk_file_replaces_every_row_so_a_removed_owner_loses_access(conn):
    sys.path.insert(0, str(REPO / "notebooks"))
    import load_owner_crosswalk as loader
    _world(conn)
    assert _read(conn, U1, "SELECT count(*) FROM shared.caller_team_keys()") == 1
    body = loader.sql_file([("T2", DISCORD[U3]), ("T2", DISCORD[U4])]).replace("BEGIN;\n", "").replace("COMMIT;\n", "")
    with conn.cursor() as cur:
        for statement in (s for s in body.split(";\n") if s.strip()):
            cur.execute(statement)
        assert cur.fetchone() == (2, 1)
    assert conn.execute("SELECT count(*) FROM shared.owner_crosswalk").fetchone()[0] == 2
    assert _read(conn, U1, "SELECT count(*) FROM shared.caller_team_keys()") == 0
    assert _read(conn, U6, "SELECT count(*) FROM shared.caller_team_keys()") == 0
    assert _read(conn, U3, "SELECT count(*) FROM shared.caller_team_keys()") == 1
    assert _read(conn, U4, "SELECT count(*) FROM shared.caller_team_keys()") == 1


@pytest.mark.parametrize("value,accepted", [("1" * 17, True), ("9" * 20, True), ("1" * 16, False),
                                            ("1" * 21, False), ("1" * 16 + "a", False), ("", False),
                                            ("1" * 8 + " " + "1" * 8, False)])
def test_the_crosswalk_takes_digits_only_seventeen_to_twenty_long(conn, value, accepted):
    sql = "INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('T', %s)"
    if accepted:
        conn.execute(sql, (value,))
    else:
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(sql, (value,))
        conn.rollback()


# --- origin commissioner, the history and the final window (ADR-0026 decisions 4 to 6; #661) ---------

def _history(conn, where="scorer_id = 'x'"):
    return conn.execute("SELECT choice, origin, coalesce(changed_by::text, '-') FROM app.contract_choice_history "
                        f"WHERE {where} ORDER BY recorded_at, changed_at").fetchall()


OWN_UPDATE = "UPDATE app.contract_choices SET choice = 'let_go', origin = 'app', changed_by = %s WHERE scorer_id = 'x'"
HISTORY_INSERT = ("INSERT INTO app.contract_choice_history (season_id, team_key, scorer_id, choice_kind, choice, "
                  "origin, changed_at) VALUES ('S', 'T', 'x', 'fa_keep', 'keep', 'app', now())")


def test_the_table_takes_origin_commissioner_and_an_owner_cannot_write_it_on_insert_or_update(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "commissioner", U1))
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "commissioner"))
    assert _choice(conn)[1] == "commissioner"
    _denied(conn, U1, "UPDATE app.contract_choices SET origin = 'commissioner', changed_by = %s WHERE scorer_id = 'x'",
            (U1,))
    assert _choice(conn)[1] == "commissioner"


def test_an_owner_overwrites_a_commissioners_entry_while_the_window_is_open_and_the_row_returns_to_app(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin, "
                 "changed_by) VALUES ('S', 'T', 'x', 'fa_keep', 'keep', 'commissioner', %s)", (U3,))
    assert _do(conn, U1, OWN_UPDATE, (U1,)) == 1
    assert _choice(conn) == ("let_go", "app", U1)


def test_an_origin_outside_the_three_is_still_refused(conn):
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "owner"))
    conn.rollback()


def test_the_history_table_has_its_key_and_its_foreign_keys(conn):
    (pk,) = conn.execute(
        "SELECT array_agg(a.attname::text) FROM pg_index i JOIN pg_attribute a "
        "ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) "
        "WHERE i.indrelid = 'app.contract_choice_history'::regclass AND i.indisprimary").fetchone()
    assert pk == ["history_id"]
    fks = dict(conn.execute("SELECT conname, confrelid::regclass::text FROM pg_constraint "
                            "WHERE conrelid = 'app.contract_choice_history'::regclass AND contype = 'f'").fetchall())
    assert fks == {"contract_choice_history_season_id_fkey": "football.dim_season",
                   "contract_choice_history_team_key_fkey": "football.dim_fantasy_teams"}


def test_an_insert_by_any_route_writes_one_history_row_with_the_database_set_columns(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    assert _history(conn) == [("keep", "loader", "-")]
    action, ok, key = conn.execute("SELECT action_id, recorded_at BETWEEN now() AND clock_timestamp(), history_id "
                                   "FROM app.contract_choice_history").fetchone()
    assert action is None and ok and key is not None


def test_an_owner_insert_and_each_update_write_one_history_row_each_with_who_wrote_it(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    assert _do(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "app", U1)) == 1
    assert _history(conn) == [("keep", "app", U1)]
    assert _do(conn, U1, OWN_UPDATE, (U1,)) == 1
    assert _do(conn, U2, OWN_UPDATE.replace("let_go", "keep"), (U2,)) == 1
    assert _history(conn) == [("keep", "app", U1), ("let_go", "app", U1), ("keep", "app", U2)]
    assert conn.execute("SELECT count(*) FROM app.contract_choice_history").fetchone()[0] == 3


def test_an_update_of_a_row_with_no_history_first_records_the_old_version_and_only_once(conn):
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    (first_changed_at,) = conn.execute("SELECT changed_at FROM app.contract_choices").fetchone()
    conn.execute("DELETE FROM app.contract_choice_history")
    conn.execute("SELECT pg_sleep(0.05)")
    conn.execute("UPDATE app.contract_choices SET choice = 'let_go'")
    assert _history(conn) == [("keep", "loader", "-"), ("let_go", "loader", "-")]
    (old_changed_at,) = conn.execute("SELECT changed_at FROM app.contract_choice_history "
                                     "WHERE choice = 'keep'").fetchone()
    assert old_changed_at == first_changed_at
    conn.execute("UPDATE app.contract_choices SET choice = 'keep'")
    assert [r[0] for r in _history(conn)] == ["keep", "let_go", "keep"]


def test_a_history_is_kept_per_row_and_one_rows_update_leaves_the_others_alone(conn):
    for scorer in ("x", "y"):
        conn.execute("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin) "
                     "VALUES ('S', 'T', %s, 'fa_keep', 'keep', 'loader')", (scorer,))
    conn.execute("DELETE FROM app.contract_choice_history WHERE scorer_id = 'y'")
    conn.execute("UPDATE app.contract_choices SET choice = 'let_go' WHERE scorer_id = 'x'")
    assert len(_history(conn, "scorer_id = 'x'")) == 2 and _history(conn, "scorer_id = 'y'") == []


@pytest.mark.parametrize("role", ["authenticated", "anon", "etl_writer", "etl_reader"])
def test_no_role_inserts_updates_or_deletes_a_history_row(conn, role):
    _world(conn)
    conn.execute(CHOICE_INSERT, ("fa_keep", "keep", "loader"))
    for sql in (HISTORY_INSERT, "UPDATE app.contract_choice_history SET choice = 'let_go'",
                "DELETE FROM app.contract_choice_history", "TRUNCATE app.contract_choice_history"):
        _denied(conn, U1, sql, role=role)
    assert len(_history(conn)) == 1


def test_the_history_writer_cannot_be_called_by_any_role(conn):
    _world(conn)
    for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
        _denied(conn, U1, "SELECT ops.record_choice_history()", role=role)


@pytest.mark.parametrize("state", ["open", "passed", "final", "none"])
def test_a_history_row_is_hidden_from_a_caller_exactly_when_its_choice_row_is(conn, state):
    _world(conn)
    if state == "final":
        _final(conn)
    elif state != "none":
        _deadline(conn, "fa_keep", FUTURE if state == "open" else PAST)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    conn.execute("UPDATE app.contract_choices SET choice = 'let_go'")
    for uid in (U1, U2, U3, U4, U5, U6):
        seen = _choices_seen_by(conn, uid)
        kept = _read(conn, uid, "SELECT count(*) FROM app.contract_choice_history WHERE scorer_id = 'x'")
        assert kept == 2 * seen, (state, uid)
    assert (_choices_seen_by(conn, U3) == 1) is (state in ("passed", "final"))


def test_a_history_row_follows_the_teams_toggle_like_its_choice_row(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
    count = "SELECT count(*) FROM app.contract_choice_history"
    assert _read(conn, U3, count) == 0
    conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared) VALUES ('S', 'T', true)")
    assert _read(conn, U3, count) == 1 and _read(conn, U4, count) == 1
    conn.execute("UPDATE app.team_choice_sharing SET shared = false")
    assert _read(conn, U3, count) == 0 and _read(conn, U1, count) == 1


def test_a_refused_owner_write_leaves_no_history_row(conn):
    _world(conn)
    _deadline(conn, "fa_keep", FUTURE)
    _denied(conn, U1, OWN_INSERT, ("T", "x", "fa_keep", "loader", U1))
    _denied(conn, U3, OWN_INSERT, ("T", "x", "fa_keep", "app", U3))
    assert conn.execute("SELECT count(*) FROM app.contract_choice_history").fetchone()[0] == 0


def test_the_loaders_file_writes_a_history_row_for_each_row_it_writes(conn):
    import load_contract_choices as loader
    rows = [{"team_key": "T", "scorer_id": s, "choice": "let_go", "locked_value": 5.0} for s in ("x", "y", "z")]
    body = loader.sql_file("S", rows).replace("BEGIN;\n", "").replace("COMMIT;\n", "")
    written, _ = conn.execute(body).fetchone()
    assert written == 3
    assert conn.execute("SELECT count(*) FROM app.contract_choice_history").fetchone()[0] == 3


NEW_MIGRATION = "_choice_history_final_window.sql"
NEW_DROPS = "_choice_history_final_window_drops.sql"


def _final_at_default(c):
    return c.execute("SELECT column_default FROM information_schema.columns WHERE table_schema = 'ops' "
                     "AND table_name = 'choice_deadline' AND column_name = 'final_at'").fetchone()[0]


def test_the_migration_gives_the_one_passed_row_its_final_instant_with_the_guard_untouched():
    """A throwaway database made here (never the one under test): every migration before
    the new ones applies, one passed deadline row and one choice row are put in, then the
    new migration applies, and then the one that drops the fill's default."""
    from psycopg import conninfo
    files = sorted((REPO / "supabase" / "migrations").glob("*.sql"))
    (new,) = [f for f in files if f.name.endswith(NEW_MIGRATION)]
    (drops,) = [f for f in files if f.name.endswith(NEW_DROPS)]
    assert files.index(drops) == files.index(new) + 1
    before = files[:files.index(new)]
    name = "migration_before_final_window"
    with psycopg.connect(URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {name}")
        admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(conninfo.make_conninfo(URL, dbname=name), autocommit=True) as c:
            c.execute(AUTH_STUB.read_text(encoding="utf-8"))
            for path in before:
                c.execute(path.read_text(encoding="utf-8"))
            c.execute("SET session_replication_role = replica")
            c.execute("INSERT INTO ops.choice_deadline (season_id, choice_kind, deadline_at) "
                      "VALUES ('S', 'fa_keep', now() - interval '1 hour')")
            c.execute("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, origin) "
                      "VALUES ('S', 'T', 'x', 'fa_keep', 'keep', 'loader')")
            c.execute("SET session_replication_role = origin")
            assert not c.execute("SELECT to_regclass('app.contract_choice_history')").fetchone()[0]
            c.execute(new.read_text(encoding="utf-8"))
            assert c.execute("SELECT count(*), bool_and(final_at = timestamptz '2027-03-01 04:59:59+00' "
                             "AND deadline_at < final_at) FROM ops.choice_deadline").fetchone() == (1, True)
            assert c.execute("SELECT tgenabled FROM pg_trigger WHERE tgrelid = 'ops.choice_deadline'::regclass "
                             "AND tgname = 'choice_deadline_guard_row'").fetchone() == ("O",)
            assert "2027-03-01" in _final_at_default(c)
            c.execute(drops.read_text(encoding="utf-8"))
            assert _final_at_default(c) is None
            assert c.execute("SELECT count(*), bool_and(final_at = timestamptz '2027-03-01 04:59:59+00') "
                             "FROM ops.choice_deadline").fetchone() == (1, True)
            with pytest.raises(psycopg.errors.RaiseException):
                c.execute("UPDATE ops.choice_deadline SET final_at = final_at + interval '1 day'")
            with pytest.raises(psycopg.errors.RaiseException):
                c.execute("DELETE FROM ops.choice_deadline")
            assert c.execute("SELECT shared.choice_window('S', 'fa_keep')").fetchone() == ("passed",)
            with c.transaction(force_rollback=True):
                c.execute("UPDATE app.contract_choices SET choice = 'let_go'")
                assert c.execute("SELECT choice FROM app.contract_choice_history ORDER BY recorded_at, changed_at"
                                 ).fetchall() == [("keep",), ("let_go",)]
    finally:
        with psycopg.connect(URL, autocommit=True) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {name}")


# --- the role table, its two checks and the role, phase and action table (ADR-0026 decisions 1, 2 and 7; #662) ---
# Made-up users, ids and teams. A stranger has a Discord identity the crosswalk does not list; the two owners own
# T and T2; the commissioner and the app admin hold a role and own no team (the role words of #675).
PERSONAS = {"stranger": ("00000000-0000-0000-0000-0000000000a1", "71111111111111111"),
            "owner_of_team": ("00000000-0000-0000-0000-0000000000a2", "72222222222222222"),
            "owner_of_other_team": ("00000000-0000-0000-0000-0000000000a3", "73333333333333333"),
            "commissioner": ("00000000-0000-0000-0000-0000000000a4", "74444444444444444"),
            "app_admin": ("00000000-0000-0000-0000-0000000000a5", "75555555555555555"),
            "commissioner_of_other_league": ("00000000-0000-0000-0000-0000000000a7", "77777777777777771")}
FOOTBALL, BASEBALL = "football", "baseball"
ROLES_OF = {"commissioner": ("commissioner", FOOTBALL), "app_admin": ("app_admin", gm.ALL_LEAGUES),
            "commissioner_of_other_league": ("commissioner", BASEBALL)}
LEAGUE_INSERT = "INSERT INTO shared.league (league_key, sport, league_name, fantrax_league_id) VALUES (%s, %s, %s, %s)"
TEAM_INSERT = "INSERT INTO shared.fantasy_team (team_key, league_key) VALUES (%s, %s)"


def _lists(conn):
    """Two made-up leagues; T and T2 are football's teams, B1 baseball's (#675)."""
    conn.execute(LEAGUE_INSERT, (FOOTBALL, "Football", "made-up F", "made-up-f"))
    conn.execute(LEAGUE_INSERT, (BASEBALL, "Baseball", "made-up B", "made-up-b"))
    for team, league in (("T", FOOTBALL), ("T2", FOOTBALL), ("B1", BASEBALL)):
        conn.execute(TEAM_INSERT, (team, league))
OWNS = {"owner_of_team": "T", "owner_of_other_team": "T2"}
ROLE_INSERT = "INSERT INTO shared.app_role (discord_user_id, role, league_key) VALUES (%s, %s, %s)"
TABLE_FILE = REPO / "tests" / "role_phase_action.csv"
PHASES = ("none", "open", "passed", "final")


def _roles_world(conn):
    """Teams T and T2, the two lists, each persona's Discord identity, the crosswalk rows and the role rows."""
    for team in ("T", "T2"):
        conn.execute("INSERT INTO football.dim_fantasy_teams (team_key) VALUES (%s)", (team,))
    _lists(conn)
    for name, (uid, discord_id) in PERSONAS.items():
        conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'discord', %s)",
                     (uid, discord_id))
        if name in OWNS:
            conn.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES (%s, %s)",
                         (OWNS[name], discord_id))
        if name in ROLES_OF:
            conn.execute(ROLE_INSERT, (discord_id, *ROLES_OF[name]))


def test_the_role_table_is_unreadable_and_unwritable_to_every_role_but_its_owner(conn):
    _roles_world(conn)
    uid = PERSONAS["commissioner"][0]
    for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
        _denied(conn, uid, "SELECT * FROM shared.app_role", role=role)
        _denied(conn, uid, ROLE_INSERT % ("'99999999999999999'", "'app_admin'", "'*'"), role=role)
        _denied(conn, uid, "UPDATE shared.app_role SET role = 'app_admin'", role=role)
        _denied(conn, uid, "DELETE FROM shared.app_role", role=role)
    assert conn.execute("SELECT relrowsecurity FROM pg_class WHERE oid = 'shared.app_role'::regclass").fetchone()[0]
    assert not conn.execute("SELECT count(*) FROM pg_policies WHERE tablename = 'app_role'").fetchone()[0]
    assert conn.execute("SELECT count(*) FROM shared.app_role").fetchone()[0] == len(ROLES_OF) == 3


def test_the_role_table_has_its_key_and_no_foreign_key(conn):
    (pk,) = conn.execute(
        "SELECT array_agg(a.attname::text ORDER BY a.attnum) FROM pg_index i JOIN pg_attribute a "
        "ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey) "
        "WHERE i.indrelid = 'shared.app_role'::regclass AND i.indisprimary").fetchone()
    assert pk == ["discord_user_id", "role", "league_key"]
    assert conn.execute("SELECT count(*) FROM pg_constraint WHERE conrelid = 'shared.app_role'::regclass "
                        "AND contype = 'f'").fetchone()[0] == 0


@pytest.mark.parametrize("value,accepted", [("1" * 17, True), ("9" * 20, True), ("1" * 16, False),
                                            ("1" * 21, False), ("1" * 16 + "a", False), ("", False),
                                            ("1" * 8 + " " + "1" * 8, False)])
def test_the_role_table_takes_digits_only_seventeen_to_twenty_long(conn, value, accepted):
    if accepted:
        conn.execute(ROLE_INSERT, (value, "commissioner", "main"))
    else:
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(ROLE_INSERT, (value, "commissioner", "main"))
        conn.rollback()


@pytest.mark.parametrize("role,league,accepted", [
    ("commissioner", "main", True), ("commissioner", "other", True), ("app_admin", "*", True),
    ("owner", "main", True), ("owner", "other", True),
    ("commissioner", "*", False), ("owner", "*", False), ("app_admin", "main", False),
    ("site_admin", "*", False), ("site_admin", "main", False), ("root", "main", False),
    ("", "main", False), ("Commissioner", "main", False), ("Owner", "main", False)])
def test_an_owner_or_commissioner_names_a_league_an_app_admin_holds_every_league_and_no_fourth_word_exists(
        conn, role, league, accepted):
    if accepted:
        conn.execute(ROLE_INSERT, ("1" * 17, role, league))
    else:
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(ROLE_INSERT, ("1" * 17, role, league))
        conn.rollback()


def test_a_person_may_hold_both_roles_and_a_repeated_pair_is_refused(conn):
    conn.execute(ROLE_INSERT, ("1" * 17, "commissioner", "main"))
    conn.execute(ROLE_INSERT, ("1" * 17, "app_admin", "*"))
    conn.execute("SAVEPOINT twice")
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute(ROLE_INSERT, ("1" * 17, "commissioner", "main"))
    conn.execute("ROLLBACK TO SAVEPOINT twice")


def test_the_two_checks_tell_the_truth_for_each_kind_of_caller(conn):
    _roles_world(conn)
    commissioner_of = "SELECT shared.caller_is_commissioner_for(%s)"
    admin = "SELECT shared.caller_is_app_admin()"
    answers = {name: (_read(conn, uid, commissioner_of, ("T",)), _read(conn, uid, commissioner_of, ("T2",)),
                      _read(conn, uid, admin)) for name, (uid, _) in PERSONAS.items()}
    assert answers == {"commissioner": (True, True, False), "app_admin": (False, False, True),
                       "owner_of_team": (False, False, False), "owner_of_other_team": (False, False, False),
                       "stranger": (False, False, False), "commissioner_of_other_league": (False, False, False)}
    assert _read(conn, "", commissioner_of, ("T",)) is False and _read(conn, "", admin) is False
    assert _read(conn, PERSONAS["commissioner"][0], commissioner_of, ("NO_SUCH_TEAM",)) is False


def test_the_commissioner_check_asks_for_the_teams_league_in_the_team_list(conn):
    _roles_world(conn)
    uid = PERSONAS["commissioner"][0]
    commissioner_of = "SELECT shared.caller_is_commissioner_for(%s)"
    assert _read(conn, uid, commissioner_of, ("T",)) is True
    assert _read(conn, uid, commissioner_of, ("B1",)) is False
    baseball_uid, baseball_id = PERSONAS["stranger"]
    conn.execute(ROLE_INSERT, (baseball_id, "commissioner", BASEBALL))
    assert _read(conn, baseball_uid, commissioner_of, ("B1",)) is True
    assert _read(conn, baseball_uid, commissioner_of, ("T",)) is False


def test_a_commissioner_row_whose_league_no_team_has_gives_no_power(conn):
    _roles_world(conn)
    uid, discord_id = PERSONAS["stranger"]
    conn.execute(ROLE_INSERT, (discord_id, "commissioner", "main"))
    for team in ("T", "T2", "B1"):
        assert _read(conn, uid, "SELECT shared.caller_is_commissioner_for(%s)", (team,)) is False


def test_a_person_holding_both_roles_passes_both_checks(conn):
    _roles_world(conn)
    uid, discord_id = PERSONAS["stranger"]
    conn.execute(ROLE_INSERT, (discord_id, "commissioner", FOOTBALL))
    conn.execute(ROLE_INSERT, (discord_id, "app_admin", "*"))
    assert _read(conn, uid, "SELECT shared.caller_is_commissioner_for('T')") is True
    assert _read(conn, uid, "SELECT shared.caller_is_app_admin()") is True


def test_a_commissioner_of_another_league_is_no_commissioner_of_this_one(conn):
    _roles_world(conn)
    uid, discord_id = PERSONAS["stranger"]
    conn.execute(ROLE_INSERT, (discord_id, "commissioner", "another_league"))
    assert _read(conn, uid, "SELECT shared.caller_is_commissioner_for('T')") is False


def test_a_role_is_read_from_the_discord_identity_and_never_from_another_provider(conn):
    _roles_world(conn)
    other = "00000000-0000-0000-0000-0000000000b1"
    conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'github', %s)",
                 (other, PERSONAS["app_admin"][1]))
    assert _read(conn, other, "SELECT shared.caller_is_app_admin()") is False
    assert _read(conn, other, "SELECT shared.caller_is_commissioner_for('T')") is False


def test_the_role_file_replaces_every_row_so_a_removed_role_is_gone(conn):
    sys.path.insert(0, str(REPO / "notebooks"))
    import load_app_roles as loader
    _roles_world(conn)
    admin_uid = PERSONAS["app_admin"][0]
    assert _read(conn, admin_uid, "SELECT shared.caller_is_app_admin()") is True
    rows = [(PERSONAS["commissioner"][1], "commissioner", FOOTBALL), (PERSONAS["stranger"][1], "app_admin", "*")]
    body = loader.sql_file(rows).replace("BEGIN;\n", "").replace("COMMIT;\n", "")
    with conn.cursor() as cur:
        for statement in (s for s in body.split(";\n") if s.strip()):
            cur.execute(statement)
        assert cur.fetchone() == (2, 2)
    assert _read(conn, admin_uid, "SELECT shared.caller_is_app_admin()") is False
    assert _read(conn, PERSONAS["stranger"][0], "SELECT shared.caller_is_app_admin()") is True
    assert _read(conn, PERSONAS["commissioner"][0], "SELECT shared.caller_is_commissioner_for('T')") is True


def test_the_pii_hash_list_holds_the_sha256_of_each_role_table_id_and_never_the_id(conn):
    import hashlib
    _roles_world(conn)
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("SELECT * FROM shared.pii_token_hashes()")
        got = {r[0] for r in cur.fetchall()}
    conn.rollback()

    def digest(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
    in_the_table = {PERSONAS["commissioner"][1], PERSONAS["app_admin"][1]}
    assert {digest(i) for i in in_the_table} <= got
    assert digest(PERSONAS["stranger"][1]) not in got
    assert not {i for _, i in PERSONAS.values()} & got


def _table_rows():
    with TABLE_FILE.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def _seed_phase(conn, phase):
    for kind in ("resign", "fa_keep"):
        if phase == "open":
            _deadline(conn, kind, FUTURE)
        elif phase == "passed":
            _deadline(conn, kind, PAST)
        elif phase == "final":
            _deadline(conn, kind, *FINAL_ROW)


def _attempt(conn, who, sql, params=(), fetch=False, refusals=(psycopg.errors.InsufficientPrivilege,)):
    """True when the persona's statement went through: a write that changed a row, or a read that
    returned a row. Postgres raises insufficient_privilege for a row-level security refusal too;
    a review write also counts the guard's refusal (`refusals`)."""
    uid = PERSONAS[who][0] if who in PERSONAS else ""
    conn.execute("SAVEPOINT cell_try")
    try:
        _as(conn, uid, "anon" if who == "signed_out" else "authenticated")
        cur = conn.execute(sql, params)
        return bool(cur.fetchall()) if fetch else cur.rowcount == 1
    except refusals:
        return False
    finally:
        conn.execute("ROLLBACK TO SAVEPOINT cell_try")


# The review queue (#787): one open and one resolved row of each queue, written as the table owner, as a
# run writes them. A decision is named by its table, its key without created_at and its created_at.
REVIEW_AT = "2026-11-01 00:00:00+00"
REVIEW_SEED = (
    "INSERT INTO ops.review_fantrax_crosswalk (scorer_id, created_at, resolved_at, resolution) "
    "VALUES ('s_open', %(at)s, NULL, NULL), ('s_done', %(at)s, %(at)s, 'applied')",
    "INSERT INTO ops.review_dynasty_crosswalk (source_uid, created_at, resolved_at, resolution) "
    "VALUES ('d_open', %(at)s, NULL, NULL), ('d_done', %(at)s, %(at)s, 'cleared')",
    "INSERT INTO ops.review_fuzzy_matches (new_name, source, created_at, resolved_at, resolution) "
    "VALUES ('n_open', 'src', %(at)s, NULL, NULL), ('n_done', 'src', %(at)s, %(at)s, 'cleared')",
    "INSERT INTO ops.review_check (check_name, table_name, row_key, created_at, resolved_at, resolution) "
    "VALUES ('c_open', 't', '{}', %(at)s, NULL, NULL), ('c_done', 't', '{}', %(at)s, %(at)s, 'cleared')")
OPEN_FANTRAX = ("review_fantrax_crosswalk", '{"scorer_id": "s_open"}')
DECIDE = ("INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision) "
          "VALUES (%s, %s::jsonb, %s::timestamptz, %s)")
WITHDRAW = "UPDATE app.review_decision SET withdrawn = true WHERE decision_id = %s"
SOMEONE_ELSE = "00000000-0000-0000-0000-0000000000e1"


def _review_world(conn):
    for sql in REVIEW_SEED:
        conn.execute(sql, {"at": REVIEW_AT})


def _owner_decides(conn, decided_by, row=OPEN_FANTRAX, decision="not_sure"):
    """A decision written as the table owner on a resolver's behalf; returns its id."""
    return conn.execute("INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision, decided_by) "
                        "VALUES (%s, %s::jsonb, %s::timestamptz, %s, %s) RETURNING decision_id",
                        (*row, REVIEW_AT, decision, decided_by)).fetchone()[0]


def _apply(conn, resolution="applied"):
    """What a run does once it has applied (or cleared) the open Fantrax row: it stamps it resolved."""
    conn.execute("UPDATE ops.review_fantrax_crosswalk SET resolved_at = now(), resolution = %s "
                 "WHERE scorer_id = 's_open'", (resolution,))


GUARDED = (psycopg.errors.InsufficientPrivilege, psycopg.errors.RaiseException)


def _read_review(view):
    def action(conn, who):
        _review_world(conn)
        return _attempt(conn, who, f"SELECT 1 FROM app.{view}", fetch=True)
    return action


def _read_decisions(conn, who):
    _review_world(conn)
    _owner_decides(conn, SOMEONE_ELSE)
    return _attempt(conn, who, "SELECT 1 FROM app.review_decision", fetch=True)


def _write_decision(conn, who):
    _review_world(conn)
    return _attempt(conn, who, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player"), refusals=GUARDED)


def _withdraw(own, applied=False):
    def action(conn, who):
        _review_world(conn)
        decision = _owner_decides(conn, (_who(who) or SOMEONE_ELSE) if own else SOMEONE_ELSE)
        if applied:
            _apply(conn)
        return _attempt(conn, who, WITHDRAW, (decision,), refusals=GUARDED)
    return action


def _who(who):
    return PERSONAS[who][0] if who in PERSONAS else None


ACTIONS = {
    "read_choices": lambda conn, who: _attempt(conn, who, "SELECT 1 FROM app.contract_choices WHERE team_key = 'T'",
                                               fetch=True),
    "write_choices": lambda conn, who: _attempt(conn, who, OWN_INSERT, ("T", "w", "fa_keep", "app", _who(who))),
    "read_toggle": lambda conn, who: _attempt(conn, who, "SELECT 1 FROM app.team_choice_sharing WHERE team_key = 'T'",
                                              fetch=True),
    "write_toggle": lambda conn, who: _attempt(conn, who, SHARE_INSERT, ("T", True, _who(who))),
    "read_windows": lambda conn, who: _attempt(conn, who, "SELECT 1 FROM app.choice_windows", fetch=True),
    "read_my_teams": lambda conn, who: _attempt(conn, who, "SELECT 1 FROM app.my_teams WHERE team_key = 'T'",
                                                fetch=True),
    "read_my_roles": lambda conn, who: _attempt(conn, who, "SELECT 1 FROM app.my_roles", fetch=True),
    "read_review_fuzzy_matches": _read_review("review_open_fuzzy_matches"),
    "read_review_fantrax_crosswalk": _read_review("review_open_fantrax_crosswalk"),
    "read_review_dynasty_crosswalk": _read_review("review_open_dynasty_crosswalk"),
    "read_review_checks": _read_review("review_open_checks"),
    "read_review_decisions": _read_decisions,
    "write_review_decision": _write_decision,
    "withdraw_own_review_decision": _withdraw(own=True),
    "withdraw_other_review_decision": _withdraw(own=False),
    "withdraw_applied_review_decision": _withdraw(own=True, applied=True),
}
# The actions that are a role's own and touch no team's data (#806, #787): only these may give a commissioner or
# an app admin more than a stranger. Withdrawing an applied decision is no one's, so it is not among them.
REVIEW_ACTIONS = frozenset(a for a in ACTIONS if "review" in a)
ROLE_OWN_ACTIONS = frozenset({"read_my_roles"}) | REVIEW_ACTIONS - {"withdraw_applied_review_decision"}


def _outcome(conn, who, action, phase):
    conn.execute("SAVEPOINT cell")
    try:
        _roles_world(conn)
        _seed_phase(conn, phase)
        conn.execute(OWN_INSERT, ("T", "x", "fa_keep", "loader", None))
        if action == "read_toggle":
            conn.execute("INSERT INTO app.team_choice_sharing (season_id, team_key, shared, changed_by) "
                         "VALUES ('S', 'T', false, NULL)")
        return "allowed" if ACTIONS[action](conn, who) else "refused"
    finally:
        conn.execute("ROLLBACK TO SAVEPOINT cell")
        conn.execute("RELEASE SAVEPOINT cell")


def test_the_table_names_every_persona_and_action_once_and_every_cell_is_allowed_or_refused():
    rows = _table_rows()
    assert list(rows[0]) == ["persona", "action", *PHASES]
    keys = [(r["persona"], r["action"]) for r in rows]
    assert len(keys) == len(set(keys))
    personas = {"stranger", "owner_of_team", "owner_of_other_team", "commissioner", "app_admin",
                "commissioner_of_other_league", "signed_out"}
    assert set(PERSONAS) | {"signed_out"} == personas
    assert set(keys) == {(p, a) for p in personas for a in ACTIONS}
    for row in rows:
        assert all(row[phase] in ("allowed", "refused") for phase in PHASES), row


def test_a_commissioner_of_another_league_holds_a_strangers_powers_and_reads_only_its_own_role():
    by = {(r["persona"], r["action"]): [r[p] for p in PHASES] for r in _table_rows()}
    for action in ACTIONS:
        expected = ["allowed"] * len(PHASES) if action == "read_my_roles" else by[("stranger", action)]
        assert by[("commissioner_of_other_league", action)] == expected, action


@pytest.mark.parametrize("action", sorted(REVIEW_ACTIONS))
def test_each_review_action_is_the_same_in_every_window_state(action):
    for row in _table_rows():
        if row["action"] == action:
            assert len({row[p] for p in PHASES}) == 1, row


def test_the_review_queue_is_open_to_a_commissioner_of_football_and_the_app_admin_and_no_one_else():
    by = {(r["persona"], r["action"]): r["none"] for r in _table_rows()}
    for action in REVIEW_ACTIONS - {"withdraw_other_review_decision", "withdraw_applied_review_decision"}:
        allowed = {p for (p, a), cell in by.items() if a == action and cell == "allowed"}
        assert allowed == {"commissioner", "app_admin"}, action
    assert {p for (p, a), c in by.items() if a == "withdraw_other_review_decision" and c == "allowed"} == {"app_admin"}
    assert {p for (p, a), c in by.items() if a == "withdraw_applied_review_decision" and c == "allowed"} == set()


def test_a_commissioner_and_an_app_admin_hold_exactly_a_strangers_powers_on_the_app_tables():
    by = {(r["persona"], r["action"]): [r[p] for p in PHASES] for r in _table_rows()}
    for action in ACTIONS:
        for persona in ("commissioner", "app_admin", "owner_of_other_team"):
            if persona != "owner_of_other_team" and action in ROLE_OWN_ACTIONS:
                continue
            assert by[(persona, action)] == by[("stranger", action)], (persona, action)


def test_the_actions_where_a_role_differs_from_a_stranger_are_exactly_the_role_own_actions():
    by = {(r["persona"], r["action"]): [r[p] for p in PHASES] for r in _table_rows()}
    differs = {action for (_, action) in by for persona in ("commissioner", "app_admin")
               if by[(persona, action)] != by[("stranger", action)]}
    assert differs == ROLE_OWN_ACTIONS


@pytest.mark.parametrize("action", sorted(ROLE_OWN_ACTIONS))
def test_a_role_own_action_is_refused_to_everyone_without_the_role_in_every_window_state(action):
    by = {(r["persona"], r["action"]): [r[p] for p in PHASES] for r in _table_rows()}
    for persona in ("stranger", "owner_of_team", "owner_of_other_team", "signed_out"):
        assert by[(persona, action)] == ["refused"] * len(PHASES), (persona, action)
    if action in REVIEW_ACTIONS:
        assert by[("commissioner_of_other_league", action)] == ["refused"] * len(PHASES), action


# A person whose only row is an `owner` role row (#675): the role grants nothing yet, so every cell is the
# stranger's. The crosswalk, not the role, links a person to a team (ADR-0026 decision 2 as amended 2026-11-26).
OWNER_ROLE_ONLY = ("00000000-0000-0000-0000-0000000000a6", "76666666666666666")


@pytest.mark.parametrize("phase", PHASES)
@pytest.mark.parametrize("action", list(ACTIONS))
def test_a_person_with_only_an_owner_role_row_holds_exactly_a_strangers_powers(conn, monkeypatch, action, phase):
    monkeypatch.setitem(PERSONAS, "owner_role_only", OWNER_ROLE_ONLY)
    monkeypatch.setitem(ROLES_OF, "owner_role_only", ("owner", FOOTBALL))
    stranger ={(r["persona"], r["action"]): r for r in _table_rows()}[("stranger", action)][phase]
    assert _outcome(conn, "owner_role_only", action, phase) == stranger


def test_an_owner_role_row_passes_neither_check(conn, monkeypatch):
    monkeypatch.setitem(PERSONAS, "owner_role_only", OWNER_ROLE_ONLY)
    monkeypatch.setitem(ROLES_OF, "owner_role_only", ("owner", FOOTBALL))
    _roles_world(conn)
    uid = OWNER_ROLE_ONLY[0]
    assert conn.execute("SELECT count(*) FROM shared.app_role WHERE role = 'owner'").fetchone()[0] == 1
    assert _read(conn, uid, "SELECT shared.caller_is_commissioner_for('T')") is False
    assert _read(conn, uid, "SELECT shared.caller_is_app_admin()") is False
    assert _read(conn, uid, "SELECT count(*) FROM app.my_teams") == 0


# --- app.my_roles over shared.caller_roles(): the caller's own commissioner and app admin rows (#801) ---
MY_ROLES = "SELECT role, league_key FROM app.my_roles ORDER BY 1, 2"


def test_a_commissioner_of_one_league_gets_one_row_with_that_league(conn):
    _roles_world(conn)
    assert _rows_as(conn, PERSONAS["commissioner"][0], MY_ROLES) == [("commissioner", FOOTBALL)]


def test_the_app_admin_gets_one_row_with_every_league(conn):
    _roles_world(conn)
    assert _rows_as(conn, PERSONAS["app_admin"][0], MY_ROLES) == [("app_admin", gm.ALL_LEAGUES)]


def test_a_person_holding_both_roles_gets_both_rows(conn):
    _roles_world(conn)
    uid, discord_id = PERSONAS["stranger"]
    conn.execute(ROLE_INSERT, (discord_id, "commissioner", FOOTBALL))
    conn.execute(ROLE_INSERT, (discord_id, "app_admin", gm.ALL_LEAGUES))
    assert _rows_as(conn, uid, MY_ROLES) == [("app_admin", gm.ALL_LEAGUES), ("commissioner", FOOTBALL)]


def test_a_commissioner_of_two_leagues_gets_a_row_for_each(conn):
    _roles_world(conn)
    uid, discord_id = PERSONAS["commissioner"]
    conn.execute(ROLE_INSERT, (discord_id, "commissioner", BASEBALL))
    assert _rows_as(conn, uid, MY_ROLES) == [("commissioner", BASEBALL), ("commissioner", FOOTBALL)]


def test_an_owner_in_the_crosswalk_with_no_role_row_gets_no_row(conn):
    _roles_world(conn)
    for who in ("owner_of_team", "owner_of_other_team"):
        uid = PERSONAS[who][0]
        assert _read(conn, uid, "SELECT count(*) FROM app.my_teams") == 1, who
        assert _rows_as(conn, uid, MY_ROLES) == [], who


def test_a_person_with_only_a_stored_owner_row_gets_no_row(conn, monkeypatch):
    monkeypatch.setitem(PERSONAS, "owner_role_only", OWNER_ROLE_ONLY)
    monkeypatch.setitem(ROLES_OF, "owner_role_only", ("owner", FOOTBALL))
    _roles_world(conn)
    assert conn.execute("SELECT count(*) FROM shared.app_role WHERE role = 'owner'").fetchone()[0] == 1
    assert _rows_as(conn, OWNER_ROLE_ONLY[0], MY_ROLES) == []
    assert _read(conn, OWNER_ROLE_ONLY[0], "SELECT count(*) FROM shared.caller_roles()") == 0


def test_a_discord_identity_with_no_row_anywhere_and_a_caller_with_no_identity_get_no_row(conn):
    _roles_world(conn)
    assert _rows_as(conn, PERSONAS["stranger"][0], MY_ROLES) == []
    assert _rows_as(conn, "00000000-0000-0000-0000-0000000000b2", MY_ROLES) == []
    assert _rows_as(conn, "", MY_ROLES) == []


def test_a_role_row_is_reached_through_the_discord_identity_and_never_another_provider(conn):
    _roles_world(conn)
    other = "00000000-0000-0000-0000-0000000000b1"
    conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'github', %s)",
                 (other, PERSONAS["app_admin"][1]))
    assert _rows_as(conn, other, MY_ROLES) == []


def test_anon_and_the_etl_roles_cannot_select_the_roles_view_or_call_its_function(conn):
    _roles_world(conn)
    uid = PERSONAS["app_admin"][0]
    for role in ("anon", "etl_writer", "etl_reader"):
        _denied(conn, uid, "SELECT * FROM app.my_roles", role=role)
        _denied(conn, uid, "SELECT * FROM shared.caller_roles()", role=role)
    for role in ("anon", "public", "etl_writer", "etl_reader"):
        assert not conn.execute("SELECT has_table_privilege(%s, 'app.my_roles', 'SELECT')", (role,)).fetchone()[0], role


def test_authenticated_still_cannot_read_the_role_table_and_the_view_has_only_the_two_columns(conn):
    _roles_world(conn)
    _denied(conn, PERSONAS["app_admin"][0], "SELECT * FROM shared.app_role")
    assert not conn.execute("SELECT has_table_privilege('authenticated', 'shared.app_role', "
                            "'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')").fetchone()[0]
    cols = conn.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'app' "
                        "AND table_name = 'my_roles' ORDER BY ordinal_position").fetchall()
    assert [c[0] for c in cols] == ["role", "league_key"]
    (returned,) = conn.execute("SELECT pg_get_function_result('shared.caller_roles()'::regprocedure)").fetchone()
    assert returned == "TABLE(role text, league_key text)"


def test_no_discord_id_is_reachable_through_app(conn):
    _roles_world(conn)
    ids = {discord_id for _, discord_id in PERSONAS.values()}
    for name in VIEWS:
        for uid, _ in PERSONAS.values():
            for row in _rows_as(conn, uid, f"SELECT * FROM {name}"):
                assert not ids & {str(v) for v in row}, (name, uid)
    held = conn.execute("SELECT table_name, column_name FROM information_schema.columns "
                        "WHERE table_schema = 'app' AND column_name LIKE '%%discord%%'").fetchall()
    assert held == []


def test_the_sign_in_pages_two_reads_give_each_of_its_four_people_their_own_roles(conn):
    """#786: the rows the browser test answers app.html with are the rows this database gives."""
    import app_page_personas as pages
    _roles_world(conn)
    for person, world_name in pages.IN_THE_ROLES_WORLD.items():
        uid = PERSONAS[world_name][0]
        teams = [{"team_key": t} for (t,) in _rows_as(conn, uid, "SELECT team_key FROM app.my_teams ORDER BY 1")]
        roles = [{"role": r, "league_key": k} for r, k in _rows_as(conn, uid, MY_ROLES)]
        assert {"my_teams": teams, "my_roles": roles} == pages.READS[person], person


ROLE_WORDS_MIGRATION = "_app_admin_role_words.sql"


def test_the_role_words_migration_moves_the_old_rows_in_place_and_the_old_function_is_gone():
    """A throwaway database made here (never the one under test): every migration before the
    role words applies, rows of the old shape are put in, then the role words migration applies."""
    from psycopg import conninfo
    files = sorted((REPO / "supabase" / "migrations").glob("*.sql"))
    (new,) = [f for f in files if f.name.endswith(ROLE_WORDS_MIGRATION)]
    name = "migration_before_role_words"
    admin_id, commissioner_id = "77777777777777777", "78888888888888888"
    admin_uid = "00000000-0000-0000-0000-0000000000d1"
    with psycopg.connect(URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {name}")
        admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(conninfo.make_conninfo(URL, dbname=name), autocommit=True) as c:
            c.execute(AUTH_STUB.read_text(encoding="utf-8"))
            for path in files[:files.index(new)]:
                c.execute(path.read_text(encoding="utf-8"))
            c.execute(ROLE_INSERT, (admin_id, "site_admin", "*"))
            c.execute(ROLE_INSERT, (commissioner_id, "commissioner", "main"))
            c.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'discord', %s)",
                      (admin_uid, admin_id))
            c.execute(new.read_text(encoding="utf-8"))
            assert sorted(c.execute("SELECT discord_user_id, role, league_key FROM shared.app_role").fetchall()) == [
                (admin_id, "app_admin", "*"), (commissioner_id, "commissioner", "main")]
            assert not c.execute("SELECT to_regprocedure('shared.caller_is_site_admin()')").fetchone()[0]
            with c.transaction():
                c.execute("SET LOCAL ROLE authenticated")
                c.execute("SELECT set_config('request.jwt.claim.sub', %s, true)", (admin_uid,))
                assert c.execute("SELECT shared.caller_is_app_admin()").fetchone()[0] is True
            with pytest.raises(psycopg.errors.CheckViolation):
                c.execute(ROLE_INSERT, ("79999999999999999", "site_admin", "*"))
            c.execute(ROLE_INSERT, ("79999999999999999", "owner", "main"))
    finally:
        with psycopg.connect(URL, autocommit=True) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {name}")


LISTS_MIGRATION = "_league_and_team_lists.sql"
LISTS_HELD = "_league_and_team_lists_held.sql"


def test_the_lists_migrations_move_the_placeholder_empty_the_crosswalk_and_recreate_the_role_loader():
    """A throwaway database made here (never the one under test): every migration before the
    league and team lists applies, rows of the old shape are put in, then the unheld file and
    the held one apply (#675)."""
    from psycopg import conninfo
    files = sorted((REPO / "supabase" / "migrations").glob("*.sql"))
    (unheld,) = [f for f in files if f.name.endswith(LISTS_MIGRATION)]
    (held,) = [f for f in files if f.name.endswith(LISTS_HELD)]
    assert files.index(held) == files.index(unheld) + 1
    name = "migration_before_lists"
    owner_id, commissioner_id, admin_id = "71111111111111110", "72222222222222220", "73333333333333330"
    commissioner_uid = "00000000-0000-0000-0000-0000000000e1"
    with psycopg.connect(URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {name}")
        admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(conninfo.make_conninfo(URL, dbname=name), autocommit=True) as c:
            c.execute(AUTH_STUB.read_text(encoding="utf-8"))
            for path in files[:files.index(unheld)]:
                c.execute(path.read_text(encoding="utf-8"))
            c.execute("INSERT INTO football.dim_fantasy_teams (team_key) VALUES ('T')")
            c.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('T', %s)", (owner_id,))
            for row in ((owner_id, "owner", "main"), (commissioner_id, "commissioner", "main"), (admin_id, "app_admin", "*")):
                c.execute(ROLE_INSERT, row)
            c.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'discord', %s)",
                      (commissioner_uid, commissioner_id))
            c.execute(unheld.read_text(encoding="utf-8"))
            assert c.execute("SELECT count(*) FROM shared.owner_crosswalk").fetchone()[0] == 1
            c.execute(held.read_text(encoding="utf-8"))
            assert sorted(c.execute("SELECT discord_user_id, role, league_key FROM shared.app_role").fetchall()) == [
                (owner_id, "owner", FOOTBALL), (commissioner_id, "commissioner", FOOTBALL), (admin_id, "app_admin", "*")]
            assert c.execute("SELECT count(*) FROM shared.owner_crosswalk").fetchone()[0] == 0
            assert not c.execute("SELECT to_regprocedure('shared.load_app_roles(text[], text[])')").fetchone()[0]
            assert c.execute("SELECT to_regprocedure('shared.load_app_roles(text[], text[], text[])')").fetchone()[0]
            assert c.execute("SELECT confrelid::regclass::text FROM pg_constraint "
                             "WHERE conname = 'owner_crosswalk_team_key_fkey'").fetchone() == ("shared.fantasy_team",)
            with pytest.raises(psycopg.errors.ForeignKeyViolation):
                c.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('T', %s)", (owner_id,))
            _lists(c)
            c.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('B1', %s)", (owner_id,))
            with c.transaction():
                c.execute("SET LOCAL ROLE authenticated")
                c.execute("SELECT set_config('request.jwt.claim.sub', %s, true)", (commissioner_uid,))
                assert c.execute("SELECT shared.caller_is_commissioner_for('T')").fetchone()[0] is True
                assert c.execute("SELECT shared.caller_is_commissioner_for('B1')").fetchone()[0] is False
    finally:
        with psycopg.connect(URL, autocommit=True) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {name}")


ALIAS_WIDENING = "_team_alias_two_teams.sql"
ALIAS_INSERT = ("INSERT INTO ops.dim_fantasy_team_alias (name_clean, fantrax_team_id, decision, recorded_at) "
                "VALUES (%s, %s, 'seed', now())")


def test_the_team_name_crosswalk_key_widens_over_stored_rows_and_then_holds_a_name_for_two_teams():
    """A throwaway database made here (never the one under test): every migration before
    the widening applies, rows of the old key are put in, then the held file applies (#819)."""
    from psycopg import conninfo
    files = sorted((REPO / "supabase" / "migrations").glob("*.sql"))
    (widening,) = [f for f in files if f.name.endswith(ALIAS_WIDENING)]
    name = "migration_before_alias_key"
    with psycopg.connect(URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {name}")
        admin.execute(f"CREATE DATABASE {name}")
    try:
        with psycopg.connect(conninfo.make_conninfo(URL, dbname=name), autocommit=True) as c:
            c.execute(AUTH_STUB.read_text(encoding="utf-8"))
            for path in files[:files.index(widening)]:
                c.execute(path.read_text(encoding="utf-8"))
            c.execute(ALIAS_INSERT, ("old alpha", "f1"))
            c.execute(ALIAS_INSERT, ("old bravo", "f2"))
            with pytest.raises(psycopg.errors.UniqueViolation):
                c.execute(ALIAS_INSERT, ("old alpha", "f2"))
            c.execute(widening.read_text(encoding="utf-8"))
            assert c.execute("SELECT count(*) FROM ops.dim_fantasy_team_alias").fetchone()[0] == 2
            c.execute(ALIAS_INSERT, ("old alpha", "f2"))
            with pytest.raises(psycopg.errors.UniqueViolation):
                c.execute(ALIAS_INSERT, ("old alpha", "f2"))
            key = c.execute(
                "SELECT array_agg(a.attname ORDER BY k.n) FROM pg_index i "
                "CROSS JOIN LATERAL unnest(i.indkey) WITH ORDINALITY AS k(attnum, n) "
                "JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = k.attnum "
                "WHERE i.indrelid = 'ops.dim_fantasy_team_alias'::regclass AND i.indisprimary").fetchone()[0]
            assert key == ["name_clean", "fantrax_team_id"]
    finally:
        with psycopg.connect(URL, autocommit=True) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {name}")


CAPTURE_INSERT = ("INSERT INTO ops.fact_roster_capture (captured_at, capture_date, season_id, conference, "
                  "scorer_id, team_key, pool_captured_at) VALUES (%s, '2026-12-30', '2026-2027', 'A', %s, %s, %s)")
CAPTURE_AT = "2026-12-30 14:00:00+00"


def test_the_roster_capture_is_private_keeps_a_player_on_no_team_and_refuses_a_repeat_and_a_stray_team(conn):
    """#551 brief 3: the daily capture of every roster, kept and never overwritten."""
    key = conn.execute(
        "SELECT array_agg(a.attname ORDER BY k.n) FROM pg_index i "
        "CROSS JOIN LATERAL unnest(i.indkey) WITH ORDINALITY AS k(attnum, n) "
        "JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = k.attnum "
        "WHERE i.indrelid = 'ops.fact_roster_capture'::regclass AND i.indisprimary").fetchone()[0]
    assert key == ["captured_at", "conference", "scorer_id"]
    nullable = {c for c, n in conn.execute(
        "SELECT column_name, is_nullable FROM information_schema.columns "
        "WHERE table_schema = 'ops' AND table_name = 'fact_roster_capture'").fetchall() if n == "YES"}
    assert nullable == {"team_key", "roster_slot", "salary", "contract_id", "pool_status"}
    assert conn.execute("SELECT relrowsecurity FROM pg_class WHERE oid = 'ops.fact_roster_capture'::regclass"
                        ).fetchone()[0]
    assert conn.execute("SELECT confrelid::regclass::text FROM pg_constraint "
                        "WHERE conname = 'fact_roster_capture_team_key_fkey'").fetchone() == ("football.dim_fantasy_teams",)
    assert not conn.execute("SELECT count(*) FROM pg_constraint WHERE conrelid = 'ops.fact_roster_capture'::regclass "
                            "AND contype = 'c'").fetchone()[0]
    for role, privilege, expected in (("etl_writer", "SELECT,INSERT,UPDATE,DELETE", True),
                                      ("etl_reader", "SELECT", True), ("etl_reader", "INSERT,UPDATE,DELETE", False),
                                      ("anon", "SELECT,INSERT,UPDATE,DELETE", False),
                                      ("authenticated", "SELECT,INSERT,UPDATE,DELETE", False)):
        assert conn.execute("SELECT has_table_privilege(%s, 'ops.fact_roster_capture', %s)",
                            (role, privilege)).fetchone()[0] is expected, (role, privilege)
    conn.execute("INSERT INTO football.dim_fantasy_teams (team_key) VALUES ('T')")
    conn.execute(CAPTURE_INSERT, (CAPTURE_AT, "s1", "T", CAPTURE_AT))
    conn.execute(CAPTURE_INSERT, (CAPTURE_AT, "s2", None, CAPTURE_AT))
    conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
    with pytest.raises(psycopg.errors.UniqueViolation):
        with conn.transaction():
            conn.execute(CAPTURE_INSERT, (CAPTURE_AT, "s1", "T", CAPTURE_AT))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with conn.transaction():
            conn.execute(CAPTURE_INSERT, (CAPTURE_AT, "s3", "NOPE", CAPTURE_AT))
    with pytest.raises(psycopg.errors.NotNullViolation):
        with conn.transaction():
            conn.execute(CAPTURE_INSERT, (CAPTURE_AT, "s4", "T", None))


def test_the_league_table_and_the_team_list_are_unreadable_and_unwritable_to_every_role_but_their_owner(conn):
    _roles_world(conn)
    uid = PERSONAS["commissioner"][0]
    for table, insert in (("shared.league", LEAGUE_INSERT % ("'x'", "'x'", "'x'", "'x'")),
                          ("shared.fantasy_team", TEAM_INSERT % ("'X1'", f"'{FOOTBALL}'"))):
        for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
            _denied(conn, uid, f"SELECT * FROM {table}", role=role)
            _denied(conn, uid, insert, role=role)
            _denied(conn, uid, f"DELETE FROM {table}", role=role)
        bare = table.split(".")[1]
        assert conn.execute("SELECT relrowsecurity FROM pg_class WHERE oid = %s::regclass", (table,)).fetchone()[0]
        assert not conn.execute("SELECT count(*) FROM pg_policies WHERE tablename = %s", (bare,)).fetchone()[0]
        for role in ("authenticated", "anon", "etl_writer", "etl_reader"):
            assert not conn.execute("SELECT has_table_privilege(%s, %s, 'SELECT,INSERT,UPDATE,DELETE')",
                                    (role, table)).fetchone()[0], (table, role)


@pytest.mark.parametrize("phase", PHASES)
@pytest.mark.parametrize("persona,action", [(r["persona"], r["action"]) for r in _table_rows()])
def test_every_cell_of_the_role_phase_and_action_table_is_proved_by_the_policies(conn, persona, action, phase):
    expected = {(r["persona"], r["action"]): r for r in _table_rows()}[(persona, action)][phase]
    assert _outcome(conn, persona, action, phase) == expected


# The four load functions of the scheduled run (ADR-0026 decision 2 as amended, #700 and #675).
L1, L2, L3, L4 = "41111111111111111", "42222222222222222", "43333333333333333", "44444444444444444"
LOAD_IDS = (L1, L2, L3, L4)
LOAD_CROSSWALK = "SELECT rows_before, rows_after FROM shared.load_owner_crosswalk(%s::text[], %s::text[])"
LOAD_ROLES = "SELECT rows_before, rows_after FROM shared.load_app_roles(%s::text[], %s::text[], %s::text[])"
LOAD_LEAGUES = ("SELECT rows_before, rows_after FROM shared.load_leagues("
                "%s::text[], %s::text[], %s::text[], %s::text[])")
LOAD_TEAMS = ("SELECT rows_before, rows_after FROM shared.load_teams("
              "%s::text[], %s::text[], %s::text[], %s::text[], %s::text[])")
LOAD_TABLES = {"shared.load_owner_crosswalk": ("shared.owner_crosswalk", "team_key, discord_user_id"),
               "shared.load_app_roles": ("shared.app_role", "discord_user_id, role, league_key"),
               "shared.load_leagues": ("shared.league", "league_key, sport, league_name, fantrax_league_id"),
               "shared.load_teams": ("shared.fantasy_team", "team_key, league_key, fantrax_team_id, team_name, division")}


def _load_world(conn):
    for team in ("T", "T2"):
        conn.execute("INSERT INTO football.dim_fantasy_teams (team_key) VALUES (%s)", (team,))
    _lists(conn)
    conn.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('T', %s), ('T2', %s)",
                 (L1, L2))
    conn.execute("INSERT INTO shared.app_role (discord_user_id, role, league_key) VALUES (%s, 'commissioner', %s)",
                 (L1, FOOTBALL))


def _load(conn, call, *arrays):
    """(counts, None) or (None, the error), called as etl_writer inside a savepoint."""
    conn.execute("SELECT 1")
    try:
        with conn.transaction():
            conn.execute("SET LOCAL ROLE etl_writer")
            return conn.execute(call, arrays).fetchone(), None
    except psycopg.errors.Error as exc:
        return None, exc
    finally:
        conn.execute("RESET ROLE")


def _rows(conn, table, columns):
    return sorted(conn.execute(f"SELECT {columns} FROM {table}").fetchall())


def _words(exc):
    d = exc.diag
    return " ".join(str(p) for p in (exc, d.message_primary, d.message_detail, d.message_hint, d.context))


@pytest.mark.parametrize("name", LOAD_FUNCTIONS)
def test_the_writer_alone_executes_each_load_function_and_it_is_a_definer_with_the_search_path_empty(conn, name):
    (oid, definer, config) = conn.execute("SELECT p.oid, p.prosecdef, p.proconfig FROM pg_proc p "
                                          "WHERE p.pronamespace = 'shared'::regnamespace AND p.proname = %s",
                                          (name,)).fetchone()
    assert definer and any(c.replace(" ", "") in ('search_path=""', "search_path=") for c in (config or []))
    for role, expected in (("etl_writer", True), ("etl_reader", False), ("authenticated", False),
                           ("anon", False), ("public", False)):
        assert conn.execute("SELECT has_function_privilege(%s, %s, 'EXECUTE')", (role, oid)).fetchone()[0] is expected, role


def test_the_writer_holds_no_grant_on_any_of_the_four_tables_and_is_refused_every_statement_on_them(conn):
    for table in ("shared.owner_crosswalk", "shared.app_role", "shared.league", "shared.fantasy_team"):
        assert not conn.execute("SELECT has_table_privilege('etl_writer', %s, 'SELECT,INSERT,UPDATE,DELETE')",
                                (table,)).fetchone()[0]
        assert not conn.execute("SELECT count(*) FROM information_schema.column_privileges WHERE grantee = 'etl_writer' "
                                "AND table_schema = 'shared' AND table_name = %s", (table.split(".")[1],)).fetchone()[0]
        assert not conn.execute("SELECT count(*) FROM pg_policies WHERE tablename = %s", (table.split(".")[1],)).fetchone()[0]
        _refused(conn, "etl_writer", f"SELECT * FROM {table}")
        _refused(conn, "etl_writer", f"DELETE FROM {table}")


def test_a_good_set_replaces_the_crosswalk_rows_and_returns_the_two_counts(conn):
    _load_world(conn)
    counts, error = _load(conn, LOAD_CROSSWALK, ["T", "T", "T2"], [L1, L3, L3])
    assert error is None and counts == (2, 3)
    assert _rows(conn, "shared.owner_crosswalk", "team_key, discord_user_id") == [("T", L1), ("T", L3), ("T2", L3)]


def test_a_good_set_replaces_the_role_rows_with_their_leagues_and_returns_the_two_counts(conn):
    _load_world(conn)
    counts, error = _load(conn, LOAD_ROLES, [L2, L3, L3, L3], ["commissioner", "app_admin", "commissioner", "commissioner"],
                          [FOOTBALL, gm.ALL_LEAGUES, FOOTBALL, BASEBALL])
    assert error is None and counts == (1, 4)
    assert _rows(conn, "shared.app_role", "discord_user_id, role, league_key") == sorted([
        (L2, "commissioner", FOOTBALL), (L3, "app_admin", gm.ALL_LEAGUES),
        (L3, "commissioner", FOOTBALL), (L3, "commissioner", BASEBALL)])


def test_an_owner_row_loads_with_its_league_like_a_commissioner_row(conn):
    _load_world(conn)
    counts, error = _load(conn, LOAD_ROLES, [L2, L2], ["owner", "commissioner"], [BASEBALL, FOOTBALL])
    assert error is None and counts == (1, 2)
    assert _rows(conn, "shared.app_role", "discord_user_id, role, league_key") == sorted([
        (L2, "commissioner", FOOTBALL), (L2, "owner", BASEBALL)])


def test_a_good_set_replaces_the_leagues_and_the_teams_and_the_crosswalk_takes_any_leagues_team(conn):
    _load_world(conn)
    counts, error = _load(conn, LOAD_LEAGUES, [FOOTBALL, BASEBALL, "basketball"], ["Football", "Baseball", "Basketball"],
                          ["F", "B", "K"], ["made-up-f", "made-up-b", "made-up-k"])
    assert error is None and counts == (2, 3)
    counts, error = _load(conn, LOAD_TEAMS, ["T", "T2", "B1", "K1"], [FOOTBALL, FOOTBALL, BASEBALL, "basketball"],
                          ["f1", None, "f3", "f4"], ["n1", None, "n3", "n4"], ["D1", None, "D3", "D4"])
    assert error is None and counts == (3, 4)
    assert _rows(conn, "shared.fantasy_team", "team_key, league_key") == [
        ("B1", BASEBALL), ("K1", "basketball"), ("T", FOOTBALL), ("T2", FOOTBALL)]
    assert _load(conn, LOAD_CROSSWALK, ["T", "K1"], [L1, L3])[0] == (2, 2)
    conn.execute("SET CONSTRAINTS ALL IMMEDIATE")


def test_a_crosswalk_or_team_row_whose_parent_is_not_in_the_lists_is_refused_at_commit(conn):
    _load_world(conn)
    conn.execute("INSERT INTO shared.owner_crosswalk (team_key, discord_user_id) VALUES ('NOT_LISTED', %s)", (L3,))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
    conn.rollback()
    _load_world(conn)
    conn.execute(TEAM_INSERT, ("X1", "no_such_league"))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute("SET CONSTRAINTS ALL IMMEDIATE")


def test_a_set_that_drops_a_row_removes_it_so_a_removed_owner_or_role_is_gone(conn):
    _load_world(conn)
    assert _load(conn, LOAD_CROSSWALK, ["T"], [L1])[0] == (2, 1)
    assert _load(conn, LOAD_ROLES, [L2], ["app_admin"], [gm.ALL_LEAGUES])[0] == (1, 1)
    assert _rows(conn, "shared.owner_crosswalk", "team_key, discord_user_id") == [("T", L1)]
    assert _rows(conn, "shared.app_role", "discord_user_id, role, league_key") == [(L2, "app_admin", "*")]


REFUSED_CROSSWALK = {
    "empty": ([], []), "null arrays": (None, None), "unequal": (["T", "T2"], [L3]),
    "short id": (["T"], ["4" * 16]), "long id": (["T"], ["4" * 21]), "letter in id": (["T"], ["4" * 16 + "x"]),
    "id with a space": (["T"], ["4" * 16 + " "]), "null id": (["T"], [None]), "null team": ([None], [L3]),
    "unknown team": (["NOPE"], [L3]), "repeated pair": (["T", "T"], [L3, L3]),
    "one bad row among good": (["T", "T2"], [L3, "4" * 16]),
}
REFUSED_ROLES = {
    "empty": ([], [], []), "null arrays": (None, None, None), "unequal": ([L3, L4], ["app_admin"], ["*"]),
    "no leagues": ([L3], ["app_admin"], []),
    "short id": (["4" * 16], ["app_admin"], ["*"]), "long id": (["4" * 21], ["app_admin"], ["*"]),
    "letter in id": (["4" * 16 + "x"], ["app_admin"], ["*"]), "null id": ([None], ["app_admin"], ["*"]),
    "the old admin word": ([L3], ["site_admin"], ["*"]), "a fourth word": ([L3], ["root"], [FOOTBALL]),
    "wrong case": ([L3], ["Commissioner"], [FOOTBALL]), "null role": ([L3], [None], [FOOTBALL]),
    "an app admin of one league": ([L3], ["app_admin"], [FOOTBALL]),
    "an owner of every league": ([L3], ["owner"], ["*"]),
    "a commissioner of every league": ([L3], ["commissioner"], ["*"]),
    "a league the table does not have": ([L3], ["commissioner"], ["main"]),
    "a null league": ([L3], ["commissioner"], [None]),
    "repeated row": ([L3, L3], ["app_admin", "app_admin"], ["*", "*"]),
    "one bad row among good": ([L3, L4], ["app_admin", "root"], ["*", FOOTBALL]),
}
REFUSED_LEAGUES = {
    "empty": ([], [], [], []), "null arrays": (None, None, None, None),
    "unequal": ([FOOTBALL, BASEBALL], ["F"], ["F", "B"], ["f", "b"]),
    "the all leagues mark": (["*"], ["x"], ["x"], ["x"]), "a capital": (["Football"], ["F"], ["F"], ["f"]),
    "a space": (["ice hockey"], ["I"], ["I"], ["i"]), "null key": ([None], ["F"], ["F"], ["f"]),
    "no fantrax id": ([FOOTBALL], ["F"], ["F"], [" "]), "repeated key": ([FOOTBALL, FOOTBALL], ["F", "F"], ["F", "G"], ["f", "g"]),
    "repeated fantrax id": ([FOOTBALL, BASEBALL], ["F", "B"], ["F", "B"], ["f", "f"]),
}
REFUSED_TEAMS = {
    "empty": ([], [], [], [], []), "null arrays": (None, None, None, None, None),
    "unequal": (["T", "T2"], [FOOTBALL], [None, None], [None, None], [None, None]),
    "no team key": ([" "], [FOOTBALL], [None], [None], [None]),
    "a league the table does not have": (["T"], ["main"], [None], [None], [None]),
    "null league": (["T"], [None], [None], [None], [None]),
    "repeated team key across leagues": (["T", "T"], [FOOTBALL, BASEBALL], [None, None], [None, None], [None, None]),
}


@pytest.mark.parametrize("call,table,columns,cases", [
    (LOAD_LEAGUES, "shared.league", "league_key, fantrax_league_id", REFUSED_LEAGUES),
    (LOAD_TEAMS, "shared.fantasy_team", "team_key, league_key", REFUSED_TEAMS)])
def test_the_league_and_team_functions_refuse_a_bad_set_change_nothing_and_name_no_value(conn, call, table, columns,
                                                                                       cases):
    for case, arrays in cases.items():
        _load_world(conn)
        before = _rows(conn, table, columns)
        counts, error = _load(conn, call, *arrays)
        assert counts is None and isinstance(error, psycopg.errors.RaiseException), case
        assert "nothing changed" in error.diag.message_primary, case
        assert not any(v in _words(error) for v in ("made-up", "T2", "football")), (case, _words(error))
        assert _rows(conn, table, columns) == before, case
        conn.rollback()


@pytest.mark.parametrize("case", REFUSED_CROSSWALK)
def test_the_crosswalk_function_refuses_a_bad_set_changes_nothing_and_names_no_value(conn, case):
    _load_world(conn)
    before = _rows(conn, "shared.owner_crosswalk", "team_key, discord_user_id")
    counts, error = _load(conn, LOAD_CROSSWALK, *REFUSED_CROSSWALK[case])
    assert counts is None and isinstance(error, psycopg.errors.RaiseException), case
    assert "nothing changed" in error.diag.message_primary
    assert not any(i in _words(error) for i in LOAD_IDS), _words(error)
    assert _rows(conn, "shared.owner_crosswalk", "team_key, discord_user_id") == before


@pytest.mark.parametrize("case", REFUSED_ROLES)
def test_the_role_function_refuses_a_bad_set_changes_nothing_and_names_no_value(conn, case):
    _load_world(conn)
    before = _rows(conn, "shared.app_role", "discord_user_id, role, league_key")
    counts, error = _load(conn, LOAD_ROLES, *REFUSED_ROLES[case])
    assert counts is None and isinstance(error, psycopg.errors.RaiseException), case
    assert "nothing changed" in error.diag.message_primary
    assert not any(i in _words(error) for i in LOAD_IDS), _words(error)
    assert _rows(conn, "shared.app_role", "discord_user_id, role, league_key") == before


@pytest.mark.parametrize("name,call,arrays", [
    ("shared.load_owner_crosswalk", LOAD_CROSSWALK, (["T", "T2", "T"], [L2, L3, L4])),
    ("shared.load_app_roles", LOAD_ROLES, ([L2, L3, L4], ["app_admin", "commissioner", "commissioner"],
                                           ["*", FOOTBALL, BASEBALL]))])
def test_a_set_that_fails_part_way_leaves_the_table_unchanged_and_the_message_names_no_id(
        conn, name, call, arrays):
    table, columns = LOAD_TABLES[name]
    _load_world(conn)
    conn.execute("CREATE FUNCTION public.boom_on_the_third() RETURNS trigger LANGUAGE plpgsql AS $b$ "
                 "BEGIN IF NEW.discord_user_id = '" + L4 + "' THEN "
                 "RAISE EXCEPTION 'the row holding % broke', NEW.discord_user_id; END IF; RETURN NEW; END $b$")
    conn.execute(f"CREATE TRIGGER boom BEFORE INSERT ON {table} FOR EACH ROW EXECUTE FUNCTION public.boom_on_the_third()")
    before = _rows(conn, table, columns)
    counts, error = _load(conn, call, *arrays)
    assert counts is None and isinstance(error, psycopg.errors.RaiseException)
    assert error.diag.message_primary.endswith("(SQLSTATE P0001); nothing changed")
    assert not any(i in _words(error) for i in LOAD_IDS), _words(error)
    assert _rows(conn, table, columns) == before


def test_the_returned_value_of_each_function_is_two_integers_and_nothing_else(conn):
    _load_world(conn)
    for call, arrays in ((LOAD_LEAGUES, ([FOOTBALL, BASEBALL], ["F", "B"], ["F", "B"], ["f", "b"])),
                         (LOAD_TEAMS, (["T", "T2"], [FOOTBALL, FOOTBALL], [None, None], [None, None], [None, None])),
                         (LOAD_CROSSWALK, (["T"], [L3])), (LOAD_ROLES, ([L3], ["app_admin"], ["*"]))):
        counts, error = _load(conn, call, *arrays)
        assert error is None and len(counts) == 2 and all(type(c) is int for c in counts)
        assert not any(i in str(counts) for i in LOAD_IDS)
    columns = conn.execute("SELECT p.proname, pg_get_function_result(p.oid) FROM pg_proc p "
                           "WHERE p.pronamespace = 'shared'::regnamespace AND p.proname = ANY(%s)",
                           (list(LOAD_FUNCTIONS),)).fetchall()
    assert {r[1] for r in columns} == {"TABLE(rows_before integer, rows_after integer)"}


def test_a_role_holder_loaded_through_the_function_reaches_the_pii_hash_list_and_the_two_checks(conn):
    import hashlib
    _load_world(conn)
    assert _load(conn, LOAD_ROLES, [L3], ["app_admin"], ["*"])[0] == (1, 1)
    conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'discord', %s)",
                 ("00000000-0000-0000-0000-0000000000c3", L3))
    with conn.cursor() as cur:
        cur.execute("SET LOCAL ROLE etl_writer")
        cur.execute("SELECT * FROM shared.pii_token_hashes()")
        got = {r[0] for r in cur.fetchall()}
    conn.execute("RESET ROLE")
    assert hashlib.sha256(L3.encode("utf-8")).hexdigest() in got and L3 not in got
    assert _read(conn, "00000000-0000-0000-0000-0000000000c3", "SELECT shared.caller_is_app_admin()") is True


# --- the review queue's read and its decision rows (#787; ADR-0025 decisions 1, 3 and 6 and ADR-0026
# decisions 2, 3 and 10 point 1, as amended for #412). The cells of the five standings are in
# role_phase_action.csv; these tests hold the rest of the plan. Made-up rows and people only.
COMM, ADMIN = PERSONAS["commissioner"][0], PERSONAS["app_admin"][0]
OPEN_ROWS = {"app.review_open_fuzzy_matches": ("new_name", "n_open"),
             "app.review_open_fantrax_crosswalk": ("scorer_id", "s_open"),
             "app.review_open_dynasty_crosswalk": ("source_uid", "d_open"),
             "app.review_open_checks": ("check_name", "c_open")}
OPEN_FUZZY = ("review_fuzzy_matches", '{"new_name": "n_open", "source": "src"}')
CHOOSE = ("INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision, chosen_gsis_id, "
          "chosen_player_key) VALUES (%s, %s::jsonb, %s::timestamptz, %s, %s, %s)")


def _review_ready(conn):
    _roles_world(conn)
    _review_world(conn)


REFUSED = psycopg.errors.RaiseException


def _decision(conn, decision_id):
    return conn.execute("SELECT decision, decided_by::text, withdrawn, withdrawn_by::text, withdrawn_at IS NOT NULL "
                        "FROM app.review_decision WHERE decision_id = %s", (decision_id,)).fetchone()


def _only_decision(conn):
    (decision_id,) = conn.execute("SELECT decision_id FROM app.review_decision").fetchone()
    return decision_id


def test_a_resolver_reads_the_open_row_of_each_queue_and_never_a_resolved_one(conn):
    _review_ready(conn)
    for uid in (COMM, ADMIN):
        for view, (key, value) in OPEN_ROWS.items():
            assert _rows_as(conn, uid, f"SELECT {key} FROM {view}") == [(value,)], (uid, view)


def test_no_one_else_reads_a_review_row_through_a_view_or_its_function(conn):
    _review_ready(conn)
    for who in ("stranger", "owner_of_team", "owner_of_other_team", "commissioner_of_other_league"):
        for view in OPEN_ROWS:
            function = view.replace("app.", "shared.") + "()"
            assert _rows_as(conn, PERSONAS[who][0], f"SELECT * FROM {view}") == [], (who, view)
            assert _rows_as(conn, PERSONAS[who][0], f"SELECT * FROM {function}") == [], (who, function)
    for view in OPEN_ROWS:
        assert _rows_as(conn, "", f"SELECT * FROM {view}") == [], view


MARKED = {"ops.review_fuzzy_matches": ("new_name = 'n_open'", "11111111-1111-1111-1111-111111111111", "no_key"),
          "ops.review_fantrax_crosswalk": ("scorer_id = 's_open'", "22222222-2222-2222-2222-222222222222",
                                           "gsis_unknown"),
          "ops.review_dynasty_crosswalk": ("source_uid = 'd_open'", "33333333-3333-3333-3333-333333333333",
                                           "no_guess")}
REFUSED_ROWS = [("11111111-1111-1111-1111-111111111111", "no_key"),
                ("22222222-2222-2222-2222-222222222222", "gsis_unknown"),
                ("33333333-3333-3333-3333-333333333333", "no_guess")]


def _review_marked(conn):
    """The seeded open rows of the three decided queues, each left with the mark of a refused decision (#1106),
    and three that must never show: a resolved row, a finding and an open row with no mark."""
    _review_ready(conn)
    for table, (where, decision_id, code) in MARKED.items():
        conn.execute(f"UPDATE {table} SET resolution = %s WHERE {where} AND resolved_at IS NULL",
                     (f"refused:{decision_id}:{code}",))
    conn.execute("UPDATE ops.review_dynasty_crosswalk SET resolution = 'refused:44444444-4444-4444-4444-444444444444:x' "
                 "WHERE source_uid = 'd_done'")
    conn.execute("UPDATE ops.review_check SET resolution = 'refused:55555555-5555-5555-5555-555555555555:x' "
                 "WHERE check_name = 'c_open'")
    conn.execute("INSERT INTO ops.review_fantrax_crosswalk (scorer_id, created_at, resolved_at, resolution) "
                 "VALUES ('s_plain', %s, NULL, NULL)", (REVIEW_AT,))


def test_a_resolver_reads_the_id_and_the_code_of_each_open_marked_row_and_nothing_else(conn):
    _review_marked(conn)
    for uid in (COMM, ADMIN):
        assert _rows_as(conn, uid, "SELECT decision_id, code FROM app.review_refused ORDER BY 1") == REFUSED_ROWS, uid
        assert _rows_as(conn, uid, "SELECT * FROM shared.review_refused() ORDER BY 1") == REFUSED_ROWS, uid


def test_no_one_else_reads_a_reason_through_the_view_or_its_function(conn):
    _review_marked(conn)
    for who in ("stranger", "owner_of_team", "owner_of_other_team", "commissioner_of_other_league"):
        assert _rows_as(conn, PERSONAS[who][0], "SELECT * FROM app.review_refused") == [], who
        assert _rows_as(conn, PERSONAS[who][0], "SELECT * FROM shared.review_refused()") == [], who
    assert _rows_as(conn, "", "SELECT * FROM app.review_refused") == []


def test_a_row_that_a_run_resolves_leaves_the_view(conn):
    _review_marked(conn)
    conn.execute("UPDATE ops.review_fantrax_crosswalk SET resolved_at = now(), resolution = 'applied:same_player' "
                 "WHERE scorer_id = 's_open'")
    assert _rows_as(conn, COMM, "SELECT decision_id, code FROM app.review_refused ORDER BY 1") == [
        REFUSED_ROWS[0], REFUSED_ROWS[2]]


def test_a_marked_row_is_still_an_open_row_with_its_decision_open_to_withdrawal(conn):
    _review_marked(conn)
    assert _rows_as(conn, COMM, "SELECT scorer_id FROM app.review_open_fantrax_crosswalk ORDER BY 1") == [
        ("s_open",), ("s_plain",)]
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    assert _do(conn, COMM, WITHDRAW, (_only_decision(conn),)) == 1


def test_the_review_tables_stay_closed_to_a_resolver_outside_the_views(conn):
    _review_ready(conn)
    for table in ("ops.review_fuzzy_matches", "ops.review_fantrax_crosswalk", "ops.review_dynasty_crosswalk",
                  "ops.review_check"):
        _denied(conn, ADMIN, f"SELECT * FROM {table}")
        _denied(conn, COMM, f"UPDATE {table} SET resolution = 'applied'")


def test_the_league_check_answers_for_each_league_and_reads_the_discord_identity_only(conn):
    _roles_world(conn)
    check = "SELECT shared.caller_is_league_commissioner(%s)"
    answers = {name: (_read(conn, uid, check, (FOOTBALL,)), _read(conn, uid, check, (BASEBALL,)))
               for name, (uid, _) in PERSONAS.items()}
    assert answers == {"commissioner": (True, False), "commissioner_of_other_league": (False, True),
                       "app_admin": (False, False), "stranger": (False, False), "owner_of_team": (False, False),
                       "owner_of_other_team": (False, False)}
    other = "00000000-0000-0000-0000-0000000000b3"
    conn.execute("INSERT INTO auth.identities (user_id, provider, provider_id) VALUES (%s, 'github', %s)",
                 (other, PERSONAS["commissioner"][1]))
    assert _read(conn, other, check, (FOOTBALL,)) is False


def test_a_decision_takes_its_who_and_when_from_the_database_and_the_caller_cannot_name_them(conn):
    _review_ready(conn)
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    assert conn.execute("SELECT decision, decided_by::text, decided_at IS NOT NULL, withdrawn, withdrawn_by, "
                        "withdrawn_at FROM app.review_decision").fetchall() == [
        ("same_player", COMM, True, False, None, None)]
    for column, value in (("decided_by", f"'{ADMIN}'::uuid"), ("decided_at", "now()"), ("withdrawn", "true"),
                          ("withdrawn_by", f"'{COMM}'::uuid"), ("withdrawn_at", "now()"),
                          ("decision_id", "gen_random_uuid()")):
        _denied(conn, COMM, f"INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision, "
                            f"{column}) VALUES ('{OPEN_FUZZY[0]}', '{OPEN_FUZZY[1]}', '{REVIEW_AT}', 'new_player', "
                            f"{value})")


def test_a_decision_on_a_review_finding_an_unknown_row_or_a_resolved_row_is_refused(conn):
    _review_ready(conn)
    for row, created in ((("review_check", '{"check_name": "c_open"}'), REVIEW_AT),
                         (("review_fantrax_crosswalk", '{"scorer_id": "nobody"}'), REVIEW_AT),
                         (OPEN_FANTRAX, "2026-01-01 00:00:00+00"),
                         (("review_fantrax_crosswalk", '{"scorer_id": "s_done"}'), REVIEW_AT),
                         (("review_dynasty_crosswalk", '{"source_uid": "d_done"}'), REVIEW_AT),
                         (("review_fuzzy_matches", '{"new_name": "n_done", "source": "src"}'), REVIEW_AT)):
        for uid in (COMM, ADMIN):
            _denied(conn, uid, DECIDE, (*row, created, "same_player"), error=REFUSED)
    assert conn.execute("SELECT count(*) FROM app.review_decision").fetchone()[0] == 0


@pytest.mark.parametrize("row_key", ['{"scorer_id": 7}', '{"scorer_id": null}', '{"scorer_id": ["s_open"]}',
                                     '{"scorer_id": {"v": "s_open"}}', '{"scorer_id": "s_open", "extra": "x"}',
                                     '{}', '{"SCORER_ID": "s_open"}', '["s_open"]', '"s_open"'])
def test_a_row_key_holds_exactly_its_tables_key_columns_each_a_json_string(conn, row_key):
    _review_ready(conn)
    _denied(conn, COMM, DECIDE, ("review_fantrax_crosswalk", row_key, REVIEW_AT, "same_player"), error=REFUSED)


def test_a_decision_names_its_rows_created_at_to_the_microsecond_as_the_view_returned_it(conn):
    _review_ready(conn)
    conn.execute("INSERT INTO ops.review_fantrax_crosswalk (scorer_id, created_at) "
                 "VALUES ('s_micro', '2026-11-02 00:00:00.123456+00')")
    row = ("review_fantrax_crosswalk", '{"scorer_id": "s_micro"}')
    _denied(conn, COMM, DECIDE, (*row, "2026-11-02 00:00:00.123+00", "same_player"), error=REFUSED)
    (seen,) = _rows_as(conn, COMM, "SELECT created_at::text FROM app.review_open_fantrax_crosswalk "
                                   "WHERE scorer_id = 's_micro'")[0]
    assert _do(conn, COMM, DECIDE, (*row, seen, "same_player")) == 1


def test_the_two_key_queue_takes_its_keys_in_any_order_as_one_row(conn):
    _review_ready(conn)
    assert _do(conn, ADMIN, DECIDE, ("review_fuzzy_matches", '{"source": "src", "new_name": "n_open"}', REVIEW_AT,
                                     "new_player")) == 1
    _denied(conn, COMM, DECIDE, (*OPEN_FUZZY, REVIEW_AT, "same_player"), error=psycopg.errors.UniqueViolation)


def test_another_candidate_names_an_id_and_no_other_decision_does(conn):
    _review_ready(conn)
    for decision, gsis, key in (("another_candidate", None, None), ("same_player", "00-0000001", None),
                                ("new_player", None, "k1"), ("not_sure", "00-0000001", "k1")):
        _denied(conn, COMM, CHOOSE, (*OPEN_FANTRAX, REVIEW_AT, decision, gsis, key), error=psycopg.errors.CheckViolation)
    assert _do(conn, COMM, CHOOSE, (*OPEN_FANTRAX, REVIEW_AT, "another_candidate", "00-0000001", None)) == 1


def test_a_not_sure_row_passes_to_the_app_admin_who_withdraws_it_and_decides(conn):
    _review_ready(conn)
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "not_sure")) == 1
    assert _rows_as(conn, COMM, "SELECT scorer_id FROM app.review_open_fantrax_crosswalk") == [("s_open",)]
    _denied(conn, ADMIN, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player"), error=psycopg.errors.UniqueViolation)
    assert _do(conn, ADMIN, WITHDRAW, (_only_decision(conn),)) == 1
    assert _do(conn, ADMIN, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    assert conn.execute("SELECT decision, decided_by::text, withdrawn, withdrawn_by::text FROM app.review_decision "
                        "ORDER BY decided_at").fetchall() == [("not_sure", COMM, True, ADMIN),
                                                              ("same_player", ADMIN, False, None)]


def test_a_commissioner_who_did_not_decide_cannot_withdraw_a_not_sure_row(conn):
    _review_ready(conn)
    decision_id = _owner_decides(conn, SOMEONE_ELSE)
    assert _do(conn, COMM, WITHDRAW, (decision_id,)) == 0
    assert _decision(conn, decision_id)[2] is False


def test_a_withdrawal_is_stamped_by_the_database_and_cannot_be_undone(conn):
    _review_ready(conn)
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    decision_id = _only_decision(conn)
    assert _do(conn, COMM, WITHDRAW, (decision_id,)) == 1
    assert _decision(conn, decision_id) == ("same_player", COMM, True, COMM, True)
    undo = "UPDATE app.review_decision SET withdrawn = false WHERE decision_id = %s"
    for uid in (COMM, ADMIN):
        assert _do(conn, uid, undo, (decision_id,)) == 0
        assert _do(conn, uid, WITHDRAW, (decision_id,)) == 0
    _denied(conn, None, undo, (decision_id,), error=REFUSED)


@pytest.mark.parametrize("set_clause", ["decision = 'new_player'", "withdrawn = true, decision = 'new_player'"])
def test_a_decision_changes_only_by_its_withdrawal(conn, set_clause):
    _review_ready(conn)
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    _denied(conn, COMM, f"UPDATE app.review_decision SET {set_clause}")


@pytest.mark.parametrize("set_clause", ["decision = 'new_player'", "withdrawn = true, decision = 'new_player'",
                                        "withdrawn = true, decided_by = gen_random_uuid()"])
def test_even_the_table_owner_changes_a_decision_only_by_its_withdrawal(conn, set_clause):
    _review_ready(conn)
    _owner_decides(conn, COMM)
    _denied(conn, None, f"UPDATE app.review_decision SET {set_clause}", error=REFUSED)


@pytest.mark.parametrize("resolution", ["applied", "cleared"])
def test_a_decision_a_run_has_applied_can_no_longer_be_withdrawn_by_its_decider_or_the_app_admin(conn, resolution):
    _review_ready(conn)
    assert _do(conn, COMM, DECIDE, (*OPEN_FANTRAX, REVIEW_AT, "same_player")) == 1
    decision_id = _only_decision(conn)
    _apply(conn, resolution)
    for uid in (COMM, ADMIN):
        _denied(conn, uid, WITHDRAW, (decision_id,), error=REFUSED)
    assert _decision(conn, decision_id)[2:] == (False, None, False)
    assert _rows_as(conn, COMM, "SELECT scorer_id FROM app.review_open_fantrax_crosswalk") == []


def test_no_one_deletes_a_decision(conn):
    _review_ready(conn)
    _owner_decides(conn, ADMIN)
    for uid in (COMM, ADMIN):
        _denied(conn, uid, "DELETE FROM app.review_decision")
    for role in ("anon", "etl_writer", "etl_reader"):
        _denied(conn, ADMIN, "DELETE FROM app.review_decision", role=role)
    assert conn.execute("SELECT count(*) FROM app.review_decision").fetchone()[0] == 1


def test_etl_writer_reads_every_decision_and_writes_none_and_etl_reader_and_anon_get_nothing(conn):
    _review_ready(conn)
    decision_id = _owner_decides(conn, COMM)
    conn.execute("SET LOCAL ROLE etl_writer")
    assert conn.execute("SELECT count(*) FROM app.review_decision").fetchone()[0] == 1
    conn.execute("RESET ROLE")
    _denied(conn, ADMIN, DECIDE, (*OPEN_FUZZY, REVIEW_AT, "new_player"), role="etl_writer")
    _denied(conn, ADMIN, WITHDRAW, (decision_id,), role="etl_writer")
    for role in ("etl_reader", "anon"):
        _denied(conn, ADMIN, "SELECT * FROM app.review_decision", role=role)
        for view in OPEN_ROWS:
            _denied(conn, ADMIN, f"SELECT * FROM {view}", role=role)
    assert not conn.execute("SELECT has_table_privilege('etl_writer', 'app.review_decision', "
                            "'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')").fetchone()[0]
    for role in ("etl_reader", "anon", "public"):
        assert not conn.execute("SELECT has_table_privilege(%s, 'app.review_decision', "
                                "'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')", (role,)).fetchone()[0], role


# ---------------------------------------------------------------------------
# The owners' choices published (#962, ADR-0025 decision 3): step 02l reads
# app.contract_choices and ops.choice_deadline as etl_writer through the seam and
# writes football.fact_contract_choices and football.dim_choice_window. The seam's
# connection is the test's own transaction, as etl_writer inside each seam call and
# the owner outside, so each case rolls back and a corrected row is made as the owner.
# ---------------------------------------------------------------------------

import importlib  # noqa: E402

sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl  # noqa: E402
import etl_storage_pg as pg  # noqa: E402

CHOICE_STEP = importlib.import_module("02l_contract_choices")
CHOICE_TABLES = ("football.fact_contract_choices", "football.dim_choice_window")


class _AsWriter:
    """What `etl_storage_pg._connect()` returns in these cases: the test's transaction,
    with the role etl_writer for the length of one seam call."""

    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        self.conn.execute("SET LOCAL ROLE etl_writer")
        return self.conn

    def __exit__(self, kind, *_):
        if kind is None:
            self.conn.execute("RESET ROLE")
        return False


@pytest.fixture()
def choices(conn, monkeypatch):
    """One window passed ('resign', 3 rows) and one open ('fa_keep', 2 rows)."""
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv(pg.URL_ENV, "postgresql://unused")
    monkeypatch.setattr(pg, "_connect", lambda: _AsWriter(conn))
    conn.execute("INSERT INTO ops.choice_deadline (season_id, choice_kind, deadline_at, final_at) VALUES "
                 "('S962', 'resign', now() - interval '2 days', now() + interval '60 days'), "
                 "('S962', 'fa_keep', now() + interval '1 day', now() + interval '60 days')")
    conn.execute("INSERT INTO app.contract_choices (season_id, team_key, scorer_id, choice_kind, choice, "
                 "locked_value, origin) VALUES "
                 "('S962', 'T1', 'a', 'resign', 'resign', 7.5, 'app'), "
                 "('S962', 'T1', 'b', 'resign', 'decline', 3.0, 'app'), "
                 "('S962', 'T2', 'a', 'resign', 'resign', 9.0, 'loader'), "
                 "('S962', 'T1', 'c', 'fa_keep', 'keep', 4.0, 'loader'), "
                 "('S962', 'T2', 'd', 'fa_keep', 'let_go', 2.0, 'loader')")
    return conn


def _count(conn, table):
    return conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def _choice_rows(conn, table):
    return conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2, 3, 4").fetchall()


def test_the_seam_shows_etl_writer_only_the_choices_whose_deadline_passed(choices):
    shown = etl.read_source("app", "contract_choices", CHOICE_STEP.FACT_COLUMNS)
    assert list(shown.columns) == CHOICE_STEP.FACT_COLUMNS
    assert sorted(shown["choice_kind"].unique()) == ["resign"] and len(shown) == 3
    deadlines = etl.read_source("ops", "choice_deadline", CHOICE_STEP.WINDOW_COLUMNS)
    assert len(deadlines) == 2
    assert str(shown["changed_at"].dtype) == "datetime64[us, UTC]"
    assert str(deadlines["deadline_at"].dtype) == str(deadlines["final_at"].dtype) == "datetime64[us, UTC]"
    assert str(shown["scorer_id"].dtype) in ("str", "object")


def test_read_source_refuses_a_table_or_a_column_the_registry_does_not_declare(choices):
    with pytest.raises(etl.StorageError):
        etl.read_source("app", "no_such_table")
    with pytest.raises(etl.StorageError):
        etl.read_source("app", "contract_choices", ["no_such_column"])
    with pytest.raises(etl.StorageError):
        etl.read_source("football", "dim_season")


def test_the_step_publishes_exactly_the_passed_choices_and_both_deadlines(choices, capsys):
    assert CHOICE_STEP.run() == 0
    out = capsys.readouterr().out
    assert "fact_contract_choices: read 3, new 3" in out
    assert _count(choices, "football.fact_contract_choices") == 3
    assert choices.execute("SELECT DISTINCT choice_kind FROM football.fact_contract_choices").fetchall() == [("resign",)]
    assert _count(choices, "football.dim_choice_window") == 2
    assert choices.execute("SELECT count(*) FROM football.fact_contract_choices f JOIN app.contract_choices s "
                           "USING (season_id, team_key, scorer_id, choice_kind) "
                           "WHERE f.choice = s.choice AND f.origin = s.origin AND f.changed_at = s.changed_at"
                           ).fetchone()[0] == 3


def test_a_second_run_changes_nothing(choices, capsys):
    assert CHOICE_STEP.run() == 0
    before = {t: choices.execute(f"SELECT ctid::text, * FROM {t} ORDER BY 2, 3").fetchall() for t in CHOICE_TABLES}
    capsys.readouterr()
    assert CHOICE_STEP.run() == 0
    out = capsys.readouterr().out
    assert "fact_contract_choices: nothing to write" in out and "dim_choice_window: nothing to write" in out
    assert {t: choices.execute(f"SELECT ctid::text, * FROM {t} ORDER BY 2, 3").fetchall()
            for t in CHOICE_TABLES} == before


def test_a_correction_after_the_deadline_is_carried_with_its_commissioner_origin(choices, capsys):
    assert CHOICE_STEP.run() == 0
    choices.execute("UPDATE app.contract_choices SET choice = 'decline', origin = 'commissioner' "
                    "WHERE season_id = 'S962' AND team_key = 'T1' AND scorer_id = 'a' AND choice_kind = 'resign'")
    capsys.readouterr()
    assert CHOICE_STEP.run() == 0
    assert "fact_contract_choices: wrote 1 row(s)" in capsys.readouterr().out
    assert choices.execute("SELECT choice, origin FROM football.fact_contract_choices "
                           "WHERE team_key = 'T1' AND scorer_id = 'a'").fetchall() == [("decline", "commissioner")]
    assert _count(choices, "football.fact_contract_choices") == 3


def test_a_window_that_passes_publishes_its_choices_on_the_next_run(choices):
    assert CHOICE_STEP.run() == 0
    choices.execute("UPDATE ops.choice_deadline SET deadline_at = now() - interval '1 minute' "
                    "WHERE season_id = 'S962' AND choice_kind = 'fa_keep'")
    assert CHOICE_STEP.run() == 0
    assert choices.execute("SELECT choice_kind, count(*) FROM football.fact_contract_choices "
                           "GROUP BY 1 ORDER BY 1").fetchall() == [("fa_keep", 2), ("resign", 3)]


def test_the_step_fails_and_writes_nothing_when_a_published_choice_has_vanished(choices, capsys):
    assert CHOICE_STEP.run() == 0
    choices.execute("DELETE FROM app.contract_choices WHERE team_key = 'T1' AND scorer_id = 'b'")
    before = {t: _choice_rows(choices, t) for t in CHOICE_TABLES}
    capsys.readouterr()
    assert CHOICE_STEP.run() == 1
    assert "FAILED: fact_contract_choices: 1 published choice(s) are not in the source" in capsys.readouterr().out
    assert {t: _choice_rows(choices, t) for t in CHOICE_TABLES} == before


def test_no_published_column_holds_who_changed_a_choice_its_locked_price_or_a_note(choices):
    for table in ("fact_contract_choices", "dim_choice_window"):
        columns = {r[0] for r in choices.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'football' "
            "AND table_name = %s", (table,)).fetchall()}
        assert columns == {c["name"] for c in etl._table_entry(table)["columns"]}
        assert not columns & {"changed_by", "locked_value", "action_id", "note", "reason"}


def test_etl_writer_still_reads_nothing_of_a_choice_before_its_deadline(choices):
    choices.execute("SET LOCAL ROLE etl_writer")
    assert choices.execute("SELECT count(*) FROM app.contract_choices WHERE choice_kind = 'fa_keep'").fetchone()[0] == 0
    assert choices.execute("SELECT count(*) FROM app.contract_choices WHERE choice_kind = 'resign'").fetchone()[0] == 3
    choices.execute("RESET ROLE")


def _poll_state_drop_sql():
    (path,) = [p for p in (REPO / "supabase" / "migrations").glob("*.sql")
               if "DROP TABLE ops.change_poll_state;" in p.read_text(encoding="utf-8")]
    return path.read_text(encoding="utf-8")


def _recreate_poll_state(conn, rows):
    conn.execute("CREATE TABLE ops.change_poll_state (team_key text PRIMARY KEY, period integer)")
    for i in range(rows):
        conn.execute("INSERT INTO ops.change_poll_state (team_key, period) VALUES (%s, 1)", (f"T{i}",))


def test_the_poll_state_table_is_gone_after_the_migrations(conn):
    assert conn.execute("SELECT to_regclass('ops.change_poll_state')").fetchone()[0] is None


def test_the_drop_of_the_poll_state_table_stops_on_a_table_with_one_row(conn):
    _recreate_poll_state(conn, 1)
    with pytest.raises(psycopg.errors.RaiseException, match="holds 1 row"):
        conn.execute(_poll_state_drop_sql())
    conn.rollback()


def test_the_drop_of_the_poll_state_table_runs_on_an_empty_table(conn):
    _recreate_poll_state(conn, 0)
    conn.execute(_poll_state_drop_sql())
    assert conn.execute("SELECT to_regclass('ops.change_poll_state')").fetchone()[0] is None
