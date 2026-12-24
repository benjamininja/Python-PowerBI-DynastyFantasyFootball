# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 16:03 UTC, by session `b521a7e7-93a3-4cfd-b67e-24bc349124f4`. It has compacted once since its start (by the app, about 16:00 UTC; the save before it was `a35a134`), so its next boundary is a clear: when PR #931 is done, or at the next 215K. Current block: 62 lines, about 7900 bytes. Worktrees: open PR 2, locked 4, other 4; loose branches 0. Read list not measured in full.

### Next (in order)

1. **`session-dispatch`**: typed by Ben in this session on 2026-12-24, and it holds after the compact. After a clear he types it again, before any dispatch, merge, resume or closeout. `a788-review` counts as an earlier session's, and its closeout has his word, for after PR #901 merges. After a clear `a927-dead-money-date` counts as one too and needs his direct word (`GOAL-RUN.md`, Closing out another session's builder).
2. **`main` at `18aa4ae`** (PR #930, merged on Ben's word; #921 closed, `a921-drafted-season` closed out, the page deployed). Its `tests` run 51619502835 was still in `storage-pg` at this save, every other job green. Read it before the next merge.
3. **#927** (medium), PR #931 at `9a400d6`, the trade page's part, 225 lines in six files: reported green by `a927-dead-money-date`. **The re-proof runs in this session.** It has no conflict with `main` at `18aa4ae`.
   - One code review at high, the tier's effort. If the PR is on the cap-ledger-auditor's list, the packet names that agent file as a further ruleset, as for PR #905.
   - Ben allowed one read, on PR #931 (issuecomment-8038624152): this manager reads the newest `ledger_captured_at` of the published `fact_fantasy_teams` and posts that date on the PR.
   - Then, by button: the merge word with the closeout, and the go for the team page's part, a second PR and a new dispatch on the same ticket. His first go named the trade page's part only.
4. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export and Green at the new head. It merges together with #789 (etl lane, built after #879 on Ben's go, the last comment on #789), on Ben's word.
5. **#925 and #932** (both `Tier: unset`, filed by this lane, the planner's to tier). #925: the receive basket keeps a dropped team's player after a conference change. #932: a drafted season's future picks stay listed when no grid lands; it also holds the three advisory findings of PR #930 and the point on Fantrax's division ids.
6. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Saving a choice is not yet tried live. The team page (PR #905) is not yet tried with a live sign-in either.
7. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
8. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** nothing open now. Next, by button, when PR #931 is Green: its merge word with the closeout, and the go for the team page's part. Later: PR #901.
- **On the planner:** its ruling on #868; the split of #663; tiers for #925 and #932; whether the trade page gets a link to `app.html` (asked, not ruled yet).

### In flight

- `a927-dead-money-date` (#927, medium), session `50c32c2e-72f9-4a29-907c-1b3df65abcf9`, branch `worktree-a927-dead-money-date`, done, pushed at `9a400d6`.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #931 `9a400d6`, the whole re-proof and Ben's word; #901 `eec3371`, with #789.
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
- Before each dispatch: the script's memory line, then the ticket's text and comments again. Every builder start needs 7,168 MB of available memory since tools PR #435, unless the project's `dispatch.json` says otherwise.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` finds email shapes only and refuses a file outside the repository.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. This file can be edited and committed with `git -C` instead.
- The main checkout stood at `8cfd1a9` at 15:58 UTC, one merge behind: name it to dff-builder-manager with the next merge.
- `closeout.py --branches --apply` also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run needs Ben's word.
- No-go dispatches in this lane: #917 and #921 (2026-12-24), both merged, none marked wrong. By 2027-01-18 the trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923 and #930 merge, each with its builder closed out (all done; the last on PR #930 issuecomment-8038623566); #927's trade page part starts (#927 issuecomment-8037568944); the one read for PR #931 (its issuecomment-8038624152).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- This manager: F2 of PR #923 went to #925 (PR #923 issuecomment-8036809074); F3 of PR #920 and the findings of PR #930 went to #932 (PR #930 issuecomment-8038206545).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
