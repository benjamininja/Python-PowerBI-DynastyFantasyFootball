# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, about 14:42 UTC, session `ed30823e-ec25-40bc-9725-8c96a83eef28`, the lane's fourth; one compact since its start, on 2026-12-24, so the next boundary is a clear. Ben invoked `session-dispatch` in it. Current block: 52 lines, 5,523 bytes. Read list: about 47,000 bytes plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **`scripts/run_pipeline.py`, one builder at a time:** #879 (in flight), then #909, then #789, then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683. No `--write` of the hand load before #879 merges.
2. **#879: `e879-hand-load`** (medium): wait for its message. At re-proof the cap-ledger-auditor reads the PR beside the code review. `scripts/run_pipeline.py` is named by a workflow, so the merge needs Ben's word.
3. **#590** (medium, `Profile: research`; Ben's go: issuecomment-8004638313): PR #919, Ben's three deny lines, merged as `fc67f79`. The dry run now passes the settings and holds on memory only (12,049 MB available, floor 14,848 MB, 7 live builders in the project, 2026-12-24 14:40 UTC). Dry run again after a builder of any lane is closed out: `-Name e590-terms -Tier medium -Profile research -NoSetup`, brief on the ticket (issuecomment-8005312226).
4. **#558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; changes `02d`): the lane's second slot after #590, held on memory the same way; dispatch text on the ticket (issuecomment-8035739452); merges from 2027-01-08. **Brief 3** (low) after #879.
5. **#909** (review F4 and F6 of PR #902): low, after #879 since both change `scripts/run_pipeline.py`, and before #484; it may go under the low-tier trial.
6. **#789** (medium): Ben's go, after #879 (#789 issuecomment-8035215140). PR #901 (app) merges only together with it.
7. **#857** (medium): Ben's go of 2026-12-24 (#857 issuecomment-8036681896), at a free slot after #590 and #558 brief 2. It removes a workflow file, so the planner reads the PR and Ben's word merges it. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** nothing open. The ticked queue entry for #590 is dff-builder-manager's to take out.
- **On memory:** #590, then #558 brief 2.
- **On the planner:** nothing open.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e879-hand-load`, session `4f792aa6-9099-410f-b406-f91843f0f3f0`, #879, dispatched by this session on 2026-12-24 at `e5970ca`.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done, worktree and branch gone; `claude rm` was not run, since the script printed no `removed`.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- #413 merged on 2026-12-24: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- #867 (app) has the turn for one sentence of `docs/data_model.yml`, no migration (#867, comment of 2026-12-23). dff-app-manager sends one line before that merge; the second of it and #558 brief 5 takes `main` in.
- For the planner's count on #746 by 2027-01-18: this lane made 1 no-go dispatch, #900 on 2026-12-24, merged, nothing went wrong.
- The merged loose branch `worktree-e558-season2` is left for the general manager's branch sweep.
- count of worktrees, 2026-12-24: merged and still there 1; no commit of its own 0; unknown 0; open PR 5; locked 1; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 2; open PR 0; tip differs from its merged PR's head 0; PR closed without a merge 0; no PR 0; could not be checked 0.

### Decided since the last merged state PR

- 2026-12-23: the five routing rules between the lanes are on `main` (PR #903): read them in `GOAL-RUN.md`, "Lanes".
- 2026-12-23: PR #899 (#558 brief 4) merged as `a0dc402` on Green, no blocking finding (PR #899 issuecomment-8005135014); its builder is closed out.
- 2026-12-23: Ben's go for #590 and #826, by button (items 4 and 5).
- 2026-12-23: rulings on #413: the step is `04h`, and DEF, TQB and TK get rows (issuecomment-8004823400).
- 2026-12-24: Ben's word, by button, to merge PR #904 at `73b9af9` and close out its builder (PR #904 issuecomment-8034052972).
- 2026-12-24: Ben's go for #789, after #879 (#789 issuecomment-8035215140), and his word to wake #413's builder for F1, by button.
- 2026-12-24: Ben's words by button: merge PR #902 at `447f583` and close out its builder (PR #902 issuecomment-8036164329; merged as `e5970ca`, closed out), merge PR #919 at `55d950e` when green (merged as `fc67f79`), and send tools-planner the context-hook proposal (tools #405 issuecomment-8036102781).
- 2026-12-24: Ben's go for #857 (issuecomment-8036681896), and his word that the manager runs once the search #879's builder was refused, both by button.
- 2026-12-24: PR #916 (#900) merged as `8de70c2` on Green, no finding (PR #916 issuecomment-8035621222).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
