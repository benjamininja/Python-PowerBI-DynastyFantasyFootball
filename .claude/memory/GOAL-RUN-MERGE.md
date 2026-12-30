# GOAL-RUN-MERGE — read before a merge or a save

A manager, and the planner for its own PRs and state, reads this file right before a merge, a merge question, a change to a gate or a CI check, or a save; it is changed as `GOAL-RUN.md` is, on Ben's word. "Lanes" is a section of `GOAL-RUN.md`.

## CI checks and what merges on Green

The six checks marked yes are required on `main`, and Windows is not run
(owner, #731, 2026-11-27). Times are whole-job times, read 2026-11-26.

| Check | What it protects | Which PRs run it | Time | Required |
|---|---|---|---|---|
| `pii-scan` | no owner's personal data in a tracked file. Once published it cannot be taken back | every PR, each push to `main` | 0.2 min | yes |
| `tests` | the whole test suite outside the database and browser marks: the helpers, the pipeline, the cap math, trade-bud, the Power BI reference tests | every PR except one whose changed paths all end in `.md` or sit under `.claude/memory/`; each push to `main` | 2.4 min | yes |
| `bot-tests` | the Discord bot's own tests | the same PRs as `tests` | 0.4 min | yes |
| `checks` | the data model file agrees with the generator and the registry, the sources file is valid, no Gate fails on the published tables, and the front page and the contributor guide match the repository | every PR, each push to `main` | 0.6 min | yes |
| `storage-pg` | the storage seam and every migration, applied on a throwaway database with the real roles. It stops a migration that cannot apply, and a merged migration is applied, not reverted | every PR except one whose changed paths all make `tests` skip or sit under `pbi/`, `mouserat_trade-bud/`, `discord_bot/` or `docs/site/`; each push to `main` | 6.3 min | yes |
| `validate` | a new migration sorts after the newest one on `main`, and the role, grant and policy tests pass on a throwaway database (`tests/test_migrations_apply.py`, which no other job runs) | a PR that changes a migration path (the list in `migrate.yml`; why a list: `schema-change-checks.md`); it also runs when its scope job fails. On a push to `main` that touches the migration paths, the `stale-prs` job marks an open PR whose own migration now sorts too early | 1.2 min | yes |
| `docs-build` | the docs site and the trade-bud export still build | a PR that changes the site, trade-bud, or the two files the site reads | not measured | no: a broken site build is undone by a revert |
| `app-browser` | the app's pages in a real browser: the sign-in, the tab-only session and what each role sees, against a fake of the one backend | a PR that changes trade-bud, a browser test or its helper files (`tests/app_page_*.py`), or the workflow file | 1.0 min | no: #665 decides, with measured times |
| Windows | nothing runs on Windows in CI | none | none | not run: every job that publishes, applies or schedules runs on `ubuntu-latest`, and a fault on the owner's machine publishes nothing |

- **The three harms, here.** A merge that adds a migration applies it.
  The scheduled run publishes data by its own PR, which waits for the
  same six checks (`REQUIRED_CHECKS` in `scripts/run_pipeline.py`).
  `pii-scan` reads every tracked file for personal data; nothing scans
  for a secret.
- **What the owner's PC cannot prove.** The `.venv` has neither the
  `discord` nor the `fastapi` package, so a bot ticket is proved by CI's
  `bot-tests` and the trade-bud export by `docs-build`.
- **A drawn page is looked at as well as read:** no review pass found F1
  of PR #1136 by reading.
- **A live check with a sign-in** uses the owner's own open tabs, reloads
  only to see a new version and never signs out. The Pages deploy takes
  about a minute, and `data/meta.json` on the site names its commit.

**What merges on Green alone.** A closed list. A builder's PR merges on
Green with no owner's word when every changed path is under one of:

- `notebooks/`
- `scripts/`, except `reproof.py` (below) and a script that a file under
  `.github/workflows/` or the hook configuration names (owner, 2026-11-29,
  #805). After a fetch, `git grep -l <script> origin/main --
  .github/workflows .pre-commit-config.yaml` prints a file for such a script
- `tests/`
- `discord_bot/`

none of them is a `CLAUDE.md`, which is rule text in any folder, and every
required check the table names for its changed paths ran, not skipped, at
its head.

**The owner's word stays for** everything else, and by name for:

- a PR that adds or changes a migration, `docs/data_model.yml` or
  `supabase/registry_state.json`: the merge applies it to the live
  database;
- a PR that changes a file under `data/`: that is published data. The
  scheduled run's own data PR keeps its own rule;
- a PR that changes `.github/`, `.claude/`, a `CLAUDE.md` in any folder,
  `CONTRIBUTING.md` or a file under `docs/adr/`: a gate or a recorded
  decision;
- a PR that changes `scripts/reproof.py`: the manager's own re-proof is a
  gate;
- a PR that changes `pbi/` or `mouserat_trade-bud/`: no required check
  proves a report or the published site. A PR that changes a page of GM
  Desk: the re-proof lists each role looked at in the local preview
  (`mouserat_trade-bud/CLAUDE.md`). A PR without that list is not Green.
  The merge question names the roles for the owner to try (owner,
  2026-12-30, #1164);
- a script a workflow or a hook names: it is a judge inside a check, or
  it runs with the live database, the published data or a secret;
- anything the shared rule already keeps: a parked item, a planner's or
  a manager's own PR.

## State saves and who merges what

**State saves (owner, 2026-11-29, #711)** follow `session-rules`, "A role's
state branch". `state/dff-planner` carries `PLANNER.md`; each manager's
branch and files stand in its row under "Lanes". The push is
`git push origin HEAD:<branch>`, and a pushed commit is enough before a
compact or a clear. The repository deletes a PR's head branch on merge
(owner, 2026-11-29, #794): after each state PR merges, the role pushes its
branch again from `main`. A rule or role-file change keeps its own PR.

**Who merges what (owner, 2026-10-31; #731, 2026-11-27).** The manager
merges a builder's PR after its re-proof: on Green alone for a PR on the
closed list under "CI checks and what merges on Green" above, and on the
owner's word for every other PR. dff-docs-manager pulls the main
checkout. The merging manager wakes a builder that has more of its brief to work. The manager merges its own PR after the owner's approval.
The planner merges its own PRs, and a rule change the owner approved in
the planner's chat or by a pane answer, and cleans up after each as "One
merge word" (below) says.
`gh pr merge` runs as one call, nothing chained.

**One merge word (owner, 2026-11-25).** One line from the owner in the
manager's chat may name several PRs, each at its head, a planner's or the
manager's own PR included (`session-rules`, "Four merge points", 4, and
"Merging on Green"). The word for a planner's or a manager's own PR also
covers its worktree and branch, removed by the closeout script's checks,
never a `state/` branch or its worktree (owner, 2026-12-24, tools #436).

A role file in `.claude/agents/` is the planner's PR. The planner tells
the manager when it opens a PR, and when a tier or a brief changes.
