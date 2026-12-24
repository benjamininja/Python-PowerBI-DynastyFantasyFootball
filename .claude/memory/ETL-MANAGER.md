# ETL-MANAGER: the etl lane manager's state

Working copy of the state of `dff-etl-manager` (lane `etl`, role file
`.claude/agents/dff-builder-manager.md`). It links to the record on
GitHub and does not replace it. Only the newest state is kept here.

## Current

**Saved:** 2026-12-24, about 14:12 UTC, session `ed30823e-ec25-40bc-9725-8c96a83eef28`, the lane's fourth; no compact since its start, prepared for one now. Fault: it worked on to about 296K tokens past the alarm, and Ben had to ask. Ben invoked `session-dispatch` in it. Current block: 51 lines, 6,006 bytes. Read list: about 47,000 bytes plus this block and the #164 and #166 resolutions (about 41,000).

### Next (in order)

1. **#413: PR #902**, head `447f583`, every check SUCCESS, no conflict, F1 closed (issuecomment-8035706826), no blocking finding open. Left, in order: `main`'s `tests` run on its newest commit green (51601499978 at `8de70c2` was running); the re-proof posted with the merge state read again; Ben's merge word by button (`docs/sources.yml` and `docs/site/stages.yml` change), with his word for the closeout, since another session dispatched the builder; merge with no `--delete-branch`; `closeout.py`; then `claude rm`. Its `probe.py` is read: one host, checked on every hop, no data changed.
2. **#909** (review F4 and F6 of PR #902): low, `lane:etl`, after PR #902 and before #484; it may go under the low-tier trial.
3. **#590** (medium, `Profile: research`, `venv: no`; Ben's go: issuecomment-8004638313) is held by the settings edit under Waiting. The brief is on the ticket (issuecomment-8005312226). When Ben has ticked the entry: copy the file unchanged into a PR, ask the merge word, restore the main checkout's copy, then dispatch with `-Profile research -NoSetup`.
4. **`scripts/run_pipeline.py`, one builder at a time:** #413, then #879 (no `--write` of the hand load before it merges), then #789, then #558 brief 5 (merges 2027-01-08 to 2027-01-31), then #683.
5. **#789** (medium): Ben's go, after #879 (#789 issuecomment-8035215140). It changes `scripts/run_pipeline.py`. PR #901 (app) merges only together with it. The planner was told the order.
6. **#558 brief 2** (medium; Ben's go: #558 issuecomment-7997771251; may start now, changes `02d`) at the slot #900 frees; merges from 2027-01-08. **Brief 3** (low) after #879. The dispatch text is on the ticket (issuecomment-8035739452); the dry run held on memory at 6 live builders, so run it again after a closeout.
7. **#857** needs Ben's go, asked after #413. **#559, then #553:** the planner brings them to Ben. **Not before the planner has read them again:** #111, #428, #551, #552, #719, #720.

### Waiting

- **On Ben:** "Add three deny lines to the research sessions' settings file, so research builders can start again" (#590), in the queue file, not ticked. `Session:` id there is the old `68d95621-2566-4bb5-a9dc-b5d757d99ee5`; dff-builder-manager was asked on 2026-12-24 to re-key it to `ed30823e-ec25-40bc-9725-8c96a83eef28`.
- **On the planner:** nothing open.
- **Behind other tickets:** #906 (low, held until #392 has split `01a`), #790 (after #789), #484 (after #909's F6 and #413's first live run), the baseline (after the rollover), #396 (February), #403 (July 2027).

### In flight

- `e413-draftsharks`, session `c3b104e5-7e3c-432f-aeb2-458b0da2c5eb`, #413: done and idle, F1 closed at `447f583`; one compact. Woken on Ben's words of 2026-12-24T12:37Z in the planner's chat, read in that transcript.
- `e826-migration-order`, session `429661fe-6ced-4d33-af56-dc498dda2096`: done. Ben's word for its closeout was given, but its worktree and local branch were already gone when the closeout script ran after the merge; `claude rm` was not run, since the script printed no `removed`.
- `e413-draftsharks` was dispatched by session `f17d308a-bd7a-48f8-93ba-461b07aea19c`, so its closeout needs Ben's direct word (`GOAL-RUN.md`): ask it with the merge word.
- `main` is at `8de70c2` (PR #916, #900; its builder is closed out); its `tests` run 51601499978 was running when this was saved.

### Peers

dff-planner, dff-builder-manager, dff-app-manager, tools-builder-manager, tools-owner-queue-manager. This lane gives the turn for migrations; none is out.

### Reads and checks due

- At the first merge of a migration with another migration PR open: whether `stale-prs` posts its failing `validate` status on that PR; post what was seen on #826.
- After #413 merges: the counts of the first live Close Day per board, format and position group, posted on #413.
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
- 2026-12-24: PR #916 (#900) merged as `8de70c2` on Green, no finding (PR #916 issuecomment-8035621222).

## Reference

- First Next list and the order of all work: #884 issuecomment-7998651855. Lane rules: `GOAL-RUN.md`, "Lanes".
- Memory: the planner's floor is 7 GB free. The dispatch script's own floor starts at 4,096 MB, so the manager checks the 7 GB by hand. One builder holds about 450 MB. Two builders at once at most.
- Dispatch and closeout scripts: the session-dispatch plugin's `scripts/` folder. The state worktree needs its own light `.venv` for the commit hook; it has one.
- A comment whose text names a push command is written with the Write tool and posted in a call of its own: the git guard reads the words in a heredoc as a push.
