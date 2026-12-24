# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 16:40 UTC, by session `e0477cb2-1f9e-4d92-bf0d-7da0568f1f7f`, **prepared for a clear**. It has not compacted since its start at 16:26 UTC. Ben typed `session-dispatch` in this chat on 2026-12-24. Current block: 65 lines, about 8802 bytes. Worktrees: open PR 2, locked 4, other 4; loose branches 0. Read list not measured in full; this session stood at 215K tokens after its start-up reads and its first step.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-24. After a reset by dff-planner that word carries over on the terms of the plugin's `references/reset.md`; after a clear by Ben he types it again. Nothing is dispatched, merged, resumed or closed out before that. `a788-review` and `a927-dead-money-date` count as an earlier session's builders, so each closeout needs his direct word (`GOAL-RUN.md`, Closing out another session's builder). `a788-review` has it, for after PR #901 merges.
2. **`main` at `18aa4ae` is green** (PR #930; `tests` run 51619502835). Read the newest commit again just before each merge.
3. **#927** (medium), PR #931, the trade page's part: **Green at `5a11719`** (PR #931 issuecomment-8039788865). F2 is closed after the re-check. **Ask Ben by button:** the merge word at that head together with the closeout of `a927-dead-money-date`, and the go for the team page's part, which is a second PR and a new dispatch on the same ticket. His first go named the trade page's part only.
   - The merge does not wait for PR #928 (etl lane). #927's last done condition does: check it after that merge (#927 issuecomment-8039325945).
4. **The link from the trade page to GM Desk** (`index.html` to `app.html`): Ben decided it by button (#869 issuecomment-8039790234). dff-planner files and tiers the ticket. It is dispatched after PR #931 merges, since both change `index.html`. Before its merge Ben tries the choices page and the team page with a real sign-in.
5. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export and Green at the new head. It merges together with #789 (etl lane, built after #879 on Ben's go, the last comment on #789), on Ben's word.
6. **#925 and #932** (both `Tier: unset`, filed by this lane, the planner's to tier; #932 has no lane label yet). #925: the receive basket keeps a dropped team's player after a conference change. #932: a drafted season's future picks stay listed when no grid lands; it also holds the three advisory findings of PR #930 and the point on Fantrax's division ids.
7. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Saving a choice is not yet tried live. The team page (PR #905) is not yet tried with a live sign-in either.
8. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
9. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** the clear of this chat, unless dff-planner resets it. Then, by button: PR #931's merge word with the closeout, and the go for the team page's part. Later: PR #901.
- **On the planner:** the ticket for the GM Desk link; its ruling on #868; the split of #663; tiers for #925 and #932, and #932's lane label.
- **On builders:** nothing. `a927-dead-money-date` has answered and only waits for the merge.

### In flight

- `a927-dead-money-date` (#927, medium), session `50c32c2e-72f9-4a29-907c-1b3df65abcf9`, branch `worktree-a927-dead-money-date`, clean and pushed at `5a11719`: done with the trade page's part.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #931 `5a11719`, Green, Ben's word; #901 `eec3371`, with #789.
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
- Git Bash rewrites `git show <ref>:<path>` when the path starts with a dot: set `MSYS_NO_PATHCONV=1` for the call. `gh api` gives a job's log only with `--allow-escape-sequences`.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. This file can be edited and committed with `git -C` instead.
- `closeout.py --branches --apply` also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run needs Ben's word.
- Who sent a start line is read from the message alone: a line with no `cross-session-message` tag is Ben's (tools #417 issuecomment-8039383263).
- No-go dispatches in this lane: #917 and #921 (2026-12-24), both merged, none marked wrong. By 2027-01-18 the trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234).
- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923 and #930 merge, each with its builder closed out (all done; the last on PR #930 issuecomment-8038623566); #927's trade page part starts (#927 issuecomment-8037568944); the one read for PR #931 (its issuecomment-8038624152).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- This manager: F2 of PR #923 went to #925 (PR #923 issuecomment-8036809074); F3 of PR #920 and the findings of PR #930 went to #932 (PR #930 issuecomment-8038206545); F1 of PR #931 closed for that PR (PR #931 issuecomment-8039325295), F2 closed after its re-check (PR #931 issuecomment-8039788865).
- Ben, 2026-12-24, relayed by dff-planner: every hand-over ends with the lines he types, each in its own code block (tools #404 issuecomment-8039155310), and the start line he pastes holds the stop text (tools #417 issuecomment-8039383263).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk is live at `app.html` beside the trade page; its five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
