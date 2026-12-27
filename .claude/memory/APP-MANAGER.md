# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-27, 12:33 UTC, by session `0b4438db-ba77-4ecd-9f47-1b46fbbf8709`, a save between preps: at work, not prepared. Ben typed `session-dispatch` in this chat on 2026-12-27. It has not compacted since its clear. No background command is running. `main`'s `tests` run at `5be7140` is green, `storage-pg` included. Worktrees of this lane: `a788-review`, `a868-choices` and the state worktree.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **#868 brief 1c** (medium, heavy; Ben's go, issuecomment-8069683894): PR #1043. The two review passes at `c53390f` found two blocking defects, F1 and F2 (PR #1043 issuecomment-8120205937); a fresh `a868-choices` works the round (#868 issuecomment-8120237158). **Next, when it reports:** a fresh reviewer re-checks F1 and F2 at the new head with the first packet, the findings and the answers; then the re-proof; then Ben's merge word and the closeout by one button, which also asks him to look at the live page signed in. After the merge, dff-planner is told that its `CLAUDE.md` sentence is due (issuecomment-8100306185). On `main` by 2027-01-24.
2. **#788**, PR #901: a fresh `a788-review` takes `main` in and writes the planner's words per list, on Ben's answer to #1040 (issuecomment-8120308642). dff-planner is asked whether the menu link goes in with this push (PR #901 issuecomment-8120385223). **Next, when it reports:** read that the diff against `main` names only the review page's files and lines; the export; a new security read; Green at the new head. It merges together with #789's PR #1036 (etl lane, in its review round), on Ben's word, and `a788-review` is closed out after it (PR #901 issuecomment-8005553481). #1040 (etl lane) follows both and changes one sentence of the page.
3. **#998, the page half:** the backend half is done and live (PR #1011; #998 issuecomment-8096786335). The page half goes after 1c and before #999; ask dff-planner for its brief when 1c is at its merge question.
4. **#999**, the overview page (high, takes in #924): no go yet. dff-planner writes its two briefs in its next session (#868 issuecomment-8100306185).
5. **#868 PR 2**, the retirement of the two old pages (low): only after Ben says that he has looked at 1c live.
6. **#964**, the locked decisions on that page (medium, heavy): Ben's go is given (#964 issuecomment-8069684775). After 1c and #559's PR 2; live by 2027-02-15.
7. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965 (etl lane), which waits until #964 is live.
8. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), each held for Ben's go; then #665; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI.

### Waiting

- **On Ben:** nothing. No entry of this lane is in the owner's queue.
- **On the planner:** the menu link of PR #901; the brief of #998's page half, then the two of #999 (it said on 2026-12-27 that they come in that order). Its words for F4 and F7 stand (PR #1043 issuecomment-8120274623).
- **On the other lanes:** the review round of PR #1036 (dff-etl-manager), which merges with PR #901.

### In flight

- `a868-choices` (#868 brief 1c, the review round; medium, heavy), session `1b40bfdf-5aa4-4e2d-a24e-25bc75961044`, branch `worktree-a868-choices`, dispatched 2026-12-27 with `-NoSetup`. PR #1043 at `c53390f`, not Green: F1 and F2 are open. The first builder, session `5a00d87c-2358-47e5-8766-53cfe25080d4`, ended on 2026-12-26.
- `a788-review` (#788, medium, not heavy), session `5ffb2f3b-e4fd-4ee2-a5e5-27cc26a21758`, branch `worktree-a788-review`, dispatched 2026-12-27 with `-NoSetup`. PR #901 at `eec3371`, in conflict with `main` until its push.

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
- **Planner's label:** `waits:planner` exists since 2026-12-26; it goes on the ticket when the lane stands still for the planner.
- **Text of an outsider:** #875 issuecomment-8069037474 is an advertisement for a bot host, by a login that is not Ben's. Nothing is done with it; Ben was told on 2026-12-26.
- **With the next `pbi/` change:** the leftover Q&A entry of the dropped column `adp` in `cultures/en-US.tmdl` goes too, once PR #1037 (etl lane) has merged. It breaks nothing.
- **A builder's settings deny `gh api`:** a brief names a comment by its opening words, read with `gh pr view` or `gh issue view` and `--comments`.
- **Closeout:** `git fetch origin`, stop the idle session by its short id, wait until its process is gone, the dry run, the apply, then `claude rm`. A builder of an earlier session is closed out on Ben's direct word, so the merge question asks for both.
- **Dispatch:** the ticket's text and comments again, then the dry run. A builder is told to open its PR without `--draft`. A bot ticket's proof is CI's `bot-tests`: this PC has no `discord`. A builder can't run `python -c` or a script of its own in `builder-state/`; a read of the tables goes in a test.
- **This file:** enter its worktree first, copy the text in from the scratchpad, and push in a call of its own that does not name `main`.
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986. None marked wrong.

### Decided since the last merged state PR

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
