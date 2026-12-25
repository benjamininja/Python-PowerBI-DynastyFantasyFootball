# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-25, 16:00 UTC, by session `8feae5ff-7994-4467-8881-f73ae26338e8`, working, not prepared; the accuracy pass of the end of the day was made at 16:00 UTC against each ticket and PR named here, and nothing was left unchecked. It has not compacted since its clear. Ben typed `session-dispatch` in this chat on 2026-12-25. Current block: 56 lines, 6,880 bytes; the read list: 47,509 bytes, of which `GOAL-RUN.md` 24,587, over its budget of 20,000 (the general manager's file). Worktrees of this lane: `a485-idp-ranks`, `a788-review` and the state worktree.

**At the start:** read this block first. The resolutions of #164 and #166, an ADR and the plugin's `references/dispatch.md` (21 KB) are read only when a step needs them. In Git Bash set `MSYS_NO_PATHCONV=1` for `git show <ref>:<path>`, and never for a call that hands a file's path to `gh` or `python`.

### Next (in order)

1. **PR #982 (#485, DraftSharks IDP ranks in the bot, medium):** Green at `f6974a8`, reviewed, re-checked and re-proved (PR #982 issuecomment-8070514195). Next: Ben's word for the merge and for the closeout of builder `a485-idp-ranks`, by button in this chat, since the PR changes `docs/adr/`. Before the merge, read `main`'s newest `tests` run. The PR says `Refs`: the look in Discord waits for a host (#875).
2. **#975**, the Build a Trade labels when a team is set back to the empty choice (low, heavy, no go needed): **from 2026-12-26 on, not before** (Ben winds down on 2026-12-25). Its brief is on the ticket (#975 issuecomment-8070114675). Dry run first: on 2026-12-25 the heavy slot was held by `e959-two-seasons` and one more. dff-etl-manager sends a line when the first is stopped.
3. **#868, the Contracts page** (high, heavy, two PRs): Ben's go is given (#868 issuecomment-8069683894). It starts after the first daily run of #961 (PR #974, etl lane), and its first dispatch is the scoping session (`GOAL-RUN.md`, Stages). PR 1 on `main` by 2027-01-24; PR 2 waits until Ben has looked at the live page.
4. **#964**, the locked decisions on that page (medium, heavy): Ben's go is given (#964 issuecomment-8069684775). After #868's PR 1 and #559's PR 2; live by 2027-02-15.
5. **#966**, the bot's `/contract-moves` answers with its table only (low, no go needed): after #965, which is not this lane's.
6. **#788**, PR #901 at `eec3371`: both reviews are closed (issuecomment-8005606926, issuecomment-8033896415). It conflicts with `main`. When #789 (etl lane) is near, it takes `main` in once; then the export, a new security read and Green at the new head. The two merge together, on Ben's word, and `a788-review` is closed out after it (PR #901 issuecomment-8005553481).
7. **#682** stays open for Ben's smoke test of a save on the choices page, in the first open window: the re-sign window of season 2027-2028 (#913 issuecomment-8042820447).
8. **#986**, the card takes the position from the row that holds the rank (advisory of PR #982): it waits for the planner's tier and label.
9. **Held or later:** #663 for a design pass (#663 issuecomment-8004971749), then #664, then #665; #924 for the overview page of #960; the folder move of #869 after 2027-03-01. With Ben first: #398 (after #407), #875 (February). Power BI tickets are on Ben's hold (PR #563).

### Waiting

- **On Ben:** the merge word for PR #982 at `f6974a8`, asked by button in this chat.
- **On the planner:** the overview page in the grill of #960, the design pass of #663, and the documents that still name the old address of the trade page (PR #957 issuecomment-8068463641).
- **On the etl lane:** the first daily run of #961, before #868; the stop of `e959-two-seasons`, before #975.

### In flight

- `a485-idp-ranks` (#485, medium), session `b3ed25c0-d6a8-45fa-87e0-3459083b14e9`, branch `worktree-a485-idp-ranks`: PR #982, Green at `f6974a8`, waits for Ben's merge word; the builder is idle.
- `a788-review` (#788, medium), session `8cdec6e4-7b2c-46b0-842c-9f6af14be0f6`, ended; branch `worktree-a788-review` at `eec3371`, pushed. State-back on #788.
- PR #563 (#556, Power BI): on Ben's hold.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep. A queue entry goes to it ready to paste, with this session's id on the `Session:` line.
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration.
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **Merge:** `main`'s newest `tests` run is read in a call of its own, then the merge in the next, with `--match-head-commit` and **without `--delete-branch`** (tools #389 issuecomment-8035645691). The Pages deploy takes about a minute; `data/meta.json` on the site names its commit.
- **Closeout:** `git fetch origin`, stop the idle session by its short id, wait until its process is gone, the dry run, the apply, then `claude rm`. A builder of an earlier session is closed out on Ben's direct word, so the merge question asks for both.
- **Dispatch:** the ticket's text and comments again, then the dry run. A builder is told to open its PR without `--draft`.
- **This file:** enter its worktree first, copy the text in from the scratchpad, and push in a call of its own that does not name `main`.
- **The builders' list:** `claude agents --json` with `jq` in Git Bash.
- **Re-proof of a page:** the `docs-build` job runs the export (the PC has no `fastapi`); the Browser pane opens the builder's page by its `file://` address, without data.
- **Reviewers:** a packet says that the ticket's link is not opened. `security-review` gets the PR's two commits by name. While one runs, this session does not switch worktrees, so near the size limit it starts none.
- **Ben's browser tabs** (his words, 2026-12-25): the trade page and GM Desk, signed in, are open in the in-app browser. A live check uses those two, reloads only to see a new version, and never signs out.
- **No-go dispatches of this lane, for the planner's count on #746 by 2027-01-18:** #279, #917, #921, #932, #936, #925, #935, #945, #942, #955, #946. None marked wrong.

### Decided since the last merged state PR

- Ben, 2026-12-25: the bot's defensive boards keep the league's position and are ordered by DraftSharks' overall rank (PR #982 issuecomment-8070215440).
- Ben, 2026-12-25: the trade page is named "GM Desk: Trade-Bud" (#944 issuecomment-8066708740); three answers on the commissioners' page (#868 issuecomment-8066928749); #924 is held for #960.
- Ben, 2026-12-24: GM Desk is the front page, and only the folder move waits for March 1 (#869 issuecomment-8042829588); the January 8 date is lifted for the GM Desk pages (#682 issuecomment-8034899717).
- This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`; builder prefix `a`; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
- Milestones: "Owners' app" (GM Desk; its map #658 is closed), milestone "Review queue" (#788, #789, #790).
