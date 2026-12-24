# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 13:31 UTC, by session `753f862a-0ea0-4cb3-b9b3-f8a2a2ffbb17`, prepared for a clear, which dff-planner makes; no compact since the last clear. Current block: 60 lines, 7010 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: Ben types it in the new session before any dispatch, merge, resume or closeout. **All four builders below were started by earlier sessions**, so each closeout needs his direct word (`GOAL-RUN.md`, Closing out another session's builder). Given: `a788-review`, after PR #901 merges. To ask by button, best together with the merge word of #908: `a908-trade-page`, `a867-team`, `b682-choices`.
2. **#908**, PR #911 at `061390e` (builder `a908-trade-page`): first of the lane's work, it merges before PR #887 and best today, on Ben's word. In order:
   - read its commits, tests, code comments and PR text for neutral wording before anything else. All public text keeps to the ticket's own words, the manager's too: a finding goes to the planner by message, never on GitHub;
   - Green at the head. `storage-pg` was still running at the last read; the rest that ran passes. The builder has not reported yet;
   - the code review: 640 lines, so two cold passes at high; tell both that nothing is posted, and post the result in neutral words;
   - the export and the `security-review` skill on the page; every view works as before;
   - Ben's merge word, by button; the `tests` run on `main` green first;
   - when it is live on the site, one line to the planner, who closes its record.
3. **#867**, PR #905 at `8c05cf6` (builder `a867-team`, working): the fixes of F1 to F4 by the ruling (PR #905 issuecomment-8033471594; F3: this season and the next only, #907 is backlog). CI had just started at this head. When the builder reports: Green, one code review of `c12b648..<head>`, the export, the security review of the page. It merges after PR #887, on Ben's word, with one line to dff-etl-manager first (#558 brief 5 may change `docs/data_model.yml` too). The second of it and PR #901 to merge takes `main` in. Earlier reviews at `c12b648`: issuecomment-8006317299 and issuecomment-8033895554, nothing blocking.
4. **#682**, PR #887 at `d6af3e6`: Green on 2026-12-24, with the export, the code review of the fixes and the security review, nothing blocking (PR #887 issuecomment-8034489182). It waits for #908, then 2027-01-08 (ADR-0026) and Ben's word for the head. Before the merge: a one-line docstring fix (F1 there) if the branch gets another commit; at a new head the export and both reviews are read again. After it: one line to dff-builder-manager (#633 waits on it, then #895).
   **#788**, PR #901 at `eec3371`: every check that ran passes, the code review is closed (issuecomment-8005606926) and the security review found nothing (issuecomment-8033896415). Left: the export at the head that merges. It merges after PR #887 and together with #789 (etl lane), on Ben's word.
5. **#663**: held, not dispatched (#663 issuecomment-8004971749). The planner splits it into a database half (etl lane) and a page half (this lane), and asks Ben's go again for the new briefs.
6. **Later, in the planner's order** (#884 issuecomment-7998651855): #868 after #867 and before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February).

### Waiting

- **On Ben:** `session-dispatch`, typed in this manager's chat. Coming later: the merge word for PR #911 and the closeout words (Next 1). No question is open and no queue entry is raised.
- **On the planner:** the split of #663; and the first comment of the builder on #908, which the planner takes up with Ben. This manager leaves that comment alone.

### In flight

- `a908-trade-page` (#908, medium), session `1e043300-3c78-47c4-934e-d30b27893122`, branch `worktree-a908-trade-page`, busy.
- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, busy. State-back on #867.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, idle. State-back on #788.
- `b682-choices` (#682, medium), session `d4165d17-4594-4017-97ce-ebf3d92a1e7a`, branch `worktree-b682-choices`, done and pushed at `d6af3e6`, idle. State-back on #682.
- Open PRs and their gates: #911 `061390e`, the review and Ben's word; #887 `d6af3e6`, #911 and 2027-01-08 and Ben's word; #905 `8c05cf6`, its CI and review, then #887; #901 `eec3371`, #887 and #789 and Ben's word.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each dispatch: the script's memory line (12.7 GB available on 2026-12-24 with three builders live), then the ticket's text and comments again. A brief never asks a builder to post a list of weak places.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` refuses a file outside the repository: check a comment's text before it is posted, not after.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell (seen on PR #887).
- Before each merge: the `tests` run on `main`'s newest commit has finished green.
- By 2027-01-18: the no-go trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button: `a867-team` and `b682-choices` resumed for their fixes (PR #887 issuecomment-8033895364); #908 dispatched (#908 issuecomment-8034045030). None is a merge word.
- Ben: merge PR #898 at `25768e2` (done); this session may message `a788-review` and close it out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
