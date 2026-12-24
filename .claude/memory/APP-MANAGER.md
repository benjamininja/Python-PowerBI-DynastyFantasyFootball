# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 18:45 UTC, by session `ccbe178b-e8ed-4916-8b35-27c3bd88241f`, **prepared for a clear**. It has not compacted since its start at 18:23 UTC. Ben typed `session-dispatch` in this chat on 2026-12-24. Current block: 72 lines, 11,677 bytes; the read list with it: 56,619 bytes. Worktrees: open PR 2, locked 4, other 4; loose branches 1 (merged). The size alarm came at 215,006 tokens, after the start-up reads, one dispatch, one merge with its closeout and the start of one review; the firm alarm came at 251,386. For the read list's #164 and #166, three comments hold the resolutions: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. The rest of both threads is not needed. **To save room at the start:** items 3 to 5 need no ticket thread and no diff read again.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-24. After a reset by dff-planner that word carries over on the terms of the plugin's `references/reset.md`; after a clear by Ben he types it again. Nothing is dispatched, merged, resumed or closed out before that. A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too. `a788-review` has that word, for after PR #901 merges.
2. **Ben waits to be told when all updates are in the app** (#869 issuecomment-8042908990 lists the five). Tell him once each is merged and read on the live site, with the page's link beside it. The links: GM Desk https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html, the salary page `team.html`, the re-sign page `choices.html` and the trade tool `index.html`, all at that address. He got them today and may have tried both pages behind the sign-in: ask what he saw. No record shows either page opened behind it yet.
3. **PR #940** (#936, low), head `459145b`: the link from the trade page to GM Desk. **First in the lane: Ben wants GM Desk launched today** (dff-planner's message in this chat, 18:43 UTC). At 18:44 UTC every check had passed but `storage-pg`, which was still running. Next: one review pass at `low` effort (`pr-code-reviewer`, ruleset `mrp-dff-code-review`), the re-proof against the ticket, then Ben's merge word by button with the closeout of `a936-gm-desk-link` (its branch has the same name: `--branch`; its session's short id is `8caac812`). **Merged is not done:** after the merge open the live trade page, follow the link, post the result on #936, close the ticket and send dff-planner one line.
4. **PR #937** (#932, low), head `1780487`: every check passes, and it is not reviewed yet. A review pass was started and stopped at the size limit with no finding returned: start it again side by side with PR #940's. Ben's one word may name both PRs.
   - Then the re-proof against the ticket's ruling and #932 issuecomment-8040644100, and Ben's merge word by button, with the closeout of `a932-future-picks`. Its PR body quotes the failures on `main` and the live-table test's two lines, the same before and after.
   - The PR's branch is `a932-future-picks`, not a `worktree-` one: name it to closeout with `--branch`. Its idle session is `85ba5d2e`: stop it by that id first.
5. **#925** (low, without Ben's go; its merge keeps his word): after #936 merges, since both change `index.html`. Its brief stands ready on the ticket (#925 issuecomment-8041130253, the `text` block): copy it to a file as it is and dispatch `a925-receive-basket` with `-Heavy`. Post the dispatch line on the ticket first.
6. **GM Desk becomes the front page now** (Ben, by button, #869 issuecomment-8042829588), and the team page says "Salaries from the roster read on {date}." (Ben, by button, #927 issuecomment-8042832310). dff-planner has the message to file and tier both (18:43 UTC). The front page comes after #936 and #925.
7. **#927** stays open for its last done condition: the day moves by itself after a hand load. It needs PR #928 of the etl lane: check it after that merge, then close the ticket. Its team page part is live (issuecomment-8042906446).
8. **`main` at `45ed2da`**: its `tests` run was still going at the save. Read the newest commit's run again just before each merge.
9. **Ask Ben by button** whether the rule "a page or ticket named to him carries its full link at first mention" goes into his root `preferences.md`. His words and the text are in the memory note `feedback-link-at-first-mention`.
10. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`, changes `app.html` as #936 does, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export and Green at the new head. It merges together with #789 (etl lane, built after #879 on Ben's go, the last comment on #789), on Ben's word.
11. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Until then the page is read only.
12. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #924 (held, four questions for Ben, asked by the planner), #663 (the planner splits it, #663 issuecomment-8004971749).
13. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** the clear of this chat, unless dff-planner resets it. No button is open. Next, by button: the merge word for PR #940 and PR #937, then for the PR of #925. Later: PR #901.
- **On the planner:** the tickets for the front page and for the "Salaries" wording; its ruling on #868; the split of #663.
- **On builders:** `a936-gm-desk-link` waits for its last check and then reports. `a932-future-picks` has reported. Both sessions stay until their closeout. No background command runs.

### In flight

- `a936-gm-desk-link` (#936, low), session `8caac812-ed91-4550-a40c-60349840aba5`, its worktree on branch `a936-gm-desk-link`: started 2026-12-24, 18:33 UTC, without Ben's go (#936 issuecomment-8042678098). PR #940 waits for its review.
- `a932-future-picks` (#932, low), session `85ba5d2e-efe9-4cbc-b97d-d0a600483fea`, its worktree on branch `a932-future-picks` at `1780487`, clean: started 2026-12-24, 17:27 UTC, without Ben's go (#932 issuecomment-8040997863). PR #937 waits for its review.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #940 `459145b` and #937 `1780487`, each the review, the re-proof and Ben's word; #901 `eec3371`, with #789.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own, look at it, then merge in the next call. A guard chained into the merge command failed on PR #887 (issuecomment-8036657901).
- Every merge here runs **without `--delete-branch`**: it removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- After each merge: the Pages deploy takes about a minute; `data/meta.json` on the site names the commit it was built from.
- Closeout refuses while the builder's idle session still runs: stop it by its short id first, then the dry run, the apply, and the removal of its session record.
- This file: enter its worktree first, since a hook refuses a write from outside. Write its text with the Write tool and push in a call of its own. The push guard reads the whole command text, so notes that name `main` beside a push are refused.
- Before each dispatch: the script's memory line, then the ticket's text and comments again. Every builder start needs 7,168 MB of available memory; at 18:30 UTC there were 9,592 MB.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 hands the whole list to a filter as one object and shows it blank.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head; a local run needs a stand-in module for `fastapi` (`APIRouter`, `Query`, `HTTPException`) and an output folder outside the repository.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` finds email shapes only and refuses a file outside the repository.
- Git Bash rewrites `git show <ref>:<path>` when the path starts with a dot: set `MSYS_NO_PATHCONV=1` for the call, and never for a `gh` call that names a file. `gh api` gives a job's log only with `--allow-escape-sequences`.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. So it cannot save either: near the size limit it starts no review.
- `closeout.py --branches --apply` also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run needs Ben's word.
- Who sent a start line is read from the message alone: a line with no `cross-session-message` tag is Ben's (tools #417 issuecomment-8039383263).
- No-go dispatches in this lane: #917 and #921 (2026-12-24), both merged, none marked wrong; #932 and #936 (2026-12-24), not merged yet. By 2027-01-18 the trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930, #931 and #934 merge, each with its builder closed out (all done; the last on PR #934 issuecomment-8042856518).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234); GM Desk becomes the front page now, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the team page's sentence says "Salaries" (#927 issuecomment-8042832310).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717). Order: PR #887, PR #905, then PR #901 with #789.
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- Ben, 2026-12-24, relayed by dff-planner: every hand-over ends with the lines he types, each in its own code block (tools #404 issuecomment-8039155310), and the start line he pastes holds the stop text (tools #417 issuecomment-8039383263).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk is live at `app.html` beside the trade page; its five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
