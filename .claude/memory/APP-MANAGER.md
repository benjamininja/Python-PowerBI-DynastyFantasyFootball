# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-30, 15:39 UTC, by session `6dcb551d-e24f-4b4c-92f5-f7be18847062`, **at work, not prepared**. dff-planner reset it on 2026-12-30 at 14:13 UTC; Ben typed `session-dispatch` in this chat on 2026-12-30, before that reset. It has not compacted since its clear. No question to Ben is open in the chat. The accuracy pass was last made on 2026-12-29 at 15:11 UTC; at this save every ticket under Next was read for its state, and the file was trimmed (#884 issuecomment-8224186530). Worktrees of this lane: the state worktree and those of the three builders.

**At the start:** read this block first. An ADR and the plugin's `references/dispatch.md` are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#1187 (low), the link "← All leagues" gets its new address, `https://dynastydickz.pages.dev/`: with its builder** `a1187-portal-address` since 2026-12-30 (#1187 issuecomment-8225996198), on Ben's words of the same day (#1154 issuecomment-8225726289). It merges before the two PRs below, which take `main` in after it. When it is green: the re-proof with `app-browser` read at the head, Ben's merge word, then the link followed there and back on the live site, written on #1187 and #1154, and both closed.
2. **#1107, the page per team (high): PR 2 of 3, the roster as one table, is PR #1184, with its fourth builder** `a1107-player-table` (medium, heavy) since 2026-12-30 (issuecomment-8225383678), from `e9cb94b`, on Ben's same go (issuecomment-8222733994). It works the list Next of issuecomment-8225120150: a few missing tests, the journey texts, the proof and the PR. When its PR is green: two review passes (the ticket is high), the re-proof with a `git diff` that shows `writeChoice` and `writeShared` unchanged and the list of roles looked at, the local preview for Ben, in which he clicks two player links, one a name with a period, then his merge word. PR 3, on brief 3, keeps its go and comes after PR 2.
3. **#1164, the local preview's role switch (medium, heavy): PR #1186, with its builder** `a1164-preview-roles` since 2026-12-30 (issuecomment-8225383723), on Ben's go (issuecomment-8223459862). The brief is the body. When its PR is green: two review passes if it still has 600 lines or more (654 at `1ba9470`), else one, then the re-proof with the roles looked at, and Ben's merge word. Best on `main` before Ben's look at PR 2 of #1107, which is no condition (issuecomment-8223603404). The PR says `Refs #1164`, since Ben's own use of the switch closes it; whichever of the two PRs merges second takes `main` in (one README).
4. **After #1107, no go yet:** #1139, the front page's three settings (low), after a last read of its brief by the planner; then #1108, Trade-Bud as a page of GM Desk (medium); then #1112, the Calendar page (medium), which also waits for #1111 (etl lane); and #1176, the contracts still to set in Fantrax on the Contracts page (medium, heavy), live by 2027-02-28, whose brief comes first.
5. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane, and #1169), each held for Ben's go; then #665, which #1025 blocks; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after the talk #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI and lifts his hold.

### Waiting

- **On Ben:** nothing now.
- **On the planner:** the place of each how-to note (#884 issuecomment-8224348191); the last read of #1139's brief; the brief of #1176.
- **On the etl lane:** #1111, before #1112 of this lane.

### In flight

- **`a1107-player-table`** (#1107 PR 2, medium, heavy), session `0de69b70-72a9-4b6f-9412-7d43cd40524c`, short id `0de69b70`; PR #1184 at `259e101`, not reported green yet.
- **`a1164-preview-roles`** (#1164, medium, heavy), session `f7073885-509f-4213-a585-56c172d86a22`, short id `f7073885`; PR #1186 at `1ba9470`, not reported green yet.
- **`a1187-portal-address`** (#1187, low, not heavy), session `658ec26b-d3c0-4bcc-aff9-b73f2d0ebdbc`, short id `658ec26b`, from `0960bcb`; no PR yet.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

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
