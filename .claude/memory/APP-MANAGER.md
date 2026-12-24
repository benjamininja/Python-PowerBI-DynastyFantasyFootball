# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-24, 20:57 UTC, by session `b2d15987-4e6c-41d0-8ddd-277c324d382a`, **prepared for a clear**. At this save every ticket, PR, comment, head, session and page named here was held against the live record, on Ben's word of that evening; the how-to notes under Reads and checks were not all run again. A second read by dff-planner followed, and its corrections are in. It has not compacted since its start at 19:24 UTC. Ben typed `session-dispatch` in this chat on 2026-12-24. Current block: 67 lines, 11,400 bytes; the read list with it: 53,333 bytes (with preferences.md, GOAL-RUN.md and PRINCIPLES.md). Worktrees: open PR 3, locked 3, other 4; loose branches 0. The size alarm came at 217,224 tokens; the last one at 306,340.

**To save room at the start:** read this block before the rest of the list, not beside it. For the read list's #164 and #166, three comments hold the resolutions: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. The plugin's `references/dispatch.md` (21 KB) is read only before a dispatch. In Git Bash set `MSYS_NO_PATHCONV=1` for every `git show <ref>:<path>`, or the call fails, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-24. After a clear he types it again. Nothing is dispatched, merged, resumed or closed out before that. After a reset by dff-planner it carries over on the terms of the plugin's `references/reset.md`, but his word for resets ended with that day (#884 issuecomment-8044576635). A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too.
2. **PR #943 (#925, low), head `281f7d3`, green: Ben's word, the merge and the closeout are left.** Re-proof: PR #943 issuecomment-8044699375. Code review: nothing blocking (issuecomment-8044552281).
   - The button for Ben: mark the PR ready, merge it at its head and close out `a925-receive-basket`. The PR is a draft, because the builder's settings refuse `gh pr ready`. A refused call is not run for a builder, so the question names that step and his yes covers it.
   - After the merge, which closes #925: the ticket's three steps on the live trade page; one line on #925 that the reviewer read the ticket's body with `gh issue view`, outside its limits; the closeout (its branch has the default name; its session has ended, so there is nothing to stop, and `closeout.py` releases the stale lock itself). A shell that stands in that worktree blocks its removal.
3. **Four tickets are ready and wait for the next start,** in the order of #884 issuecomment-8046088876. None has a builder.
   - At once, side by side, all low and not heavy: **#945**, "Salaries" on the team page: `team.js`, `tests/test_team_page.py`, `tests/test_team_page_browser.py`. **#942**, the reference note and the empty pick table: `docs/reference/mouserat-trade-bud.md`, `data_access.py`, `tests/test_trade_bud_finished_draft_slots.py`. **#935**, a test for the clamp on pick prices: `tests/test_pick_commensuration.py`; it changes a test only, so it merges on Green without Ben's word. They wait on nothing and share no file. They go without a separate go (the trial in `GOAL-RUN.md`).
   - **#944**, GM Desk as the front page (medium, heavy): right after PR #943 merges. Ben's go is in the option he picked in this manager's chat (#869 issuecomment-8042829588). It shares `tests/test_team_page.py` with #945 and the reference note with #942, so whichever merges later takes `main` in. It does not wait for draft PR #865, though both change `CLAUDE.md`. One point is open in it, the trade page's own name: until Ben's answer stands in the ticket's body, the name stays as it is.
4. **Ben waits to be told when all updates are in the app** (#869 issuecomment-8042908990 lists the five). Live: the future picks fix (#932) and the link to GM Desk (#936 issuecomment-8043622266). Left: the basket fix (PR #943), the front page (#944), "Salaries" (#945). Tell him with each page's link beside it: GM Desk https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html, and at the same address the salary page `team.html`, the re-sign page `choices.html` and the trade tool `index.html`, which is `trade.html` once #944 is live. All four answer, built from `7986a71`.
5. **#946**, the labels that keep a dropped team's name (low, heavy): after #944 and before #924, in `trade.html` and `tests/test_trade_page_browser.py`. It goes without a separate go.
6. **#924**, the Team Overview (medium, not heavy): after #944 and #946, since the three change the same page. Its body names `index.html`; after #944 that is `trade.html`. Ben's go stands (#924 issuecomment-8043234242); his answer was found in the planner's transcript, so it needs no second look. The brief is the ticket's body, not read in full by this session. The merge keeps his word.
7. **#485**, DraftSharks IDP ranks in the bot (medium): unblocked, since #413 is closed and its first live run is posted (#413 issuecomment-8042843195). It goes beside the trade page tickets, and needs Ben's go first, by button.
8. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review with no high or medium finding (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export, a new security read and Green at the new head. It merges together with #789 (etl lane, after #879, on Ben's go: #789 issuecomment-8035215140), on Ben's word. `a788-review` is closed out after it (PR #901 issuecomment-8005553481).
9. **#682** stays open for Ben's smoke test of a save on the choices page. That needs an open window, and the first is the re-sign window of season 2027-2028 (#913 issuecomment-8042820447). Until then the page is read only, and that is right.
10. **Waiting on the planner:** #868 (three answers of Ben's come first; research in #868 issuecomment-8036522528) and #663 (`held` for a design pass: #663 issuecomment-8004971749).
11. **Later:** #664 after #663, and #665 after #664; the build of #868 before 2027-03-01 and the folder move of #869 after it (#884 issuecomment-7998651855). With Ben first: #398 (after #407, still open), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-15).

### Waiting

- **On Ben:** the next start of this chat. He ended the day on 2026-12-24 with no clear (#884 issuecomment-8044576635). No button is open. The first one at the start is PR #943, then his go for #485; later PR #901.
- **On the planner:** the trade page's name in #944 and three answers on #868, each by Ben's button; the design pass of #663.
- **On builders:** none. No reviewer and no background command runs.

### In flight

- `a925-receive-basket` (#925, low), session `652c21b1-5b0f-4aaa-8c05-d8d3f646b4c2`, branch `worktree-a925-receive-basket` at `281f7d3`: reported green (#925 issuecomment-8044625993); its session has ended.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, branch `worktree-a788-review` at `eec3371`, pushed; its session has ended. State-back on #788.
- PR #563 (#556, Power BI): backlog, on Ben's hold; left as it is.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep, `lane:general` and `lane:docs`. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- Before each merge: the `tests` run on `main`'s newest commit has finished green. Read it in a call of its own, then merge in the next call, pinned with `--match-head-commit` and **without `--delete-branch`**: that one removes the worktree past closeout's checks (tools #389 issuecomment-8035645691).
- After each merge: the Pages deploy takes about a minute; `data/meta.json` on the site names the commit it was built from. A browser may hold an older copy of a page, so reload it.
- Closeout: `git fetch origin`, stop the builder's idle session by its short id, the dry run, the apply, then `claude rm` for its session record.
- Before each dispatch: the ticket's text and comments again, then the dry run, which prints the memory (the floor is 7,168 MB) and any heavy hold. The heavy slot is one for the whole PC: `grep -l '^heavy=yes'` over each repo's `.git/worktrees/*/dispatch-mark` names the marks, and a mark holds the slot only while its builder's session is live. The override is Ben's word, per dispatch.
- Each builder is told to open its PR without `--draft`: its settings have no `gh pr ready`, which is why PR #943 waits as a draft. It pushes with a bare `git push` or `git push -u origin <branch>`.
- This file: enter its worktree first, since a hook refuses a write from outside. Write the text to the scratchpad, copy it in, and push in a call of its own. The push guard reads the whole command text, search patterns too, so any command that holds a push beside `main` is refused. From inside this worktree a `git` call on another worktree is refused as well.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 shows it blank.
- A job's log: `gh run view <run id> --log` into a file, then a search of that file.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head.
- The look of a page at re-proof: the Browser pane opens the builder's own `index.html` by its `file://` address; only its data is missing.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. So it cannot save either: near the size limit it starts no review.
- No-go dispatches in this lane: #279 (2026-12-23, PR #898), #917, #921, #932 and #936 (2026-12-24), merged, none marked wrong; #925, green and not merged. The trial ends on 2027-01-18; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930, #931, #934, #937 and #940 merge, each with its builder closed out. All done; the word stands on each PR.
- Ben, 2026-12-24, by button in this chat: #925's builder starts past the heavy hold (#925 issuecomment-8043696713); a full link stands beside everything named to him (dotclaude PR 23, merged).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234); GM Desk becomes the front page now, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the team page's sentence says "Salaries" (#927 issuecomment-8042832310).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk is live at `app.html` beside the trade page; its five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
