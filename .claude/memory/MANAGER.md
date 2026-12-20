# MANAGER — the builder manager's state

The dynasty builder manager's working copy of its state. It links to
the record on GitHub and does not replace it. **Only the newest state is
kept here.** Every earlier block is in this file's git history:
`git log -p -- .claude/memory/MANAGER.md` (trimmed 2026-11-22 on the
owner's button; the last long version is at commit `995f0cf`).

Read order at a start: the role file's list, then this file, then the
main checkout's `NEEDS-OWNER.md` (the one copy the owner's pane reads).

## Standing facts

- **Paths.** Repo root `C:\source\Github\Python-PowerBI-DynastyFantasyFootball`
  (since the tools #235 move; any OneDrive path is stale). Tools repo
  `C:\source\Github\skills-plugins-hooks-agents`. The dispatch script is
  in the session-dispatch plugin's `scripts/` folder.
- **session-dispatch** must be typed by Ben in each session before any
  dispatch, merge, resume or closeout.
- **Merge (since PRs #694 and #703):** one read of
  `gh pr view <n> --json mergeStateStatus,statusCheckRollup`. Every check
  SUCCESS with no conflict is Green. Post a short Green note on the PR,
  merge squash pinned with `--match-head-commit`, then `git pull
  --ff-only` and read CI on main's new commit. `scripts/reproof.py` is
  only for chasing a failure CI shows; its review-finding lines hold row
  keys, so post counts only.
- **Dispatch from PowerShell without `2>&1`:** Windows PowerShell 5.1
  turns git's stderr into a stopping error, and the script fails after
  making the worktree. A re-run reuses the worktree.
- **Closeout:** `claude rm <id>` removes the worktree and the local
  branch. A squash-merged branch with more than one commit shows `+` in
  `git cherry`: check that the branch's files have no diff against main
  instead, and say so to Ben.
- **The Daily Run** is the `etl-daily` GitHub Actions workflow. Its log
  (`gh run view <id> --log`) holds each step's error tail, the same
  text the Discord summary posts.
- **The bot** runs on Ben's PC from `discord_bot`
  (`.\.botvenv\Scripts\python.exe bot.py`) in a terminal tab of the
  manager's session. A clear can close it: check and restart.
- **Ben's standing merge word, each when GREEN:** #616, #623, #597, #626.
  It never covers a parked Decision (an ADR amend, a DROP COLUMN).
- **The reset prompt** is a local file in the owner's profile, outside
  every repository, one per repo and role (tools #217). A new session
  told to read it, with none in its chat, looks there before it rebuilds
  from this file.
- **The queue is edited with the owner-queue command line** (add, remove,
  prune), never by hand for a whole entry. A pane Note is recorded on the
  entry's ticket word for word before the entry is removed.
- **A pane Note is not approval,** even when its words approve. Bring it
  to Ben by button in chat, then act. A tick is not approval of a merge
  either: an entry that asks for a merge is a Decision, so the pane
  writes an Answer, and it never offers the tick as a way to approve.
- **An owner's settings edit** is made by Ben in the main checkout. On
  his word the manager copies the file unchanged to a branch and a PR.
  After that PR merges, restore the main checkout's copy and pull at
  once: git refuses a pull over the same edit left uncommitted.


## CURRENT STATE (2026-12-20, refreshed by the planner for a new manager session)

**Read this block first.** Ben's PC was reinstalled on 2026-12-18 and no manager has run since 2026-11-29. The planner (session `9fbf9480-d483-4a50-a752-4fea19aa52e4`) wrote this block on Ben's approved plan of 2026-12-20. The block below it is the last manager's own save: its open items are still work, its sessions, worktrees and paths are gone.

- **Role:** dff-builder-manager (was dff-central-builder-manager; PR #847). **State branch:** `state/dff-builder-manager`, worktree state-manager. The old branch stays until Ben's word.
- **main** is at `9d51aef`. Since #835 (2026-12-05) it gained only data refreshes.
- **In flight:** nothing. No builder runs. Open PRs: #847 (the rename), #852 (draft, the planner state; it replaced #829), #827 (draft, b473), #595 and #563 (parked).
- **Gone:** every old session and worktree, `data/raw/`, `NEEDS-OWNER.md`, and b473's uncommitted files. Its pushed commits are in #827. The old Next item 2 (#473, a comparison over raw captures) cannot run as written: wait for the planner's re-scope.
- **The bot** ran on Ben's PC; as rebuilt, the PC has no file to run it with until Ben's `discord_bot` secrets and environment are back.
- **Claude's program** is installed by WinGet. Type `claude.exe` with its ending, so the managers' allow rules match. Ben changed `claude` in `.claude/dispatch.json` to the bare name; that edit is uncommitted in the main checkout: copy it unchanged to a branch and a PR on his word.

### First steps, in order

1. Ben types the `session-dispatch` command. Until then, read only.
2. Rebuild `NEEDS-OWNER.md` in the main checkout with the owner-queue command line, from what GitHub shows open: the planner's two entries (#429, #673) and the manager's (#760: delete `FANTRAX_EMAIL`, `FANTRAX_PASSWORD` and `FANTRAX_TOTP_SECRET` from the environments `etl` and `fantrax-spike`; Ben's answer is on the ticket).
3. Check the ground: `C:\Users\benha\.claude\dispatch-projects.json` exists, `supabase-dynasty` is connected, the main checkout's `.venv` is there, and a dispatch dry run prints its plan with no refusal.
4. Ask Ben's go for **#848** (medium), the first builder. It needs no key.
5. **#849** (medium) waits for the football key and the planner's word. **#850** is low. **#851** comes after the daily run is green.
6. Then the old Next list below, each item read against its ticket first.

## LAST MANAGER'S OWN SAVE (2026-11-29, fifty-fourth save, prepared for a CLEAR at Ben's word; session `7591870c-7365-4c37-8fde-cc90985849f1`)

Done items left this block: their records are on GitHub.

- **Saved:** 2026-11-29 ~20:10Z by session `7591870c-7365-4c37-8fde-cc90985849f1`, prepared for a CLEAR (Ben asked; 4 compacts since the last clear). After the clear the count is 0. Ben must invoke session-dispatch again before any dispatch, resume, merge or closeout.
- **Heads.** origin/main at `140fd83` (#828, planner ADR-0015 line), after `226119b` (#825), `6454356` (#822), `a022e67` (#824). Main green (tests at 226119b SUCCESS).
- **State branch.** `state/dff-builder-manager` (worktree `.claude/worktrees/state-manager`, with a `.venv` junction: cmd /c rmdir it before any worktree remove). After a state PR merges, push the branch again from main. The shared `docs/state-2026-11-22` and its worktree are removed; the reset prompt file is deleted. Start line: the role file's.
- **Rules in force.**
  - Six required checks. GOAL-RUN.md's closed list merges on Green alone; a ledger change also needs cap-ledger-auditor clean.
  - No-go trial to 2026-12-12 for low and haiku tickets not held or backlog. Under it: #773, #520 and #779, all merged, all went right.
  - venv: full cannot dispatch here: the dispatch config has no setupFull list (Ben's to add if ever needed).

### Next
2. **#473 brief 4, round step 1 (manager's).** Post on #473 the capture-comparison lines for DL, LB and DB under each Offense-group category, Fantrax count and points only, from 02i at `ef4b9f1`. This session lacks the earlier printed block, so make the run again: a temp worktree at ef4b9f1, junctions `.venv` and `data\raw` (cmd /c mklink /J), ETL_STORAGE unset, no Fantrax call; cmd /c rmdir both junctions BEFORE git worktree remove. All 0: wake b473-history (session `24575614-f591-4e0c-a050-0086adf40baa`, dispatched by an earlier session: its resume needs Ben's direct word) with the round (#473 issuecomment-7256425844). Any above 0: tell the planner; the builder stays parked.
3. **#784** merged (PR #800, f525b44, Ben's word), b784 closed out. The builder's state-back asks the manager to read the next two scheduled runs in a row (review tables filed, no publish held); post the read on #784. **#787:** planner read no breach (#787 issuecomment-7259337514); PR #818 merged on Ben's word (9d305cf); b787-reviewread (`b464ce5c-bfe2-4cc2-a00d-3eaa2b9777b4`) built PR #822 (12d1789); planner read no breach (pull/822#issuecomment-7259694973); PR #822 (6454356) and PR #825 (226119b, rename plus header line, on Ben's word) MERGED; b787 and b787-migorder closed out; migrate run 46298369580 pushed the file (SUCCESS): the review objects are live (#787 issuecomment-7261054605).
4. **#682** restated by the planner: waits on the #786 smoke test (passed); merges outside 2026-12-03 to 2027-01-07.
5. **#520:** after the first scheduled run past a3df887 writes a period from 04m --live, post its counts on #520 and close it.
6. **Ben's go (#412 issuecomment-7258793227)** for #780, #785, #787 to #790, #522, #523, each when ready, without asking again. **#785** merged (PR #817, 3fd9546, Ben's word), b785 closed out; F2 sent to the planner as a design note. On its green: pr-code-reviewer with supabase-auditor's file named (etl_helpers, etl_run_log, run_pipeline), effort high; merge on Ben's word (run_pipeline.py). **#819/#780** merged (PR #824, a022e67, Ben's word; F1 fixed and re-checked); PR #816 closed unmerged; b819 and b780 closed out (b780 on Ben's word). The held key migration APPLIED on Ben's approval (run 46294070009, apply-held SUCCESS; #819 issuecomment-7260417882). Seed DONE via `run.ps1 -Store` (a bare run writes parquet: the seam reads only the environment): 33 rows written, 0 held for two teams (#819 issuecomment-7260501023). #788 and #789 UNBLOCKED (planner checked both bodies: #788 issuecomment-7260840066 with a new first step, #789 issuecomment-7260840634; Ben chose (a) new review row, ADR-0015 line merged as 140fd83). FIRST NEXT STEP after the clear and Ben's session-dispatch invoke: dispatch #788, then #789 (it merges with #788), under Ben's #412 go, tier from each ticket. Gap #826 stopgap: before merging any PR that adds a migration, check its file sorts after the newest on main. Next: #788 after #787; #789 after #787, merges with #788; #790 after #789 (workflow: planner read). #522 needs #473 b3/b4 and the planner's restatement; #523 needs #521 (no go yet) and restatement. #524 waits on Ben in the planner's chat.
7. **Tools #193 and #235** (the manager's own): read.
8. **Cleanups, low:** #655 (issuecomment-7260230429: dispatch setup list is the full install for light briefs; three scratch worktrees outside the folder, branches docs/218-haiku-sentence, docs/builder-state-234, fix/292-notebook-text-m) and #237 (issuecomment-7260230871: about 80 local branches with gone remotes): one read-only pass, then one list to Ben; deletes only on his word. Queue Decision on the planner's two leftover worktrees (#655) was written by the planner itself (told: send entries instead).

### Waiting
- On Ben (queue): "Delete the Fantrax sign-in secrets" (#760), Session `7591870c-7365-4c37-8fde-cc90985849f1`; his answer (delete, spike copies too) is on #760; the old note on it was answered in chat. Planner entries #429 and #673, Session `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (re-keyed).

### In flight
- Running: none. Lesson: resume_plain only after `claude stop`; an idle bg session still counts as running and a resume then starts a copy without builder settings. Parked: b780-teamnames (#780, PR #816).
- Parked: b473-history (#473, until step 1 above). Draft PR #827 opened for its 7 pushed commits (#473 issuecomment-7260838878); its worktree holds 4 uncommitted files plus a migration dated 20261128183143 that must be regenerated, never committed.
- Open PRs: #827 (draft, b473), #595 (b589, parked), #563 (b556, Power BI backlog).
- Main checkout dirt, not the manager's, left alone: `.claude/builders.settings.json` modified (Ben's settings file), untracked `.agents/` and `GEMINI.md`.
- Worktrees (closeout --list): merged and still there 0; no commit of its own 0; unknown 0; open PR 2; locked 3; no readable HEAD 0; refused for another reason 3; outside the folder 3.

### Peers
dff-planner `2c3022b7-7a02-42e9-aa92-3d141c5150ae` (new after its clear); Tools-builder-manager `27099e78-7447-4c65-9f33-826fa09bed48`; Tools-central-planner `39d5ae79-2e67-480c-9def-187bfc12eff5`; personal-assistant `db3a19a7-8572-4e0a-84a0-226b42a747c3`. SendMessage by name.

### Reads and checks due
- Tools closeout pulls done (770bcb6, 2026-11-29): tools #369 added a builders' stop-check hook, so a clear is due (already due: third compact). Machine lock: ask Tools-builder-manager before the #473 02i rerun.
- Saturday mornings: after Ben's export, run `.venv/Scripts/python.exe scripts/load_fantrax_history.py` and post counts on #770.
- Advisor baseline: security INFO 5, WARN 1; performance unindexed FK 42, unused index 1, WARN 4 and 2.
- Before a local full test run, ask Tools-builder-manager for the machine line.

### Decided since the last merged state PR
- PR #825 merged on Ben's word (226119b), migration pushed, main green; PR #828 merged; its queue Action removed (Ben ticked). Tools now at f21d444 (#375 closeout stale lock, #352 owner-queue Session line and parking text).
- Planner (prepared for its clear): #788/#789 checked against main; gap #826; ADR line Action (PR #828) queued. Planner sends its new session id after its clear: re-key its queue entries then.
- Before the clear, on Ben's ask: every worktree surveyed; only b473 had pushed work without a PR, so draft PR #827 opened.
- PR #825 failed the drift test; Ben chose Rewrite line 1; builder resumed; #789 F1 queue entry removed after the planner's record.
- #789 F1 Decision queued for the planner; Ben answered (a), relayed.
- PR #822 (#787) merged on Ben's word (6454356); b787 closed out; migrate push failed on file order; b787-migorder dispatched on Ben's word.
- #819 team-name seed ran from main (a022e67) through run.ps1 -Store; counts on #819.
- The #819 key migration applied on Ben's approval; its queue Action removed.
- PR #824 (#819, #780) merged on Ben's word (a022e67); PR #816 closed; b819, b780 closed out; #655 queue Decision removed after the planner recorded Ben's answer.
- PR #821 (#811) merged on Ben\'s word (39026ce), b811 closed out.
- PR #817 (#785) merged on Ben\'s word (3fd9546), b785 closed out; PR #820 (planner, ADR-0018) merged on Ben\'s word (c5d51e2); #819 dispatched on Ben\'s go by name; #811 dispatched.
- PR #818 (planner, ADR-0026 names for #787) merged on Ben\'s word (9d305cf); b787 released; b811 half-dispatch cleaned on Ben\'s word (branch delete left to Ben).
- PR #800 (#784) merged on Ben's word (f525b44), b784 closed out; #787 dispatched; #780 Decision answered (a) by Ben; #506 and #512 closed on the planner's rulings.
- #786 smoke test passed on the live page (Ben, 2026-11-29); both #786 queue entries removed.
- PR #812 (#803) merged on Ben's word (85c91db), b803-browserci closed out; GOAL-RUN table of checks PR #815 merged on Ben's word (05db733); planner PR #813 merged on Ben's word (d9f3583). Tools #363 count posted (issuecomment-7258341479).
- #803 dispatched on Ben's go; #786 Owner Actions 1 to 3 done by Ben, smoke test failed on the exposed schemas (#786 issuecomment-7258009255); tools #360 lock figures posted (tools #360 issuecomment-7258062618).
- PR #808 (#806) merged on Green plus the planner's read (39339e2), b806 closed out; planner PR #810 merged on Ben's word in the manager's chat (7b65367).
- PR #809 (#786) merged on Ben's word (5da6a1c); b786 closed out; #786 Owner Actions 1-3 queued.
- PR #804 (#801) and #807 (#805, GOAL-RUN) merged on Ben's word (01d9799, 29ffd9e); b801-myroles closed out; #806 dispatched under the trial.
- PR #797 and #795 merged on Ben's word (46fa9a1, 522309b); b793-reviewregistry closed out; #801 dispatched on Ben's go; shared state branch and worktree removed.
- PR #798 merged on Ben's word (065a7fe); state moved to `state/dff-central-builder-manager`.
- PR #796 merged (`9a4b17f`) on Ben's word; #786 dispatched on Ben's go; Ben chose to keep repo auto-delete and change the #794 text.

## Queue entries raised

- None open.
