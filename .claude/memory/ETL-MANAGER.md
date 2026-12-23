# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-23, about 19:25 UTC, session `ce2d1240-0e3a-48d2-85da-425fc7026c3c`, the lane's first, prepared for a clear; no compact known. Current block: 45 lines, 5,236 bytes. Read list: 46,978 bytes (`preferences.md`, `GOAL-RUN.md`, `NEEDS-OWNER.md`, `PRINCIPLES.md`) plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **Ben types `session-dispatch`** in the new session before any dispatch, merge or closeout. Then send dff-builder-manager the new session id for the queue entry under Waiting.
2. **#413: start a third builder session** in the worktree `.claude/worktrees/e413-draftsharks` (branch `worktree-e413-draftsharks`, pushed at `0579f5c`): `dispatch.ps1 -Name e413-draftsharks -Tier medium`, no profile, `venv: light`; the script reuses the worktree. No session runs there now. The brief is #413 issuecomment-8005338079 with state-back 2 (issuecomment-8005270555): the three `dim_position` rows, the last proofs, the PR. Two sessions ran out of context, so the brief names only those comments to read. Ben's go stands (#884 issuecomment-7997219948). An earlier session dispatched this builder, so its closeout needs Ben's direct word.
3. **At #413's Green:** check the planner's rulings in the diff (issuecomment-8004970911: no rank filled from row order; crosswalk rows of unlisted players kept; the error names each failed board). Then the code review with `mrp-dff-code-review`; two passes if the PR is 600 lines or more, which is likely. Then Ben's merge word, as the PR changes `docs/sources.yml` and `docs/site/stages.yml`. `builder-state/probe.py` is read and within its limits (issuecomment-8004823400).
4. **#826** (medium, `Profile: none`, `venv: light`; Ben's go: issuecomment-8004639298) is ready now and shares no file with #413. The brief is still to be written from the ticket body. Its first step is to post the cheapest route. The builder does not edit `GOAL-RUN.md`: that text is the general manager's PR. The planner reads the PR, and it merges on Ben's word.
5. **#590** (medium, `Profile: research`, `venv: no`; Ben's go: issuecomment-8004638313) is held by the settings edit under Waiting. The brief is on the ticket (issuecomment-8005312226). When Ben has ticked the entry: copy the file unchanged into a PR, ask the merge word, restore the main checkout's copy, then dispatch with `-Profile research -NoSetup`.
6. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
7. **#558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; may start now, changes `02d`) when a slot is free; merges from 2027-01-08. **Brief 3** (low) after #879.
8. **#900** (test gaps of PR #899): the planner sets its tier and lane; it can ride with #558 brief 5.
9. **#857** needs Ben's go, asked after #413. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** "Add three deny lines to the research sessions' settings file, so research builders can start again" (#590), sent to dff-builder-manager for the queue 2026-12-23; not checked that it is in the file. `Session:` id `ce2d1240-0e3a-48d2-85da-425fc7026c3c`, to be re-keyed.
- **On the planner:** the tier and lane of #900; the routing rule between the etl and app lanes, on #884. Until it is settled: before a dispatch that changes files in the app lane's folders, or a published table the bot, trade-bud or Power BI reads, beyond what its brief names, send the planner one line.
- **Behind other tickets:** #789 and #790 (after #788), #484 (after #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- No builder runs and no PR of this lane is open. #413's branch waits at `0579f5c` (item 2).
- `main` is at `a0dc402`; its `tests` run 51413901002 was still running at the save. Read it before any merge.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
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
