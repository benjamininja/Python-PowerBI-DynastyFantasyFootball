# APP-MANAGER: the app lane manager's state

The working copy of dff-app-manager's state. It links to the record on
GitHub and does not replace it. Only the newest state is kept: earlier
ones are in git (`git log -p -- .claude/memory/APP-MANAGER.md`).

## Current

**Saved:** 2026-12-30, 18:06 UTC, by session `baca504a-12c3-4e45-a6a0-ee40f12d2483`, **prepared**, at the relaxed end of the day (Ben's word in dff-planner's chat, about 18:05 UTC). dff-planner reset this chat at about 16:50 UTC, and Ben's `session-dispatch` word, typed in this chat on 2026-12-30, carried over. It has not compacted since its clear. No run, terminal tab, subagent or question to Ben is open. **The accuracy pass** was made at this save, each item against its ticket; not checked: the board's columns, and whether the local preview starts. `main` is green at `9bb125a` (`tests` and `pii-scan`). The block has about 36 lines and 3,814 bytes, the read list about 41,100 bytes with it.

### Next (in order)

1. **#1107, PR 3 of 3 (medium, heavy): a fresh builder first thing in the morning,** in the place of the second one, which saved at 300K. It goes on in the same worktree, under the same name, on brief 3 with its point 8 and Ben's go (issuecomment-8186702043, issuecomment-8186806740). Its work list is the second state-back, issuecomment-8228500543. The start is the new one, by the line for all projects (tools PR #650).
2. **At its PR:** the review, the re-proof with the seven roles of the brief and point 8 (F4, F6, F7), the local preview for Ben (recipe: #999 issuecomment-8186958132, the same for `routers.contracts`), then his merge word. In that look he also uses the role switch once, which closes **#1164**. #1107 closes after one signed-in look at the live page, made after PR 3 (issuecomment-8228036124).
3. **#1188, the activity in units (medium, heavy),** Ben's go: its issuecomment-8226016411. It starts once dff-planner has read it against `main` after PR 3 and moved it to Ready.
4. **Then, in dff-planner's order** (#884 issuecomment-8226020754), each once it stands in Ready: #1139 (low), #1108 (medium, no go yet), #1176 (medium, Ben's go: issuecomment-8224743172; on `main` by 2027-02-28, so ahead of the others if January runs short), #1112 (medium, no go yet, after #1111 of the etl lane). **#1193** (low, Ben's go: issuecomment-8227223166) starts when #1106 of the etl lane is closed.

### Waiting

- **On Ben:** nothing. This lane has no queue entry.
- **On dff-planner:** the readings of #1188 and #1139 after PR 3; a place for notes 1 to 5, 12 and 13 of #884 issuecomment-8224348191, which are read before a dispatch until then.
- **Held or blocked, each with its trigger:** #1178, the script of tools #648; #1024, #663; #1025, #1169 and #664; #665, #1025; #398, the talk #407; #1030, the first open window; #907 and #869, 2027-03-01; #875, February 2027, with the look in Discord of #485 issuecomment-8099002112; #624, Ben's next time in Power BI.

### In flight

- **`a1107-team-page`** (#1107 PR 3), second builder, session `ae257384-4559-47dc-91bd-5d352147b6f6`, saved and idle, no PR. Branch `worktree-a1107-team-page` at `4c5fc70`, pushed and clean. Static tests: 139 passed at `a098a7a`, by its own report; the browser tests have not run since the rewrite. It is stopped by its short id `ae257384` right before the fresh one starts.

### Peers

- dff-planner `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-docs-manager `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`: the owner's queue, the pull of the main checkout, the branch sweep
- dff-etl-manager `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`: the turn for a migration
- tools-builder-manager `local_16fb63ef-dbeb-445a-8e53-894900befbd4`

### Reads and checks due

- **By 2027-01-18:** each new dispatch with no go is added on #746, below issuecomment-8230008290 (19 so far, none wrong).

### Decided since the last merged state PR

- Each decision stands on its ticket: #869, #1107, #1108, #1154, #1164, #1176. This file is not on `main`: its first state PR opens at a check-in with Ben.

## Reference

- Lane: folders `mouserat_trade-bud/`, `discord_bot/`, `pbi/`, and `.github/workflows/app-browser.yml`; builder prefix `dff-a` for a new ticket's first builder; label `lane:app` (`GOAL-RUN.md`, "Lanes").
- The main checkout is shared: nothing is written there. This file is edited in the worktree of `state/dff-app-manager`, entered with `EnterWorktree` and left with keep, and saved with the plugin's `scripts/save_state.py`.
- GM Desk's five pages and their order are Ben's (#791, the design as confirmed).
