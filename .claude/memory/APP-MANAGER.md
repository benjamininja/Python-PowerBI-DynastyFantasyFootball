# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-30, 17:00 UTC, by session `baca504a-12c3-4e45-a6a0-ee40f12d2483`, at work, **not prepared**. dff-planner (`local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`) reset this chat on 2026-12-30 at about 16:50 UTC, from the save at `51feb4b`, and Ben's `session-dispatch` word, typed in this chat on 2026-12-30, carried over. It has not compacted since its clear. No question to Ben waits in a pop-up, and no background command, terminal tab or subagent is running. The accuracy pass was last made on 2026-12-29 at 15:11 UTC. Worktrees of this lane: the state worktree and that of `a1107-team-page`. The block has about 48 lines and 6,000 bytes, budget 300 and 18,000; the read list about 47,000 bytes with this block.

**At the start:** read this block first. An ADR and the plugin's `references/dispatch.md` are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **A look at the live Contracts page, signed in,** is due after PR #1184: in Ben's own open tab (the rule in `GOAL-RUN-MERGE.md`). Checked without a sign-in on 2026-12-30: `contracts.html`, `contracts.js`, `desk.js` and `app.js` on the site equal `main` at `d5da67a`, and every player in the published `contracts.json` has `seasons`, a roster slot and a position of the list. The two GM Desk tabs in the app's browser pane are signed out, so the look waits for Ben's sign-in there. If PR 3 is merged first, the look is made at that page instead.
2. **#1107, PR 3 of 3, on brief 3, is in work:** `a1107-team-page`, its second builder. Brief 3 has a point 8 since the first dispatch, F4, F7 and the second half of F6 of PR #1184's review (issuecomment-8227651854): the re-proof checks that they are in the PR. At its PR: the code review, two passes if it has 600 lines or more or by the high ticket, the re-proof with the list of roles (owner of one team, of two, commissioner with no team, commissioner of another league, app admin, guest, visitor), the local preview for Ben with the branch's own `contracts.json` and `overview.json` (the recipe: #999 issuecomment-8186958132, the same for `routers.contracts`), then his merge word as a queue entry through dff-docs-manager. The ticket closes when Ben has seen the page in the preview and the live page was opened once.
3. **#1164, the role switch,** is merged (PR #1186) and stays open until Ben has used the switch once. His answer on PR #1184 does not say if he did. The look at PR 3 asks him to use it, and that closes the ticket.
4. **#1188, the activity in units on the front page (medium, heavy),** has Ben's go (its issuecomment-8226016411). It comes after PR 3 of #1107 and before #1139, once dff-planner has read the brief against `main` and moved it to Ready (#884 issuecomment-8226020754).
5. **After it, no go yet:** #1139, the front page's three settings (low), after a last read of its brief by the planner; then #1108, Trade-Bud as a page of GM Desk (medium); then #1176, the contracts still to set in Fantrax on the Contracts page (medium, heavy), live by 2027-02-28 and ahead of any of these if January runs short; then #1112, the Calendar page (medium), which also waits for #1111 (etl lane). #1178, browser runs take the heavy place themselves (low), is not to be built until dff-planner has read it again.
6. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane, and #1169), each held for Ben's go; then #665, which #1025 blocks; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after the talk #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI and lifts his hold.

### Waiting

- **On Ben:** a sign-in to GM Desk in the app's browser pane, for the look of Next 1, asked in this chat on 2026-12-30. No queue entry of this lane is open; the one for PR #1184 is answered (PR #1184 issuecomment-8227595687), and dff-docs-manager removes it. The go for #1193 (with #1106, etl lane) is dff-planner's own entry.
- **On the planner:** the place of each how-to note (#884 issuecomment-8224348191), partly in its PR #1190; the last read of the briefs of #1188 and #1139; the word on #1178.
- **On the etl lane:** #1111, before #1112 of this lane; #1106, before #1193 (low) of this lane.

### In flight

- **`a1107-team-page`** (#1107 PR 3, medium, heavy), second builder, session `ae257384-4559-47dc-91bd-5d352147b6f6`, short id `ae257384`, on `worktree-a1107-team-page` from `25f0f9e`, no PR yet. Plan: #1107 issuecomment-8227750350; the first builder's state-back, which is its work list: issuecomment-8227895680; the dispatch line: issuecomment-8227942003. The first builder is stopped.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Before a dispatch, a re-proof or a merge:** this lane's how-to notes are on #884 (issuecomment-8224348191) until dff-planner has placed them.
- **By 2027-01-18, the no-go dispatches of this lane, for the planner's count on #746:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058), #1082, #1126, #966, #1154, #1187. None marked wrong. #1155 had Ben's word, so it does not count.
- **With the next `pbi/` change:** the leftover Q&A entry of the dropped column `adp` in `cultures/en-US.tmdl` goes too. It breaks nothing.

### Decided since the last merged state PR

- #1107: Ben's go for all three PRs (issuecomment-8186806740), one table that the reader sorts and filters (issuecomment-8222240499), and his go for the rewritten brief 2 (issuecomment-8222733994), 2026-12-29 and 2026-12-30.
- #1164: the rule and the switch in the preview, and its go (issuecomment-8223459862), 2026-12-30.
- #1154: the link gets the new address (issuecomment-8225726289), 2026-12-30.
- #1176: way A, the Contracts page (the ticket's body), 2026-12-30.
- #1108: the percentage of a trade is counted from the smaller side (issuecomment-8189051832), 2026-12-29.
- #869: only the folder move waits for March 1 (issuecomment-8042829588), 2026-12-24.
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`, and `.github/workflows/app-browser.yml`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep, and saved with the plugin's `scripts/save_state.py`.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones of this lane's open tickets (2026-12-28): "An owner sees team, contracts and cap in one place", "Owners and the commissioner act in GM Desk", "Three leagues, one sign-in".
