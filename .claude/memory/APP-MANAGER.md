# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, about 14:10 UTC, by session `ded66ab8-4501-44bd-a3d3-3e63fae583f4`, started by dff-planner after the clear; no compact since. Start-up reads done, nothing dispatched or merged. Current block: 66 lines, about 8997 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: not typed yet in this session: Ben types it before any dispatch, merge, resume or closeout. **All four builders below were started by earlier sessions**, so each closeout needs his direct word (`GOAL-RUN.md`, Closing out another session's builder). Given: `a788-review`, after PR #901 merges. To ask by button with the merge word of PR #911: the closeout of `a908-trade-page`. Later: `a867-team`, `b682-choices`.
2. **#908**, PR #911 at `6c86991` (builder `a908-trade-page`): it merges first, on Ben's word. The review at `061390e` is posted (PR #911 issuecomment-8035106674; the planner cleared plain words for it). F1 (blocking, upheld) and F2 are fixed in `6c86991`. The plan comment on #908 is left alone, and the gap on `main` is named nowhere public.
   - The re-check accepted F1, and the manager closed it (PR #911 issuecomment-8035255197). N1 there is advisory and does not hold the merge: an old team's row clicked after a team change goes into the new team's trade, on `main` too. Its ticket is #917.
   - Left: at `6c86991` every check that ran passes, `storage-pg` too, and the merge state is `CLEAN` (read 2026-12-24, about 14:05 UTC), but the re-proof line on the PR does not say so yet; `main`'s newest `tests` run (51599354586, only `storage-pg` still running) finished green; Ben's merge word by button; then one squash-merge, and one line to the planner when it is live.
3. **#867**, PR #905 at `8c05cf6` (builder `a867-team`, stopped): reviews done, nothing blocking, CI passes (PR #905 issuecomment-8034882421). It merges after PR #887, on Ben's word, with one line to dff-etl-manager first (#558 brief 5 may change `docs/data_model.yml` too). It does not hold PR #887's newest head `d6af3e6`, so a new head comes and Green is read again there. The second of it and PR #901 to merge takes `main` in.
4. **#682**, PR #887 at `d6af3e6`: Green on 2026-12-24, with the export, the code review of the fixes and the security review, nothing blocking (PR #887 issuecomment-8034489182). **The January 8 date is lifted** (Ben, by button, #682 issuecomment-8034899717; checked in the planner's transcript). It merges right after PR #911, on Ben's word for the head. First one new commit by `b682-choices`, on Ben's word to resume it (to ask): the dated note at ADR-0026 line 174 that names that comment, and the one-line docstring fix (F1 there). At the new head: Green, the export and the reviews of the new range. After it: one line to dff-builder-manager (#633 waits on it, then #895).
   **#788**, PR #901 at `eec3371`: every check that ran passes, the code review is closed (issuecomment-8005606926) and the security review found nothing (issuecomment-8033896415). Left: the export at the head that merges. It merges after PR #887 and together with #789 (etl lane; the planner asks dff-etl-manager to take it next), on Ben's word.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **#868, research only:** Ben's go by button (recorded on #868), and the planner confirmed it on 2026-12-24: find-out only, it rules before any code. The brief is a scratch file, written again if it is gone; the dry run was right but **held on memory** (13,014 MB available, floor 13,312 MB at 6 live builders). Builder `a868-lists`, medium, `venv: light`, not heavy. The brief asks for one comment on #868: what is out of date against `main` and PR #905's branch, what the lists hold, where the page reads them, who sees what, a build plan, open questions.
   **#915** (medium, new, unused startup slots listed as picks): ready, needs Ben's go; backend only, never `frontend/index.html`. It goes before #868 if only one slot is free.
   **#917** (low, N1 of PR #911): after PR #911 merges, since both change `index.html`. Low tier, so the no-go trial covers it once `session-dispatch` is typed.
   Memory: 10,880 MB was free at the start of this session, less than the 13,014 MB of the last dry run. `a788-review` has ended by itself and is no live builder. Run the dry run again before asking Ben to stop one.
7. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben, four questions, not asked by button yet** (one sitting, after `session-dispatch`):
  1. the merge word for PR #911 at `6c86991`, once it is Green, with the closeout of `a908-trade-page`;
  2. the go for #915;
  3. the resume of `b682-choices` for the ADR-0026 note and the docstring fix on PR #887;
  4. stopping the idle `a867-team` to free memory (pushed at `8c05cf6`, state-back on #867, can be resumed), only if the dry run still holds. He was told of two builders; `a788-review` needs no stop.
- **On the planner:** the split of #663; its ruling on #868's find-out, once posted.

### In flight

- `a908-trade-page` (#908, medium), session `1e043300-3c78-47c4-934e-d30b27893122`, branch `worktree-a908-trade-page`, fix pushed at `6c86991`, reported and stopped. State-back on #908.
- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, idle. State-back on #867.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- `b682-choices` (#682, medium), session `d4165d17-4594-4017-97ce-ebf3d92a1e7a`, branch `worktree-b682-choices`, done and pushed at `d6af3e6`, idle. State-back on #682.
- Open PRs and their gates: #911 `6c86991`, `main`'s run and Ben's word; #887 `d6af3e6`, the ADR note, #911 and Ben's word; #905 `8c05cf6`, its review, then #887; #901 `eec3371`, #887 and #789 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: the script's memory line (12.7 GB available on 2026-12-24 with three builders live), then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` refuses a file outside the repository: check a comment's text before it is posted, not after.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell (seen on PR #887).
- `closeout.py --branches --apply` now also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run here needs Ben's word; only the dry run until then.
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #911, PR #887, PR #905; PR #901 with #789.
- Ben, 2026-12-24, by button: `a867-team` and `b682-choices` resumed for their fixes (PR #887 issuecomment-8033895364); #908 dispatched (#908 issuecomment-8034045030). None is a merge word.
- Ben: merge PR #898 at `25768e2` (done); this session may message `a788-review` and close it out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
