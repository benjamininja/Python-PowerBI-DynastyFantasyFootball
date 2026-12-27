# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-27, 14:56 UTC, by session `1461edcf-48f4-4c8b-a55d-1c7f516d54ce`, **prepared for a clear,** at the size alarm (about 300,000 tokens). Ben typed `session-dispatch` in this chat on 2026-12-27, and that word carried over dff-planner's reset of the same day. It has not compacted since its clear. No background command is running. `main` stands at `1506fd2`; its `tests` run was still going at this save. Current block: 70 lines, about 11,900 bytes. Worktrees of this lane: `a1050-pick-year`, `a1059-preview` and the state worktree.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **PR #1061** (#1050 and #1058, prices for the 2029 picks and the two small rank tables; low, heavy), head `f19c4a0`. The code review is over with no blocking finding (issuecomment-8122758827). Ben gave his word at `fce1b8d` (issuecomment-8123119944); then PR #1063 merged first and `main` was taken in. Read: nothing of the PR changed but one paragraph of a note (issuecomment-8123166319). Next: CI green at `f19c4a0`, and dff-etl-manager's line that `main` is green on PR #1064 (it asked this lane to merge nothing before); a short re-proof; **Ben's word once more by button, at the new head;** the merge, the live page, the closeout of `a1050-pick-year`. Before #394's PR 2 (etl lane).
2. **#1059**, the local preview of GM Desk (medium, not heavy): PR #1066 is open at `2c5f06d`, built by `a1059-preview` on Ben's go (issuecomment-8122802485); its builder has not reported yet. Not reviewed: at its report the code review at high in two passes started at once, since the PR has 949 changed lines. At re-proof the manager runs the server in the builder's worktree and opens the pages. Then **#1065**, Ben's batch of page updates, blocked by it: his list goes there, and dff-planner sorts it.
   **#1057**, Ben's live test of the review queue page: its steps are in his queue. After it, the counts of the next Daily Run go on #1057, with no name.
3. **#868 PR 2**, the retirement of the two old pages (medium, `venv: light`, not heavy): Ben's word is given (#868 issuecomment-8120860374); the brief is #868 issuecomment-8121005411. **Dispatch as `a868-retire` as soon as PR #1064 (#1040, etl lane) has merged:** the dry run passed, and the prompt's four points past the brief are in #868 issuecomment-8123166777. With `-Ticket 868`. **#868's PR 2 and #999's PR 1 run one after the other,** whichever is free first, this one when both are; this lane moves each card to Ready and In Progress itself (#868 issuecomment-8122847753). At re-proof: the export on `main` and on the head, the two `contracts.json` compared, then the two old addresses opened. CI keeps no copy of its export and the PC has no `fastapi`, so for PR #1061 a test that computes both sides stood in for that comparison.
4. **#999**, the overview page (two PRs, each medium, `venv: light`, heavy; takes in #924): Ben's go for both is given (#999 issuecomment-8120730645, found in dff-planner's transcript), the briefs are issuecomment-8120591613. **PR 1 after PR #1061 has merged** (same `trade.html`) and #868's PR 2 is not at work (the order there), and the heavy slot is free (Reads and checks due); PR 2 after PR 1. Ben's word merges each.
5. **#964**, the locked decisions on the Contracts page (medium, heavy): Ben's go is given (#964 issuecomment-8069684775). After #559's PR 2; live by 2027-02-15.
6. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965 (etl lane), which waits until #964 is live.
7. **Held or later:** #1024 (after #663, etl lane) and #1025 (after #664, etl lane), each held for Ben's go; then #665; #907 until 2027-03-01 (Ben's cut, #918); the folder move of #869 after 2027-03-01; #398 after #407; #875 in February, with the one look in Discord at #485 and #986 on its list (#485 issuecomment-8099002112); #1030, the live test of a saved choice, in the first open window; #624, until Ben next opens Power BI.

### Waiting

- **On Ben:** the live test of #1057 (dff-planner's entry in his queue), and his list for #1065.
- **On the planner:** nothing that holds this lane. Its `CLAUDE.md` sentence on the second exception comes in its own text PR (#868 issuecomment-8120667792).
- **On the other lanes:** PR #1064 (#1040, dff-etl-manager), with Ben's word there. Its line that `main` is green on PR #1064 is awaited; until then this lane merges nothing. Until that PR has merged, no PR of this lane changes `review.js`, `tests/test_review_page.py` or `tests/test_review_page_browser.py`.

### In flight

- `a1050-pick-year` (#1050 and #1058, low, heavy), session `f366a70d-7ac0-4fd3-aede-ed2ef1a2729b`, branch `worktree-a1050-pick-year`: PR #1061 at `f19c4a0`, CI running.
- `a1059-preview` (#1059, medium, not heavy), session `7c65eb84-0679-498e-9afc-2faed7639c50`, branch `worktree-a1059-preview`: PR #1066 at `2c5f06d`, CI running.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025` (was dff-builder-manager; no general lane since 2026-12-26, PR #1009): the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line. A file or ticket with no lane goes to dff-planner.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- The merge rules stand in `GOAL-RUN-MERGE.md`, read right before a merge.
- **Board 2** (`python <central checkout>/tools/board.py status benjamininja 2 <issue url> [--to "In Progress"]`): the planner keeps its Ready column since 2026-12-27. Read the card before a dispatch, move it at the dispatch.
- **The heavy slot, 2026-12-27:** taken by #66 and #293 of `benjamininja/Dugout-Standard-App`, both at once on Ben's word there (its #293 issuecomment-8122953187). dugout-standard-app-manager sends one line when both builders are idle; #999 PR 1 waits for it. Sooner, beside them, is Ben's word.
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
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946, #975, #986, #1050 (with #1058). None marked wrong.

### Decided since the last merged state PR

- Ben, 2026-12-27: his word for the merge and closeout of PR #1061 at `fce1b8d` (issuecomment-8123119944), not used, since the head moved; yes to the local preview, by the pane (#1059 issuecomment-8122802485); his go for both PRs of #999 (issuecomment-8120730645).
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
