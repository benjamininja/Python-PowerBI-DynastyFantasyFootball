# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-27, 17:49 UTC, by session `071a5970-e8dc-46c6-9132-06806ba91e85`, **at work, not prepared.** Ben typed `session-dispatch` in this chat on 2026-12-27, after the clear. It has not compacted since its clear. The preview of `main` runs in this chat's terminal panel (tab GM Desk preview, port 8510); if it has stopped, Ben's queue entry holds the command. Worktrees of this lane: `a1082-one-season` and the state worktree.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **PR #1086** (#1082, low) is Green at `1994512`, reviewed, no blocking finding (PR #1086 issuecomment-8125982704). It merges on Green once `main`'s `tests` at `98b9833` or newer are green, then the closeout.
   **#964**, the locked decisions on the Contracts page (medium, heavy; Ben's go #868 issuecomment-8069683894; live by 2027-02-15), goes before #999's PR 2, by dff-planner. PR #1062 has merged. Before the dispatch: the open blocker #559 is off the ticket (asked of dff-planner), and the heavy slot is free. Name `a964-decisions`, `-Tier medium -Ticket 964 -Heavy`; the brief is the ticket's body. The dispatch line goes on #964 first; its card goes to In Progress. It ends when the live page shows the counts of the day's `fact_rollover_label`, whose first rows come with the next Daily Run.
   **#999 PR 2**, the overview page (medium, heavy; brief issuecomment-8120591613; Ben's go issuecomment-8120730645), after #964: both change `contracts.html` and `export_static.py` may meet. PR 1 is live and checked (#999 issuecomment-8125718878). Name `a999-overview-page`, `-Tier medium -Ticket 999 -Heavy`, with the facts that PR #1077 is `2f78bc7` and that PR #1068 has merged.
2. **#1065**, Ben's batch of page updates (medium): the preview of #1059 is merged as `7bcd6d3`, closed out and tried from `main` (#1065 issuecomment-8124182346). Ben gives his list in this chat; it goes on the ticket, and dff-planner sorts it. One item stands there already. PR #1068 has merged, so its builder starts when the list is there and dff-planner has set its place beside #999.
3. **#1057**, the live test of the review queue page: Ben has tested it (issuecomment-8125351319, read only in part). After the next Daily Run has applied the decisions, this lane posts the counts per list on #1057, with no name; that comment says what the run should do. #1079, the fix he found, is the etl lane's.
4. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965 (etl lane), which waits until #964 is live.
5. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), each held for Ben's go; then #665; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI.

### Waiting

- **On Ben:** his list for #1065 (entry "Look through GM Desk in the preview and give Claude the list of changes" in his queue, `Session:` `7a60311c-3a73-4055-8a58-1497a2ea0c96`, the id from before the clear). His first line in this chat was not the start line, so the queue pane did not move the role: he was given `/owner role manager state/dff-app-manager` to type.
- **On the planner:** the open blocker #559 to come off #964 (asked 2026-12-27). Its `CLAUDE.md` sentence on the second exception comes in its own text PR (#868 issuecomment-8120667792).
- **On the other lanes:** nothing. `main` stands at `98b9833` (PR #1062, etl lane), its `tests` run going at this save.
- **Background:** two commands of this session: one waits until `main`'s `tests` after PR #1062 have ended, one until `a293-follow-ups` of dugout-standard-app, which holds the heavy slot, is idle on two looks.

### In flight

- `a1082-one-season` (#1082, low), session `c70d6db0-ec03-4201-8fd9-657265c3fae5`, branch `worktree-a1082-one-season`: idle, PR #1086 at `1994512`.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025` (was dff-builder-manager; no general lane since 2026-12-26, PR #1009): the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line. A file or ticket with no lane goes to dff-planner.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). A wait for `main`'s run is one background `gh run watch <id> --exit-status`; `storage-pg` took up to 20 minutes on 2026-12-27. The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- The merge rules stand in `GOAL-RUN-MERGE.md`, read right before a merge.
- **Board 2** (`python <central checkout>/tools/board.py status benjamininja 2 <issue url> [--to "In Progress"]`): the planner keeps its Ready column since 2026-12-27. Read the card before a dispatch, move it at the dispatch.
- **The heavy slot:** at a hold, one background command that ends when the holding builder is idle for two looks 30 seconds apart; the idle notice of a message can be an old one. A dry run that passes says `an apply run would pass`.
- **A signed-in live check** of the app was not possible on 2026-12-26: the pane's trade page tab holds no session. Ben may look at `contracts.html` himself and name changes.
- **Planner's label:** `waits:planner` exists since 2026-12-26; it goes on the ticket when the lane stands still for the planner.
- **Text of an outsider:** #875 issuecomment-8069037474 is an advertisement for a bot host, by a login that is not Ben's. Nothing is done with it; Ben was told on 2026-12-26.
- **With the next `pbi/` change:** the leftover Q&A entry of the dropped column `adp` in `cultures/en-US.tmdl` goes too, since PR #1037 (etl lane) has merged. It breaks nothing.
- **A builder's settings deny `gh api`:** a brief names a comment by its opening words, read with `gh pr view` or `gh issue view` and `--comments`.
- **Closeout:** `git fetch origin`, stop the idle session by its short id, wait until its process is gone, the dry run, the apply, then `claude rm`. A builder of an earlier session is closed out on Ben's direct word, so the merge question asks for both.
- **Dispatch:** since tools PR #539 `dispatch.ps1` takes `-Ticket <n>`, which checks who wrote the ticket's body; this lane passes it each time. the ticket's text and comments again, then the dry run. A builder is told to open its PR without `--draft`. A bot ticket's proof is CI's `bot-tests`: this PC has no `discord`. A builder can't run `python -c` or a script of its own in `builder-state/`; a read of the tables goes in a test.
- **This file:** enter its worktree first, copy the text in from the scratchpad, and push in a call of its own that does not name `main`.
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058), #1082. None marked wrong.

### Decided since the last merged state PR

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
