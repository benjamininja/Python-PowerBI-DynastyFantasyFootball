# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 17:20 UTC, by session `333524e4-6249-4613-996a-73ee3f63037d`, **prepared for a clear**. It has not compacted since its start at 17:00 UTC. Ben typed `session-dispatch` in this chat on 2026-12-24. Current block: 71 lines, 10,599 bytes. Worktrees: open PR 2, locked 3, other 4; loose branches 1 (merged). The size alarm came at 217,399 tokens, after the start-up reads and the reads for two briefs: nothing was dispatched, merged or closed out. For the read list's #164 and #166, three comments hold the resolutions, about 7,400 characters: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. The rest of both threads is not needed.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-24. After a reset by dff-planner that word carries over on the terms of the plugin's `references/reset.md`; after a clear by Ben he types it again. Nothing is dispatched, merged, resumed or closed out before that. A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too. `a788-review` has that word, for after PR #901 merges.
2. **PR #934** (#927, the team page's part), head `ba5f962`: its builder reports it green, and every required check but the skipped `validate` read SUCCESS at 17:12 UTC. Not reviewed yet. Start its reviewer first, then send the briefs of item 3 while it reads.
   - Re-prove it against the ticket and the brief's conditions (#927 issuecomment-8040237166), with one review pass (`pr-code-reviewer`, rulesets `mrp-dff-code-review` and the cap-ledger-auditor's file, as for PR #931). The published value of the new field is read from the `docs-build` job.
   - Then ask Ben by button for the merge with the closeout, and for the wording of the page's sentence on the roster read: the builder finds it not wholly true, and the PR body proposes a new one.
   - The PR's branch is `a927-team-date`, not the `worktree-` one: name it to closeout with `--branch`.
   - The ticket stays open after that PR. Its last done condition (the day moves by itself after a hand load) needs PR #928 of the etl lane: check it after that merge, then close the ticket (#927 issuecomment-8039325945).
3. **#925 and #932** (both low): not dispatched, ready to go without Ben's go until 2027-01-18. Both were read whole on 2026-12-24: tier, files and proof are there, neither is held, no earlier dispatch line. What each brief adds is on its ticket: #925 issuecomment-8040644203 and the comment after it, #932 issuecomment-8040644100. The code need not be read again. Names: `a925-receive-basket` (with `-Heavy`, as the ticket says) and `a932-future-picks`. They share no file, so they can run side by side.
4. **`main` at `c7a8909`** is green: every job of its `tests` run 51628009569 ended in success, `storage-pg` last at 17:02 UTC. Read the newest commit again just before each merge.
5. **The link from the trade page to GM Desk** (`index.html` to `app.html`): Ben decided it by button (#869 issuecomment-8039790234). dff-planner files and tiers the ticket; it was not there at 17:01 UTC. It and #925 change the same page: build them one after the other. Before its merge Ben tries the choices page and the team page with a real sign-in.
6. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export and Green at the new head. It merges together with #789 (etl lane, built after #879 on Ben's go, the last comment on #789), on Ben's word.
7. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Saving a choice is not yet tried live. The team page (PR #905) is not yet tried with a live sign-in either.
8. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
9. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** the clear of this chat, unless dff-planner resets it. No button is open. Later, by button: the merge word for PR #934 with the sentence's wording, and the merge word for PR #901.
- **On the planner:** the ticket for the GM Desk link; its ruling on #868; the split of #663.
- **On builders:** none. `a927-team-date` has reported and waits for the review of PR #934. No background command runs.

### In flight

- `a927-team-date` (#927, medium), session `77e7a535-856c-4be3-be6b-fd5bf3d4177e`, its worktree now on branch `a927-team-date` at `ba5f962`: started 2026-12-24, 16:53 UTC, on Ben's go (#927 issuecomment-8040137827). PR #934 is open and waits for the review. One refused call, a node run, was not retried.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #934 `ba5f962`, the re-proof; #901 `eec3371`, with #789.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.
- PR #933 of the general lane changes one line each in `backend/profiles.py` and `backend/routers/trade.py`. No ticket of this lane in hand changes either.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own, look at it, then merge in the next call. A guard chained into the merge command failed on PR #887 (issuecomment-8036657901).
- Every merge here runs **without `--delete-branch`**: it removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- Closeout refuses while the builder's idle session still runs: stop it by its short id first, then the dry run, the apply, and the removal of its session record.
- This file: enter its worktree first, since a hook refuses a write from outside. Write its text with the Write tool and push in a call of its own. The push guard reads the whole command text, so notes that name `main` beside a push are refused.
- Before each dispatch: the script's memory line, then the ticket's text and comments again. Every builder start needs 7,168 MB of available memory since tools PR #435, unless the project's `dispatch.json` says otherwise; at 17:04 UTC there were 10,199 MB.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 hands the whole list to a filter as one object and shows it blank.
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

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930 and #931 merge, each with its builder closed out (all done; the last on PR #931 issuecomment-8040025607). #927: its trade page part (issuecomment-8037568944), then its team page part (issuecomment-8040137827). The one read for PR #931 (its issuecomment-8038624152).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- F1 and F2 of PR #901 upheld as blocking at `2f33850` (PR #901 issuecomment-8005401687).
- This manager: F2 of PR #923 went to #925 (PR #923 issuecomment-8036809074); F3 of PR #920 and the findings of PR #930 went to #932 (PR #930 issuecomment-8038206545); the findings of PR #931 are closed (PR #931 issuecomment-8039788865). What the briefs of #925 and #932 add to their tickets (the comments under Next, item 3).
- Ben, 2026-12-24, relayed by dff-planner: every hand-over ends with the lines he types, each in its own code block (tools #404 issuecomment-8039155310), and the start line he pastes holds the stop text (tools #417 issuecomment-8039383263).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk is live at `app.html` beside the trade page; its five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
