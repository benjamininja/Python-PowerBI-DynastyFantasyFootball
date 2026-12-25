# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-25, 13:28 UTC, by session `f5344acd-837a-437f-9bba-c76abe3632df`, **prepared for a clear**. It has not compacted since its start at 12:46 UTC. Ben typed `session-dispatch` in this chat on 2026-12-25. Current block: 80 lines, 12,646 bytes; the read list with it: 54,579 bytes (with preferences.md, GOAL-RUN.md and PRINCIPLES.md). Worktrees: open PR 6, locked 5, other 3; loose branches 0. The size alarm came at 306,628 tokens; the last one at 327,164.

**To save room at the start:** read this block before the rest of the list, not beside it. For the read list's #164 and #166, three comments hold the resolutions: #164 issuecomment-6127439903 with its amendment 6129008243, and #166 issuecomment-6129005307. Of #166 read only that one: the whole thread is 36 KB. The plugin's `references/dispatch.md` (21 KB) is read only before a dispatch. In Git Bash set `MSYS_NO_PATHCONV=1` for every `git show <ref>:<path>`, or the call fails, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **`session-dispatch`**: Ben typed it in this chat on 2026-12-25. After a clear he types it again. Nothing is dispatched, merged, resumed or closed out before that. After a reset by dff-planner it carries over on the terms of the plugin's `references/reset.md`. A builder of an earlier session is closed out on his direct word (`GOAL-RUN.md`, Closing out another session's builder), so the merge question for a PR asks for its builder's closeout too.
2. **PRs #949 and #950 are green and reviewed: Ben's word, the merges and the closeouts are left.** One button may name both, each at its head, with both builders' closeouts.
   - **PR #949** (#945, "Salaries" on the team page) at `c7ee40d`: review with no finding, and re-proof, in PR #949 issuecomment-8067157347. After its merge: read the sentence in the live `team.js`, post it on #945 and close #945 (the PR says `Refs`).
   - **PR #950** (#942, the reference note and the empty pick table) at `d45c59d`: one advisory that gets no ticket, and the re-proof, in PR #950 issuecomment-8067273017. It closes #942.
   - One at a time: each waits for the `tests` run on `main`'s newest commit, about 8 minutes. The newest is `37112b6` (PR #951).
3. **PR #957 (#944, GM Desk as the front page, medium) at `6d442e9`: its builder reports every check green** (#944 issuecomment-8067443239). Not read by this session. In order:
   - **The code review,** full, at high effort, `pr-code-reviewer` with `mrp-dff-code-review`. GitHub counts 1,884 changed lines, so the rule asks for two passes. Most of that is the trade page moved to `trade.html`: with the move counted as a move, about 140 lines are new. Only Ben drops the second pass, by button, for this PR at its head; this manager would advise it.
   - The re-proof: `app-browser` and `docs-build` in CI, since the browser tests skipped on the PC. The PR changes `CLAUDE.md` and ADR-0026, as its ticket says.
   - Ben's word for the merge and the closeout of `a944-front-page`. It shares `tests/test_team_page.py` with PR #949 and the reference note with PR #950, in other places; if a merge leaves it in conflict, its builder takes `main` in.
   - After the deploy: open the main address, follow the entry and the way back, post it on #944 with the links and close it.
4. **#946**, the labels that keep a dropped team's name (low, heavy): right after #944 merges, without a separate go. Its brief is ready on the ticket: #946 issuecomment-8067416139.
5. **#924**, the Team Overview (medium, not heavy): after #946. Ben's go stands (#924 issuecomment-8043234242). The ticket's body is the brief, read in full on 2026-12-25; the brief file adds only that the page is `trade.html` now, and that `docs-build` in CI proves the export, since a builder may not run it. The merge keeps his word.
6. **#485**, DraftSharks IDP ranks in the bot (medium): after #924. Ben's go is given (#485 issuecomment-8066776413) and was found in the planner's transcript, so it needs no second look. Its first step is a find-out, posted on the ticket.
7. **Ben waits to be told when all updates are in the app** (#869 issuecomment-8042908990 lists the five). Live: the future picks fix (#932), the link to GM Desk (#936 issuecomment-8043622266) and the basket fix (#925 issuecomment-8066980547). Left: the front page (PR #957) and "Salaries" (PR #949). Tell him with each page's link beside it: GM Desk https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html, and at the same address the salary page `team.html`, the re-sign page `choices.html` and the trade tool `index.html`, which is `trade.html` once #944 is live.
8. **#955**, the two advisories of PR #951 (the reference note, the made-up pick of the test): filed with `Tier: unset`; dff-planner sets the tier or folds it into #924.
9. **#788**, PR #901 at `eec3371`: code review closed (issuecomment-8005606926), security review with no high or medium finding (issuecomment-8033896415). It conflicts with `main`, and its builder's session has ended. It takes `main` in once, when #789 is near; then the export, a new security read and Green at the new head. It merges together with #789 (etl lane, after #879, on Ben's go: #789 issuecomment-8035215140), on Ben's word. `a788-review` is closed out after it (PR #901 issuecomment-8005553481).
10. **#682** stays open for Ben's smoke test of a save on the choices page. That needs an open window, and the first is the re-sign window of season 2027-2028 (#913 issuecomment-8042820447). Until then the page is read only, and that is right.
11. **Waiting on the planner:** #868, the commissioners' page: Ben's three answers are in (#868 issuecomment-8066928749), the planner splits it into briefs and then asks his go; the page is due by 2027-02-15. #663 is `held` for a design pass (#663 issuecomment-8004971749).
12. **Later:** #664 after #663, and #665 after #664; the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407, still open), #875 (February). Power BI tickets are on Ben's hold (PR #563's comments, 2026-11-15).

### Waiting

- **On Ben:** the clear of this chat. No button is open. The first ones at the next start: the merge word for PRs #949 and #950 with their closeouts, and whether PR #957 gets one review pass or two; then PR #957's merge.
- **On the planner:** the tier of #955, the briefs of #868, the design pass of #663. It may also want to see that `.claude/memory/mouserat-trade-bud.md` and four older ADRs name the trade page as `index.html` (#944 issuecomment-8067044771); #944 leaves them.
- **On builders:** none is working. No reviewer and no background command runs.

### In flight

- `a944-front-page` (#944, medium), session `c135254a-23b5-4de2-b3b2-a43f8bef61b1`, branch `worktree-a944-front-page`: PR #957 at `6d442e9`, reported green, waiting for its review.
- `a945-salaries` (#945, low), session `ab847a71-db45-450d-ad5f-863691ac1f61`, branch `worktree-a945-salaries`: PR #949 at `c7ee40d`, green, waiting for Ben's word.
- `a942-empty-future` (#942, low), session `9d8ac91d-e340-4341-bc14-b666a8a8658f`, branch `worktree-a942-empty-future`: PR #950 at `d45c59d`, green, waiting for Ben's word.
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
- Before each dispatch: the ticket's text and comments again, then the dry run, which prints the memory (the floor is 7,168 MB) and any heavy hold. The heavy slot is one for the whole PC, and a mark holds it only while its builder's session is live. The override is Ben's word, per dispatch.
- Each builder is told to open its PR without `--draft`: its settings have no `gh pr ready`.
- `scripts/check_pii.py` takes only files inside the repository. For a comment's text in the scratchpad, a small script there loads it and runs its `_scan_text` on the file.
- A job's log: `gh run view --job <job id> --log` into a file, then a search of that file. It is empty until the whole run has ended.
- This file: enter its worktree first, since a hook refuses a write from outside. Write the text to the scratchpad, copy it in, and push in a call of its own. The push guard reads the whole command text, search patterns too, so any command that holds a push beside `main` is refused. From inside this worktree a `git` call on another worktree is refused as well.
- The builders' list: `claude agents --json` read with `jq` in Git Bash. PowerShell 5.1 shows it blank.
- The export at re-proof: the PC's `.venv` holds no `fastapi`. The `docs-build` job runs the same export at the PR's head.
- The look of a page at re-proof: the Browser pane opens the builder's own page by its `file://` address; only its data is missing.
- The `security-review` skill reads the checkout it runs in, so from `main` it shows an empty diff: give its reviewer the PR's two commits by name.
- While a reviewer subagent runs, this session does not switch worktrees: it breaks the reviewer's shell. So it cannot save either: near the size limit it starts no review.
- A reviewer packet says that the ticket's link is for the record only and is not opened; the three of 2026-12-25 kept to it.
- **Ben's browser tabs** (his words in this chat, 2026-12-25): he has the trade page and GM Desk open in the in-app browser, GM Desk signed in, and neither needs a relaunch. A live check uses those two tabs, reloads them only to see a new version, and never signs out. Both were read and touched that day.
- Closeout right after `claude stop` can be refused because the process is still ending. Look at the process id it names; once that is gone, run the same line again.
- No-go dispatches in this lane: #279 (2026-12-23, PR #898), #917, #921, #932 and #936 (2026-12-24), #925 (PR #943) and #935 (PR #951), both merged 2026-12-25; none marked wrong. #945 and #942 (2026-12-25): green and not merged. The trial ends on 2027-01-18; the planner counts it on #746.

### Decided since the last merged state PR

- Ben, 2026-12-24, by button in this chat: PRs #887, #905, #911, #920, #923, #930, #931, #934, #937 and #940 merge, each with its builder closed out. All done; the word stands on each PR.
- Ben, 2026-12-25, by button in this chat: PR #943 merges and its builder is closed out (PR #943 issuecomment-8066828171). Done.
- PR #951 merged on Green alone, 2026-12-25, as `37112b6` (PR #951 issuecomment-8067300613); its builder is closed out.
- Ben, 2026-12-24, by button in this chat: #925's builder starts past the heavy hold (#925 issuecomment-8043696713); a full link stands beside everything named to him (dotclaude PR 23, merged).
- Ben, 2026-12-24, by button in this chat: the trade page gets a link to GM Desk now (#869 issuecomment-8039790234); GM Desk becomes the front page now, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the team page's sentence says "Salaries" (#927 issuecomment-8042832310).
- Ben, 2026-12-24, by button in the planner's chat: the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- Ben, 2026-12-25, in the planner's chat: the trade page is named "GM Desk: Trade-Bud" (#944 issuecomment-8066708740); the go for #485 (#485 issuecomment-8066776413); three answers on the commissioners' page (#868 issuecomment-8066928749).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
