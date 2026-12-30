# The ETL runs on GitHub Actions; Owner PII is confined to one table

- Status: accepted. Designed through HITL grilling on 2026-09-27 ([#87](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/87)); not yet built. **Amended 2026-12-26 ([#551](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/551))**: the Change Poll, wherever this record names it, is dropped before it was built, see [ADR-0016's amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-12-26-roster-moves-from-the-daily-roster-551).
- Date: 2026-09-27
- Amends: [ADR-0014](0014-supabase-system-of-record-static-serving.md). Its rejection of "a GitHub Actions `select 1` keep-alive" was reasoned on keeping DB credentials out of Actions secrets. A remote ETL has to hold those credentials somewhere, so that reason no longer stands. The rest of ADR-0014 stands.
- Scope:
  - `scripts/run_pipeline.py` and a new Linux entrypoint
  - `.github/workflows/` (daily run, Change Poll, PII check)
  - `supabase/migrations/` (`change_poll_state`, `review_*`, `shared.owner`, `etl_run_log`)
  - the Supabase Storage `raw/` bucket

## Context

- Today the pipeline is one Windows Task Scheduler job on the owner's home PC, weekly Thursday 06:00. The owner does not want the long-term path to depend on that PC being on.
- The in-season design (#87) needs a **daily run** plus a **Change Poll** every 10 minutes in season. Both must run year-round, because the daily run's `etl_run_log` write is what keeps the Supabase Free project from pausing (ADR-0014).
- The authed Fantrax steps (`04a`/`04s`/`04t`) log in with a headless Playwright browser from `FANTRAX_EMAIL`/`FANTRAX_PASSWORD`. The code already warns about a Cloudflare/captcha gate, which is more likely from a datacenter IP.
- The repo is **public**: Actions minutes are free, and `GITHUB_TOKEN` can commit the snapshot to `main` natively.
  - *Amended 2026-11-05 (#361, PR #364; recorded by #365): the snapshot does not reach `main` by a direct commit or push. The pipeline lands it by its own data PR, gated by `pii-scan`, `tests` and `bot-tests`, and merges that PR itself, with no push to `main` and no bypass. The run log reads `published` only after the merge, with the landed sha.*
  - *Noted 2026-12-27 (#731, 2026-11-27): the data PR waits for all six checks that `main` requires now, here and in decision 4: `pii-scan`, `tests`, `bot-tests`, `checks`, `storage-pg` and `validate`. The list is kept in [CONTRIBUTING.md](../../CONTRIBUTING.md#required-checks).*
- GitHub disables scheduled workflows in a public repo after **60 days without repository activity**. A quiet off-season with change-detected commits can reach that.
- The owner scoped confidentiality to one thing: **Owner PII** (human names, emails, Fantrax usernames). Everything else is league data. At decision time 24 manager emails were found in a tracked notebook's saved outputs, and the owner sheet is link-readable with its ID committed.

## Decision

1. **Host: GitHub Actions `schedule`.**
   - Daily run: `17 11 * * *` UTC (≈06:17 CDT / 05:17 CST, after late games go final, off the top of the hour).
     - *Amended 2026-12-27 by the owner ([#1060](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1060#issuecomment-8124155343)): the daily run has two start times. `47 5 * * 0,1,2,5,6` UTC starts at 11:47 PM Central the evening before in winter and 12:47 AM in summer. `47 8 * * 3,4` UTC starts at 2:47 AM Central in winter and 3:47 AM in summer, on Wednesday and Thursday. The reason: Fantrax processes the bids on Wednesday and Thursday at 8:00 AM, and a run that starts before that shows the morning's claims a day later. The lines change if the bid days change. GitHub starts a scheduled run late: the 48 runs from 2026-11-08 to 2026-12-26 started 2.1 to 21.7 hours after 11:17 UTC, 8.1 in the middle. Expected: half of the runs start by about 10:50 AM Central on the two bid days and by about 7:50 AM on the others, and 1 to 3 of 48 would come before the bids. The league day is on the Eastern clock, so no step changes its day. The measure is taken again two weeks after the merge.*
     - *Noted 2026-12-27 (the review of PR #1067): the expected times of 10:50 AM and 7:50 AM are winter values; in summer the same runs show an hour later on the clock, and the count of 1 to 3 of 48 was not worked out for summer. Fantrax names no time zone for its 8:00 AM.*
   - ~~Change Poll: every 10 min in INSEASON/PRESEASON (`3,13,…,53`), hourly in OFFSEASON; the phase check is inside the run.~~ *Dropped 2026-12-26 by the owner (#551).*
   - Both share `concurrency: group: etl`, `cancel-in-progress: false`. Actions queues them, so runs never overlap.
   - **Gated by a spike**: a headless Fantrax login from a runner. If a runner is challenged, every datacenter host fails the same way; the fallback is a residential host. No CAPTCHA workarounds.
2. **The owner's PC holds no database password** (the owner, 2026-12-30, [#1006](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1006#issuecomment-8221562333)).
   - A step that needs it and that only the owner may start is an option of the workflow **Owner steps** (`.github/workflows/owner-steps.yml`), started by hand from `main`. A step that has no option yet gets it before it is needed again ([#1166](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1166)): the publish of a manual-only table other than `dim_contract`, the yearly price list and `scripts/export_tables.py`. The same commands still run on a PC for a person who holds the store's settings.
   - The two files of the transaction history that the owner downloads from Fantrax go to a private GitHub repository, `DeadMoney_FantasyFootball_Private`, that holds the files of hand loads and nothing else. The button reads them there, with a token of the App that lands the data PR, minted for that one repository. The run's log is public, so it shows counts and no name. #1006 builds this.
   - Rejected: the password in a settings file on the PC. It then sits in two places, and each new password has to be set in both.
   - This point first made the home PC the test and fallback runner. The owner struck that on 2026-11-07 (#93), and the scheduled task on the PC is gone since 2026-11-08.
3. **Reliability requirements.**
   - A **dead-man's switch**: each successful run pings an external check; a missed ping (~26 h) alerts.
     - *Noted 2026-12-27 ([#1060](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1060)): about 26 hours is too short. The two start times put Tuesday's and Wednesday's runs 27 hours apart, and GitHub adds its own lateness: before the change, the longest time between two starts was 32.9 hours. [#93](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/93) sets the figure when the switch is built.*
   - The daily run **re-enables its own workflows** via the Actions API (`PUT …/actions/workflows/{id}/enable`, `actions: write`), so the 60-day timer never fires. No filler commits, no third-party keepalive action.
   - `workflow_dispatch` on every workflow, for manual re-runs.
4. **Security requirements.**
   - **Owner PII lives only in `shared.owner`** (`owner_id`, `team_key`, `human_name`, `email`, `fantrax_username`). RLS on; no grant to any read or anon role; never exported to the snapshot or to raw storage. Team names, abbreviations and Fantrax team ids are public identity.
   - *Amended 2026-11-15 by [ADR-0025](0025-owner-write-path-contract-choices.md) (#548): owner PII is confined to the `shared` schema, now in two tables. `shared.owner_crosswalk` holds each team's Discord user ids under the same confinement: row-level security on, no grant to any ETL or anon role, never exported.*
   - *Amended 2026-11-23 by [ADR-0026](0026-app-roles-commissioner-actions-and-phases.md) (#654, proposed): a third table, `shared.app_role`, holds the Discord user ids of commissioners and site admins under the same confinement.*
   - *Amended 2026-11-25 by the owner ([#662](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/662); [ADR-0026](0026-app-roles-commissioner-actions-and-phases.md) decision 2): the scheduled run reads the Discord ids of the owner tab and the App roles tab into the runner's memory and passes them to two locked functions. The runner's Sheets key could already read the whole workbook, so this changes what the code does, not what the key can reach. The ids are still never written to disk, a log, the snapshot, raw storage or a notice, and the confinement of the three tables is unchanged.*
   - A **CI PII check** (and pre-commit hook) fails any commit containing an email pattern or a known `human_name`/`fantrax_username`. It runs inside the data-commit job *before* the push, and on every PR.
     - *Amended 2026-11-05 (#361, PR #364; recorded by #365): the data job pushes a data branch, not `main`. `pii-scan` runs as a required check on the data PR, which the pipeline merges only when `pii-scan`, `tests` and `bot-tests` pass. Nothing is pushed to `main` and nothing is bypassed.*
   - The ETL uses a **least-privilege Postgres writer role**, never the `service_role` key.
   - Actions hygiene: secrets in a `main`-only environment, per-job `permissions:`, third-party actions pinned by SHA, no `pull_request_target`.
5. **State that used to be local disk moves to Supabase.**
   - ~~`change_poll_state` (per-team roster hash + debounce state).~~ *Dropped 2026-12-26 (#551): the empty table goes by a migration of its own.*
   - Review queues as `review_*` tables, resolved rows marked `resolved_at`.
     - *Amended 2026-11-29 by the owner ([#789](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/789#issuecomment-7260755132)): an open row of a match queue names one candidate for good. When a run raises an open row again and the guess's ids differ, the row is closed and a new row is filed with a new `created_at`; a change of score or method alone keeps the row. A decision in `app.review_decision` points at one row by its key and `created_at` ([ADR-0026](0026-app-roles-commissioner-actions-and-phases.md) decision 10), so it is never applied to a guess its resolver did not see. Not yet built: #789 builds it.*
     - *Amended 2026-11-29 by the owner ([#412](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/412)): the four tables are wired, and a row is settled in the owners' app. A commissioner or an app admin writes a decision there. A run applies it through the seam and stamps the row (ADR-0025 decision 1, as amended). A scheduled check, about every 30 minutes, starts a short apply-only run when decided rows wait. That run runs the apply steps and publishes what they changed by the pipeline's data PR, and nothing else. The hand load's team-name and transaction-history lists are not among the four.*
   - Raw payloads to a private Storage bucket `raw/`, gzipped: dailies 14 days, period-closing pulls and failed runs kept. Owner PII is stripped at capture, before upload. *Not built as of 2026-12-30: a run's raw payloads go with its runner.*

## Alternatives considered

- **Keep the home PC as the host.** Rejected: the owner wants the pipeline independent of the PC.
- **Railway cron beside the bot.** Rejected: usage cost, a separate PAT for the push, and the same datacenter-IP login risk. More precise timing is not needed at a 10-minute poll.
- **A self-managed VPS.** Rejected: maintenance burden for no gain at this scale.
- **Actions artifacts for raw payloads and review queues.** Rejected: artifacts on a public repo are readable by any signed-in GitHub user, expire within 90 days, and give review resolutions no path back.
- **A weekly keep-alive job.** Rejected: a 7-day cadence against Supabase's 7-day pause has no margin, and the job would itself be disabled at GitHub's 60 days.
- **Treating any string containing an owner's name as PII.** Rejected: it would force hashing team names out of the snapshot and break the bot and app.

## Consequences

- ADR-0014's "DB credentials stay out of Actions secrets" no longer holds. The credentials live in a `main`-only environment instead.
- Map #69 gains `change_poll_state`, `review_*`, `shared.owner` and the `raw/` bucket. `01c` stops reading manager emails from the sheet; owners are maintained in `shared.owner`.
- Discord posts only on events (failure, period close, drift, poll-triggered run). Silence means success, which is why the dead-man's switch is required. *[ADR-0008's amendment](0008-regression-testing-standard.md#amendment-2026-10-03-publish-gate-post-run-checks-ci-88) (decision 12) adds one daily-digest line: counts of new Review findings, only when there are any.*
  - *Amended 2026-11-29 by the owner ([#412](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/412)): the run's daily post stops. Each run's summary is kept in the database. One digest is posted a week, on Tuesday, with counts only. A failed run or a held Chain still posts the same day, and every other event waits for the digest. Silence between digests still means success, so the dead-man's switch is still required. This replaces the daily-digest line of ADR-0008 decision 12.*
  - *Amended 2026-12-23 ([#876](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/876)): a failed run posts only when a failure starts, when its cause changes, or when the run before it cannot be read (the log off or unreadable, or that run never finished); the first passing run after a failure posts once, and a run that fails for the cause of the run before posts nothing. The run before is the daily run before it; a run of another trigger posts its own failure every time and never a recovery. The weekly digest names what still fails and since when. Silence between digests now means success or a failure already posted, so the dead-man's switch is still required.*
  - *Amended 2026-12-23 ([#823](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/823)): the digest is due on Tuesday. When no daily run posts it that day, the next daily run does, once, and its counts start where the last posted digest ended.*
- Freshness is bounded by the poll (10 min + a one-poll debounce) plus ~2 min for publishing. *(2026-12-26: by the daily run, #551.)*
- Docs and commits refer to people by role, not by name.
- *2026-11-05: the daily schedule keeps one Weekly Final per week in history, and each step declares a cadence ([ADR-0020](0020-daily-runs-weekly-finals.md)).*
