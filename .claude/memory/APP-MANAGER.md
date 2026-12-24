# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 15:35 UTC, by session `b521a7e7-93a3-4cfd-b67e-24bc349124f4`, past 295K with no compact since its start; the `/compact` line is with Ben, and no new work starts before it. One subagent runs (Waiting). No background command runs. Current block: 64 lines, about 8200 bytes. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: typed by Ben in this session on 2026-12-24. After a clear he types it again. `a788-review` counts as an earlier session's; its closeout has his word, for after PR #901 merges.
2. **`main` at `8cfd1a9` is green** (PR #929, etl lane). Read the newest commit again just before each merge.
3. **#867** is done: PR #905 merged as `c6efa74`, `a867-team` closed out (PR #905 issuecomment-8037567790).
4. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`. It takes `main` in after PR #905 merges, so once; its builder's session has ended. Then the export and Green at the new head. It merges together with #789, on Ben's word. #789 is built after #879 (Ben's go, 2026-12-24, the last comment on #789), so taking `main` in can wait until #789 is near.
5. **#921** (low), PR #930 at `d9b90d0`: in re-proof, not Green yet. What holds so far is on the PR (issuecomment-8038015945). **Left:** the code review's findings (one pass, low; a subagent of this session runs it), this manager's ruling on each, the Green comment, then Ben's word by button for the merge with the closeout of `a921-drafted-season`. If the subagent's result is lost, start a fresh pass with the same packet. One point to rule on: `_read_periods()` returns nothing, without a word, when the period table is missing, and also catches a `KeyError` that only the tests' stand-in can raise; required tests already read that published file, so it reads as advisory.
6. **#927** (medium), PR #931 at `9a400d6` (the trade page's part, 225 lines, six files): reported green by `a927-dead-money-date`; **the re-proof has not started.** It needs one code review at high. It and PR #930 both change `backend/data_access.py`: after the first merge, read the other's merge state again. One refused call of the builder's is for Ben (PR #931 issuecomment-8038016706): this session does not run it for the builder. The team page's part is a second PR, a new dispatch on the same ticket.
7. **#925** (`Tier: unset`, filed by this session): the receive basket keeps a dropped team's player after a conference change; the test for PR #923's F1 goes with it. Named to the planner in this session's first report. **#932** (`Tier: unset`, filed by this session) holds F3 of PR #920: a drafted season's future picks stay listed when no grid lands. Both are the planner's to tier.
8. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Saving a choice is not yet tried live.
9. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
10. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** the `/compact` line in this chat. After it, by button: the merge word of PR #930 once it is Green, then that of PR #931 with the refused read. Later: PR #901.
- **On the planner:** its ruling on #868; the split of #663; tiers for #925 and #932; whether the trade page gets a link to `app.html` (asked, not ruled yet).
- **On a subagent:** the code review of PR #930 at `d9b90d0`. Its result comes to this chat by itself.

### In flight

- `a921-drafted-season` (#921, low), session `3bd98424-f46c-4489-ae28-c2bacb47eab6`, branch `worktree-a921-drafted-season`, done, clean and pushed at `d9b90d0`.
- `a927-dead-money-date` (#927, medium), session `50c32c2e-72f9-4a29-907c-1b3df65abcf9`, branch `worktree-a927-dead-money-date`, done, pushed at `9a400d6`.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #930 `d9b90d0`, the review, Green and Ben's word; #931 `9a400d6`, the whole re-proof and Ben's word; #901 `eec3371`, with #789.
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
- No-go dispatches in this lane: #917 (2026-12-24), merged, and #921 (2026-12-24), PR #930 in re-proof; none marked wrong. By 2027-01-18 the trial ends; the planner counts it on #746.
- Every builder start needs 7,168 MB of available memory since tools PR #435, unless the project's `dispatch.json` says otherwise: read the dry run's memory line.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PR #887 merges with `b682-choices` closed out; PRs #920 and #923 merge with their builders closed out; `a867-team` resumes for PR #905 (all done). Earlier the same day: PR #911 merges, #915 starts, #868's research starts.
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- Ben, 2026-12-24, by button in this chat: PR #905 merges with `a867-team` closed out (done); #927 starts now.
- This manager: F2 of PR #923 is older than the PR and outside its ticket, so it went to #925 (PR #923 issuecomment-8036809074).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
