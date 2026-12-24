# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 19:21 UTC, by session `9816ad92-cacd-4fd9-bdc5-bc6e65259c9b`, **prepared for a clear**. It has not compacted since its start at 19:03 UTC. Ben typed `session-dispatch` in this chat on 2026-12-24. Current block: 75 lines, 12,369 bytes; the read list with it: 54,145 bytes (with preferences.md, GOAL-RUN.md and PRINCIPLES.md). Worktrees: open PR 3, locked 2, other 4; loose branches 1 (merged). The size alarm came at 215,185 tokens, after the start-up reads, two merges with their closeouts and live checks, and one dispatch; the next at 235,225.

**To save room at the start:** for the read list's #164 and #166, three comments hold the resolutions: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. #925's thread and brief need no second read: item 2 holds what its review needs. The plugin's `references/dispatch.md` (21 KB) is read only before a dispatch. Set `MSYS_NO_PATHCONV=1` for every `git show <ref>:<path>` in Git Bash, or the call fails.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-24. After a reset by dff-planner that word carries over on the terms of the plugin's `references/reset.md`; after a clear by Ben he types it again. Nothing is dispatched, merged, resumed or closed out before that. A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too. `a788-review` has that word, for after PR #901 merges.
2. **PR #943 (#925, low): once its builder says it is green, review it, re-prove it, then ask Ben for the merge word with the closeout of `a925-receive-basket` in the question.** At 19:20 UTC its head `9e93425` held the new test alone, with `app-browser` red there, as the brief allows; the fix comes next. Ben wants GM Desk launched today, and the front page waits on this PR.
   - Wait for the builder's message that it is green, or read its state-back on #925.
   - Code review: one pass at low effort, ruleset `mrp-dff-code-review`. Only `mouserat_trade-bud/frontend/index.html` and `tests/test_trade_page_browser.py` may change.
   - Done conditions: after my team changes to a team of the other conference, and after it changes to the other team itself, each time with a player in the receive basket: both baskets read `empty`, `#giveTotal` and `#receiveTotal` read `0`, `Cap Room After Trade` equals `Cap Room` with no change in brackets, and `#receiveAssets` holds no row. The new test failed on the page as it was on `main`: the red `app-browser` run at `9e93425` shows it, and that check is green at the last head.
   - After the merge, which closes #925: follow the ticket's three steps on the live trade page, then the closeout of `a925-receive-basket` (short id `652c21b1`) with `--branch` for its branch if it is not `worktree-a925-receive-basket`.
3. **GM Desk as the front page** (Ben, by button, #869 issuecomment-8042829588) and **"Salaries from the roster read on {date}." on the team page** (Ben, by button, #927 issuecomment-8042832310). His order: a builder starts after #936 (done) and #925. dff-planner files and tiers both; no ticket stood at 19:12 UTC. The front page may change `index.html`, `app.html`, `export_static.py` and `tests/test_app_page.py`, so it goes before #924.
4. **Ben waits to be told when all updates are in the app** (#869 issuecomment-8042908990 lists the five). Two are live: the future picks fix (#932) and the link to GM Desk (#936, issuecomment-8043622266). Left: #925, the front page, "Salaries". Tell him with each page's link beside it. The links: GM Desk https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html, the salary page `team.html`, the re-sign page `choices.html` and the trade tool `index.html`, all at that address. He opened both pages behind the sign-in and both opened fine (#682 issuecomment-8043579911).
5. **The link rule in Ben's global `preferences.md`:** he said "Add it" by button. https://github.com/benjamininja/dotclaude/issues/22 holds the exact line, its place and the reason. Open the PR there, then ask his approval of that PR by button. The checkout `~/.claude` has a changed `settings.json` that is not this session's: leave it out, and work in a worktree. After the merge, delete the scratch note `feedback-link-at-first-mention` and its index line.
6. **#924**, the Team Overview (medium): dispatched once #925 and the front page are merged, on Ben's go by button in the planner's chat (#924 issuecomment-8043234242). His words stand there as dff-planner quotes them; find them in the planner's transcript before the dispatch (`GOAL-RUN.md`, the owner's word across sessions). The brief is the ticket's body, not read by this session. The merge keeps his word.
7. **#942** (the two advisories of PR #937): waits for the planner's tier, label and lane.
8. **#927** stays open for its last done condition: the day moves by itself after a hand load. It needs PR #928 of the etl lane, still open at 19:05 UTC: check it after that merge, then close the ticket. Its team page part is live (issuecomment-8042906446).
9. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review found nothing (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export and Green at the new head. It merges together with #789 (etl lane, built after #879 on Ben's go, the last comment on #789), on Ben's word.
10. **#682** stays open for Ben's smoke test of the choices page, once the 2027 deadlines are in `ops.choice_deadline`. Until then the page is read only.
11. **Held or waiting on the planner:** #868 (no build before its ruling is on the ticket; research in #868 issuecomment-8036522528, line references not checked by this session), #663 (the planner splits it, #663 issuecomment-8004971749).
12. **Later, in the planner's order** (#884 issuecomment-7998651855): the build of #868 before 2027-03-01; #664 after #663's page half; #665 after #664; #485 after #413's first live run; the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-14).

### Waiting

- **On Ben:** the clear of this chat, unless dff-planner resets it. No button is open. Next, by button: the merge word for PR #943 with its builder's closeout, then his approval of the dotclaude PR. Later: PR #901.
- **On the planner:** the tickets for the front page and for "Salaries"; the tier and lane of #942; its ruling on #868; the split of #663.
- **On builders:** `a925-receive-basket` works on PR #943; it sends one message when CI is green. No reviewer and no background command runs.

### In flight

- `a925-receive-basket` (#925, low), session `652c21b1-5b0f-4aaa-8c05-d8d3f646b4c2`, branch `worktree-a925-receive-basket`: started 2026-12-24, 19:14 UTC, without Ben's go for the tier, and past the heavy hold on his word for this one dispatch (#925 issuecomment-8043696713 and issuecomment-8043729299).
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review`, clean and pushed at `eec3371`, session ended. State-back on #788.
- Open PRs and their gates: #943, its builder's CI, then review and Ben's word; #901 `eec3371`, with #789.
- PR #563 (#556, Power BI): open and blocked, backlog. Not on the planner's list; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. At `7986a71` (PR #937): its `storage-pg` job was still running at 19:20 UTC and every other job had passed. Read it in a call of its own, look at it, then merge in the next call, pinned with `--match-head-commit`.
- Every merge here runs **without `--delete-branch`**: it removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- After each merge: the Pages deploy takes about a minute; `data/meta.json` on the site names the commit it was built from. A browser keeps a page for 10 minutes, so reload it before reading it.
- Closeout: `git fetch origin`, stop the builder's idle session by its short id, the dry run, the apply, then `claude rm` for its session record.
- This file: enter its worktree first, since a hook refuses a write from outside. Write the text to the scratchpad, copy it in, and push in a call of its own. The push guard reads the whole command text, so notes that name `main` beside a push are refused.
- Before each dispatch: the script's memory line, then the ticket's text and comments again. Every builder start needs 7,168 MB of available memory; at 19:14 UTC there were 9,634 MB.
- The heavy slot is one for the whole PC. `grep -l '^heavy=yes'` over each repo's `.git/worktrees/*/dispatch-mark` names its holders. At 19:14 UTC: `a182-round-two` (working) and `a157-lost-taps` (done, still open), both of dugout-standard-app. A done builder is stopped by its own manager; the override is Ben's word, per dispatch.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 shows it blank.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head.
- The look of a page at re-proof: the Browser pane opens the builder's own `index.html` by its `file://` address; only its data is missing.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- A builder's push: only a bare `git push` from its worktree or `git push -u origin <branch>` is allowed by its settings.
- `check_pii.py` finds email shapes only and refuses a file outside the repository.
- Never set `MSYS_NO_PATHCONV` for a `gh` call that names a file. `gh api` gives a job's log only with `--allow-escape-sequences`.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. So it cannot save either: near the size limit it starts no review.
- `closeout.py --branches --apply` also deletes merged PRs' branches on GitHub (tools PR #424): its first apply run needs Ben's word.
- No-go dispatches in this lane, all 2026-12-24: #917, #921, #932 and #936, merged, none marked wrong; #925, at work. By 2027-01-18 the trial ends; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930, #931, #934, #940 and #937 merge, each with its builder closed out (all done; the last two on PR #940 issuecomment-8043576291 and PR #937 issuecomment-8043762013).
- Ben, 2026-12-24, by button in this chat: #925's builder starts past the heavy hold (#925 issuecomment-8043696713); the link rule goes into his global `preferences.md` (dotclaude issue 22).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234); GM Desk becomes the front page now, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the team page's sentence says "Salaries" (#927 issuecomment-8042832310).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- Ben: `a788-review` is closed out after its PR merges (PR #901 issuecomment-8005553481).
- Ben, 2026-12-24, relayed by dff-planner: every hand-over ends with the lines he types, each in its own code block (tools #404 issuecomment-8039155310), and the start line he pastes holds the stop text (tools #417 issuecomment-8039383263).
- The planner's map of files against the lanes, a proposal and not a rule yet: #884 issuecomment-8005124283.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk is live at `app.html` beside the trade page; its five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
