# Schema change checks

The rules for a PR or a ticket that changes the database schema, moved here
from `GOAL-RUN.md`, beside this file, on 2026-12-25 (#633). A manager reads
them when such a PR is at its re-proof, when it has merged, and after SQL was
run by hand against the live database. The planner and the builder of a schema
ticket read "After a schema change lands". This is rule text: a change to it
needs the owner's word, as one to `GOAL-RUN.md` does. `migrate.yml` is the
only way the schema reaches the real project without an agent writing to it
(owner's ruling 2026-10-12).

## The order of migrations

One item of "Green means all of", and why its job runs from a list of paths:

- for a PR that adds a migration, the required `validate` job of
  `migrate.yml` (#688, #731) is the proof that its file sorts after the
  newest one on `main`; the manager runs no local order check. A file that
  sorts at or before the newest one goes back to the builder to
  regenerate, never to rename by hand. When `main` has gained a migration
  since the PR's last push, or the PR's base was changed to `main`, the PR
  takes a merge of `main` before its merge, and `validate` at the new head
  is the proof. A merge that adds a migration also runs the `stale-prs`
  job, which posts a failing status `validate` on the head of each open PR
  whose own migration now sorts at or before the newest (#826). Until that
  job has ended, no other migration PR is read as Green. Where it is red,
  or warns that a head could not be fetched, each other open migration PR
  takes a merge of `main` first. That job alone red is not a red `main`:
  it asks for no revert and holds no PR without a migration. A failing
  `validate`, check or status, is not Green. Where it fails on the order,
  it clears only with a new head: the builder takes `main` in and
  regenerates the file. A `validate` job that fails on anything else is a
  red check like any other.
- **`validate` runs from a list of paths, not a skip list.** `storage-pg`
  applies every migration too, and skips only by a skip list, so a
  migration that cannot apply is caught either way. What only `validate`
  holds is the order check and the role, grant and policy tests;
  `tests/role_phase_action.csv` is on its list (#722).

## After a schema change lands

**After a schema change lands** (owner, 2026-11-25: the short check). This applies to a merged PR that touches `supabase/migrations/`, `docs/data_model.yml`'s DDL entries, `scripts/generate_migrations.py`, roles or grants. Once `migrate.yml`'s push job for that merge on main reads SUCCESS, and its `apply-held` job too where one ran (#744: a held file is applied only when `apply-held` has run, after the owner's approval; `push` ends green with the held file waiting), and before the ticket is closed out, the manager:
- runs `get_advisors` on `supabase-dynasty` for `security` and for `performance`;
- posts on the ticket: the push job's result, the `apply-held` job's result where one ran, and the advisor findings by level. No secret, no row value, no owner PII.

What it does without the tools, and which results park: "When either check parks", below.

The facts of the catalog (RLS flags, grants, policies, function privileges, triggers, checks) are proved by `tests/test_migrations_apply.py`, in the `validate` job, on a throwaway database built from the same migrations. A schema ticket adds its facts there as tests. It adds no line here, and the planner posts no list of check lines on the ticket.

## The full read of the live catalog

**The full read of the live catalog** is run only after SQL was run by hand against the live database, or on the owner's word. The manager reads the live roles, grants, policies, RLS flags and function privileges with `SELECT` only, through `supabase-dynasty`'s `execute_sql` (`pg_roles`, `information_schema.role_table_grants`, `information_schema.column_privileges`, `pg_policies`, `pg_class.relrowsecurity`, `pg_proc` with `has_function_privilege`), compares them with ADR-0018 decisions 9 and 10, ADR-0025 decision 6 and ADR-0026, and posts each comparison as holds or does not hold:
  - every table in `football`, `ops`, `shared` and `app` has RLS on;
  - `etl_writer` has no BYPASSRLS, has no grant on `shared.owner`, `shared.owner_crosswalk` or `shared.app_role`, has EXECUTE on `shared.pii_token_hashes()`, and on `app` holds SELECT on `app.contract_choices` only;
  - `etl_writer` and `etl_reader` hold SELECT only on `ops.choice_deadline`;
  - the read-only login has SELECT on `football` and `ops` only, and no grant on `app`;
  - `anon` has no grant and no policy in any schema;
  - `authenticated` holds only what ADR-0025 decision 6 and ADR-0026 list: USAGE on `app`, SELECT on its tables, INSERT and UPDATE by column on `app.contract_choices` and `app.team_choice_sharing` (never `locked_value` or `changed_at`), no DELETE, USAGE on `shared` and EXECUTE on the functions of `shared` the generator grants it by name, and nothing on `football` or `ops`;
  - no other function in `shared` is executable by `authenticated`, `anon` or `PUBLIC`, and `shared.pii_token_hashes()` is executable by `etl_writer` only.

## When either check parks

This holds for the short check and for the full read.

A session sees `supabase-dynasty` only if it started after the server was added. A session without its tools does not run this check another way. It parks the check for a session that has them.

A push or `apply-held` job that fails, a new advisor finding beyond the accepted INFO (RLS on with no policy, which is the design) on `shared.owner` (#108), `shared.owner_crosswalk` (#661), `shared.app_role` (#662), `shared.league` and `shared.fantasy_team` (#675), or a comparison that does not hold parks with the owner as a Decision, with the PR's ticket left open. The manager changes nothing live.
