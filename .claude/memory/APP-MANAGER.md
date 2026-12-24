# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, about 15:35 UTC, by session `b521a7e7-93a3-4cfd-b67e-24bc349124f4`, at its first 215K; no compact since its start. No background command runs. Current block: 59 lines, about 7100 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: typed by Ben in this session on 2026-12-24. After a clear he types it again. `a788-review` and `a867-team` count as an earlier session's, so each closeout needs his direct word (`GOAL-RUN.md`, Closing out another session's builder); `a788-review` has it, for after PR #901 merges.
2. **`main` at `1e5733f` is green** (`tests`, `pii-scan` and the Pages deploy, read 15:06 UTC). Read the newest commit's run again just before each merge.
3. **#867**, PR #905 at `cb215c84`: the builder is done (#867 issuecomment-8037183977). Read by this session: the six required checks, `docs-build` and `app-browser` pass, no conflict, also with `1e5733f`. The merge commit only joins both sides' lines, and the team page's own files equal the reviewed head `8c05cf6` (PR #905 issuecomment-8034882421), so no new code review. No other open PR changes `docs/data_model.yml`. The re-proof is posted (PR #905 issuecomment-8037464827). **Next action:** Ben's word by button for the merge at this head together with the closeout of `a867-team`; then the merge, a look at `main`'s runs, and the closeout.
4. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`. It takes `main` in after PR #905 merges, so once; its builder's session has ended. Then the export and Green at the new head. It merges together with #789, on Ben's word. #789 is built after #879 (Ben's go, 2026-12-24, the last comment on #789), so taking `main` in can wait until #789 is near.
5. **#921** (low): builder `a921-drafted-season` works it, sent under the no-go trial (#921 issuecomment-8037474229). Its PR changes `mouserat_trade-bud/`, so the merge keeps Ben's word. On `main` before the 2027 rookie draft's grid lands.
6. **#927** (medium, needs Ben's go): cap room shows the date its Dead Money is from. Ready, PRs #920 and #923 are merged. First step is a find-out posted on the ticket. The team page's half is a second PR, after PR #905.
7. **#925** (`Tier: unset`, filed by this session): the receive basket keeps a dropped team's player after a conference change; the test for PR #923's F1 goes with it. Named to the planner in this session's first report.
8. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Saving a choice is not yet tried live.
9. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
10. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** by button in this chat: the merge word of PR #905 with its closeout, and the go for #927. Coming later: the merge words of #921's PR and PR #901.
- **On the planner:** its ruling on #868; the split of #663; a tier for #925; whether the trade page gets a link to `app.html` (asked, not ruled yet).

### In flight

- `a921-drafted-season` (#921, low), session `3bd98424-f46c-4489-ae28-c2bacb47eab6`, branch `worktree-a921-drafted-season`, working.
- `a867-team` (#867, medium), session `65728772-a014-482a-8c36-3774a4014515`, branch `worktree-a867-team`, done, clean and pushed at `cb215c84`.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #905 `cb215c84`, Green, Ben's word; #901 `eec3371`, after #905 with #789.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own, look at it, then merge in the next call. A guard chained into the merge command failed on PR #887 (issuecomment-8036657901).
- Every merge here runs **without `--delete-branch`**: it removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- This file: write its text with the Write tool and push in a call of its own. The push guard reads the whole command text, so notes that name `main` beside a push are refused.
- Before each dispatch: the script's memory line, then the ticket's text and comments again.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` finds email shapes only and refuses a file outside the repository.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell.
- `closeout.py --branches --apply` also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run needs Ben's word.
- No-go dispatches in this lane: #917 (2026-12-24), merged, and #921 (2026-12-24), running; none marked wrong. By 2027-01-18 the trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PR #887 merges with `b682-choices` closed out; PRs #920 and #923 merge with their builders closed out; `a867-team` resumes for PR #905 (all done). Earlier the same day: PR #911 merges, #915 starts, #868's research starts.
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- This manager: F2 of PR #923 is older than the PR and outside its ticket, so it went to #925 (PR #923 issuecomment-8036809074).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
