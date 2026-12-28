# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-28, 21:32 UTC, by session `92df131d-c6f9-4d74-a342-251a5d186f0e`, **not prepared**, with PR #1123 (#1065) Green and waiting for Ben. dff-planner reset this chat on 2026-12-28; Ben's `session-dispatch` word, typed here the same day, carried over. It has not compacted since its clear. One background command is running, the local preview of PR #1123 on port 8510 (stopped after Ben's look), and no question to Ben is open in the chat. The last accuracy pass was at 13:07 UTC. Worktrees of this lane: the state worktree and `a1065-banner`.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#1065, the banner and one look,** is PR #1123, Green at `f7f846d` (re-proof: PR #1123 issuecomment-8164839491). It waits for Ben's answer to the queue entry (Waiting), which holds his look and the merge word. As planned: one look for Ben **before the merge question**: `preview.py` from the PR's branch, with the front page, Contracts and the review queue. A change he asks for there goes into the same PR. Then his merge word, the merge, the closeout, and one look at the live pages. Ben's go and the words of the four buttons: #1065 issuecomment-8159297793.
2. **#999 PR 2**, the overview as GM Desk's front page: Ben's go is given (#999 issuecomment-8159298491) and the new brief stands in the body, tier high. Dispatched only after #1065's PR is merged, since both change `app.html`. Ben sees it in the local preview before the merge question.
3. **#964, one look by Ben.** The live figures match `fact_rollover_label` row for row: 30 kept, 63 let go, 54 no choice, 44 not applicable (#964 issuecomment-8158901453). Not seen: the live page behind the real sign-in. When Ben's look agrees, or his numbers match the table of the day that the page names: record it, have the entry removed, close #964 and tell dff-etl-manager, since #965 waits for it.
4. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965 (etl lane), which waits until #964 is live.
5. **The next pages, no go yet:** #1107, the page per team (high), and #1108, Trade-Bud as a page of GM Desk (medium), both after #1065 and #999 PR 2; #1112, the Calendar page (medium), after #1108 and #1111 (etl lane). dff-planner writes the briefs of #1107 and #1108 and then asks Ben.
6. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), each held for Ben's go; then #665, which #1025 blocks; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after the talk #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI and lifts his hold.

### Waiting

- **On Ben:** the Decision "GM Desk's new banner: look at the pages in the local preview, then merge PR #1123?" (#1065), sent to dff-docs-manager for the queue on 2026-12-28, 21:30 UTC, with this session's id on its `Session:` line. The entry has the command that starts the preview, if a clear has stopped it.
- **On Ben:** the Action "Look once at the published decisions on the live Contracts page" (#964), in the queue with this session's id on its `Session:` line (read 2026-12-28, 20:30 UTC).
- **On the planner:** the briefs of #1107 and #1108, once #1065 and then #999 PR 2 are on `main`.
- **On the etl lane:** #1057, the live test of the review queue page. dff-etl-manager posts the counts of the next Daily Run there ("applied again 36" expected, issuecomment-8126401616), and dff-planner closes it. #965 comes after #964 is live, and #966 of this lane after #965.
- **To tell the planner with the merge of PR #1123:** #1126 (`tier:unset`), the two advisory findings outside #1065's brief: the banner when the session could not be read, and texts in `CLAUDE.md`, `personas.md` and `context.md`.
- **`main`** stands at `09de737` (PR #1118, docs lane), its `tests` run 52381683149 green (read 2026-12-28, 21:00 UTC).

### In flight

- **`a1065-banner`**, session `6f1852dc-1656-41ab-bd87-e088bf2953eb` (short id `6f1852dc`), on #1065: medium, heavy, started 2026-12-28, 20:36 UTC, on the branch of the first builder at `b5083a5` (#1065 issuecomment-8163551535). The first one (`89500fd8`) saved at 300K tokens and is stopped; its state-back is #1065 issuecomment-8163429398. PR #1123 was green at `79ca08f`; both review passes found nothing that blocks (PR #1123 issuecomment-8164261639), and F1, F2, F4 and F5 are fixed at `f7f846d` (issuecomment-8164488015). The builder is idle, kept for a change Ben may ask. CI's `docs-build` ran the export and wrote `desk.js`, `desk.css` and `logo.webp`. The manager has seen the four pages in the preview at that head. While this work is open, this lane starts nothing on the files of its brief. For Ben at the preview: two status colors in the script of `trade.html` stay old pink and grey, since the brief allows no change to that script; and the `?` buttons on Contracts are large circles, by the 44 pixels rule.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025` (was dff-builder-manager; no general lane since 2026-12-26, PR #1009): the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line. A file or ticket with no lane goes to dff-planner.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **The browser tests on this PC:** a folder that an app session makes under `%LOCALAPPDATA%` is the app's private copy, which a builder does not see (#964 issuecomment-8149370134). An install a builder needs runs in the terminal panel, on Ben's word.
- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). A wait for `main`'s run is one background `gh run watch <id> --exit-status`; `storage-pg` took up to 20 minutes on 2026-12-27. The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- The merge rules stand in `GOAL-RUN-MERGE.md`, read right before a merge.
- **Board 2** (`python <central checkout>/tools/board.py status benjamininja 2 <issue url> [--to "In Progress"]`): the planner keeps its Ready column since 2026-12-27. Read the card before a dispatch, move it at the dispatch.
- **The heavy slot and the memory floor:** at a hold, one background command that ends when the holding builder is idle and the memory is over the floor on two looks; the idle notice of a message can be an old one. A dry run that passes says `an apply run would pass`.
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
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058), #1082. None marked wrong.

### Decided since the last merged state PR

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
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
