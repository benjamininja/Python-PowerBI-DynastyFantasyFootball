# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-30, 14:12 UTC, by session `054b54ab-1b15-4eb8-bbdd-dedcd4d86b6e`, **prepared**, at about 290K tokens. Ben typed `session-dispatch` in this chat on 2026-12-30, after the clear. It has not compacted since its clear. No question to Ben is open in the chat, and no background command or subagent is running. The accuracy pass was last made on 2026-12-29 at 15:11 UTC; since then #1154, #1107 and #1155 were read again. Worktrees of this lane: the state worktree and the builder's. Current block: 96 lines, about 16501 bytes; the read list with it about 46178 bytes.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#1154, the link "← All leagues": live as `f16f73e` (PR #1158), but the portal it opens answers 404 since 2026-12-30** and the partner's repository is not visible any more (#1154 issuecomment-8220758754). Ben keeps the link and asks the partner (#1154 issuecomment-8220894959). #1154 is reopened and held for one look, with no builder (issuecomment-8220961059). **On 2026-12-31 look at the portal again:** if it is back, follow the link there and back, write it on #1154 and close it; if it is still gone, write that there and tell dff-planner, who asks Ben.
2. **#1107, the page per team (high): PR 2 of 3, the roster as one table, is with its second builder** `a1107-player-table` (medium, heavy) since 2026-12-30, 14:10 UTC (the first saved at 300K: #1107 issuecomment-8223498224), on Ben's go (#1107 issuecomment-8222733994) and the rewritten brief 2 (issuecomment-8186702043). When its PR is green: two review passes (the ticket is high), the re-proof with a `git diff` that shows `writeChoice` and `writeShared` unchanged, the local preview for Ben, in which he clicks two player links, one a name with a period, then his merge word. PR 3, on brief 3, keeps its go and comes after PR 2.
3. **#1164, the local preview's role switch (medium, heavy): to dispatch as soon as a heavy place is free.** Its card is in Ready, and Ben's go is given, beside PR 2 of #1107 (#1164 issuecomment-8223459862). The brief is the body. A dry run on 2026-12-30 passed but for the heavy hold (`a1107-player-table` and the dugout builder `a394-weak-spots`). Name `a1164-preview-roles`, `-Heavy`, `-Ticket 1164`. The PR says `Refs #1164`, since Ben's own use of the switch closes it; whichever of the two PRs merges second takes `main` in (one README).
4. **After #1107, no go yet:** #1139, the front page's three settings (low); then #1108, Trade-Bud as a page of GM Desk (medium), where the percentage is counted from the smaller side by Ben's answer (#1108 issuecomment-8189051832); then #1112, the Calendar page (medium), which also waits for #1111 (etl lane).
5. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), each held for Ben's go; then #665, which #1025 blocks; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after the talk #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI and lifts his hold.

### Waiting

- **On Ben:** no question of this lane. He asks the partner about the portal (#1154).
- **On the planner:** before #1139's turn a last read of its brief.
- **On the etl lane:** #1111, before #1112 of this lane.
- **`main`** stands at `1354c6a` (another lane's merge); its `tests` run 52766791984 was in progress. The site's last change is `2d22f53` (PR #1167, this lane). Its `tests` run 52764178017 is green.

### In flight

- **`a1107-player-table`** (#1107 PR 2, medium, heavy), session `007b3853-41c6-4029-bb96-7d8e954b3d68`, short id `007b3853`, on `worktree-a1107-player-table` from `21eb02a`; no PR yet. If it saves at 300K too, a fresh one goes on in the same way (`-NoSetup`).
- No background command, terminal tab or subagent of this session is running.
- **Closed out on 2026-12-30:** `a1155-signin-messages` (PR #1167), `a1154-portal-link` (PR #1158) and `a1107-team-panel` (PR #1160, two builders one after the other).
- **Closed out on 2026-12-29:** `a966-moves-table-only` (PR #1151 issuecomment-8190113678), `a1126-desk-states` and `a1143-signin-research` (its read: #1143 issuecomment-8189579139).

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025` (was dff-builder-manager; no general lane since 2026-12-26, PR #1009): the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line. A file or ticket with no lane goes to dff-planner.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **The browser tests on this PC:** a folder that an app session makes under `%LOCALAPPDATA%` is the app's private copy, which a builder does not see (#964 issuecomment-8149370134). An install a builder needs runs in the terminal panel, on Ben's word.
- **Roles looked at:** a page PR's re-proof lists each role looked at in the local preview, and the merge question names the roles for Ben to try (Ben's rule of 2026-12-30, #1164 issuecomment-8223459862); it lands in `mouserat_trade-bud/CLAUDE.md` and `GOAL-RUN-MERGE.md`.
- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). A wait for `main`'s run is one background `gh run watch <id> --exit-status`; `storage-pg` took up to 20 minutes on 2026-12-27. The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- The merge rules stand in `GOAL-RUN-MERGE.md`, read right before a merge.
- **Board 2** (`python <central checkout>/tools/board.py status benjamininja 2 <issue url> [--to "In Progress"]`): the planner keeps its Ready column since 2026-12-27. Read the card before a dispatch, move it at the dispatch. An answer `not on board 2` was wrong twice on 2026-12-29: read it a second time.
- **The heavy slot and the memory floor:** at a hold, one background command that ends when the holding builder is idle and the memory is over the floor on two looks; the idle notice of a message can be an old one. A dry run that passes says `an apply run would pass`.
- **The preview of a page whose figures are not live yet:** the recipe is #999 issuecomment-8186958132; for `contracts.json` the same with `routers.contracts`. It runs in a terminal tab, which outlives a reset. Sign out and sign in there to choose any team or role (#1164). Look at the drawn table too: neither review pass saw F1 of PR #1136 by reading.
- **The Contracts page on live figures without a sign-in:** `preview.py`'s window is always open; for the look of 2026-12-28 its fake was given `windows("passed")` from outside, and no file changed. `app.choice_windows` refuses the look-only login.
- **A signed-in live check** of the app was not possible on 2026-12-26: the pane's trade page tab holds no session. Ben may look at `contracts.html` himself and name changes.
- **Planner's label:** `waits:planner` exists since 2026-12-26; it goes on the ticket when the lane stands still for the planner.
- **Text of an outsider:** #875 issuecomment-8069037474 is an advertisement for a bot host, by a login that is not Ben's. Nothing is done with it; Ben was told on 2026-12-26.
- **With the next `pbi/` change:** the leftover Q&A entry of the dropped column `adp` in `cultures/en-US.tmdl` goes too, since PR #1037 (etl lane) has merged. It breaks nothing.
- **A builder's settings deny `gh api`:** a brief names a comment by its opening words, read with `gh pr view` or `gh issue view` and `--comments`.
- **Closeout:** `git fetch origin`, stop the idle session by its short id, wait until its process is gone, the dry run, the apply, then `claude rm`. A builder of an earlier session is closed out on Ben's direct word, so the merge question asks for both.
- **The heavy slot** can be taken between a free dry run and the start (2026-12-28): the wait asks for two free looks 20 seconds apart, and the start is the first call after it.
- **Dispatch:** the weekly usage is read first since tools PR #591. Since tools PR #539 `dispatch.ps1` takes `-Ticket <n>`, which checks who wrote the ticket's body; this lane passes it each time. Read the ticket's text and comments again right before the dry run. A builder is told to open its PR without `--draft`. A bot ticket's proof is CI's `bot-tests`: this PC has no `discord`. A builder can't run `python -c` or a script of its own in `builder-state/`; a read of the tables goes in a test.
- **This file:** enter its worktree first, copy the text in from the scratchpad, and push in a call of its own that does not name `main`.
- **A `cd` into a builder's worktree moves this session there,** and that folder can't be closed out until it leaves; use absolute paths. Git calls on another worktree are refused while the session is in the state worktree.
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058), #1082, #1126, #966, #1154. None marked wrong. #1155 had Ben's word, so it does not count.

### Decided since the last merged state PR

- Ben, 2026-12-30, by button in dff-planner's chat: his go for the rewritten brief 2 of #1107 (#1107 issuecomment-8222733994).
- Ben, 2026-12-30, by the pane: his word for the merge and closeout of PR #1167 at `6622550` (PR #1167 issuecomment-8223065228), done, live as `2d22f53`; #1155 is closed (issuecomment-8223133824).
- Ben, 2026-12-30, in this chat: the player list becomes one table that the reader sorts and filters by position, no cards (#1107 issuecomment-8222240499); testing as any owner or as a commissioner becomes the standard (#1164).
- Ben, 2026-12-30, by button in this chat: his word for the merge and closeout of PR #1160 at `e4922b8` (PR #1160 issuecomment-8222271471), done, as `3cc0080`.
- Ben, 2026-12-30, by the pane: the link "← All leagues" stays while the portal is down; he asks the partner, and it is looked at again on 2026-12-31 (#1154 issuecomment-8220894959).
- Ben, 2026-12-30, by the pane: his word for the merge and closeout of PR #1158 at `0ffdf11` (PR #1158 issuecomment-8220684461), done, live as `f16f73e`.
- Ben, 2026-12-29: GM Desk gets a way back to the portal (#1154, with his words), "← All leagues" at the top left above the logo (#1154 issuecomment-8190499754).
- Ben, 2026-12-29, by the pane: the three sign-in messages are changed in one small ticket, #1155, and #1143 is closed (#1143 issuecomment-8190499054).
- Ben, 2026-12-29, by the pane: the percentage of a trade is counted from the smaller side (#1108 issuecomment-8189051832).
- Ben, 2026-12-29, by the pane: his word for the merge and closeout of PR #1145 at `2cc9174` (PR #1145 issuecomment-8189766101), done, as `bcbd150`; #1126 is closed.
- Ben, 2026-12-29, by the pane: his go for the research on the Discord sign-in (#1143 issuecomment-8188971450); the answer was read in the source session.
- Ben, 2026-12-29, by button in dff-planner's chat: his go for all three PRs of #1107 (#1107 issuecomment-8186806740).
- Ben, 2026-12-29, by the pane: his word for the merge and closeout of PR #1136 at `b686297` (PR #1136 issuecomment-8187099835), done, live as `a582336`; #999 is closed (#999 issuecomment-8187155430).
- Ben, 2026-12-29, by the pane: the live Contracts page shows the published decisions; #964 is closed (#964 issuecomment-8186987175).
- Ben, 2026-12-28, by the pane: he has seen the pages, and his word for the merge and closeout of PR #1123 at `f7f846d` (PR #1123 issuecomment-8165049921), done, live as `d79ec55`.
- Ben, 2026-12-28, by the pane: his go for #1065 with the words of the four buttons (#1065 issuecomment-8159297793), and for #999 PR 2 after it (#999 issuecomment-8159298491).
- Ben, 2026-12-28: his word for the merge and closeout of PR #1097 at `7708773` (PR #1097 issuecomment-8150988455), done, live as `9f04f01` (#964 issuecomment-8151078375).
- Ben, 2026-12-28: #964 is finished with cards first, and the one table comes after it (#964 issuecomment-8149484861).
- Ben, 2026-12-27, three answers on #964: next season's cap room takes off the kept players of every team; a team's line names every group that is not zero; the Minor to 1st card shows the published label with a note (#964 issuecomment-8127086178).
- Ben, 2026-12-27: his word for the merge and closeout of PR #1077 at `75b3a19` (issuecomment-8125675429), done, live as `2f78bc7` (#999 issuecomment-8125718878).
- Ben, 2026-12-27: his word for the merge and closeout of PR #1068 at `d3adea4` (issuecomment-8124552552), done, live as `0a5f036`; #868 is closed (issuecomment-8124813119).
- Ben, 2026-12-27: his word for the merge and closeout of PR #1061 (issuecomment-8123327395), done, live as `f096313` (issuecomment-8123925808); of PR #1066 at `9130ef4` (issuecomment-8123602087), merged as `7bcd6d3`; yes to the local preview, by the pane (#1059 issuecomment-8122802485); his go for both PRs of #999 (issuecomment-8120730645).
- Ben, 2026-12-27: his words for the merge and closeout of PR #1052 (#998, issuecomment-8122144075), done, live as `b786e8a` (#998 issuecomment-8122239808), and of PR #901 (issuecomment-8122040328), done, live as `e0405f8` (#788 issuecomment-8122602917). His override of the heavy hold was for #998's start only.
- Ben, 2026-12-27, by the pane: the live Contracts page is right and the two old pages go (#868 issuecomment-8120860374).
- Ben, 2026-12-27: his word for the merge and closeout of PR #1043 (#868 1c, issuecomment-8120632314); done, live as `325ff96`. The planner, the same day: the menu link goes into PR #901, and PR #1036 merges first (PR #901 issuecomment-8120496695).
- Ben, 2026-12-26: his word for the merge and closeout of PR #1028 (#868 1b-2, issuecomment-8100230431); done. The planner, the same day: every filter but All, and the search, read the whole roster (PR #1028 issuecomment-8099256874).
- Ben, 2026-12-26: #998 is split and its backend half goes ahead of the Contracts page (#998 issuecomment-8095380368); the proposal of a waiting line for the heavy slot is posted for the Tools planner, with no go for a build (tools #472 issuecomment-8094903848).
- Ben, 2026-12-26: his words for the merges and closeouts of PR #989 (#975, issuecomment-8092920357), PR #995 (#868 1a, issuecomment-8094127945), PR #1011 (#998, issuecomment-8096748355) and PR #1014 (#868 1b-1, issuecomment-8097319615). PR #990 (#986) merged on Green as `e56491b`; its one look in Discord goes with #485's, after #875.
- Ben, 2026-12-25: the bot's defensive boards keep the league's position and are ordered by DraftSharks' overall rank (PR #982 issuecomment-8070215440). His word for its merge and closeout: PR #982 issuecomment-8070646003; done.
- Ben, 2026-12-25: the trade page is named "GM Desk: Trade-Bud" (#944 issuecomment-8066708740); three answers on the commissioners' page (#868 issuecomment-8066928749).
- Ben, 2026-12-24: GM Desk is the front page, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`, and `.github/workflows/app-browser.yml`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones of this lane's open tickets (2026-12-28): "An owner sees team, contracts and cap in one place", "Owners and the commissioner act in GM Desk", "Three leagues, one sign-in".
