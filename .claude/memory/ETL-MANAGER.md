# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-23, about 19:41 UTC, session `f17d308a-bd7a-48f8-93ba-461b07aea19c`, the lane's second; no compact since the start. Current block: 48 lines, 6,328 bytes. Read list: 46,978 bytes (`preferences.md`, `GOAL-RUN.md`, `NEEDS-OWNER.md`, `PRINCIPLES.md`) plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **`session-dispatch` is invoked** in session `f17d308a-bd7a-48f8-93ba-461b07aea19c` (2026-12-23). A new session needs it again.
2. **#413: PR #902** (two-pass class). The first review is posted (PR #902 issuecomment-8006304740): F1, F2 and F3 are blocking and upheld by the manager, and the builder was asked for its one answer with a test per fix. The planner's three rulings are in the diff at `1474b6d`. In order: (a) at its answer, a fresh `pr-code-reviewer` re-checks F1 to F3 only, at the new head, then the ruling table goes on the PR; (b) one ticket, `Tier: unset`, for the advisories F4 and F6 (F6 before #484); (c) post the re-proof; (d) ask Ben's merge word by button, as `docs/sources.yml` and `docs/site/stages.yml` change; (e) read `main`'s `tests` run, merge, close out the builder, which this session dispatched.
3. **#906** (the three `dim_position` rows PR #902 leaves out): `Tier: unset`; the planner sets the tier and names a route for the notebook edit.
4. **#826: PR #904** is at its re-proof, head `f8f17b4`, 211 lines, medium: one full review. Read once at that head: every check SUCCESS or skipped, merge state clean. The first review is posted (PR #904 issuecomment-8006152527): F1 is blocking, confirmed by the manager, and the builder was asked for its one answer. In order: (a) at its answer, a fresh `pr-code-reviewer` re-checks F1 only, at the new head, then the ruling table goes on the PR; (b) the planner's read, on the PR; (c) post the re-proof; (d) ask Ben's merge word by button, for the head at that time, since `migrate.yml` and a script a workflow names change; (e) read `main`'s `tests` run, merge, read `migrate` and `tests` on `main`, close out the builder. Then send dff-builder-manager the `GOAL-RUN.md` text that stands in the PR body, corrected for F3: keep the merge of `main` when it has gained a migration, and wait for `stale-prs` to finish. The two-PR trial in the PR body applies no-op migrations to the live database: not run without Ben's word, and the planner was asked if it is needed.
5. **#590** (medium, `Profile: research`, `venv: no`; Ben's go: issuecomment-8004638313) is held by the settings edit under Waiting. The brief is on the ticket (issuecomment-8005312226). When Ben has ticked the entry: copy the file unchanged into a PR, ask the merge word, restore the main checkout's copy, then dispatch with `-Profile research -NoSetup`.
6. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
7. **#558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; may start now, changes `02d`) when a slot is free; merges from 2027-01-08. **Brief 3** (low) after #879.
8. **#900** (test gaps of PR #899): low, `lane:etl`, set by the planner. It may go under the low-tier trial, or ride with #558 brief 5.
9. **#857** needs Ben's go, asked after #413. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** "Add three deny lines to the research sessions' settings file, so research builders can start again" (#590), in the queue file, not ticked, and the three lines are not in the settings file (read 2026-12-23). `Session:` id `f17d308a-bd7a-48f8-93ba-461b07aea19c` (re-keyed, read back).
- **On the planner:** the routing rule between the etl and app lanes, on #884. Until it is settled: before a dispatch that changes files in the app lane's folders, or a published table the bot, trade-bud or Power BI reads, beyond what its brief names, send the planner one line.
- **On other sessions:** the #413 builder's answer on PR #902; the #826 builder's answer to F1 on PR #904 (its head has moved to `73b9af9`, no answer comment yet); dff-planner's read of PR #904 and the tier of #906, asked 2026-12-23.
- **Behind other tickets:** #789 and #790 (after #788), #484 (after #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e413-draftsharks`, session `c3b104e5-7e3c-432f-aeb2-458b0da2c5eb`, #413, medium: PR #902 open, reviewed at `1474b6d`, the builder answers F1 to F3. Its context may run short; then a fresh session goes on from #413 and the PR comment.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`, #826, medium: reported green, PR #904 open, reviewed at `f8f17b4`, the builder answers F1.
- `main` is at `a0dc402`; its `tests` run 51413901002 finished green.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- #867 (app) has the turn for one sentence of `docs/data_model.yml`, no migration (#867, comment of 2026-12-23). dff-app-manager sends one line before that merge; the second of it and #558 brief 5 takes `main` in.
- For the planner's count on #746 by 2027-01-18: this lane made no no-go dispatch.
- The merged loose branch `worktree-e558-season2` is left for the general manager's branch sweep.
- count of worktrees, 2026-12-23: merged and still there 1; no commit of its own 0; unknown 0; open PR 3; locked 2; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 1, all others 0.

### Decided since the last merged state PR

- 2026-12-23: PR #899 (#558 brief 4) merged as `a0dc402` on Green, no blocking finding (PR #899 issuecomment-8005135014); its builder is closed out.
- 2026-12-23: Ben's go for #590 and #826, by button (items 4 and 5).
- 2026-12-23: rulings on #413: the step is `04h`, and DEF, TQB and TK get rows (issuecomment-8004823400).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
