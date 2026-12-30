# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-30, 15:57 UTC, by session `bd0f44f8-d827-4ecc-990c-0f454c342deb`, at work, not prepared. Ben typed `session-dispatch` in this chat on 2026-12-30, and the word carries over the reset by dff-planner of 15:45 UTC. It has not compacted since its clear. **Open to Ben in this chat, by button: the merge word for PR #1189, then PR #1186.** One terminal tab runs: the local preview of PR #1186 on port 8510, closed before that builder's closeout. No subagent and no background command is running. The accuracy pass was last made on 2026-12-29 at 15:11 UTC. Worktrees of this lane: the state worktree and those of the three builders. The block's budget is 300 lines and 18,000 bytes.

**At the start:** read this block first. An ADR and the plugin's `references/dispatch.md` are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#1187 (low), the link "← All leagues" gets its new address: PR #1189 at `a3b7add` is Green, reviewed with no finding** (PR #1189 issuecomment-8226480155). It waits for Ben's merge word and merges first: each click ends on a 404 until then. After it: the closeout of `a1187-portal-address`, the link followed there and back on the live site, written on #1187 and #1154, and both closed.
2. **#1164, the local preview's role switch (medium): PR #1186 at `1ba9470` is Green** (PR #1186 issuecomment-8226494004), and a trial merge with PR #1189 has no conflict. It waits for the same word and merges second, once `main`'s tests are green after the first. Then the closeout of `a1164-preview-roles`. #1164 stays open until Ben has used the switch once.
3. **#1107, the page per team (high): PR 2 of 3, the roster as one table, is PR #1184.** The review at `259e101` upheld two blocking findings, F1 (counts of pinned rows) and F2 (OL, ST and Pick in the Position row): PR #1184 issuecomment-8226479559. `a1107-player-table` fixes both and answers once. Then: a fresh reviewer re-checks F1 and F2 alone; once #1189 and #1186 are on `main`, the builder takes `main` in, which also means changing `test_what_a_page_saves_stays_across_a_change_of_person` to the table; the full re-proof at the last head with the list of roles; the local preview for Ben, in which he clicks two player links, one a name with a period, then his merge word. The preview needs the branch's own `contracts.json` and `overview.json` (the recipe: #999 issuecomment-8186958132). PR 3, on brief 3, keeps its go and comes after PR 2.
4. **#1188, the activity in units on the front page (medium, heavy),** has Ben's go (its issuecomment-8226016411). It comes after PR 3 of #1107 and before #1139, once dff-planner has read the brief against `main` and moved it to Ready (#884 issuecomment-8226020754).
5. **After it, no go yet:** #1139, the front page's three settings (low), after a last read of its brief by the planner; then #1108, Trade-Bud as a page of GM Desk (medium); then #1176, the contracts still to set in Fantrax on the Contracts page (medium, heavy), live by 2027-02-28 and ahead of any of these if January runs short; then #1112, the Calendar page (medium), which also waits for #1111 (etl lane). #1178, browser runs take the heavy place themselves (low), is not to be built until dff-planner has read it again.
6. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane, and #1169), each held for Ben's go; then #665, which #1025 blocks; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after the talk #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI and lifts his hold.

### Waiting

- **On Ben:** the merge word for PR #1189 at `a3b7add` and PR #1186 at `1ba9470`, asked by button in this chat.
- **On the planner:** the place of each how-to note (#884 issuecomment-8224348191), partly in its PR #1190; the last read of the briefs of #1188 and #1139; the word on #1178.
- **On the etl lane:** #1111, before #1112 of this lane.

### In flight

- **`a1107-player-table`** (#1107 PR 2, medium, heavy), session `0de69b70-72a9-4b6f-9412-7d43cd40524c`, short id `0de69b70`, at work on F1 and F2 of PR #1184; it stood at 212K tokens when they were sent.
- **`a1164-preview-roles`** (#1164, medium, heavy), session `f7073885-509f-4213-a585-56c172d86a22`, short id `f7073885`, done; PR #1186 at `1ba9470`, waits for Ben's word.
- **`a1187-portal-address`** (#1187, low, not heavy), session `658ec26b-d3c0-4bcc-aff9-b73f2d0ebdbc`, short id `658ec26b`, done; PR #1189 at `a3b7add`, waits for Ben's word.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Before any heavy start on 2026-12-30:** another project asks for the first heavy place that comes free, for one build with a slow measuring run (#1107 issuecomment-8226144309). No fresh heavy builder of this lane before that run has ended or the day is over; if this lane has to go first, one line to the planner that asked.
- **Before a dispatch, a re-proof or a merge:** this lane's how-to notes are on #884 (issuecomment-8224348191) until dff-planner has placed them.
- **By 2027-01-18, the no-go dispatches of this lane, for the planner's count on #746:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058), #1082, #1126, #966, #1154. None marked wrong. #1155 had Ben's word, so it does not count.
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
