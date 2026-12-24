# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, about 14:55 UTC, by session `ded66ab8-4501-44bd-a3d3-3e63fae583f4`, started by dff-planner after the clear; no compact since. No compact yet: this is the first save at 215K, so the app's compact comes next, then a clear at the next 215K. `session-dispatch` is invoked in this session (a clear asks for it again). Current block: 65 lines, about 8666 bytes. Read list not measured in full.

### Next (in order)

1. **Closeouts:** `a788-review`, `a867-team` and `b682-choices` were started by earlier sessions, so each needs his direct word (`GOAL-RUN.md`, Closing out another session's builder); `a788-review` has it, for after PR #901 merges.
2. **#908** is done: PR #911 merged as `ff16e9e` (issuecomment-8035908349) and live, builder closed out, `main` green there, dff-planner told.
3. **#867**, PR #905 at `8c05cf6` (builder `a867-team`, stopped): reviews done, nothing blocking, CI passes (PR #905 issuecomment-8034882421). It merges after PR #887, on Ben's word, with one line to dff-etl-manager first (#558 brief 5 may change `docs/data_model.yml` too). It does not hold PR #887's newest head `d6af3e6`, so a new head comes and Green is read again there. The second of it and PR #901 to merge takes `main` in.
4. **#682**, PR #887 at `38ea8d4` (the ADR-0026 note and the docstring, pushed by `b682-choices`, which reports every check passing): **the next merge, and the one Ben is waiting to see.** Left: read the range `d6af3e6..38ea8d4`, Green at the head, the re-proof line on the PR (the reviews and the export at `d6af3e6` stand in issuecomment-8034489182), then Ben's merge word by button. The January 8 date is lifted (#682 issuecomment-8034899717). After it: one line to dff-builder-manager (#633 waits on it, then #895), and Ben's word for the closeout.
   **#788**, PR #901 at `eec3371`: every check that ran passes, the code review is closed (issuecomment-8005606926) and the security review found nothing (issuecomment-8033896415). Left: the export at the head that merges. It merges after PR #887 and together with #789 (etl lane; the planner asks dff-etl-manager to take it next), on Ben's word.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **#868, research only:** Ben's go by button (recorded on #868), and the planner confirmed it on 2026-12-24: find-out only, it rules before any code. Dispatched on Ben's word (#868 issuecomment-8036119852), builder `a868-lists`. The brief asks for one comment on #868: what is out of date against `main` and PR #905's branch, what the lists hold, where the page reads them, who sees what, a build plan, open questions.
   **#915**, PR #920 at `f4e519c` (builder `a915-startup-slots`, reported and idle): checks read SUCCESS once, picks listed 5 to 0 for 2026-2027 and no other change. One code review pass at high is running as a subagent of this session (start it again if it is lost). Left: post its findings, the re-proof line, Ben's merge word. At closeout the worktree holds one untracked probe, `tests/test_probe_915.py`: read by the manager, it only prints counts from published tables; the script refuses until it is gone. #921 (`Tier: unset`, a season listing twice) goes to dff-planner.
   **#917**: dispatched under the no-go trial (#917 issuecomment-8035980611), builder `a917-old-list`. Its merge keeps Ben's word.
   Every merge here runs **without `--delete-branch`** (it removes the worktree past closeout's checks, tools #389 issuecomment-8035645691).
7. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **Ben asked, 2026-12-24, why the site shows only the trade tool:** the GM Desk pages (choices PR #887, cap PR #905, review PR #901) are not merged, and the live trade page has no link to `app.html`. Answered in chat; the link has no ticket: ask the planner if Ben wants it before #869.
- **On Ben:** nothing open. Coming later: the merge words of PRs #887, #905 and #901.
- **On the planner:** the split of #663; its ruling on #868's find-out, once posted.

### In flight

- `a915-startup-slots` (#915, medium), session `2adf1cde-76a2-4e54-8346-48bbde8e05e9`, branch `worktree-a915-startup-slots`, dispatched by this session, working.
- `a917-old-list` (#917, low, no-go trial), session `9a6de4c0-07f4-43dc-ba27-baf3d0c2f8df`, branch `worktree-a917-old-list`, dispatched by this session, working.
- `a868-lists` (#868, medium, research only), session `eda47106-f2a5-450a-945e-52da7c6d02d0`, branch `worktree-a868-lists`, dispatched by this session, working.
- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, **stopped on Ben's word** to free memory, clean and pushed at `8c05cf6`, can be resumed. State-back on #867.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- `b682-choices` (#682, medium), session `d4165d17-4594-4017-97ce-ebf3d92a1e7a`, branch `worktree-b682-choices`, done and pushed at `38ea8d4`, idle. State-back on #682.
- Open PRs and their gates: #887 `38ea8d4`, the re-proof and Ben's word; #920 `f4e519c`, its review and Ben's word; #905 `8c05cf6`, its review, then #887; #901 `eec3371`, #887 and #789 and Ben's word.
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
- No-go dispatches so far in this lane: #917 (2026-12-24), none marked wrong. By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, in this chat: `a867-team` is stopped and #868's research starts.
- Ben, 2026-12-24, by button in this chat: PR #911 merges and its builder is closed out (both done); #915 starts; `b682-choices` resumes.
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #911 (merged), PR #887, PR #905; PR #901 with #789.
- Ben, 2026-12-24, by button: `a867-team` and `b682-choices` resumed for their fixes (PR #887 issuecomment-8033895364); #908 dispatched (#908 issuecomment-8034045030). None is a merge word.
- Ben: merge PR #898 at `25768e2` (done); this session may message `a788-review` and close it out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
