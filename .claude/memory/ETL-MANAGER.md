# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, about 13:33 UTC, session `68d95621-2566-4bb5-a9dc-b5d757d99ee5`, the lane's third, prepared for a clear at the planner's request; no compact since the start. After the clear Ben types `session-dispatch` again; until then the session only reads. Current block: 50 lines, 5,889 bytes. Read list: about 47,000 bytes plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **#826:** PR #904 is merged as `43fe73b`; `migrate` on `main` is green. `tests` on `main` is green. Left: dff-builder-manager's `GOAL-RUN.md` PR closes the ticket (text sent, issuecomment-8033669974).
2. **#413: PR #902**, head `b389c64`: F2 and F3 closed, F1 upheld (issuecomment-8033894654). Planner's ruling: tell same-name players apart by DraftSharks' `data-key` (issuecomment-8033502028). The key check holds, on saved pages, no web request. The owner of a slug is matched on the stored `gsis_id` (planner, issuecomment-8034326496); its first step gives one match (the PR comment after it). The builder was woken with it on 2026-12-24. On its report: a fresh `pr-code-reviewer` re-checks F1 at the new head, then the ruling, the re-proof with the merge state read again, Ben's merge word by button (`docs/sources.yml` and `docs/site/stages.yml` change) with his word for the closeout, merge, close out.
3. **#909** (review F4 and F6 of PR #902): low, `lane:etl`, after PR #902 and before #484; it may go under the low-tier trial.
4. **#590** (medium, `Profile: research`, `venv: no`; Ben's go: issuecomment-8004638313) is held by the settings edit under Waiting. The brief is on the ticket (issuecomment-8005312226). When Ben has ticked the entry: copy the file unchanged into a PR, ask the merge word, restore the main checkout's copy, then dispatch with `-Profile research -NoSetup`.
5. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
6. **First dispatches after the clear, nothing in the lane holds them** (two builders at once at most, 7 GB free): #900 and #558 brief 2. **#558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; may start now, changes `02d`) when a slot is free; merges from 2027-01-08. **Brief 3** (low) after #879.
7. **#900** (test gaps of PR #899): low, `lane:etl`, set by the planner. It may go under the low-tier trial, or ride with #558 brief 5.
8. **#857** needs Ben's go, asked after #413. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** `session-dispatch`, typed in the new chat, and "Add three deny lines to the research sessions' settings file, so research builders can start again" (#590), in the queue file, not ticked. `Session:` id `68d95621-2566-4bb5-a9dc-b5d757d99ee5` (this session's; a new id after the clear needs a re-key by dff-builder-manager if the mod does not do it).
- **On the planner:** nothing open.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #789 and #790 (after #788), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e413-draftsharks`, session `c3b104e5-7e3c-432f-aeb2-458b0da2c5eb`, #413: building F1's fallback since 2026-12-24, no compact yet and about 207K tokens at its wake. Woken on Ben's words of 2026-12-24T12:37Z in the planner's chat, read in that transcript.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done. Ben's word for its closeout was given, but its worktree and local branch were already gone when the closeout script ran after the merge; `claude rm` was not run, since the script printed no `removed`.
- `e413-draftsharks` was dispatched by session `f17d308a-bd7a-48f8-93ba-461b07aea19c`, so its closeout needs Ben's direct word (`GOAL-RUN.md`): ask it with the merge word.
- `main` is at `43fe73b`; its `tests` run 51592186573 finished green.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
- Before each merge: `main`'s `tests` run on its newest commit has finished green (lane rule).
- #867 (app) has the turn for one sentence of `docs/data_model.yml`, no migration (#867, comment of 2026-12-23). dff-app-manager sends one line before that merge; the second of it and #558 brief 5 takes `main` in.
- For the planner's count on #746 by 2027-01-18: this lane made no no-go dispatch.
- The merged loose branch `worktree-e558-season2` is left for the general manager's branch sweep.
- count of worktrees, 2026-12-24: merged and still there 1; no commit of its own 0; unknown 0; open PR 5; locked 1; no readable HEAD 0; refused for another reason 4; outside the folder 0. count of loose branches: merged 2, all others 0.

### Decided since the last merged state PR

- 2026-12-23: the five routing rules between the lanes are on `main` (PR #903): read them in `GOAL-RUN.md`, "Lanes".
- 2026-12-23: PR #899 (#558 brief 4) merged as `a0dc402` on Green, no blocking finding (PR #899 issuecomment-8005135014); its builder is closed out.
- 2026-12-23: Ben's go for #590 and #826, by button (items 4 and 5).
- 2026-12-23: rulings on #413: the step is `04h`, and DEF, TQB and TK get rows (issuecomment-8004823400).
- 2026-12-24: Ben's word, by button, to merge PR #904 at `73b9af9` and close out its builder (PR #904 issuecomment-8034052972).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
