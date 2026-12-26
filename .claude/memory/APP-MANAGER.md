# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-26, 17:18 UTC, by session `a91fd55d-da1f-40a4-ac18-d3988be2745b`, **prepared for a clear,** on Ben's word. dff-planner reset this chat on 2026-12-26 from `19ad333`; Ben typed `session-dispatch` in this chat on 2026-12-26 and that word carried over. The last accuracy pass was made on 2026-12-25 at 16:22 UTC; at this save every ticket the file names was read again for its live state. It has not compacted since its clear. No background command is running. Current block: 61 lines, about 8,920 bytes; the read list: about 51,600 bytes, with the owner's queue at 11,968. Worktrees of this lane: `a788-review`, `a868-filters` and the state worktree.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#998:** the backend half is done: merged, live and closed out (PR #1011, `7880c5a`; the live check: #998 issuecomment-8096786335). The page half waits for #868's 1b-1, 1b-2 and 1c, and goes before #999; its brief comes when 1c is near its merge.
2. **#868, the Contracts page** (five PRs): the final briefs and their tiers are the planner's, #868 issuecomment-8093024527, on Ben's go (#868 issuecomment-8069683894). 1a (PR #995) and 1b-1 (PR #1014, `f61ae4c`) are done and live (#868 issuecomment-8097545566). **1b-2 is PR #1028**, builder `a868-filters` (dispatch: #868 issuecomment-8098552118), still at work at this save. **Next: at its message, or if it is idle at the start, the review (medium, so high effort; 884 lines at `8d88d6e`, so two passes, started together), the re-proof, then Ben's merge word and the closeout by one button.** Then **1c** (medium, heavy), after 1b-2 has merged; its working lines are those of the 1b-2 dispatch; all on `main` by 2027-01-24. Then **2** (low), only after Ben says that he has looked at 1c live.
3. **#964**, the locked decisions on that page (medium, heavy): Ben's go is given (#964 issuecomment-8069684775). After #868's PR 1 and #559's PR 2; live by 2027-02-15.
4. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965 (etl lane), which waits until #964 is live.
5. **#788**, PR #901 at `eec3371`: both reviews are closed (issuecomment-8005606926, issuecomment-8033896415). It conflicts with `main`. When #789 (etl lane) is near, it takes `main` in once; then the export, a new security read and Green at the new head. The two merge together, on Ben's word, and `a788-review` is closed out after it (PR #901 issuecomment-8005553481).
6. **#999**, the overview page (high, takes in #924): no go yet; the planner writes its briefs after #868's 1b-2 is merged.
7. **#682** stays open for Ben's smoke test of a save on the choices page, in the first open window: the re-sign window of season 2027-2028 (#913 issuecomment-8042820447).
8. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), the page halves the planner split off on 2026-12-26, each held for Ben's go (#663 issuecomment-8098447924); then #665; #907 stays undispatched until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). #485 is merged (PR #982, `2a9ad56`) and stays open for one look in Discord after #875 (#485 issuecomment-8070843223). Power BI is #624 alone, held until Ben next opens it; PR #563 is closed unmerged on his answer (PR #563 issuecomment-8093348751).

### Waiting

- **On Ben:** nothing now. The live Contracts page was not looked at with a real sign-in; his look is asked at 1c.
- **On the planner:** the overview page in the grill of #960, and the documents that still name the old address of the trade page (PR #957 issuecomment-8068463641).
- **On the other lanes:** nothing. The `nflverse` Chain that was held on 2026-12-25 is dff-etl-manager's.

### In flight

- `a868-filters` (#868 brief 1b-2, medium, heavy), session `a7492300-1477-4c08-a940-091afb1b211a`, dispatched 2026-12-26 from `45b6c50`, at work. PR #1028 is open at `8d88d6e`; it waits for the builder's message.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, ended; branch `worktree-a788-review` at `eec3371`, pushed. State-back on #788.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025` (was dff-builder-manager; no general lane since 2026-12-26, PR #1009): the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line. A file or ticket with no lane goes to dff-planner.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- The merge rules stand in `GOAL-RUN-MERGE.md`, read right before a merge.
- **The heavy slot:** at a hold, one background command that ends when the holding builder is idle for two looks 30 seconds apart; the idle notice of a message can be an old one. A dry run that passes says `an apply run would pass`.
- **A signed-in live check** of the app was not possible on 2026-12-26: the pane's trade page tab holds no session. Ben may look at `contracts.html` himself and name changes.
- **Not a fault:** once Ben has started the step of PR #1018 (etl), about 17 future picks show under other teams on the trade page.
- **Planner's label:** `waits:planner` exists since 2026-12-26; it goes on the ticket when the lane stands still for the planner.
- **Closeout:** `git fetch origin`, stop the idle session by its short id, wait until its process is gone, the dry run, the apply, then `claude rm`. A builder of an earlier session is closed out on Ben's direct word, so the merge question asks for both.
- **Dispatch:** the ticket's text and comments again, then the dry run. A builder is told to open its PR without `--draft`. A bot ticket's proof is CI's `bot-tests`: this PC has no `discord`. A builder can't run `python -c` or a script of its own in `builder-state/`; a read of the tables goes in a test.
- **This file:** enter its worktree first, copy the text in from the scratchpad, and push in a call of its own that does not name `main`.
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986. None marked wrong.

### Decided since the last merged state PR

- Ben, 2026-12-26: #998 is split and its backend half goes ahead of the Contracts page (#998 issuecomment-8095380368); the proposal of a waiting line for the heavy slot is posted for the Tools planner, with no go for a build (tools #472 issuecomment-8094903848).
- Ben, 2026-12-26: his words for the merges and closeouts of PR #989 (#975, issuecomment-8092920357), PR #995 (#868 1a, issuecomment-8094127945), PR #1011 (#998, issuecomment-8096748355) and PR #1014 (#868 1b-1, issuecomment-8097319615). PR #990 (#986) merged on Green as `e56491b`; its one look in Discord goes with #485's, after #875.
- Ben, 2026-12-25: the bot's defensive boards keep the league's position and are ordered by DraftSharks' overall rank (PR #982 issuecomment-8070215440). His word for its merge and closeout: PR #982 issuecomment-8070646003; done.
- Ben, 2026-12-25: the trade page is named "GM Desk: Trade-Bud" (#944 issuecomment-8066708740); three answers on the commissioners' page (#868 issuecomment-8066928749); #924 is held for #960.
- Ben, 2026-12-24: GM Desk is the front page, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`, and `.github/workflows/app-browser.yml`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
